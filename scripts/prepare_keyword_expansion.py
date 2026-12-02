"""Build an expanded source-backed keyword dataset without touching older versions."""
import csv
import hashlib
import io
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

for key in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY', 'DO_NOT_TRACK'):
    os.environ[key] = '1'

from scripts.keyword_expansion_seeds import ADDITIONS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/keyword_qa_v2'
PRIOR = ROOT / 'data/keyword_qa_v1'
PASSAGES = ROOT / 'data/book_assistant_v1/sources/train.passages.jsonl'
KEYWORDS = {'WHAT', 'WHY', 'WHERE', 'WHEN', 'HOW', 'WHICH', 'WHO'}

DEVELOPMENT = [
 ((0, 2), 0, 'What should a developer establish before entering advocacy, in Britt Barak’s view?'),
 ((0, 4), 1, 'Which scheduling tool does Britt Barak use to organize personal and professional commitments?'),
 ((1, 2), 2, 'Where did Ellen Shapiro study application development for her certificate?'),
 ((2, 4), 3, 'How does Antonio Leiva suggest starting an email audience for self-published work?'),
 ((6, 2), 1, 'Who helps Corey Leigh Latislaw judge which talk topics will be compelling?'),
 ((14, 4), 0, 'When does Hadi Hariri get several hours of especially productive uninterrupted work?'),
 ((17, 4), 0, 'How would John Sundell arrange meeting participation to include remote colleagues?'),
 ((18, 4), 1, 'Why does Felix Krause exercise midway through his working day?'),
 ((26, 2), 0, 'Which activities recharge Marcin Moskala when he works from home?'),
 ((27, 2), 1, 'How would Iñaki Villar expand a successful limited trial of a new technology?'),
 ((39, 4), 0, 'When should a colleague reply to Slack in Dr. Joseph Howard’s example?'),
 ((41, 2), 2, 'Which editing checks does Ray Wenderlich require for tutorials?'),
 ((42, 4), 0, 'Why does Cate Huston question stories that portray success as entirely deserved?'),
 ((49, 4), 0, 'What does Mark Allison usually create before writing the article itself?'),
]


