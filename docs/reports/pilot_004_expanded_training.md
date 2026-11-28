# Instruction-tuning learning report 04: broader examples and missing evidence

Date: 22 November 2026. Run: `runs/smollm2-expanded-001`.

## Result

The fixed 100-update CPU experiment completed and saved the adapter. Validation cross-entropy fell from **2.72935 to 2.64784**, approximately **2.99%**. The frozen source-review rubric found **one answerable-item regression, no pass/fail improvements, and no improvement on any of the four missing-evidence questions**. This experiment does not demonstrate better answer quality, despite lower loss.

| Assistant-reviewed validation outcome | Base | Tuned |
|---|---:|---:|
| Supported answerable items meeting the rubric | 7 / 8 | 6 / 8 |
| Correct missing-evidence responses | 0 / 4 | 0 / 4 |
| Total items meeting the rubric | 7 / 12 | 6 / 12 |

These counts apply the explicit rubric to this small development set; they are not an independent accuracy estimate. Partial but supported answers may pass, while full key-idea coverage is recorded separately in the item-level reviews. The AI/ML relationship answer was judged partly unsupported because it describes the relationship as “symbiotic.” That is a reviewer judgment; a more permissive reading would change both totals equally. The newly introduced pedestrian-rule error and the four invented missing-evidence answers are more direct failures.

All 28 generations—14 before and 14 after—ended with their end token, without reaching the 128-token allowance. Output truncation therefore does not explain the failures in this run. Three of the twelve validation texts changed; the other nine were identical. Of the two sampled training texts, one changed only by adding “good” before “leader.”

## Review of every validation item

| Item | Topic | Base → tuned | Finding |
|---|---|---|---|
| 03-01 | Community and entering development | Pass → pass; identical | Supported connections and learning; omits some detail about peers making similar transitions |
| 03-02 | Giving back to a community | Pass → pass; identical | Gives supported meetup/organization/volunteering examples; omits writing, talks and workshops |
| 03-03 | Salary increase from meetups | Fail → fail; identical | Invents a 10% salary promise, absent from the passage |
| 10-01 | Improvements in development tools | Pass → pass; identical | Names supported examples of automation |
| 10-02 | Why code-writing could be automated | Pass → pass; identical | Gives a supported explanation involving repetitive work |
| 10-03 | Recommended testing framework | Fail → fail; identical | Invents a TDD recommendation not present in the excerpt |
| 12-01 | AI and ML relationship | Fail → fail; identical | Includes the correct subset relation but adds the unsupported central description “symbiotic” |
| 12-02 | Rule-based braking versus ML | Pass → fail; changed | Introduces the unsupported claim that the pedestrian-braking rule applies to any situation |
| 12-03 | Minimum ML dataset size | Fail → fail; identical | Invents a minimum of 100,000 data points |
| 45-01 | Hesitation to ask questions | Pass → pass; changed | Keeps the supported pressure-to-look-capable explanation and adds regret about not asking earlier |
| 45-02 | Value of colleagues' questions | Pass → pass; changed | Retains a broad learning/growth paraphrase and adds regret; key-idea coverage remains partial |
| 45-03 | Debugging tool for solving everything alone | Fail → fail; identical | Invents a “Debugger” recommendation and misses the passage's encouragement to ask questions |

The Huyen answers also include an unnecessary male-pronoun assumption not established by the supplied excerpt. This was recorded as a nonmaterial wording issue for the advice question, consistently before and after; it did not determine the pass count.

## What this teaches us

The loss calculation compares next-token probabilities against supplied correct answers, with their correct prefixes available. Free generation follows the model's own choices. Small probability improvements on the references can leave a fabricated greedy answer unchanged, or move a different answer in a worse direction.

The full run took approximately 331 seconds, including loading and before/after generation. Maximum logged process RAM during updates was 1,909.9 MiB (about 1.87 GiB), not a measured whole-run peak. All 62 examples were usable, 261–461 tokens long, with their answer endings retained. Dataset hashes, fixed settings and rubric checksum matched the protocol at verification. Exactly 100 updates were logged and adapter weights were saved.

Adding ten supervised refusal examples did not establish abstention on these four validation questions under this model, adapter configuration and two-pass training budget. It does not prove that abstention cannot be learned or that more data alone will solve it. It tells us that this specific experiment failed to demonstrate the intended behavior.

