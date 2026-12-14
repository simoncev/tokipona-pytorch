# Merged keyword Q&A v1

Prepared on 7 December 2026 for the proposed fresh-base experiment. **No training, model changes or export were performed.** Dataset: `data/merged_keyword_qa_v1/`. Human-readable guide: `README.md` in that folder. Builder: `scripts/prepare_merged_keyword_qa.py`; new source-reviewed additions: `scripts/merged_qa_expansion.py`; saved-artifact auditor: `scripts/audit_merged_keyword_qa.py`.

The corpus includes selected existing Q&A from all eight books, plus 104 newly authored keyword questions on 52 cards. It covers 1098 source-card identifiers grouped into 175 broader concept/source families; these counts are not counts of independent facts. Title-scoped and title-free access forms deliberately share targets and always stay in the same split. Literal duplicate checks found no repeated full prompt/answer pair in the final corpus; replay copies were not imported.

| Scope | Q&A rows | Concept/source families |
|---|---:|---:|
| Train | 2311 | 107 |
| Development | 365 | 25 |
| New test | 477 | 27 |
| Protected legacy development | 935 | 16 |
| Total | 4088 | 175 |

| Book | Train | Development | New test | Legacy development |
|---|---:|---:|---:|---:|
| Living by the Code | 568 | 70 | 177 | 0 |
| The Second Age of Computer Science | 523 | 98 | 47 | 181 |
| Design and Analysis of Algorithms | 273 | 42 | 41 | 88 |
| The Age of Algorithms | 258 | 29 | 36 | 76 |
| What Can Be Computed? | 113 | 26 | 56 | 195 |
| Algorithmic Mathematics | 203 | 45 | 58 | 117 |
| Essentials of Mathematical Thinking | 231 | 40 | 35 | 78 |
| Operating Systems: From 0 to 1 | 142 | 15 | 27 | 200 |

Training uses all seven question keywords: What 644, How 400, Who 79, Why 385, Which 618, Where 79, When 106. Training has 1297 book-scoped prompts, 733 title-free technical prompts and 281 title-free prompts retaining the interview contributor. Across all splits there are 2300 book-scoped, 1385 title-free technical and 403 named-attribution prompts. Title-free candidates with obvious missing referents were suppressed; their source-scoped form is retained.

New material adds distinctions, mechanisms and small worked examples, including algorithm versus program, ordinary functions versus injectivity, a two-input injectivity counterexample, sampling policies, prediction versus explanation, rational versus floating-point arithmetic, topological orders, birthday assumptions, ELF fields and little-endian byte order. It also expands ALGOL history and attributed leadership/public-speaking questions. New cards are distributed across training and evaluation according to their families; being an expansion does not automatically make a card training data.

The earlier automatically extracted 192 original interview Q&A seeds are inventoried in `excluded.jsonl` for future concise attributed rewriting. Their five old contextual wrappers are not copied into training. Original withheld wording and interview-disjoint development are stored separately in `legacy_wording_and_interviews.jsonl`. The original sealed final-test files were not opened.

## How to use

Use **train.jsonl only** for training, and validation.jsonl for development. Preserve test.jsonl for the proposed fresh-base evaluation. The train_<book>.jsonl shards contain the same training examples and must not be concatenated with train.jsonl. All-split audit files (all_qa.jsonl, qa_pairs.jsonl and questions.csv) contain evaluation data and must not be used wholesale for training.

`sampling_weight` assigns total mass 1/8 per book. A future trainer must implement this weighted sampler, or choose the eight book shards with equal probability. Standard shuffled training does not use these weights automatically. No book was padded with copied rows to equalize its row count.

The intended training format is system/user/assistant chat, with supervision on answer tokens. Plain question and answer fields are also available in qa_pairs.jsonl for inspection. All rows were checked with the original SmolLM2 tokenizer at 1024 tokens, with supervised EOS and no truncation; the longest row is 150 tokens.

## Evidence and validation

`evidence.jsonl` contains cited source context, exact anchors and checksums. `concept_groups.jsonl` records grouping membership and topic tags. Whole technical pages, whole interviews, known cross-book topic families, identical bare questions and substantial identical answers are linked before deterministic splitting. Any family touching an original concept-held-out development card is kept out of training. Each book has at least three families in development and three in the new test.

The separate audit passed 76 input/output checksum checks, split-disjoint family IDs, bare questions, pages and interviews, equal per-book sampling mass, absence of original withheld prompts from training, and a cross-split lexical near-overlap scan at Jaccard 0.85 (minimum five informative tokens). Audit: `runs/dataset-audits/merged-keyword-qa-v1.json`. Dataset manifest SHA256: `dd668cb71a66c66555dc6506b161ae416af7be0adf980eade340a9457c2a13a6`.

New expansion answers were reviewed against source prose; legacy answers retain inherited assistant review and underwent mechanical traceability checks. There is no independent human verification of the whole corpus. A zero lexical-overlap flag count does not prove semantic independence. Selected source claims are explicitly corrected or qualified in evidence records, including byte significance in little-endian order and the limits of Benford-law fraud screening. Unfinished OS sections remain excluded.

This is selected book knowledge, not full-text training or exhaustive coverage. The new test can contain concepts previously trained in v10, so it evaluates a new base-initialized run and is not uniformly unseen by earlier adapters. No guarantee of factual accuracy follows from dataset size, tokenization, source anchors or future loss reductions.
