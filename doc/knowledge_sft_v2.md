# Experimental knowledge SFT v2: 1,500 candidates

This experiment trains a fresh LoRA adapter on the unchanged local
`HuggingFaceTB/SmolLM2-360M-Instruct` checkpoint. Neither `tokipona-base-v1` nor
`tokipona-book-v1`, their exports, or their adapters is modified. It is supervised
fine-tuning, with no retrieval, continued pretraining, DPO, or reinforcement stage.

## Candidate construction

`data/knowledge_sft_v2/train.jsonl` contains exactly 1,500 candidate examples:

| Component | Seed pairs | Prompt forms | Training examples |
|---|---:|---:|---:|
| Automatically screened original interview Q/A | 192 | 5 | 960 |
| Assistant-authored, source-reviewed focused Q/A | 108 | 5 | 540 |
| Total | 300 | 5 | 1,500 |

These are 300 seed pairs with contextual wording variations, not 1,500 independent
facts or independently written questions. Some focused seeds overlap subjects in
the original interviews. The 192 original pairs retain attributed quotation targets;
the 108 focused targets are concise answers written by the assistant. Crucially,
neither type supplies its answer passage in the user prompt. The system instruction
does not require a supplied excerpt. Approval flags authorize this experiment and
do not assert independent human semantic approval.

Sources cover all 33 original training interviews. Each focused example carries a
checked source checksum and an exact supporting substring; those checks establish
traceability, not proof of semantic entailment. Source review is recorded in
`scripts/knowledge_seed_questions.py`. The original book extraction remains incomplete.

`candidate_questions.csv` provides a readable export of every question, answer,
method, contributor, and page reference. `seeds.jsonl` contains the 300 underlying
pairs. The manifest freezes source/output hashes and records response-mask token
counts. Only `messages` is tokenized; provenance remains audit metadata. Every
example retains the entire target and supervised end marker within 1,024 tokens.

Reproduce preparation without overwriting changed frozen files:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_knowledge_1500
```

## Evaluation scopes

| File | Examples | What it measures |
|---|---:|---|
| `validation_known_facts.jsonl` | 60 | Loss on training facts with an unseen prompt wrapper |
| `validation_unseen_interviews.jsonl` | 33 | Loss on four entirely untrained interviews |
| `generation_probes.jsonl` | 8 | Differently worded questions about selected training facts |

Known-fact validation deliberately overlaps training facts; it is development
evaluation of recall and prompt-form transfer, not an independent fact split.
The 60 wrapper changes are weaker than entirely new semantic paraphrases. The
eight authored probes provide a small additional check. Unseen-interview loss does
not measure recall of facts the model was never taught. Final-test interviews and
candidate files remain unopened. Do not combine these scopes into an accuracy score.

The run also records two unseen-interview generations and two general/attribution
diagnostics before and after training. The Bill Gates question is diagnostic; no
source-verified reference answer is asserted. General behavior can regress. Reduced
loss alone does not demonstrate factual accuracy or successful attribution.

## CPU training and recovery

```powershell
.\.venv\Scripts\python.exe -u -m scripts.train_knowledge_1500
```

Defaults: CPU float32, four threads, batch size one, two epochs (3,000 updates),
learning rate 0.0002 with 5% warmup and linear decay, response-only loss,
gradient checkpointing, and rank-16 q/v LoRA in the final 16 layers. This increases
adapter capacity relative to v1 but is still an experimental choice, not a
guarantee of learning the facts. Training starts from the original checkpoint,
whose weight/config hashes must match the previous full-run record.

`runs/knowledge-sft-v2-001/` contains:

- `protocol.json` and `run.json`: frozen settings, source hashes, and validation metrics.
- `before_after.json`: the exact generation prompts, references where available,
  answers, and token-limit/EOS metadata.
- `heartbeat.json`: latest stage, step, timestamp, PID, and sampled process RAM.
- `progress.jsonl`: losses, elapsed time, and RAM observations.
- `checkpoints/`: optimizer, scheduler, adapter, and RNG recovery state every 100
  updates; newest three retained.
- `adapter/`, `reload_verification.json`, `report.md`, and `completed.json` after
  successful completion and an exact saved-adapter generation reload check.

The trainer requests temporary Windows system/display wakefulness. The request is
released on process exit; no permanent power-plan setting is changed. It does not
prevent manual sleep, policy-driven locking, power loss, restart, or termination
by the execution environment. A Windows file lease prevents duplicate trainers.

For a graceful checkpointed stop, create `runs/knowledge-sft-v2-001/STOP`.
Remove that file before resuming:

```powershell
.\.venv\Scripts\python.exe -u -m scripts.train_knowledge_1500 --resume
```

Recovery uses the last complete Trainer checkpoint. Work after that checkpoint may
be repeated; earlier progress entries remain an audit trail. If interrupted before
any checkpoint, restarting from the base is allowed only if no updates were logged.
Otherwise choose a new run output to keep attempts separate.

A two-update smoke test must use a separate output directory:

```powershell
.\.venv\Scripts\python.exe -u -m scripts.train_knowledge_1500 --smoke --output runs/knowledge-sft-v2-smoke-001
```

This trainer saves a new adapter and report. It does not automatically merge,
quantize, register, or overwrite an Ollama model. Export can follow after inspecting
the actual generation results.
