# Learn to Code by Solving Problems: incremental training

New book: **Learn to Code by Solving Problems: A Python Programming Primer**, Daniel Zingaro (2021), 339 PDF pages. Supplied PDF: `book_sources/5_6332311326647393620.pdf`; SHA-256 `230ecfb8c68470b25b72b8b5782f037db0dd7d64ba9be40be937b8e175aaeffb`.

This stage continues the latest deployed model's saved adapter, `runs/corrective-merged-v1-001/checkpoint-192`, on the original SmolLM2-360M-Instruct base. Parent adapter SHA-256: `45a7984f3a28cd1cd56b0e7254a756e8422aa0990cf1873d312d61e50de95710`. The model is loaded once with `is_trainable=True`; no additional adapter is stacked. The loaded tensors must equal the saved parent tensors before training. Prior models and the base remain unchanged. No Ollama export is automatic.

## Dataset

Files: `data/learn_to_code_sft_v1/`; extracted pages: `data/new_book_20261212/source/`.

Forty assistant-reviewed cards span all ten chapters. Each card has six natural keyword question forms, with book-scoped and title-free prompts. These 240 forms represent forty concepts, not 240 independent facts or the full book.

| Scope | Examples | Use |
|---|---:|---|
| Thirty taught new-book cards, five forms each | 150 | Training |
| One reserved wording per taught card | 30 | Development only |
| Ten withheld cards on separate pages, six forms each | 60 | Development only |
| Earlier merged training examples, twenty per book | 160 | Replay |
| Recent correction examples | 9 | Replay |
| Prior-training retention examples, excluding replay concept groups | 17 | Development only |

Generic concepts on held pages can already have appeared in earlier books. The held-card loss is not evidence of genuinely unseen factual knowledge. Reserved wordings test recall of taught concepts. Retention measures old training knowledge, not unseen interviews. No protected final-test Q&A was loaded.

Every new card contains the inspected source page, page hash, literal evidence anchor, source text, and book attribution. One constant-time card also cites the next page for the O(1) notation. PDF line-break hyphenation is normalized for anchor checks; original extracted source text is retained. PDF dingbat font warnings occurred during extraction; the selected prose was inspected. Source alignment checks do not establish entailment or substitute for independent human review.

The preparation audit checks question uniqueness, held-page separation, dataset hashes, response-only labels, supervised end markers, and no truncation at 512 tokens. Replay repeats historical training examples and corrections; it does not include held-out answers.

## Run

`runs/learn-to-code-incremental-v1-001/` stores the protocol, heartbeat, progress log, checkpoint trainer states, validation losses, and before/after generation diagnostics.

- 319 examples per epoch; two epochs; **638 updates**.
- CPU float32, four threads, batch size one.
- Fresh AdamW, learning rate 0.00002, linear decay, 5% warmup.
- Existing 819,200 trainable LoRA parameters; original base frozen.
- Save every 50 updates; evaluate every 200 updates and before/after training.
- Keep the latest three optimizer checkpoints.
- Windows system/display wakefulness is requested only for the trainer's lifetime.
- File lease and process checks guard against duplicate trainers. Windows venv launcher ancestors are excluded from the duplicate check.

```powershell
.\.venv\Scripts\python.exe -u scripts\train_learn_to_code_incremental.py

# After an interruption, inspect the run and resume its optimizer checkpoint:
.\.venv\Scripts\python.exe -u scripts\train_learn_to_code_incremental.py --resume
```

A `STOP` file inside the run requests a checkpointed interruption. Completed runs are preserved. The initial preflight misidentified its own Windows venv launcher as a duplicate and exited before any update. That guard was corrected, the original protocol preserved, and the zero-update repair recorded in `preflight_repair.json` before continuing.

Completion requires all 638 updates, changed adapter weights, an exact generation check after reloading the saved adapter, and unchanged parent/base hashes. Successful completion writes `completed.json`, `reload_verification.json`, and `report.md`.

**Lower loss is not proof of factual accuracy.** The parent has recorded errors and wording sensitivity; this stage may retain or introduce errors. Review generated answers and retention diagnostics before choosing whether to deploy.
