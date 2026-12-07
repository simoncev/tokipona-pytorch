# Algorithms incremental training v5

## Verified completion

The full run completed **732/732 updates** at **2026-12-04 00:18:00 Europe/Warsaw**. `completed.json` confirms status completed, smoke false, and reload verified. `run.json` agrees on 732 completed steps; `reload_verification.json` records an exact output match and the saved adapter hash `863917979792f74464da5eec74f7e0a943b2f543a8acda2e284850340dc5a3e8`. Independent file hashing after completion confirmed that the prior v4 adapter and original base still match the run protocol.

| Evaluation scope | Before | After |
|---|---:|---:|
| Algorithms exact training questions (15) | 2.148240 | 2.027728 |
| Algorithms held-out questions (24) | 2.271156 | 2.209948 |
| Living by the Code development questions (21) | 2.391190 | 2.390792 |
| Second Age exact prior training questions (14) | 1.520872 | 1.469619 |

Adapter: `runs/algorithms-incremental-v5-001/adapter/`. Full report and recorded outputs: `runs/algorithms-incremental-v5-001/report.md`. A subsequent user-authorized deployment exported and registered `tokipona-algorithms-v5`; see `docs/algorithms_v5_ollama.md`.

Generation checks remain weak despite reduced losses. The tuned model still fails to state the nonnegativity condition for Markov's inequality and gives `1/2k` instead of `1/k` for the recorded bound question. Its linearity-of-expectation answer introduces an unnecessary independence condition. These outputs do not demonstrate reliable mastery of the book.

## Execution history

The second two-update smoke run completed and passed exact saved-adapter reload verification. The initial full-run launch was blocked by automatic rejection of an unexpected Visual Studio telemetry connection despite the process opt-out. The user subsequently explicitly approved that connection. The same run was then resumed with its original protocol; there had been no optimizer updates or recovery checkpoint before the blocked launch ended. Training subsequently advanced past step 100 and saved `checkpoints/checkpoint-100/trainer_state.json` with global step 100 of 732.

The blocked attempt's last heartbeat was **2026-12-03 23:49:49 Europe/Warsaw**, at step zero during baseline evaluation. The successful launch's process start was **2026-12-04 00:05:46 Europe/Warsaw**. Full baseline losses: Living by the Code development 2.391190; Second Age exact seen questions 1.520872; algorithms held-out questions 2.271156; algorithms exact training questions 2.148240. See the run's heartbeat for its latest timestamp and `completed.json`, `run.json`, `reload_verification.json`, and `report.md` for verified final results once present.

This experiment continues the saved **v4 adapter**, which already includes v3 training, on the original unchanged SmolLM2-360M-Instruct base. It does not stack adapters. The optimizer starts fresh for the new stage.

Source: *Design and Analysis of Algorithms: A Contemporary Perspective*, Sandeep Sen and Amit Kumar. The PDF SHA256 is `174a95b89dde1b58769ed0da225708364422d773669023e8185b5f5c33792ac9`.

The initial curated set contains 240 keyword questions accessing 120 fact cards in two directions. It samples readable prose from 30 pages across 15 chapters. This is selective coverage, not a comprehensive algorithms curriculum. Damaged mathematical extraction and apparent source errors were avoided. Answers and page evidence have assistant review, not independent human review.

## Data and evaluation

- 216 new training questions, 24 held-out questions from 12 complete cards on three source pages.
- 50 replay examples from Living by the Code and 100 from The Second Age of Computer Science, selected only from their training sets.
- 366 examples per epoch, two epochs, **732 optimizer updates**, CPU float32, four threads, batch size one, learning rate 0.00005.
- Evaluation: 15 exact new training questions; 24 held-out questions; 21 prior Living by the Code development questions; 14 exact prior Second Age training questions.

Both forms of each new held-out card are excluded from training. Related concepts on other pages may still overlap. Exact-question evaluations measure memory, and prior-book evaluations can overlap replay. They do not establish unseen-interview generalization. Loss reduction does not prove factual accuracy. The pre-existing final test remains unused.

## Files

- Question seeds: `scripts/algorithms_question_seeds.py`
- Dataset builder: `scripts/prepare_algorithms_240.py`
- Dataset and manifest: `data/algorithms_sft_v5/`
- Trainer: `scripts/train_algorithms_incremental.py`
- Separate verification smoke run: `runs/algorithms-incremental-v5-smoke-002/`
- Full run: `runs/algorithms-incremental-v5-001/`

The trainer checks source and dataset hashes, prior v4 completion and adapter hash, unchanged base hashes, exact loaded prior adapter tensor identity, trainable parameters, and changed adapter weights after training. It records before/after generation diagnostics and verifies exact generation after reloading the saved adapter.

Windows system and display stay awake through a temporary thread-scoped execution-state request while the trainer is alive; the request is released at exit. No permanent power settings are changed. Model loading is offline, reporting integrations and telemetry are disabled, and a Windows file lease prevents duplicate trainers for the same run. The first smoke attempt was interrupted after its two test updates by automatic rejection of a Visual Studio telemetry connection. The subsequent process opts out with `VSCMD_SKIP_SENDTELEMETRY=1`, the guard present in the installed `VsDevCmd.bat`, before importing ML libraries. Its artifacts are separate from that interrupted attempt.

Run with the inherited Windows project environment:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.train_algorithms_incremental
```

After an interruption, use `--resume` to recover the same run from its latest own checkpoint. A `STOP` file in the run directory requests a checkpointed stop. Do not restart from v4 into an existing partially trained run. Completion is established only by a non-smoke `completed.json`, matching step counts and `reload_verification.json`; heartbeat freshness alone does not establish completion. Ollama export is a separate operation.
