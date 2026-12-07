"""Freeze 500 questions and a replay subset for incremental learning from v3."""
import csv
import hashlib
import io
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
import re
import unicodedata
from scripts.second_age_question_seeds import CARDS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/second_age_sft_v4'
PAGES = ROOT / 'data/second_age_v1/source/pages.jsonl'
SYSTEM = ('Answer questions about programming, computer science and its history accurately. '
          'Attribute historical claims to the named source. Do not invent facts, dates, quotations or unsupported attributions.')
CHAPTERS = [(30, 1), (56, 2), (88, 3), (130, 4), (173, 5), (207, 6), (256, 7)]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return [json.loads(s) for s in Path(path).read_text(encoding='utf-8').splitlines() if s.strip()]


def normalize(text):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', text).translate(
        str.maketrans({'’': "'", '‘': "'", '–': '-', '—': '-'}))).casefold()


def main():
    pages = {p['pdf_page']: p for p in read(PAGES)}
    source_manifest = json.loads((PAGES.parent / 'manifest.json').read_text(encoding='utf-8'))
    if sha(PAGES) != source_manifest['pages_sha256']:
        raise ValueError('Page extraction changed')
    pdf = ROOT / source_manifest['source_file']
    if sha(pdf) != source_manifest['source_sha256']:
        raise ValueError('Source PDF changed')
    candidates = []
    for number, cards in CARDS.items():
        p = pages[number]
        if sha_text(p['text']) != p['text_sha256']:
            raise ValueError('Page checksum mismatch')
        chapter = max([c for start, c in CHAPTERS if number >= start], default=0)
        for index, (q, a, reverse_q, reverse_a, anchor) in enumerate(cards):
            if normalize(anchor) not in normalize(p['text']):
                raise ValueError(f'Unsupported source anchor: {number}/{index}: {anchor}')
            # 25 whole fact cards held out: prologue, two complete pages,
            # and six Norman/connectionism cards. The plants card remains train.
            held_out = number in (13, 34, 121) or (number == 287 and index < 6)
            fact = f'second-age-p{number:03d}-f{index:02d}'
            for direction, question, answer in [('forward', q, a), ('reverse', reverse_q, reverse_a)]:
                split = 'validation' if held_out else 'train'
                keyword = question.split()[0].upper()
                if keyword not in {'WHAT', 'WHY', 'WHERE', 'WHEN', 'HOW', 'WHICH', 'WHO'}:
                    raise ValueError(question)
                candidates.append(dict(id=f'{fact}-{direction}', fact_id=fact, group_id=fact,
                    split=split, usage='validation_only' if held_out else 'training',
                    approved_for_training=not held_out, approved_for_evaluation=held_out,
                    qualification='User-requested experimental dataset; assistant source review, not independent human review.',
                    keyword=keyword, direction=direction, chapter=chapter, kind='closed_book_qa',
                    messages=[dict(role='system', content=SYSTEM),
                              dict(role='user', content='In The Second Age of Computer Science: ' + question),
                              dict(role='assistant', content=answer)],
                    provenance=dict(book='The Second Age of Computer Science: From ALGOL Genes to Neural Nets',
                        author='Subrata Dasgupta', pdf_page=number, printed_page=number-29 if number>=30 else None,
                        source_sha256=source_manifest['source_sha256'], page_text_sha256=p['text_sha256'],
                        evidence_anchor=anchor, source_text=p['text'],
                        review_status='Assistant read this page; anchor checks establish traceability, not entailment.')))
    train = [r for r in candidates if r['split'] == 'train']
    held = [r for r in candidates if r['split'] == 'validation']
    assert len(candidates) == 500 and len(train) == 450 and len(held) == 50
    assert not {r['fact_id'] for r in train} & {r['fact_id'] for r in held}
    # Exact training-question loss is explicitly labeled memorization, not generalization.
    known = []
    for chapter in range(1, 8):
        known.extend([r for r in train if r['chapter'] == chapter and r['direction'] == 'forward'][:2])
    retention = read(ROOT / 'data/keyword_sft_v3/validation_known_facts.jsonl')
    old_train = read(ROOT / 'data/keyword_sft_v3/train.jsonl')
    # Round-robin over contributors before taking 100, preserving all 33.
    buckets = defaultdict(list)
    for row in old_train:
        buckets[row['contributor']].append(row)
    replay = []
    while len(replay) < 100:
        for name in sorted(buckets):
            if buckets[name] and len(replay) < 100:
                replay.append(buckets[name].pop(0))
    for label, rows in [('replay', replay), ('retention', retention)]:
        for row in rows:
            row['id'] = 'v4-' + label + '-' + row['id']
            row['messages'][0]['content'] = SYSTEM
    from transformers import AutoTokenizer
    from tokipona_torch.data import inspect_example
    tokenizer = AutoTokenizer.from_pretrained(str(ROOT / 'models/SmolLM2-360M-Instruct'), local_files_only=True)
    for row in candidates + replay + retention:
        audit = inspect_example(row, tokenizer, 512)
        if audit['truncated'] or not audit['eos_supervised']:
            raise ValueError('Incomplete response: ' + row['id'])
        row.update(total_tokens=audit['original_tokens'], supervised_tokens=audit['supervised_tokens'])
    prompts = [normalize(r['messages'][1]['content']) for r in candidates]
    assert len(prompts) == len(set(prompts))
    assert all(r['messages'][1]['content'].endswith('?') for r in candidates)
    files = {}
    for name, rows in [('questions.jsonl', candidates), ('train.jsonl', train),
                       ('validation_new_facts.jsonl', held), ('validation_seen_questions.jsonl', known),
                       ('replay_v3.jsonl', replay), ('validation_v3_retention.jsonl', retention)]:
        files[name] = ''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in rows).encode('utf-8')
    table = io.StringIO(newline='')
    writer = csv.writer(table)
    writer.writerow(['id', 'fact_id', 'split', 'keyword', 'chapter', 'pdf_page', 'question', 'answer', 'source_anchor'])
    for r in candidates:
        writer.writerow([r['id'], r['fact_id'], r['split'], r['keyword'], r['chapter'], r['provenance']['pdf_page'],
                         r['messages'][1]['content'], r['messages'][2]['content'], r['provenance']['evidence_anchor']])
    files['questions.csv'] = table.getvalue().encode('utf-8-sig')
    inputs = [PAGES, PAGES.parent/'manifest.json', pdf, Path(__file__),
              ROOT/'scripts/second_age_question_seeds.py', ROOT/'data/keyword_sft_v3/train.jsonl',
              ROOT/'data/keyword_sft_v3/validation_known_facts.jsonl']
    manifest = dict(version='second-age-incremental-v4', questions=500, fact_cards=250,
        train_questions=len(train), held_out_questions=len(held), seen_question_evaluation=len(known),
        replay_examples=len(replay), retention_examples=len(retention), source_pages=len(CARDS),
        keywords=dict(sorted(Counter(r['keyword'] for r in candidates).items())),
        max_tokens=max(r['total_tokens'] for r in candidates+replay+retention), system=SYSTEM,
        input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
        output_sha256={name:sha_text(data) for name,data in files.items()},
        limitations=['500 questions access 250 fact cards in two directions; not 500 independent facts.',
            'Selected readable text from 36 pages; not exhaustive book coverage.',
            'Held-out fact cards have no training forms, but topics and one source page can overlap.',
            'Seen-question loss uses exact training questions and measures memorization only.',
            'Historical source claims and extraction spelling are not independently fact-checked.',
            'Font-encoding warnings occurred in extraction; damaged code/equations and bibliography pages were avoided.',
            'Reduced loss and source anchors do not establish factual answer accuracy.'])
    files['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    for name,data in files.items():
        if (OUT/name).exists() and (OUT/name).read_bytes()!=data:
            raise ValueError('Preserve differing existing dataset: '+name)
    OUT.mkdir(parents=True,exist_ok=True)
    for name,data in files.items():
        (OUT/name).write_bytes(data)
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('input_sha256','output_sha256')},indent=2))


def sha_text(value):
    return hashlib.sha256(value.encode('utf-8') if isinstance(value,str) else value).hexdigest()


if __name__ == '__main__':
    for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK'):
        os.environ[key]='1'
    main()
