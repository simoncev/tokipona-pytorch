"""Incremental Operating Systems training of the saved math-thinking-v9 adapter on CPU.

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
for _key in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_HUB_DISABLE_TELEMETRY', 'DO_NOT_TRACK', 'WANDB_DISABLED',
             'VSCMD_SKIP_SENDTELEMETRY', 'DOTNET_CLI_TELEMETRY_OPTOUT'):
    os.environ[_key] = '1'
os.environ['WANDB_MODE'] = 'disabled'
DATA = Path('data/operating_system_sft_v10')
SYSTEM = json.loads((Path(__file__).resolve().parents[1] / DATA / 'manifest.json').read_text(encoding='utf-8'))['system']
MAX_LENGTH = 1024

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUN = Path('runs/operating-system-incremental-v10-001')
PRIOR = Path('runs/math-thinking-incremental-v9-001/adapter')
BASE = Path('models/SmolLM2-360M-Instruct')


def write_json(path, value):
    """Atomic replacement avoids half-written progress/checkpoint metadata."""
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    # Windows readers/indexers can briefly deny replacing an otherwise writable file.
    # Keep the old complete record visible and retry; persistent errors still fail.
    for attempt in range(8):
        try:
            temporary.replace(path)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(min(0.025 * 2**attempt, 0.5))


def utc():
    return datetime.now(timezone.utc).isoformat()


def validate_dataset():
    from tokipona_torch.training.pilot import validate_split_rows
    manifest = json.loads((DATA / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['questions'] != 240 or manifest['fact_cards'] != 40:
        raise ValueError('Unexpected source-card count')
    for name, expected in manifest['output_sha256'].items():
        if sha(DATA / name) != expected:
            raise ValueError('Dataset changed: ' + name)
    for path, expected in manifest['input_sha256'].items():
        if sha(path) != expected:
            raise ValueError('Frozen source changed: ' + path)
    new_train = read(DATA / 'train.jsonl')
    replay = read(DATA / 'replay_prior_books.jsonl')
    held_out = read(DATA / 'validation_new_facts.jsonl')
    retention = read(DATA / 'validation_v3_retention.jsonl')
    seen_questions = read(DATA / 'validation_seen_questions.jsonl')
    second_retention = read(DATA / 'validation_v4_retention.jsonl')
    third_retention = read(DATA / 'validation_v5_retention.jsonl')
    fourth_retention = read(DATA / 'validation_v6_retention.jsonl')
    paraphrases = read(DATA / 'validation_paraphrases.jsonl')
    fifth_retention = read(DATA / 'validation_v7_retention.jsonl')
    sixth_retention = read(DATA / 'validation_v8_retention.jsonl')
    seventh_retention = read(DATA / 'validation_v9_retention.jsonl')
    if len(seventh_retention) != 12:
        raise ValueError('Unexpected v9 memory-evaluation size')
    if (len(new_train), len(replay), len(held_out), len(retention)) != (180, 350, 24, 21):
        raise ValueError('Unexpected dataset sizes')
    if (len(seen_questions), len(second_retention), len(third_retention)) != (12, 14, 15):
        raise ValueError('Unexpected memory-evaluation sizes')
    if (len(fourth_retention), len(paraphrases), len(fifth_retention), len(sixth_retention)) != (19,36,12,12):
        raise ValueError('Unexpected fourth-book or paraphrase sizes')
    if {r['fact_id'] for r in new_train} & {r['fact_id'] for r in held_out}:
        raise ValueError('Held-out fact leaked into training')
    validate_split_rows(new_train + replay, held_out)
    train_prompts = {r['messages'][1]['content'] for r in new_train + replay}
    if train_prompts & {r['messages'][1]['content'] for r in held_out}:
        raise ValueError('Held-out prompt leaked into training')
    if any(r['messages'][0]['content'] != SYSTEM for r in new_train + replay + held_out + retention + seen_questions + second_retention + third_retention + fourth_retention + paraphrases + fifth_retention + sixth_retention + seventh_retention):
        raise ValueError('Inconsistent system instruction')
    return manifest, new_train + replay, held_out, retention, seen_questions, second_retention, third_retention, fourth_retention, paraphrases, fifth_retention, sixth_retention, seventh_retention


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
    from tokipona_torch.shared.generation import generate_answer

    if psutil.virtual_memory().available < 5 * 2**30:
        raise ValueError('Less than 5 GiB available RAM; free memory before training')
    torch.set_num_threads(4)
    set_seed(42)
    manifest, train_rows, unseen_rows, known_rows, probe_rows, second_rows, third_rows, fourth_rows, paraphrase_rows, fifth_rows, sixth_rows, seventh_rows = validate_dataset()
    prior_run = json.loads(Path('runs/math-thinking-incremental-v9-001/run.json').read_text(encoding='utf-8'))
    prior_completion = json.loads(Path('runs/math-thinking-incremental-v9-001/completed.json').read_text(encoding='utf-8'))
    prior_verification = json.loads(Path('runs/math-thinking-incremental-v9-001/reload_verification.json').read_text(encoding='utf-8'))
    prior_sha = sha(PRIOR / 'adapter_model.safetensors')
    if (prior_completion['status'] != 'completed' or prior_completion['smoke'] is not False
            or prior_completion['steps'] != 1440 or prior_completion['reload_verified'] is not True
            or prior_run['completed_steps'] != 1440 or prior_run['protocol']['smoke'] is not False
            or prior_verification['matches'] is not True or prior_verification['adapter_sha256'] != prior_sha):
        raise ValueError('Verified completed math-thinking-v9 adapter required')
    # The original base is checked against the first full training run, not our merged model.
    original = json.loads(Path('runs/book-assistant-full-001/run.json').read_text(encoding='utf-8'))
    base_hash = sha(BASE / 'model.safetensors')
    if base_hash != original['model_weights_sha256']:
        raise ValueError('Original base checkpoint has changed')
    if sha(BASE / 'config.json') != original['model_config_sha256']:
        raise ValueError('Original base configuration changed')
    if args.smoke:
        train_rows, unseen_rows, known_rows, probe_rows, second_rows, third_rows, fourth_rows, paraphrase_rows, fifth_rows, sixth_rows, seventh_rows = train_rows[:5], unseen_rows[:2], known_rows[:2], probe_rows[:1], second_rows[:2], third_rows[:2], fourth_rows[:2], paraphrase_rows[:2], fifth_rows[:2], sixth_rows[:2], seventh_rows[:2]
    protocol = dict(stage='incremental closed-book supervised LoRA from math-thinking-v9', candidate_status='experimental',
        base=str(BASE), base_sha256=base_hash, new_adapter=False, prior_custom_adapter_used=True,
        prior_adapter=str(PRIOR), prior_adapter_sha256=prior_sha, optimizer='fresh for this new data stage',
        dataset_manifest_sha256=sha(DATA / 'manifest.json'), system=SYSTEM,
        train_examples=len(train_rows), held_out_new_fact_validation=len(unseen_rows),
        v3_retention_validation=len(known_rows), v4_seen_retention_validation=len(second_rows), v5_seen_retention_validation=len(third_rows), v6_seen_retention_validation=len(fourth_rows), v7_seen_retention_validation=len(fifth_rows), v8_seen_retention_validation=len(sixth_rows), v9_seen_retention_validation=len(seventh_rows), paraphrase_validation=len(paraphrase_rows), new_seen_question_validation=len(probe_rows),
        new_book_train_examples=180, replay_examples=350, source_fact_cards=40, question_forms_per_concept=6, trained_forms_per_concept=5,
        device='cpu', dtype='float32', threads=4, epochs=3, batch_size=1,
        learning_rate=0.00005, schedule='linear', warmup_ratio=0.05,
        max_length=MAX_LENGTH, lora=dict(layers=16, rank=16, alpha=32, targets=['q_proj', 'v_proj']),
        smoke=args.smoke, final_test_used=False,
        source_sha256={p: sha(p) for p in ('scripts/train_operating_system_incremental.py',
            *TRAINING_SOURCES)})
    protocol_path = out / 'protocol.json'
    if protocol_path.exists():
        if json.loads(protocol_path.read_text(encoding='utf-8')) != protocol:
            raise ValueError('Resume protocol changed')
    else:
        write_json(protocol_path, protocol)
    from peft import PeftModel, get_peft_model_state_dict
    from safetensors.torch import load_file
    base_model, tokenizer, _ = load_base(str(BASE), 'cpu', tokenizer_source=str(PRIOR))
    model = PeftModel.from_pretrained(base_model, str(PRIOR), is_trainable=True)
    saved_prior = load_file(str(PRIOR / 'adapter_model.safetensors'))
    loaded_prior = get_peft_model_state_dict(model)
    if set(saved_prior) != set(loaded_prior) or any(not torch.equal(saved_prior[k], loaded_prior[k].cpu()) for k in saved_prior):
        raise ValueError('Loaded adapter tensors differ from saved v9 weights')
    del saved_prior, loaded_prior
    model.eval()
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
        for row in probe_rows[:3] + unseen_rows[::6][:4] + paraphrase_rows[::12][:3] + known_rows[:2] + second_rows[:2] + third_rows[:2] + fourth_rows[:2] + fifth_rows[:2] + sixth_rows[:2] + seventh_rows[:2]:
            comparisons.append(dict(id=row['id'], scope='v9_seen_retention' if row in seventh_rows else 'seen_training_question' if row in probe_rows else ('v3_retention' if row in known_rows else ('v4_seen_retention' if row in second_rows else ('v5_seen_retention' if row in third_rows else ('v6_seen_retention' if row in fourth_rows else ('v7_seen_retention' if row in fifth_rows else ('v8_seen_retention' if row in sixth_rows else ('held_out_paraphrase' if row in paraphrase_rows else 'held_out_new_fact'))))))),
                prompt=row['messages'][:-1], reference=row['messages'][-1]['content']))
        if not args.smoke:
            for identifier, question in [
                ('general-junior', 'How can a junior programmer improve code quality and communication without burning out?'),
                ('name-substitution', 'According to Bill Gates, what qualities make a good leader?'),
                ('abstraction-regression', 'In The Age of Algorithms, why do the mechanic and the traffic officer describe the same car differently?'),
                ('dynamic-programming-regression', 'In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?')]:
                comparisons.append(dict(id=identifier, scope='general_retention_or_attribution_diagnostic',
                    prompt=[dict(role='system', content=SYSTEM), dict(role='user', content=question)], reference=None))
        write_json(comparisons_path, comparisons)
    for row in comparisons:
        if 'before' not in row:
            row['before'] = generate_answer(model, tokenizer, row['prompt'], 128, True)
            write_json(comparisons_path, comparisons)
            write_json(out / 'heartbeat.json', dict(pid=os.getpid(), stage='baseline_generation', step=0, utc=utc(), id=row['id']))
            print('Baseline:', row['id'], flush=True)
    # Keep training the loaded v9 adapter; never call add_lora here.
    initial_adapter = {n:p.detach().cpu().clone() for n,p in model.named_parameters() if p.requires_grad}
    if not initial_adapter:
        raise ValueError('The loaded v9 adapter is frozen')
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
        eval_dataset=dict(v3_retention=known, v4_seen_retention=encoded(second_rows), v5_seen_retention=encoded(third_rows), v6_seen_retention=encoded(fourth_rows), v7_seen_retention=encoded(fifth_rows), v8_seen_retention=encoded(sixth_rows), v9_seen_retention=encoded(seventh_rows), new_paraphrases=encoded(paraphrase_rows), new_held_out=unseen, new_seen_questions=encoded(probe_rows)), processing_class=tokenizer,
        data_collator=DataCollatorForSeq2Seq(tokenizer), callbacks=[Progress()])
    run_path = out / 'run.json'
    if run_path.exists():
        run = json.loads(run_path.read_text(encoding='utf-8'))
    else:
        initial = trainer.evaluate()
        run = dict(protocol=protocol, initial_validation=initial,
            validation_note='Before means saved v9. Exact new and old training questions measure memorization; held-out cards can share concepts with training pages. All prior-book scopes can overlap replay and are not unseen-interview evaluation.',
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
            # Baseline evaluation logs at step zero are safe to repeat from the prior adapter.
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
    if not any(not torch.equal(initial_adapter[n], p.detach().cpu()) for n,p in model.named_parameters() if n in initial_adapter):
        raise ValueError('No adapter weights changed during training')
    del initial_adapter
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
        prior_adapter_tensor_identity_verified=True, adapter_weight_changes_verified=True,
        completed_utc=utc(), last_session_elapsed_seconds=time.perf_counter() - started)
    write_json(run_path, run)
    report = ['# Operating Systems: From 0 to 1 incremental SFT v10 experiment', '',
        f'Trained {len(train)} candidate examples for {expected_steps} CPU updates continuing the saved math-thinking-v9 adapter.', '',
        '240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 350 total. Continues v9 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.', '',
        '## Validation loss', '', '| Scope | Before | After |', '|---|---:|---:|']
    for scope in ('new_seen_questions', 'new_paraphrases', 'new_held_out', 'v3_retention', 'v4_seen_retention', 'v5_seen_retention', 'v6_seen_retention', 'v7_seen_retention', 'v8_seen_retention', 'v9_seen_retention'):
        key = 'eval_' + scope + '_loss'
        report.append(f'| {scope} | {run["initial_validation"][key]:.6f} | {final[key]:.6f} |')
    report += ['', 'New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. '
               'Neither loss establishes reliable factual recall. Final test remains sealed.', '',
               '## Recorded generation diagnostics', '']
    for row in comparisons:
        report.extend([f'### {row["id"]}', '', row['prompt'][-1]['content'], '',
            '**Before:**', '', row['before']['text'], '', '**After:**', '', row['after']['text'], ''])
    (out / 'report.md').write_bytes(('\n'.join(report) + '\n').encode('utf-8'))
    write_json(out / 'completed.json', dict(status='completed', utc=utc(), steps=expected_steps,
        smoke=args.smoke, final_test_used=False, reload_verified=True,
        prior_adapter_tensor_identity_verified=True, adapter_weight_changes_verified=True))
    write_json(out / 'heartbeat.json', dict(pid=os.getpid(), stage='completed', step=expected_steps, utc=utc()))
    print(json.dumps(run, indent=2), flush=True)


if __name__ == '__main__':
    main()
