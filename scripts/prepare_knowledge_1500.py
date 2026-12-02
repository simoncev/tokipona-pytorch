"""Prepare 1,500 closed-book candidates: 300 seed pairs, five prompt forms each."""
import csv
import hashlib
import io
import json
from pathlib import Path

from scripts.knowledge_seed_questions import FOCUSED, PROBES

OUT = Path('data/knowledge_sft_v2')
SYSTEM = ('Answer questions about programming and professional development accurately. '
          'When discussing Living by the Code, attribute views to the named interview contributor '
          'and treat the interview as a historical account. Do not invent facts or unsupported attributions.')
MAX_LENGTH = 1024


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]


def forms(name, question):
    # These are controlled contextual variations, not five independently authored facts.
    return [
        f'In Living by the Code, answer this question about {name}: {question}',
        f'According to {name} in Living by the Code: {question}',
        f'Question for {name}, as discussed in Living by the Code: {question}',
        f'Answer based on the interview with {name}: {question}',
        f'Living by the Code — interview with {name}.\n{question}',
    ]


def natural_seeds(path):
    seeds = []
    for row in read(path):
        if row['kind'] != 'interview_qa':
            continue
        p = row['provenance']
        if not set(p['quality_flags']) <= {'question_context_expanded_review', 'compound_question_recovered_review'}:
            raise ValueError('Unexpected extraction flags')
        seeds.append(dict(id='natural-' + p['id'], group_id=p['group_id'], contributor=p['contributor'],
            question=p['question'], answer=f'{p["contributor"]} says in the interview:\n“{p["answer"]}”',
            source_id=p['id'], provenance=p, method='automatically_screened_interview_qa',
            review_status='Source-screened candidate; no independent semantic review. Original answer quoted.'))
    return seeds


def make_row(seed, split, prompt, suffix):
    return dict(id=f'knowledge-v2-{seed["id"]}-{suffix}', seed_id=seed['id'], split=split,
        group_id=seed['group_id'], contributor=seed['contributor'], kind='closed_book_qa',
        source_id=seed['source_id'], provenance=seed['provenance'], method=seed['method'],
        review_status=seed['review_status'], candidate_status='experimental',
        usage='training' if split == 'train' else 'validation_only',
        approved_for_training=split == 'train', approved_for_evaluation=split != 'train',
        qualification='Authorized experimental candidate; mechanical checks are not human semantic approval.',
        messages=[dict(role='system', content=SYSTEM), dict(role='user', content=prompt),
                  dict(role='assistant', content=seed['answer'])])


