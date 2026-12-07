# Algorithmic Mathematics incremental v8

## Verified completion

The full run completed **1290/1290 updates** at **2026-12-04 10:01:12 Europe/Warsaw**. Non-smoke completion metadata, `run.json` and exact saved-adapter reload verification agree. The adapter SHA256 is `66b00215011787784ad46a181e8d430f7b43a0653a7244c6d1536a4e82c7ec91`. Post-run hashes confirmed that the prior v7 adapter and original base were unchanged.

| Loss scope | Before | After |
|---|---:|---:|
| Exact new training questions (12) | 2.104595 | 1.804828 |
| Held-out wording (36) | 2.136555 | 1.862406 |
| Held-out concepts (24 questions) | 2.645870 | 2.597949 |
| Living by the Code development (21) | 2.474828 | 2.513224 |
| Second Age seen questions (14) | 1.397341 | 1.346505 |
| Design and Analysis seen questions (15) | 1.946696 | 1.921147 |
| Age of Algorithms seen questions (19) | 2.421331 | 2.359879 |
| What Can Be Computed seen questions (12) | 2.076818 | 2.066119 |

Generated explanations remain unreliable despite lower losses. The exact trained injectivity question receives a general function definition instead of the distinct-input/distinct-output condition. Weak connectivity is confused with strong connectivity, the strong-connectivity answer is incorrect, and the rounding/regrouping answer wrongly says the result is unchanged. The partial-order paraphrase remains correct, but it was already correct before training. The mechanic/traffic-officer and dynamic-programming regression prompts remain incorrect. First-book loss worsened. These are qualitative development observations, not a scored accuracy benchmark or proof of an improved model.

Report: `runs/algorithmic-math-incremental-v8-001/report.md`. Saved adapter: `runs/algorithmic-math-incremental-v8-001/adapter/`. A subsequent user-authorized export registered `tokipona-algorithmic-math-v8`; see `docs/algorithmic_math_v8_ollama.md`. Previous deployments remain available.

Source: *Algorithmic Mathematics*, Stefan Hougardy and Jens Vygen, English translation by Rabe von Randow, Springer 2016. PDF: `book_sources/5_6145665826218320927.pdf`, 167 pages, SHA256 `321de891a301741a075765c54ec2c30c5fb4aa6fbc42ee5f330588f8dd146a6b`.

Extraction: `scripts/extract_new_book_v8.py`; page text and checksums: `data/new_book_v8/source/`. Twenty selected prose pages cover foundational definitions, induction, divisibility, numerical error, graph representations, traversal, sorting, heaps, shortest paths, flow and elimination. Some blank pages are omitted in the PDF, so the dataset uses an explicit PDF-to-printed-page mapping. Extracted mathematical symbols are often encoded as control names; symbolic formulas and numerical examples were not reconstructed from damaged text.

## Dataset and evaluation

`scripts/algorithmic_math_question_seeds.py` contains 40 concepts with six question forms each (240 forms, not 240 independent facts). Canonical answers are intentionally repeated across forms. `scripts/prepare_algorithmic_math_240.py` freezes source-linked rows in `data/algorithmic_math_sft_v8/` and checks hashes, anchors, unique prompts and complete supervised EOS.

- 36 taught concepts, five forms each: 180 training questions.
- One withheld wording per taught concept: 36 paraphrase checks.
- Four wholly withheld concepts on PDF pages 64 and 81: 24 questions, covering rounding/algebraic laws and weak/strong connectivity. Related ideas may still occur elsewhere.
- 12 exact training questions separately measure memorization.
- 50 replay examples from each of five previous books, 250 total, selected only from prior training sets.
- Separate prior-book memory scopes: 21, 14, 15, 19 and 12 questions. These may overlap replay and are not unseen-interview evaluations.

This is selective coverage, with assistant source review rather than independent human review. Source anchors prove traceability, not semantic entailment. Generated-answer diagnostics retain explicit references and include the previous mechanic/traffic-officer and dynamic-programming regression prompts.

## Training

Trainer: `scripts/train_algorithmic_math_incremental.py`. It continues the saved v7 adapter on the original unchanged SmolLM2-360M-Instruct base, applies the adapter once, verifies exact starting tensor identity, and creates a fresh optimizer. There are 430 training/replay rows per epoch, three epochs, **1290 updates**, CPU float32, four threads, batch one, learning rate 0.00005 with linear decay. Checkpoints every 100 steps, eight separate loss scopes every 200. Newest three checkpoints retained.

Verification smoke run: `runs/algorithmic-math-incremental-v8-smoke-002/`. Full run: `runs/algorithmic-math-incremental-v8-001/`. The first smoke attempt hit a Windows permission/sharing violation while atomically replacing heartbeat metadata after its two updates. The v8 trainer now retries transient `PermissionError` replacement failures with bounded backoff, preserving the previous complete record and still failing on persistent errors. A focused injected-failure check verifies successful replacement after two transient denials. The first attempt's artifacts are preserved separately.

A Windows file lease prevents duplicate trainers for that run. The trainer requests temporary system/display wakefulness and offline model loading, with telemetry opt-outs. The user's prior explicit approval covers incidental Visual Studio telemetry from the inherited environment.

Completion must be verified from non-smoke `completed.json` at 1290 steps, agreement with `run.json`, matching adapter hash and exact reload generation in `reload_verification.json`. The final `report.md` records losses and before/after generated outputs. Lower loss does not establish factual accuracy or improved generated answers. Existing weights and Ollama tags are preserved; deployment is a separate task.
