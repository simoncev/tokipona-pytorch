# Book Evidence: local Ollama browser client

Start from the project directory in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.evidence_web
```

Open http://127.0.0.1:8765. Keep that terminal running; Ctrl+C stops this client server. An alternative launcher is `scripts\start_evidence_client.ps1`. Use `--port 8766` if the default port is occupied. No new Python packages are required. Ollama must already be running.

The interface offers the installed Ollama models, an optional different review model, a book filter, the exact supporting passage and PDF page, expandable requests/responses, and a downloadable JSON record. Each question starts with fresh model context. Default answer model: `tokipona-merged-keyword-corrected-v1:latest`. This client does not train, export, pull, delete, or modify models.

## Default: exact source wording

The prior correction experiment showed that generated explanations and even model reviews can be wrong. Exact source wording is therefore the default:

1. Retrieve the best passage using a local BM25-style index, contributor names, and training-question hints. Target answers are not indexed or supplied as ground truth.
2. Build short quotation candidates deterministically from that passage.
3. Ask Ollama to select a quotation ID, or none. Python resolves that ID to the actual text; the model does not write the displayed quotation.
4. Ask the review model whether the selection answers the question. Retry selection once if it fails; otherwise show excerpts without asserting an answer.

There are at most four model calls per question. A separate reviewer can be selected, but using the same model twice is not independent verification. Quote matching establishes provenance, not factual truth or relevance. A selected passage can still be incomplete, irrelevant, or wrong in its source. OCR defects are preserved in exact quotations.

Checked explanation is experimental: the model may supply one short claim linked to a selected quotation. The client applies source matching, a conservative lexical-overlap check, a check for newly introduced numbers, and model review. These checks can reject valid paraphrases and can miss semantic errors. Do not interpret the badge as independent factual verification.

## Collection and test separation

The current index contains 669 evidence records referenced by approved training rows in `data/merged_keyword_qa_v1/train.jsonl`, across all eight books. These are selected passages, not the full books. Only eligible IDs enter the index; development/test-only evidence is discarded. Protected test Q&A files are not loaded. Duplicate passage text is suppressed in retrieval results.

Retrieval uses book titles and question hints to improve matching. An explicit book selection takes priority; otherwise an exact book title in the question restricts search. The first version uses one passage per answer to keep the 360M model's task small. Cross-book synthesis and long multi-part questions can therefore be incomplete.

All model stages receive explicit source attribution: book title, contributor when available, PDF pages, and source ID. Quotation IDs are linked to their source IDs in the initial selection/explanation prompt; revisions inherit that same context. Review and recheck use the same attribution labels with the full retrieved excerpt. Selecting a book therefore both filters retrieval and supplies the retrieved book's title in the prompts, even when the question does not name the book.

## Traceability and operation

Each result is saved under `runs/evidence-client/<request-id>.json`: question, model digests, source fingerprint, retrieved excerpt, quotation candidates, exact prompts, raw outputs, rejection reasons, and elapsed time. Prompts and passages remain within the local client/Ollama workflow. The server binds only to loopback and rejects cross-origin browser POSTs, non-JSON submissions, and concurrent questions. The UI renders content as text rather than HTML. Request logs contain the user's questions and source text.

Python components: `tokipona_torch/evidence_client.py`, `tokipona_torch/evidence_web.py`; static interface: `tokipona_torch/web/`. The API uses Ollama's `/api/chat` JSON-schema format: https://docs.ollama.com/capabilities/structured-outputs. Structured formatting does not ensure correct content; every response is validated by the client.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_evidence_client.py -v
node --check tokipona_torch\web\evidence.js
.\.venv\Scripts\python.exe scripts\smoke_evidence_client.py --label exact-source
```

The live smoke uses three already-discussed development diagnostics, not sealed test questions. Records are under `runs/evidence-client-smoke/`. Earlier trials intentionally remain available: large JSON claims, shorter focused claims, and quote-ID selection with generated text. They exposed fabricated quotations and false reviewer approvals, motivating the default that displays copied source wording. This is a small engineering smoke test, not an accuracy benchmark.

The browser's HTML/config endpoints were checked over HTTP. Visual inspection could not be completed because no browser automation connection was available and native Chrome observation failed on its minimized window.

### Final live HTTP smoke, 8 December 2026

All four frontend/config endpoints returned HTTP 200. Eleven automated tests passed and the JavaScript syntax check passed. The final browser API returned:

| Question | Observed behavior |
|---|---|
| The word algorithm derives from which person's name? | Selected the actual passage naming Al-Khwarizmi and explaining the origin; OCR splits the name as Al-Khw arizmi. |
| Britt Barak's leadership qualities | Selected the exact sentence about empathy, humility, vision, and execution. |
| Definition of greatest common divisor | Did not establish a supported answer; displayed the retrieved mathematics excerpt instead. |

These are three familiar diagnostics used during development, not held-out accuracy measurements. The final exact-wording path avoided asserting the prior Alan Turing answer, but the gcd case remains unresolved. Raw HTTP records: `runs/evidence-client-smoke/http-results.json`.

The application was launched with explicit user approval after automatic review flagged an unexpected Visual Studio telemetry connection. Telemetry opt-out environment variables are set in the launcher/server; these settings do not prove the absence of unrelated host-level telemetry. The application implementation itself sends its model requests only to a validated loopback Ollama origin.