def main():
    from transformers import AutoTokenizer
    from tokipona_torch.data import inspect_example
    from tokipona_torch.pilot import validate_split_rows

    inputs = [Path(p) for p in (
        'data/book_assistant_v1/full_v1/train.jsonl',
        'data/book_assistant_v1/full_v1/validation.jsonl',
        'data/book_assistant_v1/full_v1/manifest.json',
        'data/book_assistant_v1/sources/train.passages.jsonl',
        'data/book_assistant_v1/sources/source_manifest.json',
        'scripts/knowledge_seed_questions.py', 'scripts/prepare_knowledge_1500.py')]
    previous = json.loads(inputs[2].read_text(encoding='utf-8'))
    for path in inputs[:2]:
        if sha(path) != previous['output_sha256'][path.name]:
            raise ValueError('Existing frozen dataset changed')
    source_lock = json.loads(inputs[4].read_text(encoding='utf-8'))
    passages = read(inputs[3])
    first = {}
    for p in passages:
        if p['split'] != 'train' or p['quality_flags']:
            raise ValueError('Training-only, unflagged source required')
        if hashlib.sha256(p['text'].encode('utf-8')).hexdigest() != p['text_sha256']:
            raise ValueError('Source checksum mismatch')
        first.setdefault(int(p['section_id'].split('-')[1]), p)
    seeds = natural_seeds(inputs[0])
    if len(seeds) != 192:
        raise ValueError('Expected 192 screened original interview questions')
    focused = []
    for section, specs in FOCUSED.items():
        source = first[section]
        for index, (question, answer, evidence) in enumerate(specs):
            if evidence not in source['text']:
                raise ValueError(f'Support not found in section {section}: {evidence!r}')
            focused.append(dict(id=f'focused-{section:02d}-{index:02d}',
                group_id=source['group_id'], contributor=source['contributor'], question=question, answer=answer,
                source_id=source['id'], provenance=dict(source, supporting_substring=evidence),
                method='assistant_authored_source_review',
                review_status='Assistant reviewed against cited training passage; no independent human review.'))
    if len(focused) != 108:
        raise ValueError(f'Expected 108 focused seed pairs, found {len(focused)}')
    seeds.extend(focused)
    train = [make_row(s, 'train', prompt, f'v{i+1}') for s in seeds
             for i, prompt in enumerate(forms(s['contributor'], s['question']))]
    # Interview-disjoint development loss measures transfer, not recall of unseen facts.
    valid_seeds = natural_seeds(inputs[1])
    valid = [make_row(s, 'validation', forms(s['contributor'], s['question'])[0], 'unseen')
             for s in valid_seeds]
    validate_split_rows(train, valid)
    for rows in (train, valid):
        expected = 'train' if rows is train else 'validation'
        if any(source_lock['groups'][r['group_id']] != expected for r in rows):
            raise ValueError('Original source split changed')
    # Known-fact development prompts intentionally share training facts, never training wording.
    recall = []
    for s in focused[:60]:
        prompt = f'What does the historical interview with {s["contributor"]} say about the following?\n{s["question"]}'
        row = make_row(s, 'validation', prompt, 'known-fact-dev')
        row['evaluation_scope'] = 'Seen training fact; held-out wrapper only. Not an independent fact split.'
        recall.append(row)
    probes = []
    for (section, index), question in PROBES.items():
        seed = next(s for s in focused if s['id'] == f'focused-{section:02d}-{index:02d}')
        row = make_row(seed, 'validation', question, 'paraphrase-dev')
        row['evaluation_scope'] = 'Assistant-written paraphrase about a seen fact; development only.'
        probes.append(row)
    tokenizer = AutoTokenizer.from_pretrained('models/SmolLM2-360M-Instruct', local_files_only=True)
    for row in train + valid + recall + probes:
        audit = inspect_example(row, tokenizer, MAX_LENGTH)
        if audit['truncated'] or not audit['eos_supervised']:
            raise ValueError(f'Incomplete target: {row["id"]}, {audit["original_tokens"]} tokens')
        row.update(total_tokens=audit['original_tokens'], supervised_tokens=audit['supervised_tokens'])
        if row['messages'][1]['content'] == row['messages'][2]['content']:
            raise ValueError('Answer copied into prompt')
    prompts = [r['messages'][1]['content'] for r in train]
    if len(train) != 1500 or len(set(prompts)) != 1500:
        raise ValueError('Expected exactly 1,500 unique candidate prompts')
    if {r['messages'][1]['content'] for r in recall + probes} & set(prompts):
        raise ValueError('Development prompt appears in training')
    files = {}
    for name, rows in [('train.jsonl', train), ('validation_unseen_interviews.jsonl', valid),
                       ('validation_known_facts.jsonl', recall), ('generation_probes.jsonl', probes),
                       ('seeds.jsonl', seeds)]:
        files[name] = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode('utf-8')
    table = io.StringIO(newline='')
    writer = csv.DictWriter(table, fieldnames=['id', 'seed_id', 'contributor', 'question', 'answer', 'method', 'pdf_pages'])
    writer.writeheader()
    for row in train:
        spans = row['provenance'].get('source_spans', row['provenance'].get('answer_source', []))
        writer.writerow(dict(id=row['id'], seed_id=row['seed_id'], contributor=row['contributor'],
            question=row['messages'][1]['content'], answer=row['messages'][2]['content'], method=row['method'],
            pdf_pages=', '.join(str(n) for n in sorted({s['pdf_page'] for s in spans}))))
    files['candidate_questions.csv'] = table.getvalue().encode('utf-8-sig')
    manifest = dict(version='knowledge-sft-v2-1500', system=SYSTEM, max_length=MAX_LENGTH,
        candidate_examples=len(train), seed_pairs=len(seeds), prompt_variants_per_seed=5,
        automatic_seeds=192, assistant_reviewed_focused_seeds=108,
        training_interviews=len({r['group_id'] for r in train}),
        unseen_interview_validation=len(valid), seen_fact_validation=len(recall), paraphrase_probes=len(probes),
        final_test_used=False, total_training_tokens=sum(r['total_tokens'] for r in train),
        supervised_training_tokens=sum(r['supervised_tokens'] for r in train),
        max_actual_tokens=max(r['total_tokens'] for r in train + valid + recall),
        input_sha256={str(p): sha(p) for p in inputs},
        tokenizer_sha256={p.name: sha(p) for p in Path('models/SmolLM2-360M-Instruct').glob('*token*.json')},
        output_sha256={k: hashlib.sha256(v).hexdigest() for k, v in files.items()},
        limitations=[
            '1,500 candidate examples are five contextual variants of 300 seed pairs, not 1,500 independent facts.',
            '192 original interview Q/A pairs are automatically screened, not independently semantically reviewed.',
            '108 focused pairs were authored and source-reviewed by the assistant; not independently human-reviewed.',
            'Original interview targets remain attributed quotations; no answer excerpt appears in their prompts.',
            'Book extraction is incomplete; only original training interviews supply training facts.',
            'Known-fact validation shares facts with training by design and measures prompt-form transfer.',
            'Interview-disjoint validation concerns unseen facts; its loss is not a test of learned fact recall.',
            'No-text pages, quarantined passages and unattributed essays remain excluded; final test stays sealed.'])
    files['manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    for name, content in files.items():
        if (OUT / name).exists() and (OUT / name).read_bytes() != content:
            raise ValueError('Preserve frozen outputs; choose a new dataset version')
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        if not (OUT / name).exists():
            (OUT / name).write_bytes(content)
    print(json.dumps({k: v for k, v in manifest.items() if k not in ('input_sha256', 'output_sha256', 'tokenizer_sha256')}, indent=2))


if __name__ == '__main__':
    main()