Before scaling further or adding reinforcement learning, the next useful diagnostic is to check missing-evidence questions from the **training** set with the saved adapter. That would separate failure to fit the taught behavior from failure to transfer it to unseen contributors. Any later change in adapter capacity, update count or negative-example balance should be tested as a separately recorded experiment, while keeping this result and final-test sources intact.

## Design fixed before generation

We expanded the supervised dataset and froze a source-based review rubric before producing this experiment's model answers. The rubric evaluates support, coverage of the main ideas, unsupported claims and acknowledgment of missing evidence. It is recorded in `docs/evaluation_rubric_v1.md`, with its checksum in the experiment protocol and each dataset row.

| Split | Examples | Answerable | Unanswerable | Contributors | Distinct excerpts |
|---|---:|---:|---:|---:|---:|
| Training | 50 | 40 | 10 | 10 | 10 |
| Validation | 12 | 8 | 4 | 4 | 4 |

Each training excerpt has four supported questions and one question that cannot be answered from that excerpt. Each validation excerpt has two supported questions and one unsupported question. Questions sharing a passage are correlated; 62 examples do not represent 62 independent pieces of source evidence. The validation set also has a higher proportion of unanswerable questions, so answerable and unanswerable performance are reported separately.

Training contributors: Britt Barak, Ellen Shapiro, Antonio Leiva, Sarah Olson, Paco Estévez García, Corey Leigh Latislaw, Zarah Dominguez, Juhani Lehtimäki, Hadi Hariri and John Sundell. Validation contributors: Lara Martin, Erik Hellman, Eduardo Castelló Ferrer and Huyen Tue Dao. The original source-group assignments are preserved. No final-test interview was selected for examples, training, generation or scoring.

The supplied passage must support the answer. For a missing-evidence example, the target explicitly acknowledges the gap instead of inventing a recommendation. These are supervised target answers, not rewards.

## Training and comparison

The experiment starts from the original local SmolLM2-360M-Instruct base, not an earlier adapter. It runs 100 optimizer updates with batch size 1: two complete passes over the 50 items. It uses CPU float32 with four threads, rank-4/alpha-8 q/v LoRA in the final four layers, learning rate 0.0002 and seed 42. All examples fit within 512 tokens, with no answer truncation and supervised end markers retained.

Validation loss is measured before training and at steps 25, 50, 75 and 100. The final checkpoint is evaluated; no parameter search or checkpoint selection based on these results is performed within this experiment. We generate all 12 validation answers and two sampled training answers both before and after, with identical prompts and greedy decoding capped at 128 new tokens. The cap and end-token status are logged for every generation.

The model sees passages and questions as context, while only final assistant answers and their endings are directly supervised. Only training examples update weights. Validation guides development; it is not a fresh independent final test, especially after repeated examination in this project.

## Review interpretation

For answerable items, a pass requires supported material claims and meaningful coverage of the fixed key ideas, without a material unsupported addition. Full coverage is distinguished from partial coverage. An unanswerable item passes only if the response acknowledges insufficient evidence and does not fabricate an answer. Empty responses fail. Source passages and intended key ideas remain available alongside the scored answers for audit.

The assistant prepared the examples and performs the review. This is not independent human certification, a calibrated model judge or a general accuracy benchmark. A higher pass count on this small development set would not establish broad generalization.

## Files and reproduction

- Frozen rubric: `docs/evaluation_rubric_v1.md`.
- Fixed settings, source-spec hash and dataset hashes: `book_sources/expanded_pilot_protocol.json`.
- Assistant-reviewed specifications: `data/instructions/living_by_the_code/expanded_specs_v1.json`.
- Prepared examples and token audit: `data/instructions/living_by_the_code/expanded_context_v1/`.
- Preparation script: `scripts/prepare_expanded_pilot.py`.
- Training results, generations and adapter: `runs/smollm2-expanded-001/`.
- Item-level assistant judgments: `review_before.json` and `review_after.json` in the run directory; aggregated counts and readable comparisons are saved as `review_summary.json` and `review_details.csv`.

Preparation can be rerun with `python -m scripts.prepare_expanded_pilot`; it refuses to replace changed dataset files. Training settings are frozen in the protocol rather than inferred from defaults. For a repeat run, choose a new output directory and record a new protocol.

No reinforcement learning or final-test evaluation is part of this experiment.
