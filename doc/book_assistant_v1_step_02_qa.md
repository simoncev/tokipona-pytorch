# Book assistant v1 — step 02: natural question/answer candidates

Date: 28 November 2026.

## Outcome

The book's interview dialogue has been exported as **477 candidate question/answer pairs**, with original wording, contributor identity, source split and page/character references. No answers were invented or paraphrased, and no model training or generation occurred.

| Split | Candidates | Structurally eligible | Flagged for review |
|---|---:|---:|---:|
| Training | 382 | 140 | 242 |
| Validation | 47 | 24 | 23 |
| Reserved final test | 48 | 16 | 32 |
| Total | 477 | 180 | 297 |

“Structurally eligible” means the pair passed the parser's basic checks. It does **not** mean that its speaker boundaries or meaning have been fully reviewed, or that it is ready for training. All exported pairs have `approved_for_training: false`.

This is a candidate collection rather than a claim that every real interview turn was recovered. Plain-text extraction loses the bold styling that distinguishes interviewer prompts from respondent prose. Some prompts are statements without question marks, while some answers contain rhetorical questions. Both can confuse automatic boundary detection.

## How extraction works

The source is the same interview-body text locked in step 01. The parser uses line positions, question endings, interrogative wording and recognizable interviewer prefaces. It handles multiline and compound questions, questions beginning inside a line, quoted rhetorical questions and answers that continue onto another page.

The question and answer strings are normalized only for layout whitespace. Their source spans refer to the **prepared page text**, with zero-based character offsets and an exclusive end offset. This differs from step 01's normalized-body-page offset basis; each file explicitly states its basis and records the corresponding page checksum.

The parser flags uncertain prefixes, embedded question marks, unresolved question boundaries, possible decorative pull quotes, short answers, potentially incomplete endings and interview tails. Answers longer than 512 tokenizer tokens are flagged for target-length design rather than silently truncated. Original answer lengths range from 11 to 1,409 SmolLM2 tokens; 26 candidates have answers longer than 512 tokens.

Long original answers are not automatically usable in a 512-token instruction example, especially when a source passage is also included. The later formatting stage must budget the passage, question, chat markers and target together.

The original 33/4/4 interview assignments are unchanged. The ten Further Reading essays remain outside version 1. Final-test candidates were extracted mechanically; no final-test model answers or scores were produced.

## Boundary review completed

The assistant read 17 selected full candidates from 14 contributors, covering ten training contributors and all four validation contributors. This was a targeted review that included known ambiguous cases, not a random estimate of dataset accuracy.

| Reviewed subset | Boundary accepted | Held for repair |
|---|---:|---:|
| Training | 11 | 1 |
| Validation | 3 | 2 |
| Total | 14 | 3 |

Examples of accepted alignments include Britt Barak's leadership and Developer Relations answers, Ellen Shapiro's cross-platform discussion, Zarah Dominguez's complexity advice, Hadi Hariri's first-talk advice, and the AI/ML clarification from Eduardo Castelló Ferrer.

The three held cases demonstrate why unreviewed candidates should not be sent directly to training:

- **Ellen Shapiro's company-origin question:** the extracted answer also contains a follow-up question about building client applications, its answer and a decorative quote. It needs splitting.
- **Lara Martin's biology-to-QA question:** the answer also includes a declarative interviewer prompt about moving into development. That prompt has no question mark, so the automatic parser merges the turns. A decorative quote also needs handling.
- **Huyen Tue Dao's early-career advice:** the answer ends with a pull quote about a different topic, “rockstar” job advertisements. That quote should be removed from this pair before use.

A question mark inside an answer is not always an error. Ellen's accepted cross-platform answer contains a genuine rhetorical question by the respondent. That flag was resolved by reading the full answer. Similarly, an expanded preface or compound question can be valid once its alignment has been checked.

The accepted subset is approved for **dialogue-boundary alignment only**. It is not approval of every historical claim as a present-day fact. Original answers can use first-person autobiographical language; the eventual assistant should attribute those statements to the contributor rather than adopt the contributor's identity.

## Verification

- All 477 candidate IDs are unique.
- Every question and answer reconstructs exactly from its recorded source spans after whitespace normalization.
- All 41 contributor groups retain their original split membership.
- No exact complete Q/A pair was found duplicated across splits. This does not rule out semantic overlap or repeated generic question wording.
- Four regression checks passed: compound-question separation, prefaced lowercase questions, quoted rhetorical questions, and cross-page answer reconstruction.
- Rebuilding the candidate export and applying the recorded review preserve existing file hashes. Changes require a new version rather than silently overwriting frozen data.

## Files to inspect

Folder: `data/book_assistant_v1/qa_pairs_v1/`.

- `train.candidates.jsonl`, `validation.candidates.jsonl`, `test.candidates.jsonl`: full original Q/A candidates, token counts and quality flags.
- `qa_manifest.json`: source and parser hashes, split counts, per-interview coverage and limitations.
- `boundary_reviewed/train.pairs.jsonl` and `validation.pairs.jsonl`: the 14 boundary-accepted pairs.
- `boundary_reviewed/held.jsonl`: the three held examples and their review reasons.
- `boundary_reviewed/reviewed_pair_examples.csv`: readable question/answer examples with the 17 review decisions.

The parser policy is `book_sources/book_assistant_v1_qa.json`. Explicit review decisions are versioned in `book_sources/book_assistant_v1_qa_boundary_review.json`; applying them does not grant model-training approval.

Reproduce with:

```powershell
.\.venv\Scripts\python.exe -m scripts.extract_book_qa_v1
.\.venv\Scripts\python.exe -m scripts.apply_book_qa_review_v1
```

## Next step

Prepare the reviewed instruction dataset: continue boundary review in batches, repair merged turns and pull quotes, and select source-supported answers that fit the model's complete token budget. Then create attributed, context-grounded chat messages and balanced missing-evidence examples, preserving the interview-level splits.

We will inspect tokenization and response-only labels on those actual training examples before starting the book-based training run. Source passages, raw dialogue candidates and approved training examples are distinct stages; this step creates the middle one.
