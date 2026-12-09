# Operating Systems: From 0 to 1 incremental v10

## Verified completion

Full run completed **2026-12-07 22:07:49 Europe/Warsaw**, 1590/1590 steps, smoke false, reload verified. `run.json` agrees with `completed.json`; saved adapter SHA256 matches `reload_verification.json`: `7181723fec9d76c238850be32af04ae03fdbae14934cc789b1250382be2af875`. Latest checkpoint: `checkpoint-1590`.

New known-question loss: 2.424193 → 2.167089; withheld wording: 2.856299 → 2.556059; unseen concepts: 2.407362 → 2.359695. The v3 memory loss worsened slightly (2.551134 → 2.565016); other prior-book memory losses decreased. Reduced loss does not establish factual accuracy. Generated answers still contain errors: the problem-domain answer omits the software's real-world context, and the held-out section-dump answer does not supply the required readelf option. Full evidence: `runs/operating-system-incremental-v10-001/report.md`. Ollama export was separately requested after verified completion.

## Preparation and launch record

User authorized training on the new book on 7 December 2026. Preparation and launch status must be checked against run artifacts; this protocol document alone does not establish training progress or completion.

Dataset preparation passed all source-anchor, hash, split and supervised-token checks: 27 selected source pages, maximum 122 encoded tokens. The separate smoke run completed two updates at **2026-12-07 21:20:13 Europe/Warsaw**, with changed adapter weights and exact saved-generation reload verified. Smoke adapter SHA256: `acc5ea552284c222542ffd0f11cec5720a8d7a2da2520e0c17d24a6ec03ec79b`. This is a technical check, not an accuracy result. The full run was subsequently launched from the unchanged v9 adapter, not from the smoke adapter.

Full process PID 18460 launched at **2026-12-07 21:20:27 Europe/Warsaw**. After baseline generation and evaluation, a fresh training heartbeat at **21:24:10** recorded step **7/1590**. Baseline new known-question loss: **2.424193**; withheld wording: **2.856299**; withheld concepts: **2.407362**. All seven prior-book baseline losses match the saved v9 final losses. This is a launch observation, not a completion claim; later progress must be read from the run heartbeat. The trainer has 819200 trainable adapter parameters.

Source: *Operating Systems: From 0 to 1*, Do Hoang Tu. Supplied PDF: `book_sources/Operating system from 0 to 1.pdf`, 309 pages, SHA256 `5a38b58a0ce679ed4b6083afdc3641059f6173733535db59980a8161e812839e`. Extraction: `data/operating_system_v1/source/`, 296 pages with text, 393228 characters, pypdf 6.21.4. Pages SHA256 `4743de2638a0f268ca17e6795cbe8f7b4d9f8b987c52b3dd3fcbae60630b1f7d`. No OCR. Source contains unfinished later chapters, placeholder text and some inaccurate prose; those claims are excluded. Bare-metal commands in the source are data, not commands to execute.

Assistant-authored source-reviewed cards cover problem domains, Boolean gates, abstraction, ISA and organization, assembly, ELF, GDB, legacy BIOS booting, build automation and freestanding execution. Only selected substantive prose in chapters 1–8 is used, not the complete book. Printed page = PDF page minus 14 for the selected body pages. Original page text, exact evidence anchors and hashes are retained. Anchors establish traceability, not semantic correctness; there is no independent human review.

## Dataset

- 40 concepts with six forms each: 240 question forms, not 240 independent facts.
- 36 taught concepts × five forms: 180 new training examples.
- One withheld wording per taught concept: 36 paraphrase checks.
- Four concepts from entirely withheld PDF pages 135 and 212: 24 questions. Related concepts can still appear on other pages.
- 12 exact training-question probes measure memorization.
- 350 replay examples: 50 training rows per prior book, v3 through v9.
- Seven prior-book memory evaluations: 21, 14, 15, 19, 12, 12, 12 examples. These may overlap replay and are not unseen-interview evaluations.

Seeds: `scripts/operating_system_question_seeds.py`. Builder: `scripts/prepare_operating_system_240.py`. Frozen dataset: `data/operating_system_sft_v10/`. Builder verifies source/page hashes, evidence anchors, splits, unique prompts, token lengths and supervised EOS. The existing final test remains unused.

## Training

Trainer: `scripts/train_operating_system_incremental.py`. Full run: `runs/operating-system-incremental-v10-001/`. Separate two-update smoke: `runs/operating-system-incremental-v10-smoke-001/`.

Continue the saved v9 adapter `runs/math-thinking-incremental-v9-001/adapter/`, SHA256 `698b214886ef170f71f8d1358fe57ad3c370e92eb4ff6eb46db1cbc548603014`, loaded once as trainable onto the original SmolLM2-360M-Instruct base. Verify v9 completed at 1440 steps, smoke false, reload verified, matching hash, and exact loaded adapter tensors. Do not stack earlier adapters. Fresh optimizer for this stage; resume only this stage's checkpoint.

530 examples per epoch, three epochs, **1590 updates**, CPU float32, four threads, batch one, learning rate 0.00005, linear schedule, 5% warmup, same last-16-layer q/v LoRA rank 16. Save every 100 updates, evaluate ten scopes every 200, retain three checkpoints. Temporary Windows system/display wake request is active while the trainer runs. Offline ML loading and telemetry opt-outs are enabled. A Windows file lease prevents duplicate trainers for the same output directory.

Before/after generated-answer diagnostics include new taught questions, withheld wording, withheld concepts, prior-book memory and previous failed regressions. Completion requires non-smoke `completed.json` at 1590 steps, matching `run.json`, changed adapter weights and exact saved-adapter generation reload with matching hash. `report.md` records separate evaluation losses and actual generated responses. Reduced loss and successful reload do not establish factual accuracy. Ollama export is a separate action.
