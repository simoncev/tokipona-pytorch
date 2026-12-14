# Fresh-base merged keyword Q&A training

## Verified completion: 8 December 2026

The full run completed **6933/6933 updates** at **09:47:56 Europe/Warsaw**, smoke false. `completed.json` and `run.json` agree; original-base initialization, changed adapter weights, exact consumed sample order and saved-adapter generation reload all verified. Adapter SHA256: `0ea9a2a7603d242ad9291d9989fb2f5aa437e03400b0fb7c242e6a212a4cd0f5`. Final checkpoint: checkpoint-6933. Actual sampling covered all 2311 source training rows, with 866 or 867 draws per book (6933 total). The 477-question new test and original sealed final test remain unused.

| Evaluation | Before | After |
|---|---:|---:|
| Exact training questions, 64 | 2.806080 | 1.812798 |
| Equal-book mean development loss | 2.995953 | 2.530950 |
| What Can Be Computed? development | 2.771608 | 2.869353 |

The equal-book mean is the arithmetic mean of the eight development-book losses, not an additional evaluation pass or a token-weighted corpus loss. Seven book scopes improved from the original base; computability development worsened. The generated `runs/merged-keyword-base-v1-001/report.md` preserves all eight book losses and before/after outputs.

**Technical completion does not establish useful factual recall.** Recorded generation shows serious regressions, including exact training questions: the source of the word algorithm changed from al-Khwarizmi to the incorrect answer Alan Turing; the gcd definition was replaced by a statement about coprimality; Dijkstra's minimum tentative-distance criterion was replaced by a shortest-edge claim. Britt Barak's leadership answer remains unsupported. The unprefixed algorithm definition and algorithm/program distinction are clearer, but those improvements do not cancel the failed factual probes. The mechanic/traffic-officer explanation remains wrong. These diagnostic observations do not use the held-out new test.

Saved adapter: `runs/merged-keyword-base-v1-001/adapter/`. Full observed schedule and hashes are available in sampling_observed.json, checkpoint-6933/sampling_observed.json and reload_verification.json. A separate completion_audit.json checks status, matching run steps, adapter/base/source hashes, full checkpoint sample order, unique training-row coverage and unused-test flags. The later-epoch loader repair is documented below and preserved with its source/function hashes in the run directory.

## Original protocol and launch record

User authorized this training after preparation of the merged eight-book dataset. This run creates a fresh LoRA on `models/SmolLM2-360M-Instruct`; it does not continue v10. Earlier adapters and Ollama models are preserved. No export is part of this training launch.

Trainer: `scripts/train_merged_keyword_base.py`. Full run: `runs/merged-keyword-base-v1-001/`. Separate two-update smoke: `runs/merged-keyword-base-v1-smoke-001/`. Read heartbeat/progress/completion artifacts for the current state; this document records the intended protocol.

The smoke run completed at **7 December 2026, 23:03:38 Europe/Warsaw**, with fresh-base initialization, changed adapter weights, exact consumed sample order and exact saved-adapter generation reload verified. Its adapter SHA256 is `22aaf01cf9832b3fa5bb42bfdb4fa3619205dd117343fa49868a76e1ae1f72ab`. The full run was then launched separately from the original base with a fresh adapter, not from the smoke adapter.

Full process PID 31620 launched at **23:04:14 Europe/Warsaw** on 7 December 2026. Baseline generation and evaluation finished at **23:10:19**. A fresh training heartbeat at **23:10:26** recorded **8/6933** updates, establishing that training had begun advancing. These are launch observations, not completion claims; later progress must be read from the run artifacts. Baseline exact-training-question loss is 2.806080. Per-book development baseline losses are: Age of Algorithms 3.387195; What Can Be Computed 2.771608; Design and Analysis 3.405042; Living by the Code 2.757085; Algorithmic Mathematics 3.025879; Operating Systems 2.679057; Second Age 2.982729; Mathematical Thinking 2.959030.

## Authorized resume on 7 December

The first process was absent when checked at 23:46 Europe/Warsaw; its last saved heartbeat was 23:26:19, during evaluation at update 1000, with no completion artifact. Latest recoverable checkpoint was checkpoint-750, including optimizer, RNG, trainer state and a matching 750-index sampler trace. The cause of process exit was not established. The user explicitly requested continuing training. A normal --resume launch restored this checkpoint; unsaved updates after 750 are repeated. PID 4020 produced a fresh training heartbeat at **23:50:57**, update **761/6933**, confirming that recovery and subsequent updates succeeded. Console output is saved to `runs/merged-keyword-base-v1-001/resume-20261207-001.log`. Earlier step-1000 evaluation records remain historical records of the interrupted attempt until the resumed run evaluates again.

## Authorized resume on 8 December

PID 4020 later disappeared after the 7 December 23:58:18 heartbeat at step 1199. Checkpoint-1000 contained matching 1000-step trainer/sampler state plus optimizer and RNG files. The user requested restarting training. A hidden Start-Process launch at 00:02:35 exited without a new heartbeat or log output; it did not establish progress. A normal terminal --resume launch then restored checkpoint-1000. PID 41860 recorded **1006/6933** at **8 December 2026, 00:04:01 Europe/Warsaw**, confirming successful resumed updates. Unsaved updates after 1000 are repeated. Output: `runs/merged-keyword-base-v1-001/resume-20261208-0004.log`. Causes of the earlier process exits remain unestablished.

