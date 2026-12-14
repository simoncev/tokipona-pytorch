"""Bounded incremental correction experiment; never exports or edits its parent."""
import atexit
import argparse
from collections import Counter
import ctypes
import hashlib
import json
import os
from pathlib import Path
import random
import time

for name in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY',
             'DO_NOT_TRACK', 'WANDB_DISABLED'):
    os.environ[name] = '1'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
import sys
sys.path.insert(0, str(ROOT))
from train_merged_keyword_base import read, rows, save, sha, utc

OUT = ROOT / 'runs/corrective-merged-v1-001'
PARENT = ROOT / 'runs/merged-keyword-base-v1-001'
DATA = ROOT / 'data/merged_keyword_qa_v1'
BASE = ROOT / 'models/SmolLM2-360M-Instruct'
STEPS = 192
FACTS = [
    dict(key='origin', id='merged-d60c7ca30549cd66846c',
         train=['Whose name gave rise to the word algorithm?',
                'Where does the term algorithm come from?'],
         probes=['Identify the mathematician behind the name algorithm.',
                 'The word algorithm derives from which person\'s name?']),
    dict(key='dijkstra', id='merged-abc59579b4aaeaccc33b',
         train=['In Dijkstra\'s algorithm, which unvisited vertex is finalized next?',
                'What tentative-distance rule does Dijkstra use to select the next unsettled vertex?'],
         probes=['How does Dijkstra choose the next vertex whose distance becomes final?',
                 'Among unsettled vertices, which distance determines Dijkstra\'s next choice?']),
    dict(key='gcd', id='merged-a6d80c7b4820d27d8422',
         train=['Define the greatest common divisor of two positive integers.',
                'What does the gcd of two positive whole numbers mean?'],
         probes=['Which positive number is called the greatest common divisor of two integers?',
                 'Explain what gcd(a, b) represents for positive integers a and b.']),
]


