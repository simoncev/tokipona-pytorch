# Expanded keyword questions: version 2

`data/keyword_qa_v2/` contains 400 candidate training Q/A rows and 21 development
rows. It retains all 128 version-1 candidates and adds 272 assistant-authored
questions from 66 additional training passages. In total, 99 passages and all
33 original training contributors are represented. This is a selected expansion,
not complete coverage of all 426 extracted training passages or the entire book.

| Keyword | Candidate training rows |
|---|---:|
| WHAT | 122 |
| WHY | 69 |
| WHERE | 18 |
| WHEN | 23 |
| HOW | 79 |
| WHICH | 64 |
| WHO | 25 |
| Total | 400 |

New subjects include DevRel preparation, calendar planning, functional programming,
inclusive remote meetings, asynchronous communication, technology adoption,
publishing, testing, interviewing, tutorial editing, open-source sponsorship,
code maintainability, product thinking, mentorship, and professional networks.

Each question has a concise target answer. The prompt contains the book title
and question, without a supplied excerpt. Full cited source passages, source
checksums, page spans, contributor identities, and exact supporting substrings
are retained outside the messages. Newly authored evidence anchors also have
offsets into the cited passage. Curly/straight quote differences are matched
without changing source text; stored evidence is an exact original substring.

## Files

- `questions.csv`: all 400 questions and answers, with categories, contributors,
  pages, evidence anchors, and construction method; UTF-8 with BOM for Excel.
- `train.jsonl`: candidate chat-message records, full provenance, and token counts.
- `development.jsonl`: seven prior and fourteen new differently worded questions
  about training facts. These are development recall probes, not independent facts.
- `manifest.json`: construction counts, source/output checksums, checks, and caveats.

## Validation and limits

Checks verify original training-only interview membership, unflagged additional
passages, source checksums, exact evidence anchors, unique normalized prompts
and IDs, absence of full target answers from questions, valid Unicode, and
tokenization without response truncation. End-of-response supervision is retained.
The longest formatted example is 114 tokens under the 1,024-token limit.

A wording-similarity scan of newly added questions within each contributor found
three pairs above 0.80 character similarity; inspection showed different requested
content (tutorial goals versus editing stages, admitting versus discussing failure
modes, and SDK management versus mocking). This scan is not semantic deduplication.

Question count does not equal independent-fact count: subquestions and alternate
access directions can share facts. Categories are intentionally uneven; facts are
not invented to meet quotas. No automatic five-wrapper multiplication is used.
Source evidence proves traceability, not entailment, factual accuracy, or exclusive
attribution. Candidates were prepared after reading the cited passages by the
assistant; no independent human review is claimed. Some retained v1 candidates
were reviewed in the previous preparation step.

These sources belong to the original training split. Previously used knowledge-v2
development questions may overlap, so they are not untouched evaluation for this
dataset. New development questions share training facts and were prepared in the
same authoring process. Original validation and final-test interviews are not used
to produce these training rows; final-test files were not opened.

Historical technology statements are attributed to the interview and should not
be presented as verified current technical recommendations. No training, retraining,
model export, or Ollama model change was performed. Candidates remain marked
`approved_for_training: false`, as in v1; the existing loader rejects unselected
candidate rows. Earlier datasets and model artifacts remain unchanged.

## Reproduction

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_keyword_expansion
```

New question specifications are recorded in `scripts/keyword_expansion_seeds.py`.
The generator refuses to replace differing existing output files.
