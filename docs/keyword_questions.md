# Keyword question dataset v1

`data/keyword_qa_v1/` contains 128 candidate closed-book question/answer rows
covering 33 interview contributors. Questions use WHAT, WHY, WHERE, WHEN,
HOW, WHICH, and WHO. Source passages stay in provenance, outside the model's
messages. Answers are concise rather than long attributed quotations.

| Keyword | Candidate rows |
|---|---:|
| WHAT | 39 |
| WHY | 16 |
| WHERE | 8 |
| WHEN | 8 |
| HOW | 22 |
| WHICH | 22 |
| WHO | 13 |

108 rows reuse or rephrase the focused knowledge-v2 seeds; 20 questions were
added against the same cited training passages. These are not 128 independent
facts. Multiple question types sometimes access the same fact. Counts are
uneven because the passages do not support every question type equally.

Files:

- `questions.csv`: readable questions, answers, keywords, page references,
  supporting substrings, and construction method; UTF-8 with BOM for Excel.
- `train.jsonl`: 128 candidate chat-message records with full provenance.
- `development.jsonl`: seven alternative wordings about training facts.
- `manifest.json`: counts, checksums, construction notes, and limitations.

Examples:

| Type | Question | Target answer |
|---|---|---|
| WHERE | Where does Hadi Hariri recommend giving your first public talks? | User groups and meetups; the first talk need not be at a conference. |
| WHICH | Which venues does Hadi Hariri suggest as alternatives to a conference for a first talk? | User groups and meetups. |
| WHO | Who recommends user groups and meetups as places to start public speaking in Living by the Code? | Hadi Hariri. |

Development questions share facts with training and are not an independent
accuracy benchmark. Existing knowledge-v2 development probes may now overlap
this new dataset; they must not be treated as untouched evaluation questions.
The original interview splits are preserved, and final-test files were not read.

Checks performed: original training-only group membership, source text checksums,
exact supporting substring presence, unique prompts across the new training and
development files, answer absence from prompts, and local-tokenizer response
mask/truncation/end-marker checks. The longest formatted example is 114 tokens.
These mechanical checks do not prove semantic correctness or unique attribution.
The assistant prepared and reviewed candidates; no independent human review is
claimed. Historical technical statements remain attributed to their interviews.

No training was started and existing datasets, adapters, and Ollama models were
not changed. `approved_for_training` is false because these are candidate data;
the existing dataset loader will reject them until selected for an experiment.

Reproduce from the project directory:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_keyword_questions
```

The generator refuses to replace differing files in the output directory.
