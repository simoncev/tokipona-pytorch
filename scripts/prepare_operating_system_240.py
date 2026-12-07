"""Freeze 40 operating-system concepts and seven-book replay for v10."""
import csv
from collections import Counter, defaultdict
import io
import json
import os
from pathlib import Path

from scripts.operating_system_question_seeds import CARDS
from scripts.prepare_age_algorithms_240 import normalize, read, sha, sha_text, SYSTEM

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/operating_system_sft_v10'
PAGES = ROOT / 'data/operating_system_v1/source/pages.jsonl'
CHAPTERS = [(3,1),(11,2),(33,3),(49,4),(107,5),(151,6),(193,7),(217,8)]
PRINTED = {c['pdf_page']: c['pdf_page'] - 14 for c in CARDS}
PREFIX = 'In Operating Systems: From 0 to 1: '


def balanced(rows, field, count):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row[field]].append(row)
    result = []
    while len(result) < count:
        before = len(result)
        for key in sorted(buckets):
            if buckets[key] and len(result) < count:
                result.append(buckets[key].pop(0))
        if len(result) == before:
            raise ValueError('Insufficient replay examples')
    return result


def main():
    pages = {p['pdf_page']:p for p in read(PAGES)}
    source_manifest = json.loads((PAGES.parent/'manifest.json').read_text(encoding='utf-8'))
    pdf = ROOT/source_manifest['source_file']
    assert sha(PAGES) == source_manifest['pages_sha256']
    assert sha(pdf) == source_manifest['source_sha256']
    assert len(CARDS) == 40 and len({c['key'] for c in CARDS}) == 40
    candidates = []
    for card in CARDS:
        number = card['pdf_page']
        p = pages[number]
        assert sha_text(p['text']) == p['text_sha256']
        if normalize(card['anchor']) not in normalize(p['text']):
            raise ValueError(f"Missing anchor: {card['key']} / {card['anchor']}")
        held = number in (135,212)
        fact = 'operating-system-' + card['key']
        for variant, question in enumerate(card['questions']):
            scope = 'held_out_concept' if held else ('held_out_paraphrase' if variant == 5 else 'training')
            training = scope == 'training'
            keyword = question.split()[0].upper()
            assert keyword in {'WHAT','WHY','WHEN','WHERE','HOW','WHICH','WHO'}, question
            candidates.append(dict(id=f'{fact}-q{variant}', fact_id=fact, group_id=fact,
                split='train' if training else 'validation', usage='training' if training else 'validation_only',
                approved_for_training=training, approved_for_evaluation=not training,
                qualification='User-requested experiment; assistant source review, not independent human review.',
                evaluation_scope=scope, keyword=keyword, variant=variant,
                chapter=max(c for start,c in CHAPTERS if PRINTED[number]>=start), kind='closed_book_qa',
                messages=[dict(role='system',content=SYSTEM),dict(role='user',content=PREFIX+question),
                          dict(role='assistant',content=card['answer'])],
                provenance=dict(book='Operating Systems: From 0 to 1',
                    author='Do Hoang Tu',pdf_page=number,printed_page=PRINTED[number],
                    source_sha256=source_manifest['source_sha256'],page_text_sha256=p['text_sha256'],
                    evidence_anchor=card['anchor'],source_text=p['text'],
                    review_status='Assistant reviewed prose; anchors prove traceability, not entailment.')))
    train = [r for r in candidates if r['evaluation_scope']=='training']
    held = [r for r in candidates if r['evaluation_scope']=='held_out_concept']
    paraphrases = [r for r in candidates if r['evaluation_scope']=='held_out_paraphrase']
    seen = [r for r in train if r['variant']==0][::3]
    assert (len(candidates),len(train),len(held),len(paraphrases),len(seen)) == (240,180,24,36,12)
    assert not {r['fact_id'] for r in train}&{r['fact_id'] for r in held}
    assert {r['fact_id'] for r in paraphrases} <= {r['fact_id'] for r in train}
    source_specs = [
        ('v3','data/keyword_sft_v3','contributor','validation_known_facts.jsonl'),
        ('v4','data/second_age_sft_v4','chapter','validation_seen_questions.jsonl'),
        ('v5','data/algorithms_sft_v5','chapter','validation_seen_questions.jsonl'),
        ('v6','data/age_algorithms_sft_v6','chapter','validation_seen_questions.jsonl'),
        ('v7','data/computability_sft_v7','chapter','validation_seen_questions.jsonl'),
        ('v8','data/algorithmic_math_sft_v8','chapter','validation_seen_questions.jsonl'),
        ('v9','data/math_thinking_sft_v9','chapter','validation_seen_questions.jsonl')]
    replay = []
    memory = {}
    inputs = [PAGES,PAGES.parent/'manifest.json',pdf,Path(__file__),ROOT/'scripts/operating_system_question_seeds.py',
              ROOT/'scripts/prepare_age_algorithms_240.py']
    for version,folder,field,validation in source_specs:
        old_train = ROOT/folder/'train.jsonl'
        old_valid = ROOT/folder/validation
        inputs += [old_train,old_valid]
        selected = balanced(read(old_train),field,50)
        for row in selected:
            row['id'] = 'v10-replay-'+row['id']
            row['messages'][0]['content'] = SYSTEM
        replay += selected
        memory[version] = read(old_valid)
        for row in memory[version]:
            row['messages'][0]['content'] = SYSTEM
    from transformers import AutoTokenizer
    from tokipona_torch.data import inspect_example
    tokenizer = AutoTokenizer.from_pretrained(str(ROOT/'models/SmolLM2-360M-Instruct'),local_files_only=True)
    for row in candidates+replay+sum(memory.values(),[]):
        audit = inspect_example(row,tokenizer,512)
        if audit['truncated'] or not audit['eos_supervised']:
            raise ValueError('Truncated or unsupervised EOS: '+row['id'])
        row.update(total_tokens=audit['original_tokens'],supervised_tokens=audit['supervised_tokens'])
    prompts = [normalize(r['messages'][1]['content']) for r in candidates]
    assert len(prompts)==len(set(prompts)) and all(q.endswith('?') for q in prompts)
    outputs = [('questions.jsonl',candidates),('train.jsonl',train),('validation_new_facts.jsonl',held),
               ('validation_paraphrases.jsonl',paraphrases),('validation_seen_questions.jsonl',seen),
               ('replay_prior_books.jsonl',replay)]
    for version,rows in memory.items():
        outputs.append((f'validation_{version}_retention.jsonl',rows))
    files = {name:''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode('utf-8') for name,rows in outputs}
    table=io.StringIO(newline='')
    writer=csv.writer(table)
    writer.writerow(['id','fact_id','scope','keyword','pdf_page','question','answer','source_anchor'])
    for r in candidates:
        writer.writerow([r['id'],r['fact_id'],r['evaluation_scope'],r['keyword'],r['provenance']['pdf_page'],
                         r['messages'][1]['content'],r['messages'][-1]['content'],r['provenance']['evidence_anchor']])
    files['questions.csv']=table.getvalue().encode('utf-8-sig')
    manifest=dict(version='operating-system-incremental-v10',questions=240,fact_cards=40,forms_per_concept=6,
        train_concepts=36,train_questions=180,held_out_concepts=4,held_out_questions=24,
        held_out_paraphrases=36,seen_question_evaluation=12,replay_examples=350,replay_per_book=50,
        retention_examples={k:len(v) for k,v in memory.items()},
        source_pages=len({c['pdf_page'] for c in CARDS}),system=SYSTEM,
        keywords=dict(Counter(r['keyword'] for r in candidates)),
        max_tokens=max(r['total_tokens'] for r in candidates+replay+sum(memory.values(),[])),
        input_sha256={str(p.relative_to(ROOT)):sha(p) for p in inputs},
        output_sha256={name:sha_text(data) for name,data in files.items()},
        limitations=['240 question forms access only 40 concepts and repeat canonical targets; not 240 independent facts.',
            'Selected prose across substantive chapters 1 through 8; not exhaustive coverage of the 309-page PDF. Printed page equals PDF page minus 14 in these chapters. Later unfinished sections, erroneous reset details and malformed code examples are excluded. Legacy BIOS claims are scoped to the described example, not UEFI systems.',
            'Four concepts from two whole pages are excluded; related ideas on other pages may overlap.',
            'One question wording per taught concept is withheld; it measures paraphrase transfer, not unseen concepts.',
            'Exact training-question and prior-book memory scopes can overlap training/replay.',
            'Assistant source review only; malformed extracted numerical examples and code were avoided.',
            'Loss, substring matches and successful reload do not establish factual accuracy.'])
    files['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    for name,data in files.items():
        if (OUT/name).exists() and (OUT/name).read_bytes()!=data:
            raise ValueError('Preserve existing differing dataset: '+name)
    OUT.mkdir(parents=True,exist_ok=True)
    for name,data in files.items():
        (OUT/name).write_bytes(data)
    print(json.dumps({k:v for k,v in manifest.items() if not k.endswith('sha256')},indent=2))


if __name__=='__main__':
    for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK',
                'VSCMD_SKIP_SENDTELEMETRY','DOTNET_CLI_TELEMETRY_OPTOUT'):
        os.environ[key]='1'
    main()