def rule(key, text):
    s = text.lower()
    if key == 'origin':
        return 'khwarizmi' in s
    if key == 'dijkstra':
        return ('smallest' in s or 'minimum' in s or 'shortest' in s) and 'distance' in s
    return (('largest' in s or 'greatest' in s) and
            ('divides' in s or 'dividing' in s) and ('both' in s or 'common' in s))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume-pretraining', action='store_true',
                        help='Continue only a run blocked after baseline and before its first update')
    args = parser.parse_args()
    if OUT.exists() and not args.resume_pretraining:
        raise ValueError('Existing experiment preserved; use a new named run for another experiment')
    if args.resume_pretraining and ((OUT/'progress.jsonl').exists() or
                                   not (OUT/'evaluations.json').exists()):
        raise ValueError('Baseline-only recovery requires baseline results and no training updates')
    if read(PARENT/'completed.json').get('status') != 'completed':
        raise ValueError('Parent must be completed')
    OUT.mkdir(exist_ok=args.resume_pretraining)
    import msvcrt
    lease = (OUT/'train.lock').open('a+b')
    if lease.tell() == 0:
        lease.write(b'0'); lease.flush()
    lease.seek(0)
    msvcrt.locking(lease.fileno(), msvcrt.LK_NBLCK, 1)
    atexit.register(lease.close)
    wake = ctypes.windll.kernel32.SetThreadExecutionState
    if not wake(0x80000003):
        raise OSError('Windows wakefulness request failed')
    atexit.register(wake, 0x80000000)
    start = time.perf_counter()
    def heartbeat(stage, step=0, **kw):
        save(OUT/'heartbeat.json', dict(utc=utc(), pid=os.getpid(), stage=stage,
             step=step, total_steps=STEPS, elapsed_seconds=time.perf_counter()-start, **kw))
    save(OUT/'process.json', dict(pid=os.getpid(), started_utc=utc(),
         wake_request='ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED'))
    heartbeat('preparing')
    train = rows(DATA/'train.jsonl')  # No development or test answers become training data.
    byid = {r['id']: r for r in train}
    corrections, probes = [], []
    corrected_groups = {byid[f['id']]['concept_group'] for f in FACTS}
    for fact in FACTS:
        source = byid[fact['id']]
        for i, q in enumerate([source['messages'][-2]['content']] + fact['train']):
            corrections.append(dict(id=f"correction-{fact['key']}-{i}", fact=fact['key'],
                original_id=source['id'], evidence_ids=source['evidence_ids'],
                messages=[source['messages'][0], dict(role='user', content=q), source['messages'][-1]]))
        for i, q in enumerate([source['messages'][-2]['content']] + fact['probes']):
            probes.append(dict(id=f"probe-{fact['key']}-{i}", fact=fact['key'],
                scope='trained_wording' if i == 0 else 'reserved_wording_of_taught_fact',
                messages=[source['messages'][0], dict(role='user', content=q)],
                reference=source['messages'][-1]['content']))
    # Reserve one old-training fact per book from this experiment's replay.
    # These check retention, not unseen-fact generalization.
    rng = random.Random(20261208)
    replay, retention = [], []
    for book in sorted({r['book_key'] for r in train}):
        pool = [r for r in train if r['book_key'] == book and r['concept_group'] not in corrected_groups]
        rng.shuffle(pool)
        r = pool[0]
        retention.append(dict(id=r['id'], fact=None, scope='old_training_retention',
            book_key=book, messages=r['messages'][:-1], reference=r['messages'][-1]['content']))
        candidates = [v for v in pool[1:] if v['concept_group'] != r['concept_group']]
        replay.extend(candidates[:4])
    probes += retention
    assert len(corrections) == 9 and len(replay) == 32 and len(probes) == 17
    train_questions = {r['messages'][-2]['content'] for r in corrections + replay}
    assert not any(p['messages'][-1]['content'] in train_questions for p in probes
                   if p['scope'] != 'trained_wording')
    for name, records in [('corrections.jsonl', corrections), ('replay.jsonl', replay),
                          ('probes.jsonl', probes)]:
        (OUT/name).write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in records), encoding='utf-8')
    # Freeze exact draws: 50% correction, 50% equal-book replay over the whole run.
    ci, ri = list(range(9)), list(range(32))
    rng.shuffle(ci); rng.shuffle(ri)
    draws = [('correction', ci[(s//2) % 9]) if s % 2 == 0 else
             ('replay', ri[(s//2) % 32]) for s in range(STEPS)]
    parent_hash = sha(PARENT/'adapter/adapter_model.safetensors')
    base_hash = sha(BASE/'model.safetensors')
    protocol = dict(started_utc=utc(), parent=str(PARENT), parent_adapter_sha256=parent_hash,
        base_sha256=base_hash, steps=STEPS, learning_rate=2e-5, optimizer='fresh AdamW',
        batch_size=1, threads=4, seed=20261208, correction_draws=96, replay_draws=96,
        corrected_facts=3, correction_forms=9, replay_rows=32, milestones=[0,48,96,192],
        new_test_used=False, development_answers_used_for_training=False,
        evaluation='Known-fact wording transfer and old-training retention; no unseen-fact accuracy claim',
        scoring='Lexical checks are diagnostics only; inspect generated answers for correctness and additions',
        dataset_manifest_sha256=sha(DATA/'manifest.json'), script_sha256=sha(Path(__file__)),
        draws=draws)
    if args.resume_pretraining:
        original = read(OUT/'run.json')
        assert all(original[k] == json.loads(json.dumps(v)) for k, v in protocol.items()
                   if k not in ('started_utc', 'script_sha256'))
        save(OUT/'baseline_resume.json', dict(utc=utc(), original_script_sha256=original['script_sha256'],
             resumed_script_sha256=sha(Path(__file__)),
             reason='Explicit user approval after automatic review blocked Visual Studio telemetry',
             previous_updates=0, scoring_change='GCD rule requires divides/dividing; title words alone do not pass'))
    else:
        save(OUT/'run.json', protocol)
    import torch
    from peft import PeftModel
    from transformers import set_seed
    from tokipona_torch.shared.model import load_base
    from tokipona_torch.training.data import encode, inspect_example
    from tokipona_torch.shared.generation import generate_answer
    torch.set_num_threads(4)
    set_seed(20261208)
    heartbeat('loading_parent')
    base, tokenizer, _ = load_base(str(BASE), 'cpu', tokenizer_source=str(PARENT/'adapter'))
    model = PeftModel.from_pretrained(base, str(PARENT/'adapter'), is_trainable=True)
    params = [p for p in model.parameters() if p.requires_grad]
    assert sum(p.numel() for p in params) == 819200
    inspections = [inspect_example(r, tokenizer, 256) for r in corrections + replay]
    assert all(not r['truncated'] and r['eos_supervised'] for r in inspections)
    save(OUT/'label_audit.json', inspections)
    encoded = {k: [encode(r, tokenizer, 256, 'response') for r in values]
               for k, values in [('correction', corrections), ('replay', replay)]}
    results = read(OUT/'evaluations.json') if args.resume_pretraining else []
    if args.resume_pretraining:
        assert len(results) == 1 and results[0]['step'] == 0
        for r in results[0]['results']:
            r['rule_pass'] = rule(r['fact'], r['answer']['text']) if r['fact'] else None
        results[0]['correction_rule_passes'] = sum(r['rule_pass'] is True for r in results[0]['results'])
        save(OUT/'evaluations.json', results)
    def evaluate(step):
        heartbeat('evaluating', step)
        stage = []
        for i, probe in enumerate(probes):
            answer = generate_answer(model, tokenizer, probe['messages'], 64, return_metadata=True)
            stage.append(dict(**probe, answer=answer,
                rule_pass=rule(probe['fact'], answer['text']) if probe['fact'] else None))
            heartbeat('evaluating', step, probe=i+1, probes=len(probes))
        results.append(dict(step=step, results=stage,
            correction_rule_passes=sum(r['rule_pass'] is True for r in stage), correction_probes=9))
        save(OUT/'evaluations.json', results)
        print(json.dumps(dict(event='evaluation', step=step,
              correction_rule_passes=results[-1]['correction_rule_passes'], total=9)), flush=True)
    if not args.resume_pretraining:
        evaluate(0)
    optimizer = torch.optim.AdamW(params, lr=2e-5, weight_decay=0.01)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    model.enable_input_require_grads()
    model.config.use_cache = False
    for step, (kind, index) in enumerate(draws, 1):
        model.train()
        item = encoded[kind][index]
        batch = {k: torch.tensor([v], dtype=torch.long) for k, v in item.items()}
        optimizer.zero_grad(set_to_none=True)
        loss = model(**batch).loss
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite training loss')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        optimizer.step()
        record = dict(step=step, utc=utc(), kind=kind, row_index=index, loss=float(loss.detach()))
        with (OUT/'progress.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(record)+'\n')
        heartbeat('training', step, loss=record['loss'])
        if step % 8 == 0:
            print(json.dumps(record), flush=True)
        if step in (48,96,192):
            dest = OUT/f'checkpoint-{step}'
            model.save_pretrained(dest)
            tokenizer.save_pretrained(dest)
            save(dest/'trainer_state.json', dict(global_step=step, parent_adapter_sha256=parent_hash))
            torch.save(dict(optimizer=optimizer.state_dict(), rng=torch.get_rng_state()), dest/'optimizer_rng.pt')
            evaluate(step)
    model.gradient_checkpointing_disable()
    model.config.use_cache = True
    final_answer = results[-1]['results'][0]['answer']['text']
    del optimizer, params, model, base
    import gc
    gc.collect()
    heartbeat('reload_verification', STEPS)
    base, tokenizer, _ = load_base(str(BASE), 'cpu', tokenizer_source=str(OUT/'checkpoint-192'))
    model = PeftModel.from_pretrained(base, str(OUT/'checkpoint-192'))
    reloaded = generate_answer(model, tokenizer, probes[0]['messages'], 64)
    assert final_answer == reloaded
    assert sha(PARENT/'adapter/adapter_model.safetensors') == parent_hash
    assert sha(BASE/'model.safetensors') == base_hash
    save(OUT/'reload_verification.json', dict(matches=True, before=final_answer, after=reloaded))
    save(OUT/'completed.json', dict(status='completed', steps=STEPS, smoke=False,
         reload_verified=True, utc=utc(), parent_unchanged=True, base_unchanged=True,
         new_test_used=False, deployed=False))
    lines = ['# Incremental correction experiment', '',
        'Three already-trained facts; reserved wording tests recall, not unseen-fact generalization.',
        'Lexical rule counts are screening results, not factual accuracy scores.', '',
        '| Step | Rule matches / 9 |', '|---|---|']
    lines += [f"| {r['step']} | {r['correction_rule_passes']} |" for r in results]
    for i, probe in enumerate(probes):
        lines += ['', f"## {probe['messages'][-1]['content']}", '',
                  f"Scope: {probe['scope']}", '', f"Reference: {probe['reference']}"]
        for r in results:
            lines += ['', f"Step {r['step']}: {r['results'][i]['answer']['text']}"]
    (OUT/'report.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    heartbeat('completed', STEPS)
    print('COMPLETED '+str(OUT), flush=True)


if __name__ == '__main__':
    main()
