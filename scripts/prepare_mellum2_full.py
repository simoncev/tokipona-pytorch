"""Recover complete V1 training content by following the recorded adapter chain."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'runs/mellum2-full-v1'
FINAL = 'decoding-llms-incremental-v1-001'
CORRECTION = 'corrective-merged-v1-001'
BASE = 'merged-keyword-base-v1-001'


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]


def chain():
    runs = []
    current = FINAL
    adapter = 'adapter'
    child_hash = '39cfe77e0fd3100ecdc006432ce0c565f50fe8360932aebf76341f8d99409ef5'
    while True:
        path = ROOT / 'runs' / current
        require(path not in [r[0] for r in runs], 'Cycle in lineage')
        require(digest(path/adapter/'adapter_model.safetensors') == child_hash, current+' adapter mismatch')
        meta = read(path/'run.json')
        protocol = meta.get('protocol', meta)
        done = read(path/'completed.json')
        require(done['status']=='completed' and done['reload_verified'] and not done['smoke'], current)
        require(done['steps']==protocol.get('expected_steps',protocol.get('steps')), current+' steps')
        runs.append((path,protocol,done['steps'],child_hash))
        if current == BASE:
            break
        child_hash = protocol['parent_adapter_sha256']
        if current == CORRECTION:
            current, adapter = BASE, 'adapter'
        else:
            current, adapter = protocol['parent_adapter'].replace('\\','/').split('/')[-2:]
    require(len(runs)==24, 'Expected 24 stages')
    return reversed(runs)


def main():
    manifests = {digest(p):p for p in (ROOT/'data').glob('*/manifest.json')}
    stages, originals = [], {}
    datasets = {k:{} for k in ('train','validation','test')}

    def add(row, split, stage, correction=False):
        if not correction:
            require(row['split']==split and row['approved_for_training'] is (split=='train'), row['id'])
        base = originals[row['original_id']] if correction else row
        item = dict(id=row['id'], book=base['book_key'], group=base.get('concept_group') or base.get('group_id') or base['id'],
                    kind='historical', messages=row['messages'], occurrences=[])
        key = json.dumps(item['messages'], sort_keys=True, ensure_ascii=False)
        kept = datasets[split].setdefault(key, item)
        kept['occurrences'].append([stage, row['id']])
        require(kept['book']==item['book'], 'Ambiguous book '+row['id'])

    for path, protocol, steps, weight in chain():
        manifest = manifests[protocol['dataset_manifest_sha256']]
        hashes = read(manifest)['output_sha256']
        def checked(name):
            file = manifest.parent / name
            require(digest(file)==hashes[name], str(file))
            return rows(file)
        entry = dict(run=path.name, directory=manifest.parent.name, steps=steps, adapter=weight,
                     manifest=protocol['dataset_manifest_sha256'])
        if path.name == CORRECTION:
            corrections = rows(path/'corrections.jsonl')
            replay = rows(path/'replay.jsonl')
            draws = [[r['kind'],r['row_index']] for r in rows(path/'progress.jsonl')]
            require(draws==protocol['draws'] and len(draws)==steps, 'Correction schedule')
            for kind, group in [('correction',corrections),('replay',replay)]:
                require({idx for what,idx in draws if what==kind}==set(range(len(group))),kind)
                for row in group:
                    if kind=='replay':
                        require(row['messages']==originals[row['id']]['messages'],row['id'])
                    add(row,'train',path.name,kind=='correction')
            entry.update(rows=len(corrections)+len(replay),corrective_files={n:digest(path/n) for n in ('corrections.jsonl','replay.jsonl')})
        else:
            base = path.name==BASE
            name = 'train.jsonl' if base else 'training.jsonl'
            train = checked(name)
            require(len(train)==protocol.get('train_examples',protocol.get('training_examples')),name)
            if base:
                audit = read(path/'sampling_observed.json')
                require(audit['exact_schedule_match'] and audit['unique_training_rows']==len(train), 'Sampling')
                originals = {r['id']:r for r in train}
            else:
                new = checked('train_new.jsonl')
                require(len(new)==protocol['new_examples'] and len(train)-len(new)==protocol['replay_examples'], path.name)
                require({r['id'] for r in new} <= {r['id'] for r in train}, path.name+' incomplete')
            for row in train:
                add(row,'train',path.name)
            for split, file in [('validation','validation.jsonl' if base else 'validation_held_cards.jsonl'), ('test','test.jsonl')]:
                if file in hashes:
                    for row in checked(file):
                        add(row,split,path.name)
            entry.update(rows=len(train),file=name,sha256=hashes[name])
        stages.append(entry)
    require(len({x['book'] for x in datasets['train'].values()})==30, 'Missing book')
    OUT.mkdir(exist_ok=True,parents=True)
    summary = dict(stages=stages, historical_steps=sum(x['steps'] for x in stages),
                   source_rows=sum(x['rows'] for x in stages), splits={})
    pilot = ROOT/'runs/mellum2-grounded-v1/train.jsonl'
    grounded = rows(pilot)
    train_groups = {r['group'] for r in datasets['train'].values()}
    require(len(grounded)==196 and all(r['group'] in train_groups for r in grounded),
            'Recheck grounded training groups')
    summary.update(historical_unique=len(datasets['train']), grounded=len(grounded),
                   grounded_sha256=digest(pilot))
    for split, unique in datasets.items():
        records=list(unique.values())
        if split=='train':
            records.extend(grounded)
        random.Random(42).shuffle(records)
        file = OUT / (split+'.jsonl')
        file.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records),encoding='utf8')
        summary['splits'][split]=dict(count=len(records), books=dict(Counter(r['book'] for r in records)),sha256=digest(file))
        print(split,len(records),len(summary['splits'][split]['books']))
    (OUT/'manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print('Source rows',summary['source_rows'],'previous update steps',summary['historical_steps'])


if __name__=='__main__':
    main()
