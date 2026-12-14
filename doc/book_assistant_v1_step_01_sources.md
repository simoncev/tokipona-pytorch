# Book assistant v1 — step 01: source preparation

Date: 28 November 2026.

## Outcome

The interview-source collection is prepared for the first book-based assistant. It preserves the original contributor-level splits and contains 514 eligible source passages with page and character references. Five short fragments are held separately for review. No model training, answer generation or performance evaluation occurred in this step.

| Source split | Interviews | Eligible passages | Set aside |
|---|---:|---:|---:|
| Training | 33 | 426 | 5 |
| Validation | 4 | 42 | 0 |
| Reserved final test | 4 | 46 | 0 |

These are **source passages**, not newly approved prompt/answer examples. The existing experimental datasets and adapters remain separate.

## What version 1 will do

The intended first model is a local software-engineering practice, career, community and leadership assistant that answers using supplied evidence from *Living by the Code*. It will use SmolLM2-360M-Instruct with a CPU-trained LoRA adapter. The scope fits the book's interview content; it does not claim to become a general commercial-scale coding model.

For this version, preparation selects the 41 interview bodies. The ten Further Reading essays are held separately because their attribution needs review. Profile pages, front matter and part dividers are excluded. Every interview has a detectable body heading. There are 332 text-bearing pages in the selected bodies after excluding the part divider that falls within an interview's original section range.

The original extraction has 450 text-bearing records out of 520 PDF pages. Within the selected interview-body ranges, 23 page records returned no text. They are recorded for visual review and are not assumed blank or OCR-complete. The remaining no-text pages belong outside the selected body ranges. A prepared source collection is not proof that every visual element in the PDF has been captured.

## How the passages were prepared

1. Verify the raw extraction checksum against its existing manifest.
2. Preserve each interview's contributor, source-group ID and train/validation/test assignment.
3. Select the interview body and normalize layout whitespace while retaining page provenance.
4. Divide the body into non-overlapping windows of at most 256 SmolLM2 source tokens, preferring sentence boundaries. This is a source budget; final training examples will also need room for instructions, questions, answers and chat markers.
5. Set aside fragments shorter than 24 words and flag suspicious extraction characters.
6. Check exact duplicates and highly similar five-word-shingle passages across splits. No conflicts were found by these checks. They do not rule out all semantic overlap.
7. Save file hashes, tokenizer fingerprint and source membership so the collection can be reproduced without silently changing it.

Paragraph and sentence boundaries in the extraction are imperfect. A passage can start or end within an interview turn. The next stage must recover and review question/answer boundaries; a token window alone is not an instruction example.

Character references are zero-based, end-exclusive offsets in normalized interview-body page text. The pipeline records each normalized page's hash, allowing passage text to be reconstructed and checked against its exact input. These are not PDF visual coordinates.

## Checks completed

The actual 519 candidate records, including the five quarantined fragments, were checked for unique IDs, exact reconstruction from cited page spans, non-overlapping character ranges, token-budget compliance and preservation of all 41 disjoint source groups. All stored records are marked `instruction_ready: false`.

Source and output hashes are checked when the script is rerun. Existing output that differs is rejected; a changed source policy should use a new version. No passages move between splits to make a count look better.

The validation interviews have already informed earlier development experiments and should be treated as development data. Final-test sources were processed mechanically into passages; no model answers or final-test scores were produced. Final-test prompt/answer examples still need to be prepared and frozen before the later training/evaluation cycle.

## Where to inspect

Policy: `book_sources/book_assistant_v1.json`.

Output folder: `data/book_assistant_v1/sources/`.

- `train.passages.jsonl`, `validation.passages.jsonl`, `test.passages.jsonl`: eligible source text with contributor, split and provenance.
- `quarantine.jsonl`: five short fragments, retained for review.
- `quality_review.json`: no-text pages, excluded sections and duplicate findings.
- `source_manifest.json`: source checksums, tokenizer fingerprint, split membership, counts and limitations.

Rebuild or verify with:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_book_sources_v1
```

The source files are under ignored `data/`; preparation code and policy can be versioned in Git without committing the book text.

## Next step

Extract candidate **interview question → answer** pairs from the existing dialogue, preserving the speaker and page references. This uses the book's natural structure and reduces the need to invent examples one by one. We will review turn boundaries and evidence support in batches, then render the accepted examples as model-appropriate chat messages and inspect their final token lengths.

Any scenario questions, paraphrased answers or missing-evidence examples will be labeled as derived additions rather than presented as original interview text. Contributor advice and historical predictions must retain their source context rather than becoming unqualified present-day facts.

This first preparation step does not perform continued pretraining, supervised tuning or reinforcement learning.
