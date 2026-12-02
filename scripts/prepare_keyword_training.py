"""Freeze the user-authorized 400-example keyword training experiment."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/keyword_qa_v2'
OUT = ROOT / 'data/keyword_sft_v3'


def read(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    source_manifest = json.loads((SOURCE / 'manifest.json').read_text(encoding='utf-8'))
    for name, expected in source_manifest['output_sha256'].items():
        if sha(SOURCE / name) != expected:
            raise ValueError('Candidate dataset changed: ' + name)
    train = read(SOURCE / 'train.jsonl')
    known = read(SOURCE / 'development.jsonl')
    unseen = read(ROOT / 'data/knowledge_sft_v2/validation_unseen_interviews.jsonl')
    for row in train:
        row.update(split='train', usage='training', approved_for_training=True,
                   seed_id=row['id'], qualification='User authorized experimental training on 2026-11-29; no independent human semantic review claimed.')
    for row in known:
        candidates = [t for t in train if t['source_id'] == row['source_id']
                      and t['messages'][-1]['content'] == row['messages'][-1]['content']]
        if not candidates:
            raise ValueError('Development target not linked to a training fact: ' + row['id'])
        row.update(split='validation', usage='validation_only', approved_for_training=False,
                   approved_for_evaluation=True, seed_id=candidates[0]['id'])
    probes = known[::3]
    inputs = [SOURCE / 'manifest.json', SOURCE / 'train.jsonl', SOURCE / 'development.jsonl',
              ROOT / 'data/knowledge_sft_v2/validation_unseen_interviews.jsonl', Path(__file__)]
    files = {}
    for name, rows in [('train.jsonl', train), ('validation_known_facts.jsonl', known),
                       ('validation_unseen_interviews.jsonl', unseen), ('generation_probes.jsonl', probes)]:
        files[name] = ''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows).encode('utf-8')
    manifest = dict(version='keyword-sft-v3', candidate_examples=len(train), seed_pairs=len(train),
        prompt_forms_per_seed=1, known_fact_validation=len(known), unseen_interview_validation=len(unseen),
        generation_probes=len(probes), final_test_used=False,
        system=train[0]['messages'][0]['content'], max_length=1024,
        authorization='User requested training of the 400-question dataset on 2026-11-29.',
        input_sha256={str(p.relative_to(ROOT)): sha(p) for p in inputs},
        tokenizer_sha256={p.name: sha(p) for p in (ROOT / 'models/SmolLM2-360M-Instruct').glob('*token*.json')},
        output_sha256={name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
        limitations=['Question count is not independent-fact count.',
                     'Known-fact development shares training facts and was prepared alongside training.',
                     'Unseen-interview validation reuses the existing development split, not a final test.',
                     'Assistant-reviewed candidates are not independently verified facts.'])
    files['manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    for name, data in files.items():
        if (OUT / name).exists() and (OUT / name).read_bytes() != data:
            raise ValueError('Preserve frozen training data: ' + name)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (OUT / name).write_bytes(data)
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
