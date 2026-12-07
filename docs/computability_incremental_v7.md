# Computability incremental training v7

## Verified completion and qualitative review

The full run completed **1140/1140 updates** at **2026-12-04 09:19:58 Europe/Warsaw**. Completion metadata confirms non-smoke status, exact prior-adapter tensor identity, changed adapter weights and successful saved-adapter reload. `run.json` agrees on completed steps. Post-run hashing verified the unchanged v6 adapter and original base. The new adapter SHA256 is `1bcde1805d9a15a6c63ddb050737b1611aef6ebaeeff53c491330bffae4a1fea`.

| Loss scope | Before | After |
|---|---:|---:|
| Exact new training questions (12) | 2.477916 | 2.076818 |
| Held-out wording of taught concepts (36) | 2.697355 | 2.276056 |
| Entirely held-out concepts (24 questions) | 3.480476 | 3.368385 |
| Living by the Code development (21) | 2.437764 | 2.474828 |
| Second Age exact seen questions (14) | 1.435556 | 1.397341 |
| Design and Analysis exact seen questions (15) | 1.994893 | 1.946696 |
| Age of Algorithms exact seen questions (19) | 2.469721 | 2.421331 |

The stronger teacher-forced loss reduction did not yield dependable generated explanations. The trained tractability question still omits efficiency; the decision-program question still misses yes/no outputs. The held-out configuration answer lists machine components instead of a current state/tape/head snapshot, and the nondeterminism answer incorrectly calls the model deterministic. The universal-program paraphrase improved by explicitly mentioning execution of other programs. The mechanic/traffic-officer regression still fails, and the dynamic-programming answer remains incomplete about reuse and dependency order. These are qualitative development observations, not a scored accuracy benchmark. First-book loss worsened despite decreases in the other earlier-book scopes.

Full report and actual outputs: `runs/computability-incremental-v7-001/report.md`. Adapter: `runs/computability-incremental-v7-001/adapter/`. A subsequent user-authorized deployment registered `tokipona-computability-v7`; see `docs/computability_v7_ollama.md`. Earlier deployments are preserved.

Book: *What Can Be Computed? A Practical Guide to the Theory of Computation*, John MacCormick, 2018. Source: `book_sources/What Can Be Computed_ _ A Practical Guide to the Theory.pdf`, 405 PDF pages, SHA256 `edf0a33b204363f74ce2a82f6b4005c3e38b7d8b2ce1de12e618d64f251060d9`. Selected text uses printed-page index = PDF-page index minus 21.

Following poor generated recall in v5/v6, this experiment emphasizes repeated access to fewer concepts. It is still closed-book supervised training and adds no retrieval. The user explicitly requested continuation on the new book.

## Data and split

The assistant authored 240 question forms for **40 concepts**, based on 20 reviewed pages of foundational prose through chapter 10. This is not comprehensive coverage of the book. The six forms per concept deliberately share canonical answers; they are not 240 independent facts. Damaged extracted code and incorrect numerical examples were excluded.

- 36 concepts have five forms trained: 180 training examples.
- The sixth wording for each taught concept is withheld: 36 paraphrase checks.
- Four concepts on PDF pages 94 and 175 are completely withheld: 24 questions. Related concepts elsewhere may still overlap.
- 12 exact training questions provide a separate memorization-loss scope.
- Replay is 50 examples from each earlier book, 200 total, drawn only from their training sets.
- Earlier-book memory evaluations contain 21, 14, 15 and 19 examples respectively, and may overlap replay.

Question seeds: `scripts/computability_question_seeds.py`. Frozen dataset builder: `scripts/prepare_computability_240.py`. Dataset: `data/computability_sft_v7/`. Source anchors, source-page checksums, input/output hashes, explicit memberships and complete supervised EOS are checked. Paraphrase groups intentionally overlap taught concept groups, but completely withheld concept groups do not overlap training. Source review is by the assistant, not an independent human reviewer.

## Training and verification

Trainer: `scripts/train_computability_incremental.py`. Prior checkpoint: the saved v6 adapter, applied once to the original unchanged SmolLM2-360M-Instruct base. The starting adapter tensors are compared exactly, then made trainable. Optimizer state starts fresh for this stage.

380 training/replay examples per epoch, three epochs, **1140 updates**, CPU float32, four threads, batch one, learning rate 0.00005 with linear decay. Checkpoints every 100 updates, seven separate loss scopes every 200, newest three checkpoints retained. Temporary Windows system/display wakefulness is requested while the process runs. A file lease guards against duplicate trainers for the same run. Offline model loading and telemetry opt-outs remain enabled; the user's earlier explicit approval covers incidental Visual Studio telemetry from the inherited environment.

Smoke run: `runs/computability-incremental-v7-smoke-001/`. Full run: `runs/computability-incremental-v7-001/`. Generation diagnostics separate exact training prompts, withheld paraphrases, withheld concepts and earlier-book memory. The user's failed mechanic/traffic-officer and dynamic-programming prompts are included. These prompts have been used for development and are not a sealed test set. The pre-existing final test remains unused.

Completion requires non-smoke `completed.json` at 1140 steps, matching `run.json` and saved-adapter `reload_verification.json`. `report.md` includes all loss scopes and actual before/after generated answers. Neither lower loss nor a reload match establishes correct explanations or factual accuracy. Existing models and Ollama deployments are preserved; export is a separate task.
