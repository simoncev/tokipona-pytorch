# Second Age: incremental keyword training from v3

Source: Subrata Dasgupta, *The Second Age of Computer Science: From ALGOL Genes
to Neural Nets*. The local PDF has 356 pages; 346 yielded text. The source PDF,
page extraction, page checksums, and evidence anchors are preserved.

## Dataset

`data/second_age_sft_v4/` contains 500 questions from 250 source cards, with two
distinct access directions per card. These are not 500 independent facts. The
selected source material covers 36 readable pages across all seven chapters and
the prologue, not the entire book. Bibliography-only pages and damaged code or
equation examples were not used for these targets.

| Scope | Questions |
|---|---:|
| New-book training | 450 |
| New-book held-out development | 50 |
| Prior v3 replay included in training | 100 |
| Prior-book retention evaluation | 21 |
| Exact seen-question memorization evaluation | 14 |

There are 225 WHICH, 117 WHAT, 40 WHO, 38 WHEN, 35 HOW, 27 WHY, and 18 WHERE
questions among the 500. Counts follow the source cards rather than equal quotas.

The 25 held-out source cards keep both question directions out of training.
They comprise the five prologue cards, all cards on PDF pages 34 and 121, and
the six Norman/connectionism cards on page 287. The separate plant-book card on
page 287 is training material. Topics and that source page can therefore overlap;
this is fact-card separation, not independent chapter separation. The 14 seen
questions are exact training questions and measure memorization, not paraphrase
generalization. The old-book evaluation measures retention of previously taught
facts. No claim of independent human semantic verification is made.

`questions.csv` is the review table, including split, question, answer, chapter,
page, source anchor, and shared fact ID. `questions.jsonl` has all 500 records.
The training, replay, and each evaluation scope also have separate JSONL files.
`manifest.json` freezes all sources and outputs. Token audits found no response
truncation, preserved supervised end markers, and a maximum of 106 formatted tokens.
Original extraction emitted font-encoding warnings; a matching evidence anchor
establishes traceability, not complete text fidelity or semantic correctness.

## Incremental model initialization

The trainer loads the unchanged original SmolLM2 base, then loads
`runs/keyword-sft-v3-001/adapter` using `PeftModel.from_pretrained` with
`is_trainable=True`. It does not call `add_lora` to create a fresh adapter.
Every loaded adapter tensor is compared exactly against the saved v3 tensors
before training. Completion and reload metadata and the adapter checksum are checked.

This is a new data stage with a fresh optimizer and learning-rate schedule.
Resuming this new stage instead restores its own latest checkpoint, including
its optimizer and scheduler. The original v3 files and all existing Ollama tags
remain unchanged. No model is exported to Ollama automatically.

Defaults: 450 new examples plus 100 replay examples, shuffled, batch size one,
two epochs (1,100 updates), CPU float32, four threads, learning rate 0.00005,
5% warmup, linear decay, and response-only loss. The same v3 rank-16 q/v LoRA
structure is retained. Replay samples contributors round-robin so all 33 original
training contributors are represented; replay reduces forgetting risk but cannot
guarantee retention. The system instruction now covers both books and computing
history; before/after evaluation uses the same new instruction, so losses should
not be compared directly to earlier reports using different instructions or scopes.

## Commands and recovery

```powershell
# Reproduce frozen data; refuses differing existing files:
.\.venv\Scripts\python.exe -m scripts.prepare_second_age_500

# New full run (do not launch if one is already active):
.\.venv\Scripts\python.exe -u -m scripts.train_second_age_incremental

# Resume an interrupted new-stage run:
.\.venv\Scripts\python.exe -u -m scripts.train_second_age_incremental --resume
```

The full run uses `runs/second-age-incremental-v4-001/`. Its heartbeat, protocol,
process metadata, metrics, before/after answers, and checkpoints are saved there.
A Windows file lease prevents two trainers from using the same run. Checkpoints
save every 100 updates and evaluation runs every 200. The latest three checkpoints
are retained. A `STOP` file requests checkpointed stopping; remove it before resume.
The trainer requests temporary system/display wakefulness, uses offline model
loading, and disables telemetry. This does not prevent forced restarts or power loss.

Successful completion saves a new adapter, report, separate losses for all three
evaluation scopes, and an exact-generation reload check. The trainer also verifies
that adapter weights actually changed. Neither lower loss nor a successful reload
demonstrates factual answer accuracy.

A separate two-update test in `runs/second-age-incremental-v4-smoke-001/` passed
v3 tensor identity, weight-change detection, checkpoint saving, and reload matching.
It is excluded from the full run.