## Data and objective

Frozen corpus: `data/merged_keyword_qa_v1/`, manifest SHA256 `dd668cb71a66c66555dc6506b161ae416af7be0adf980eade340a9457c2a13a6`. Training uses only 2311 training rows. Development uses 365 held-out rows across all books, reported separately per book. An additional 64 exact training questions (eight per book) measure memorization. Supervision is on answer tokens in the model's chat format, including EOS; prompts are masked.

The 477 new test questions and 935 protected legacy-development rows are not used for training or development evaluation in this run. Their file checksums are verified without loading their question/answer records. The original sealed final test remains unused. Before/after generation includes train/development examples per book plus four previously used development diagnostics. Those four prompts are not a new unseen benchmark.

## Initialization and training

Original base weights and config are checked against the first full experiment. Base SHA256 `e6bffe7435d7ddc10fd3b9a9efd429dafbacb1cb17015fb5562664e7532bf86e`. No previous adapter is loaded. A fresh q/v LoRA covers the last 16 layers, rank 16, alpha 32, zero dropout, with 819200 trainable parameters. Initial B matrices must be zero, and the fresh adapter must exactly reproduce a recorded original-base generation before training. End-of-run checks require adapter weights to have changed and the original base file to remain unchanged.

CPU float32, four threads, batch one, three epochs of 2311 draws each: **6933 updates**. Learning rate 0.00005, linear schedule, 5% warmup, AdamW, gradient clipping 1.0 and gradient checkpointing. Save every 250 updates; evaluate every 1000; retain three checkpoints. Evaluate all development scopes before and after training. Windows system/display wake requests are temporary and restored on process exit. Model loading is offline with telemetry opt-outs.

## Book-balanced sampling

The trainer implements the dataset's equal-book sampling objective with deterministic cycling, rather than relying on an ignored metadata weight. Each epoch draws 288 or 289 examples per book, rotating the one-book shortfall. Within each book it traverses shuffled cycles continuously across epochs. The three-epoch schedule covers every one of the 2311 source training rows at least once; smaller books recur more often to balance their contribution. The saved dataset itself is not padded or changed.

`tokipona_torch/book_sampling.py` reconstructs the schedule from seed 42 and epoch number. Unit checks verified epoch quotas, full source-row coverage, determinism and epoch changes. The trainer intercepts the actual indices consumed by each training step and requires them to match the frozen schedule. Checkpoints preserve the observed-index prefix for resume verification. `sampling_schedule.json` records quotas and sequence hashes; final `sampling_observed.json` records actual per-book draws and unique coverage.

## Recovery and completion

The output directory has a Windows file lease to prevent duplicate trainers. Existing runs require explicit --resume; completed runs are preserved. A STOP file requests a checkpointed stop. Resume uses only this run's checkpoint, requires unchanged protocol/source hashes and replays the same epoch schedule before skipping completed steps.

Completion requires exactly 6933 full-run steps, non-smoke completed status, correct observed sample order and full row coverage, changed adapter weights, original-base initialization verification, and exact saved-adapter generation after reload with matching SHA256. `run.json`, `completed.json`, `reload_verification.json`, `sampling_observed.json` and `report.md` provide the evidence. Reduced loss and successful technical checks do not establish factual accuracy.

At 8 December 2026 00:32 Europe/Warsaw, the user again authorized continuation after a stale step-2000 heartbeat from 00:19:36. Latest valid checkpoint was 1750 with matching sampler trace, optimizer and RNG. A normal terminal --resume launch acquired the run lock; PID 62476 reached update 1781/6933 at 00:33:32, confirming resumed progress. Unsaved updates after 1750 are repeated. Log: runs/merged-keyword-base-v1-001/resume-20261208-0033.log.

## Later-epoch resume repair

On 8 December the user authorized continuing from checkpoint-5750 after the last 01:38:21 heartbeat at step 5787. A direct resume failed the consumed-index guard before any new update. Inspection reproduced a local Accelerate issue: skip_first_batches creates a new DataLoaderShard with iteration zero; its iterator resets the underlying sampler to that epoch, despite the original loader having been set to epoch two.

`scripts/resume_merged_keyword_epoch.py` wraps only the skip function in the current process, copying the original loader epoch onto the new skip loader. The frozen trainer, dataset, sampling schedule, optimization settings and consumed-index assertion remain unchanged. Independent data-loader checks covered every remaining index when resuming from steps 750 (epoch zero), 2750 (epoch one) and 5750 (epoch two); all repaired sequences matched. The existing 5750-index checkpoint prefix also matched the original schedule exactly. Diagnostic results and repair source/function hashes are saved in resume-epoch-repair-*.json beside the run artifacts.

The repaired explicit --resume launch reached **5757/6933** at **8 December 2026, 09:25:02 Europe/Warsaw**, PID 36436, confirming valid resumed updates. Logs: `runs/merged-keyword-base-v1-001/resume-20261208-epochfix.log`. Future resumes after epoch zero should use this launcher, retaining --resume, so the same library issue does not recur.