def read(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalized(text):
    # One-to-one substitutions preserve character offsets into the original text.
    return text.translate(str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"'})).lower()


def evidence_for(text, anchor):
    start = normalized(text).find(normalized(anchor))
    if start < 0:
        raise ValueError('Evidence not found: ' + repr(anchor))
    return text[start:start + len(anchor)], start


def main():
    groups = defaultdict(list)
    for p in read(PASSAGES):
        groups[int(p['section_id'].split('-')[1])].append(p)
    lock_path = ROOT / 'data/book_assistant_v1/sources/source_manifest.json'
    lock = json.loads(lock_path.read_text(encoding='utf-8'))
    previous_manifest = json.loads((PRIOR / 'manifest.json').read_text(encoding='utf-8'))
    for name in ('train.jsonl', 'development.jsonl'):
        if sha((PRIOR / name).read_bytes()) != previous_manifest['output_sha256'][name]:
            raise ValueError('Original keyword dataset changed: ' + name)
    train = read(PRIOR / 'train.jsonl')
    development = read(PRIOR / 'development.jsonl')
    system = train[0]['messages'][0]['content']
    for row in train + development:
        row['id'] = 'kwv2-prior-' + row['id']
        row['dataset_version'] = 'keyword-qa-v2'
        row['construction'] = 'retained_keyword_v1_candidate'
    added = {}
    for (section, index), specs in ADDITIONS.items():
        p = groups[section][index]
        if p['split'] != 'train' or p['quality_flags'] or lock['groups'][p['group_id']] != 'train':
            raise ValueError('Only original unflagged training passages are allowed')
        if sha(p['text'].encode('utf-8')) != p['text_sha256']:
            raise ValueError('Source checksum mismatch: ' + p['id'])
        for number, (question, answer, anchor) in enumerate(specs):
            question = question.format(name=p['contributor'])
            keyword = question.split()[0].upper()
            if keyword not in KEYWORDS:
                raise ValueError(question)
            evidence, offset = evidence_for(p['text'], anchor)
            row = dict(id=f'kwv2-{section:02d}-{index:03d}-{number:02d}',
                seed_id=f'kwv2-{section:02d}-{index:03d}-{number:02d}',
                dataset_version='keyword-qa-v2', split='train', keyword=keyword,
                source_id=p['id'], group_id=p['group_id'], contributor=p['contributor'],
                candidate_status='experimental', approved_for_training=False,
                kind='closed_book_qa', construction='new_assistant_authored_source_grounded_question',
                review_status='Assistant read the cited training passage and authored this concise target; no independent human review.',
                messages=[dict(role='system', content=system),
                          dict(role='user', content='In Living by the Code: ' + question),
                          dict(role='assistant', content=answer)],
                provenance=dict(p, supporting_substring=evidence,
                                supporting_substring_start=offset, supporting_substring_end=offset + len(evidence)),
                source_fact_overlap='Original training interview; some facts may overlap earlier experiments. Not an independent test.')
            train.append(row)
            added[((section, index), number)] = row
    for index, (key, number, question) in enumerate(DEVELOPMENT):
        original = added[(key, number)]
        row = dict(original, id=f'kwv2-development-{index:02d}', split='development',
            messages=[dict(role='system', content=system), dict(role='user', content='In Living by the Code: ' + question),
                      dict(role='assistant', content=original['messages'][2]['content'])],
            evaluation_scope='Different wording of a training fact; development recall only, not unseen-fact accuracy.')
        row['keyword'] = question.split()[0].upper()
        development.append(row)

    prompts = [normalized(r['messages'][1]['content']).strip() for r in train + development]
    if len(prompts) != len(set(prompts)):
        raise ValueError('Duplicate prompts across training/development')
    if len({r['id'] for r in train + development}) != len(train + development):
        raise ValueError('Duplicate example identifiers')
    for row in train + development:
        p = row['provenance']
        if row['keyword'] not in KEYWORDS or not row['messages'][1]['content'].endswith('?'):
            raise ValueError('Question format: ' + row['id'])
        if p['supporting_substring'] not in p['text'] or p['split'] != 'train':
            raise ValueError('Source mismatch: ' + row['id'])
        if sha(p['text'].encode('utf-8')) != p['text_sha256']:
            raise ValueError('Source checksum mismatch: ' + row['id'])
        if row['messages'][2]['content'] in row['messages'][1]['content']:
            raise ValueError('Target leaked into prompt')
        if '\ufffd' in ''.join(m['content'] for m in row['messages']):
            raise ValueError('Unicode replacement character: ' + row['id'])
    from transformers import AutoTokenizer
    from tokipona_torch.data import inspect_example
    tokenizer = AutoTokenizer.from_pretrained(str(ROOT / 'models/SmolLM2-360M-Instruct'), local_files_only=True)
    for row in train + development:
        audit = inspect_example(row, tokenizer, 1024)
        if audit['truncated'] or not audit['eos_supervised']:
            raise ValueError('Incomplete training target: ' + row['id'])
        row.update(total_tokens=audit['original_tokens'], supervised_tokens=audit['supervised_tokens'])

    files = {name: ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode('utf-8')
             for name, rows in [('train.jsonl', train), ('development.jsonl', development)]}
    table = io.StringIO(newline='')
    fields = ['id', 'keyword', 'contributor', 'question', 'answer', 'pdf_pages', 'source_id', 'supporting_text', 'construction']
    writer = csv.DictWriter(table, fieldnames=fields)
    writer.writeheader()
    for row in train:
        writer.writerow(dict(id=row['id'], keyword=row['keyword'], contributor=row['contributor'],
            question=row['messages'][1]['content'], answer=row['messages'][2]['content'],
            pdf_pages=', '.join(str(n) for n in sorted({s['pdf_page'] for s in row['provenance']['source_spans']})),
            source_id=row['source_id'], supporting_text=row['provenance']['supporting_substring'], construction=row['construction']))
    files['questions.csv'] = table.getvalue().encode('utf-8-sig')
    manifest = dict(version='keyword-qa-v2', candidate_training_rows=len(train), development_rows=len(development),
        retained_keyword_v1_rows=previous_manifest['candidate_training_rows'], newly_authored_rows=len(added),
        additional_source_passages=len(ADDITIONS),
        keywords=dict(sorted(Counter(r['keyword'] for r in train).items())),
        contributors=len({r['contributor'] for r in train}), distinct_cited_passages=len({r['source_id'] for r in train}),
        max_tokens=max(r['total_tokens'] for r in train + development),
        source_files_sha256={str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in
                             [PASSAGES, lock_path, PRIOR / 'train.jsonl', PRIOR / 'development.jsonl',
                              Path(__file__), ROOT / 'scripts/keyword_expansion_seeds.py']},
        output_sha256={k: sha(v) for k, v in files.items()}, final_test_used=False, training_started=False,
        checks_passed=['Training-only original group membership', 'Source text checksums',
                       'Exact source evidence retained', 'Unique normalized prompts and example IDs',
                       'No full answer supplied in user question', 'No Unicode replacement characters',
                       'No truncated targets; supervised end marker present'],
        limitations=[
            'Candidate rows, not an independently reviewed factual benchmark.',
            'Question count does not equal independent-fact count; related subquestions share passages and facts.',
            'Development examples share training facts; prepared alongside training data.',
            'Includes prior training sources; earlier knowledge-v2 probes may overlap and are not untouched tests.',
            'Source anchors and checksums prove traceability, not semantic entailment or unique attribution.',
            'No fixed category quotas or wrapper multiplication; counts follow available source support.',
            'Historical technology advice is attributed to its interview, not current technical guidance.',
            'Candidate approval remains false; no training or export was initiated.'])
    files['manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    # Check all existing output paths before writing anything.
    for name, data in files.items():
        if (OUT / name).exists() and (OUT / name).read_bytes() != data:
            raise ValueError('Preserve existing differing dataset: ' + name)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (OUT / name).write_bytes(data)
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
