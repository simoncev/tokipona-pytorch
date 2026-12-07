# The Age of Algorithms incremental v6

## Verified outcome

Completed **882/882 updates** at **2026-12-04 00:48:52 Europe/Warsaw**. The non-smoke completion record and run metadata agree, saved-adapter reload output matches, and the adapter SHA256 is `9869111b8cc1058ebcea7fee01fcf0663dbd4e226892b2a22fc5d5cce151fb41`. Post-training hashes confirmed the prior v5 adapter and original base were unchanged.

| Loss scope | Before | After |
|---|---:|---:|
| New exact training questions (19) | 2.590255 | 2.469721 |
| New held-out questions (24) | 2.548255 | 2.517110 |
| Living by the Code development (21) | 2.390792 | 2.437764 |
| Second Age exact seen questions (14) | 1.469619 | 1.435556 |
| Design and Analysis exact seen questions (15) | 2.027728 | 1.994893 |

The first-book loss worsened. Generation quality remains unreliable: the user's dynamic-programming prompt still receives the incorrect answer “When the table entry is not needed again.” Several new-book answers remain unchanged and unsupported. These diagnostics are not a scored accuracy benchmark, and the loss reductions do not establish learning or correct recall of the book's claims.

Final adapter: `runs/age-algorithms-incremental-v6-001/adapter/`. Full report: `runs/age-algorithms-incremental-v6-001/report.md`. A subsequent user-authorized deployment registered `tokipona-age-algorithms-v6`; see `docs/age_algorithms_v6_ollama.md`. Earlier model tags remain available.

Source: *The Age of Algorithms*, Serge Abiteboul and Gilles Dowek, English translation credited to K-Rae Nelson. The source is the 168-page PDF `book_sources/The age of algorithms.pdf` (SHA256 `8d98b9327e63f46e8e3ec975c8298031f049c6881544ad414f4d719407e9df40`). Chapter 20 is physically located between chapters 2 and 3; dataset provenance records PDF and printed pages accordingly.

The assistant reviewed 30 selected pages across 20 chapters and authored 240 questions accessing 120 fact cards in two directions. Social judgments, economic arguments and future predictions represent the named authors' account; they are not independently verified current facts. Source anchors establish traceability, not automatic entailment or independent human review.

The split holds out all eight questions from each of PDF pages 57, 116 and 152: 24 questions, 12 whole cards. The remaining 216 questions are training examples. Related concepts can still occur on other pages. Question count does not equal independent fact count.

Replay contains 75 training examples from each of Living by the Code, The Second Age of Computer Science, and Design and Analysis of Algorithms. The new stage therefore uses 441 examples per epoch and two epochs: **882 updates**. The trainer loads the original SmolLM2-360M-Instruct base and the saved v5 adapter once, marks that adapter trainable, verifies exact starting tensor identity, and starts a fresh optimizer. Previous adapters and Ollama tags are preserved.

Evaluation separates 19 exact new training questions, 24 held-out new questions, 21 first-book development questions, 14 second-book exact training questions, and 15 third-book exact training questions. Memory sets can overlap replay and do not establish unseen-interview generalization. A generation diagnostic repeats the user's failed dynamic-programming question. Reduced loss does not establish factual correctness.

Scripts:

- `scripts/extract_age_algorithms.py`: page extraction.
- `scripts/age_algorithms_question_seeds.py`: reviewed question pairs and anchors.
- `scripts/prepare_age_algorithms_240.py`: frozen dataset and provenance hashes.
- `scripts/train_age_algorithms_incremental.py`: CPU continuation, four threads, batch size one, learning rate 0.00005, linear decay, checkpoint every 100 updates, evaluation every 200.

Dataset: `data/age_algorithms_sft_v6/`. Smoke run: `runs/age-algorithms-incremental-v6-smoke-001/`. Full run: `runs/age-algorithms-incremental-v6-001/`.

The process temporarily requests Windows system/display wakefulness, uses offline model loading and disables reporting integrations and telemetry where supported. The user previously explicitly approved the inherited environment's incidental Visual Studio telemetry connection after automatic review blocked it. A Windows run lease prevents duplicate trainers. Resume only this run's own checkpoint with `--resume`; a run-directory `STOP` file requests a checkpointed stop.

Completion requires `completed.json` confirming a non-smoke completed run at 882 updates with reload verified, agreement with `run.json`, and a matching saved-adapter hash in `reload_verification.json`. `report.md` records losses and actual generated outputs. Ollama deployment is a separate stage.
