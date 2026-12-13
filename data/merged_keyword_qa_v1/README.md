# Merged keyword Q&A dataset v1

Prepared data only; no training was launched. All eight books are represented. This merges selected existing assistant-authored Q&A and adds 52 source-reviewed cards with 104 new questions. It does not cover every fact or page of every book.

## Contents

4088 unique question/answer rows: 2311 training, 365 development, 477 new test, and 935 protected legacy-development rows.

| Book | Train | Development | New test | Legacy development |
|---|---:|---:|---:|---:|
| Living by the Code | 568 | 70 | 177 | 0 |
| The Second Age of Computer Science: From ALGOL Genes to Neural Nets | 523 | 98 | 47 | 181 |
| Design and Analysis of Algorithms: A Contemporary Perspective | 273 | 42 | 41 | 88 |
| The Age of Algorithms | 258 | 29 | 36 | 76 |
| What Can Be Computed? | 113 | 26 | 56 | 195 |
| Algorithmic Mathematics | 203 | 45 | 58 | 117 |
| Essentials of Mathematical Thinking | 231 | 40 | 35 | 78 |
| Operating Systems: From 0 to 1 | 142 | 15 | 27 | 200 |

Use train.jsonl for training and validation.jsonl for development. test.jsonl is reserved for evaluation of the proposed fresh-base experiment. Never train on all_qa.jsonl, questions.csv, qa_pairs.jsonl, evidence.jsonl or any evaluation file: these audit files deliberately contain all splits.

The train_<book>.jsonl files are alternative per-book shards of train.jsonl, not additional examples. Do not concatenate them with train.jsonl. Chat messages retain the model-compatible system/user/assistant structure, with the answer as the intended supervised target. qa_pairs.jsonl also exposes plain question and answer fields for review.

## Expansion and review

Questions use What, Why, How, When, Where, Which and Who where appropriate. General technical questions include title-free versions only after a conservative contextual-reference filter. Personal claims keep the contributor and historical interview attribution. Counts are question forms, not independent facts.

New additions include algorithm-versus-program and function-versus-injective distinctions, a small injectivity counterexample, recommendation-versus-explanation, discrete and inverse-CDF sampling, exact versus floating-point arithmetic, topological orders, birthday assumptions, ELF header fields and byte order. They also deepen the ALGOL history and attributed leadership/public-speaking material. Existing book coverage supplies dynamic programming, searching, graphs, computability, professional development and other topics.

New cards were reviewed against the cited source prose. Inherited cards retain earlier assistant review; this work verifies their source hashes and evidence anchors but does not claim a fresh independent semantic review of every inherited answer. No independent human review has occurred. 192 automatically extracted original interview answers are quarantined for concise attributed rewriting rather than copied five times through their old prompt wrappers. The curated Living by the Code keyword questions remain represented.

Source corrections are explicit in evidence records: little-endian order is defined by byte significance, not numerical byte values; the source's 0x1234 example supports the corrected target. Benford screening is qualified to suitable data and is not treated as proof of fraud. Later unfinished OS chapters are not used.

## Split and balance safeguards

All forms of a source card stay together. Entire technical source pages and entire interviews stay together. Listed cross-book topic families, identical bare questions and substantive identical answers are linked before splitting. Any family touching original concept-held-out development is kept out of training. Original withheld paraphrases and unseen-interview development are retained separately in legacy_wording_and_interviews.jsonl and are never promoted into training.

Every book has at least three concept/source families in development and three in the new test. Grouping is conservative and deterministic; it is not proof that all possible semantic overlap has been detected. The original sealed final-test files were not opened. New test examples may have been seen during v10 training, so this test is held out for a new base-initialized experiment, not necessarily for the old adapters.

Book balance is specified by sampling_plan.json and each training row's sampling_weight: each book has total sampling mass 1/8. A normal Trainer ignores this field. A future trainer must implement the weighted sampler or sample from the eight shards with equal book probability. All curated training examples remain available; no minority book is padded with duplicate rows.

## Validation

Builder checks include frozen legacy dataset hashes, source PDF/page hashes, exact evidence anchors, question keywords, unique IDs, conflicting identical prompts, exact duplicate pairs, split-disjoint family IDs, per-book split coverage, and answer-token/EOS coverage with the original local SmolLM2 tokenizer at 1024 tokens. No truncated targets are accepted. Manifest records input/output/tokenizer hashes. Mechanical checks and reduced training loss cannot establish factual accuracy.

evidence.jsonl records source context and exact anchors; concept_groups.jsonl records family membership; excluded.jsonl records quarantined candidates; coverage.json records detailed counts. manifest.json freezes the dataset. Do not edit these files in place after training begins; create a new dataset version.

