"""CPU-only closed-book SFT from the original SmolLM2 instruction checkpoint.

Run with --resume after interruption. A STOP file requests a recoverable stop.
Model exports and the previous adapters are never modified by this trainer.
"""
import argparse
import atexit
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import time
from types import SimpleNamespace

from scripts.training_sources import TRAINING_SOURCES
from scripts.prepare_knowledge_1500 import read, sha

# Offline and telemetry settings apply before importing ML dependencies.
for _key in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY', 'DO_NOT_TRACK', 'WANDB_DISABLED'):
    os.environ[_key] = '1'
os.environ['WANDB_MODE'] = 'disabled'
DATA = Path('data/keyword_sft_v3')
SYSTEM = json.loads((Path(__file__).resolve().parents[1] / DATA / 'manifest.json').read_text(encoding='utf-8'))['system']
MAX_LENGTH = 1024

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUN = Path('runs/keyword-sft-v3-001')
BASE = Path('models/SmolLM2-360M-Instruct')


def write_json(path, value):
    """Atomic replacement avoids half-written progress/checkpoint metadata."""
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    temporary.replace(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def validate_dataset():
    from tokipona_torch.training.pilot import validate_split_rows
    manifest = json.loads((DATA / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['candidate_examples'] != 400 or manifest['seed_pairs'] != 400:
        raise ValueError('Unexpected dataset size')
    for name, expected in manifest['output_sha256'].items():
        if sha(DATA / name) != expected:
            raise ValueError(f'Frozen output changed: {name}')
    for path, expected in manifest['input_sha256'].items():
        if sha(path) != expected:
            raise ValueError(f'Frozen source changed: {path}')
    for name, expected in manifest['tokenizer_sha256'].items():
        if sha(BASE / name) != expected:
            raise ValueError(f'Tokenizer changed: {name}')
    train = read(DATA / 'train.jsonl')
    unseen = read(DATA / 'validation_unseen_interviews.jsonl')
    known = read(DATA / 'validation_known_facts.jsonl')
    probes = read(DATA / 'generation_probes.jsonl')
    validate_split_rows(train, unseen)
    if len(train) != 400 or len({r['seed_id'] for r in train}) != 400:
        raise ValueError('Candidate or seed count changed')
    prompts = {r['messages'][1]['content'] for r in train}
    seeds = {r['seed_id'] for r in train}
    for row in known + probes:
        if row['seed_id'] not in seeds or row['messages'][1]['content'] in prompts:
            raise ValueError('Recall probes require seen facts and held-out questions')
    if any(row['messages'][0]['content'] != SYSTEM for row in train + unseen + known + probes):
        raise ValueError('System instruction changed')
    return manifest, train, unseen, known, probes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--smoke', action='store_true', help='Two-update test in a separate run directory')
    parser.add_argument('--output', type=Path, default=DEFAULT_RUN)
    args = parser.parse_args()
    os.chdir(ROOT)
    out = args.output.resolve()
    if args.smoke and out == (ROOT / DEFAULT_RUN).resolve():
        parser.error('--smoke requires a separate --output directory')
    if (out / 'completed.json').exists():
        raise ValueError('Completed run exists; keep it and choose another output directory')
    if out.exists() and any(out.iterdir()) and not args.resume:
        raise ValueError('Existing run preserved; use --resume')
    out.mkdir(parents=True, exist_ok=True)
    # Windows releases this process lease if the trainer crashes or is killed.
    import msvcrt
    lease = (out / 'train.lock').open('a+b')
    if lease.tell() == 0:
        lease.write(b'0')
        lease.flush()
    lease.seek(0)
    try:
        msvcrt.locking(lease.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        raise ValueError('A trainer already holds this run lease') from exc
    atexit.register(lease.close)
    # Temporary thread-scoped requests: keep system and display awake, then restore.
    wake = ctypes.windll.kernel32.SetThreadExecutionState
    if not wake(0x80000003):
        raise OSError('Windows rejected the temporary awake request')
    atexit.register(wake, 0x80000000)
    started = time.perf_counter()
    write_json(out / 'process.json', dict(pid=os.getpid(), started_utc=utc(), resume=args.resume,
        smoke=args.smoke, wake_request='ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED'))
    write_json(out / 'heartbeat.json', dict(pid=os.getpid(), stage='loading', step=0, utc=utc()))
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    import psutil
    import torch
    from transformers import Trainer, TrainerCallback, TrainingArguments, DataCollatorForSeq2Seq, set_seed
    from tokipona_torch.training.data import encode
    from tokipona_torch.shared.model import load_base, load_adapter
    from tokipona_torch.training.model import add_lora
    from tokipona_torch.shared.generation import generate_answer

    if psutil.virtual_memory().available < 5 * 2**30:
        raise ValueError('Less than 5 GiB available RAM; free memory before training')
    torch.set_num_threads(4)
    set_seed(42)
    manifest, train_rows, unseen_rows, known_rows, probe_rows = validate_dataset()
    # The original base is checked against the first full training run, not our merged model.
    original = json.loads(Path('runs/book-assistant-full-001/run.json').read_text(encoding='utf-8'))
    base_hash = sha(BASE / 'model.safetensors')
    if base_hash != original['model_weights_sha256']:
        raise ValueError('Original base checkpoint has changed')
    if sha(BASE / 'config.json') != original['model_config_sha256']:
        raise ValueError('Original base configuration changed')
    if args.smoke:
        train_rows, unseen_rows, known_rows, probe_rows = train_rows[:5], unseen_rows[:2], known_rows[:2], probe_rows[:1]
    protocol = dict(stage='closed-book supervised LoRA', candidate_status='experimental',
        base=str(BASE), base_sha256=base_hash, new_adapter=True, prior_custom_adapter_used=False,
        dataset_manifest_sha256=sha(DATA / 'manifest.json'), system=SYSTEM,
        train_examples=len(train_rows), unseen_interview_validation=len(unseen_rows),
        known_fact_validation=len(known_rows), seed_pairs=400, prompt_forms_per_seed=1,
        device='cpu', dtype='float32', threads=4, epochs=4, batch_size=1,
        learning_rate=0.0002, schedule='linear', warmup_ratio=0.05,
        max_length=MAX_LENGTH, lora=dict(layers=16, rank=16, alpha=32, targets=['q_proj', 'v_proj']),
        smoke=args.smoke, final_test_used=False,
        source_sha256={p: sha(p) for p in ('scripts/train_keyword_400.py',
            *TRAINING_SOURCES)})
    protocol_path = out / 'protocol.json'
    if protocol_path.exists():
        if json.loads(protocol_path.read_text(encoding='utf-8')) != protocol:
            raise ValueError('Resume protocol changed')
    else:
        write_json(protocol_path, protocol)
    model, tokenizer, _ = load_base(str(BASE), 'cpu')
    def encoded(rows):
        values = [encode(row, tokenizer, MAX_LENGTH, 'response') for row in rows]
        if any(v is None for v in values):
            raise ValueError('Missing supervised target')
        return values
    train, unseen, known = encoded(train_rows), encoded(unseen_rows), encoded(known_rows)
    comparisons_path = out / 'before_after.json'
    if comparisons_path.exists():
        comparisons = json.loads(comparisons_path.read_text(encoding='utf-8'))
    else:
        comparisons = []
        for row in probe_rows + unseen_rows[:2]:
            comparisons.append(dict(id=row['id'], scope='known_fact_paraphrase' if row in probe_rows else 'unseen_interview',
                prompt=row['messages'][:-1], reference=row['messages'][-1]['content']))
        if not args.smoke:
            for identifier, question in [
                ('general-junior', 'How can a junior programmer improve code quality and communication without burning out?'),
                ('name-substitution', 'According to Bill Gates, what qualities make a good leader?')]:
                comparisons.append(dict(id=identifier, scope='general_retention_or_attribution_diagnostic',
                    prompt=[dict(role='system', content=SYSTEM), dict(role='user', content=question)], reference=None))
        write_json(comparisons_path, comparisons)
    for row in comparisons:
        if 'before' not in row:
            row['before'] = generate_answer(model, tokenizer, row['prompt'], 128, True)
            write_json(comparisons_path, comparisons)
            write_json(out / 'heartbeat.json', dict(pid=os.getpid(), stage='baseline_generation', step=0, utc=utc(), id=row['id']))
            print('Baseline:', row['id'], flush=True)
    model = add_lora(model, SimpleNamespace(**protocol['lora'], four_bit=False))
    # add_lora accepts named configuration attributes; target list is documented in protocol.
    model.config.use_cache = False

    class Progress(TrainerCallback):
        def heartbeat(self, stage, state):
            record = dict(pid=os.getpid(), stage=stage, step=state.global_step, total_steps=state.max_steps,
                          utc=utc(), session_elapsed_seconds=round(time.perf_counter() - started, 2),
                          rss_mib=round(psutil.Process().memory_info().rss / 2**20, 1))
            write_json(out / 'heartbeat.json', record)
            return record

        def on_step_end(self, training_args, state, control, **kwargs):
            self.heartbeat('training', state)
            if (out / 'STOP').exists():
                control.should_training_stop = True
                control.should_save = True

        def on_log(self, training_args, state, control, logs=None, **kwargs):
            record = dict(self.heartbeat('training_or_evaluation', state), metrics=logs or {})
            with (out / 'progress.jsonl').open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(record) + '\n')
            print(json.dumps(record), flush=True)

        def on_epoch_end(self, training_args, state, control, **kwargs):
            if control.should_training_stop and state.global_step < state.max_steps:
                control.should_evaluate = False

    settings = TrainingArguments(output_dir=str(out / 'checkpoints'), num_train_epochs=protocol['epochs'],
        max_steps=2 if args.smoke else -1, learning_rate=protocol['learning_rate'],
        lr_scheduler_type='linear', warmup_ratio=0.05, optim='adamw_torch',
        per_device_train_batch_size=1, per_device_eval_batch_size=1, gradient_accumulation_steps=1,
        gradient_checkpointing=True, gradient_checkpointing_kwargs={'use_reentrant': False},
        use_cpu=True, logging_steps=1 if args.smoke else 10, eval_strategy='steps',
        eval_steps=1 if args.smoke else 200, save_strategy='steps', save_steps=1 if args.smoke else 100,
        save_total_limit=3, report_to=[], seed=42, data_seed=42,
        disable_tqdm=True, dataloader_pin_memory=False, max_grad_norm=1.0)
    trainer = Trainer(model=model, args=settings, train_dataset=train,
        eval_dataset=dict(known_facts=known, unseen_interviews=unseen), processing_class=tokenizer,
        data_collator=DataCollatorForSeq2Seq(tokenizer), callbacks=[Progress()])
    run_path = out / 'run.json'
    if run_path.exists():
        run = json.loads(run_path.read_text(encoding='utf-8'))
    else:
        initial = trainer.evaluate()
        run = dict(protocol=protocol, initial_validation=initial,
            validation_note='Trainer mean of per-example response losses; known-fact and unseen-interview scopes differ.',
            trainable_parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),
            dependencies={p: __import__('importlib.metadata', fromlist=['version']).version(p)
                          for p in ('torch', 'transformers', 'peft', 'accelerate')},
            started_utc=utc(), final_test_used=False)
        write_json(run_path, run)
    checkpoint = None
    if args.resume:
        from transformers.trainer_utils import get_last_checkpoint
        checkpoint = get_last_checkpoint(str(out / 'checkpoints')) if (out / 'checkpoints').exists() else None
        if checkpoint is None and (out / 'progress.jsonl').exists():
            # Baseline evaluation logs at step zero are safe to repeat from the base.
            logs = [json.loads(s) for s in (out / 'progress.jsonl').read_text().splitlines()]
            if any(r['step'] > 0 for r in logs):
                raise ValueError('No recovery checkpoint; choose a fresh run rather than mixing training attempts')
    expected_steps = 2 if args.smoke else protocol['epochs'] * len(train)
    outcome = trainer.train(resume_from_checkpoint=checkpoint)
    if trainer.state.global_step < expected_steps:
        write_json(out / 'interrupted.json', dict(step=trainer.state.global_step, utc=utc(), recoverable=True))
        print('Checkpointed interruption; remove STOP and resume when ready.', flush=True)
        return
    final = trainer.evaluate()
    model.config.use_cache = True
    trainer.save_model(str(out / 'adapter'))
    tokenizer.save_pretrained(out / 'adapter')
    model.eval()
    for row in comparisons:
        row['after'] = generate_answer(model, tokenizer, row['prompt'], 128, True)
        write_json(comparisons_path, comparisons)
        write_json(out / 'heartbeat.json', dict(pid=os.getpid(), stage='final_generation',
            step=trainer.state.global_step, utc=utc(), id=row['id']))
        print('Tuned:', row['id'], flush=True)
    # Confirm the saved adapter can be loaded and reproduces a recorded answer.
    expected = comparisons[0]['after']
    del trainer, model
    import gc
    gc.collect()
    reloaded, reload_tokenizer = load_adapter(out / 'adapter', str(BASE), 'cpu')
    actual = generate_answer(reloaded, reload_tokenizer, comparisons[0]['prompt'], 128, True)
    if actual != expected:
        raise ValueError('Saved adapter failed exact PyTorch generation reload check')
    write_json(out / 'reload_verification.json', dict(matches=True, id=comparisons[0]['id'],
        adapter_sha256=sha(out / 'adapter/adapter_model.safetensors'), generation=actual))
    run.update(final_validation=final, completed_steps=expected_steps, training_metrics=outcome.metrics,
        completed_utc=utc(), last_session_elapsed_seconds=time.perf_counter() - started)
    write_json(run_path, run)
    report = ['# Keyword SFT v3 experiment', '',
        f'Trained {len(train)} candidate examples for {expected_steps} CPU updates from the original instruction-tuned base.', '',
        '400 keyword questions with concise answers; 128 retained candidates and 272 newly authored questions. Subquestions may share facts. Assistant-reviewed; no independent human semantic review.', '',
        '## Validation loss', '', '| Scope | Before | After |', '|---|---:|---:|']
    for scope in ('known_facts', 'unseen_interviews'):
        key = 'eval_' + scope + '_loss'
        report.append(f'| {scope} | {run["initial_validation"][key]:.6f} | {final[key]:.6f} |')
    report += ['', 'Known-fact validation shares training facts; unseen-interview validation does not. '
               'Neither loss establishes reliable factual recall. Final test remains sealed.', '',
               '## Recorded generation diagnostics', '']
    for row in comparisons:
        report.extend([f'### {row["id"]}', '', row['prompt'][-1]['content'], '',
            '**Before:**', '', row['before']['text'], '', '**After:**', '', row['after']['text'], ''])
    (out / 'report.md').write_bytes(('\n'.join(report) + '\n').encode('utf-8'))
    write_json(out / 'completed.json', dict(status='completed', utc=utc(), steps=expected_steps,
        smoke=args.smoke, final_test_used=False, reload_verified=True))
    write_json(out / 'heartbeat.json', dict(pid=os.getpid(), stage='completed', step=expected_steps, utc=utc()))
    print(json.dumps(run, indent=2), flush=True)


if __name__ == '__main__':
    main()
