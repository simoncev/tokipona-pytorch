# Book Chat and Evidence

Start Ollama and run one of these commands in the project directory. The launcher compiles TypeScript first. The Python command uses the compiled JavaScript.

```powershell
.\start-book-chat.ps1
.\.venv\Scripts\python.exe -m tokipona_torch.book_server --port 3000
```

[Book Chat](http://127.0.0.1:3000/chat) and [Evidence](http://127.0.0.1:3000/) share the same server. Stop it with Ctrl+C. Use `--scope evaluation` without a port override for the restricted server on port 8766.

## Components

- [The shared server](../applications/server.py) serves static files, PDF references, configuration and the question API. See the [application guide](0.1/source-map.md) for individual launchers and source folders.
- `book_engine.py` ranks passages, constructs prompts, checks responses and records requests.
- [The collection reader](../tokipona_torch/runtime/collection.py) reads prepared passages and publications from `collections/books-v1` by default.
- `semantic_index.py` provides local MiniLM search alongside BM25. The app can use BM25 alone if embeddings are unavailable.
- [Book CLI](../applications/book_cli/main.py) searches the full collection using BM25 and loads the merged PyTorch model by default. Pass `--backend ollama` to use the final Ollama model. The original interview-only reader remains available with `--source data/book_assistant_v1/sources/train.passages.jsonl`.

## BM25 indexes

Full collection search uses `indexes/bm25/collections/<manifest-digest>/full.json.gz`. Restricted evaluation uses `indexes/bm25/evaluation.json.gz` and stores approved incremental passages in `indexes/bm25/passages/`. Each index contains per-passage term counts, document frequencies and average passage length.

Startup still checks source hashes and training eligibility. Missing, damaged or outdated caches rebuild automatically. To force a complete BM25 rebuild, stop the server, remove `indexes/bm25/` and start both scopes again. MiniLM vectors and Ollama models are stored separately.

## Final collection

The collection contains 30 books. Book Chat, Evidence and the Ollama console use `tokipona-decoding-llms-v1:latest` by default when installed. Restart a running server after an update so it loads the new catalog and model settings. Refresh the browser after the restart.

With Ollama and `all-minilm:22m` available, run `.\.venv\Scripts\python.exe -m scripts.verify_final_indexes` to check the catalog, fill missing vector caches and verify cited matches in both modes. It writes counts, source checks and index fingerprints to `indexes/final-book-indexes.json`.

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --backend ollama --book decoding-llms --question "How does LoRA reduce the number of trainable parameters?"
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --book think-algorithms --question "What is a loop invariant?"
```

## Modes and data separation

Full search retrieves up to five passages and can include material reserved for evaluation. Evaluation searches only training-referenced passages and returns one. Keep the two sets of results separate when measuring performance.

Quotation asks the model to select source wording. A reviewer checks the selection and the engine can retry once. The UI labels unverified matches. Contextual sends the retrieved excerpts to the model for an explanation. The engine checks citation identifiers. Inspect the cited text to assess factual support.

## Request logs

Full searches go to `runs/full-book-logs/` and evaluation requests go to `runs/evidence-client/`. The records include questions, source text, prompts and responses. The server binds to loopback and sends model requests to local Ollama.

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
