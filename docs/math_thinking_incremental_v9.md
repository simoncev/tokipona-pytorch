# Essentials of Mathematical Thinking incremental v9

## Recorded state: full run completed and reload verified

Verified full completion at **2026-12-04 23:28:22 Europe/Warsaw**: 1440 steps, smoke false, reload verified, prior tensor identity verified and adapter weight changes verified. `run.json` agrees with `completed.json`. The saved adapter matches the reload verification SHA256 `698b214886ef170f71f8d1358fe57ad3c370e92eb4ff6eb46db1cbc548603014`. See `runs/math-thinking-incremental-v9-001/report.md` for all losses and generated diagnostics. New seen-question loss: 2.467350 → 2.139957; withheld wording: 2.809742 → 2.485154; entirely withheld concepts: 2.669102 → 2.599518. These improvements do not establish factual accuracy: the cake-division output still omits the cut-and-choose procedure, and the random-chord answer remains inadequate. Prior v3 memory loss worsened from 2.513224 to 2.551134. Ollama deployment was separately requested after completion.

The full 1440-update run was launched at **2026-12-04 23:02:18 Europe/Warsaw**, PID 4832, with Windows system/display wakefulness requested. Its artifacts are under `runs/math-thinking-incremental-v9-001/`. A fresh training heartbeat at **23:04:01 Europe/Warsaw** recorded step **15/1440**, following the logged step 10, establishing that updates had begun advancing. This does not establish completion; consult its current heartbeat and completion artifacts for later progress.

Dataset preparation and checks passed. Smoke attempt 001 reached two updates but was interrupted before reload verification. Smoke attempt 002 was initially blocked by automatic review over telemetry. After the user's instruction to continue, a normal direct resume succeeded: `completed.json` records two updates, smoke true and reload verified at **2026-12-04 23:02:11 Europe/Warsaw**. `reload_verification.json` records an exact generation match and adapter SHA256 `64a72271c67656f93c4d9454c223d4b46a73684e5c6be7b8a9d47713d7342664`. The smoke output is a technical check, not evidence of answer accuracy. The full run starts from the verified v8 adapter, not the smoke adapter. Source v8 and existing Ollama deployments are unchanged.

Source: *Essentials of Mathematical Thinking*, Steven G. Krantz, CRC Press. The PDF copyright page says 2018 and its version date is 2017; the supplied filename also contains 2017. Source PDF: `book_sources/Essentials_of_Mathematical_Thinking_2017,_Chapman_and_Hall_CRC_libgen.pdf`, 352 pages, SHA256 `a6b4d2b2cbe95906d4eca3878505b2758befadbdb05f422013fc342ffe42eab7`.

Source extraction: `scripts/extract_math_thinking.py`, stored under `data/math_thinking_v1/source/`. The selected body pages have printed page = PDF page minus 17, checked against the explicit typesetting header. Source evidence preserves the extracted page text and hashes; decorative printer marks are not fed to the model.

The assistant reviewed selected prose and authored 40 concepts with six question forms per concept: 240 forms, not 240 independent facts. The selected 21 source pages cover reasoning, probability, counting, games, geometry, voting, infinite sets, basic encryption, optimal stopping and graph models. This is not exhaustive book coverage. Questionable side claims and damaged calculations were excluded. Monty Hall assumes an informed host who always reveals a goat; the conditional-coin target refers to a specified first coin, not an unspecified at-least-one-head event. Classical Platonic-solid questions are restricted to the convex case. Source review is by the assistant, not an independent human reviewer.

## Split and replay

- 36 concepts, five forms each: 180 new training examples.
- One withheld wording per taught concept: 36 paraphrase checks.
- Four completely withheld concepts on PDF pages 66 and 171: 24 questions on weighing strategy and Platonic solids. Related topics can still occur elsewhere.
- 12 exact training questions separately measure memorization.
- 50 training examples from each of six earlier books: 300 replay examples.
- Six prior-book memory scopes with 21, 14, 15, 19, 12 and 12 examples. These may overlap replay and are not unseen-interview evaluations.

Question seeds: `scripts/math_thinking_question_seeds.py`. Frozen builder: `scripts/prepare_math_thinking_240.py`. Dataset: `data/math_thinking_sft_v9/`. The builder verifies anchors, source hashes, split counts, unique prompts and complete supervised EOS. Canonical answers intentionally repeat across each concept's forms. Lower loss or a substring match does not prove factual accuracy.

## Training protocol

Trainer: `scripts/train_math_thinking_incremental.py`. Prior adapter: `runs/algorithmic-math-incremental-v8-001/adapter/`. The original SmolLM2-360M-Instruct base is unchanged; the saved v8 adapter is loaded once as trainable and its starting tensors checked exactly. The optimizer starts fresh for this stage.

480 examples per epoch, three epochs, **1440 updates**, CPU float32, four threads, batch one, learning rate 0.00005 and linear decay. Checkpoints every 100 updates, nine separate evaluation scopes every 200. Generated before/after answers include both previously failed regression prompts and memory prompts from every prior book. These are development diagnostics; the pre-existing final test remains unused.

Smoke path: `runs/math-thinking-incremental-v9-smoke-001/`. Full path: `runs/math-thinking-incremental-v9-001/`. Windows file locking guards against duplicate trainers, bounded replacement retries handle transient metadata sharing violations, and temporary wakefulness keeps system/display awake while training. Model loading is offline and reporting/telemetry opt-outs are enabled. Automatic review interrupted the first dataset-preparation attempt over external telemetry; the preparation process was subsequently given explicit Visual Studio and .NET telemetry opt-outs. The user had previously explicitly approved incidental Visual Studio telemetry, but that does not authorize arbitrary unrelated endpoints.

Completion requires non-smoke `completed.json` at 1440 steps, agreement with `run.json`, and matching saved-adapter hash and exact generation in `reload_verification.json`. The generated `report.md` records losses and actual outputs. Existing adapters and Ollama tags are preserved; export is separate.
