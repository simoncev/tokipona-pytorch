# Tokipona 0.1 applications

See the [application manual](applications.md) for examples, answer modes, HTTP requests and troubleshooting.

Run one command in PowerShell from the repository root. The browser apps and Ollama console require local Ollama. Book CLI uses the local PyTorch model by default.

| Application | Launch command | What opens |
|---|---|---|
| Book Chat | `.\applications\book_chat\start.ps1` | [Chat](http://127.0.0.1:3000/chat) searches the full text of 30 books. |
| Evidence | `.\applications\evidence\start.ps1` | [Evaluation](http://127.0.0.1:8766/) searches passages cited in approved training examples. |
| Book CLI | `.\applications\book_cli\start.ps1` | Interactive book search and answers in the terminal. Add `--backend ollama` to switch engines. |
| Ollama Console | `.\applications\ollama_console\start.ps1` | Direct model prompts without book retrieval. Use `/compare` to compare answers. |

For a browser app, follow the printed URL and keep the terminal open. Press Ctrl+C to stop the server. The terminal apps accept `/exit`.

## Where to read the code

| Feature | Source | What to look for |
|---|---|---|
| Book Chat | [HTML](../../applications/book_chat/chat.html), [CSS](../../applications/book_chat/chat.css), [TypeScript](../../applications/book_chat/chat.ts) | Page structure, presentation, event handlers and API calls. The root `start-book-chat.ps1` recompiles TypeScript into `chat.js`. |
| Evidence | [HTML](../../applications/evidence/evidence.html), [CSS](../../applications/evidence/evidence.css), [JavaScript](../../applications/evidence/evidence.js) | Question submission, retrieval settings and source display. |
| Book CLI | [Python](../../applications/book_cli/main.py) | Argument parsing, passage selection and the PyTorch or Ollama answer loop. |
| Ollama Console | [Python](../../applications/ollama_console/main.py) | Model selection, conversation history, comparisons and logging. |
| Shared HTTP server | [Python](../../applications/server.py) | Both pages use the same endpoints. The server scope determines which passages are searchable. |
| Shared retrieval | [Book index](../../tokipona_torch/book_index.py), [ranking and answers](../../tokipona_torch/book_engine.py), [vectors](../../tokipona_torch/semantic_index.py) | Source loading, BM25 scores, MiniLM similarity and citations. |

To inspect full-book evidence, open [Evidence on the full server](http://127.0.0.1:3000/) while Book Chat is running. To chat with restricted passages, open [Chat on the evaluation server](http://127.0.0.1:8766/chat) while Evidence is running.

## What to back up

Paths below are relative to the repository root. [Storage settings](../../tokipona_torch/paths.py) define the main locations.

| Folder | Contents and retention |
|---|---|
| `models/` | Back up the base model and final export. The final adapter and verification records are in `tokipona-decoding-llms-v1/training/`. |
| `archive/training/` | Keep completed historical results, including adapters where available. The legacy interview reader uses `book-assistant-full-001/adapter/`. |
| `book_sources/` | Original PDF and EPUB editions only. |
| `catalog/` | The 30-book search catalog and the original Living by the Code section metadata. |
| `protocols/` | Training policies, comparison protocols and review decisions. Preserve exact file contents for hash checks. |
| `data/` | Prepared datasets, manifests and training references used for restricted search and training. |
| `indexes/` | Reusable BM25 indexes, extracted passages, MiniLM vectors and the verification report. Rebuild with `.\.venv\Scripts\python.exe -m scripts.verify_final_indexes` with Ollama and MiniLM available. |
| `runs/` | Working directories, checkpoints, diagnostics and request logs. Logs can contain questions, source text and answers. Preserve any experiments, local Ollama store or logs you still need before cleanup. |

The new model, archive and index files are ignored by Git. Back them up separately. Older files already tracked in Git remain tracked until explicitly removed from version control.

Run `.\.venv\Scripts\python.exe -m scripts.archive_training` to snapshot completed non-smoke runs. It checks file hashes and stops on a conflicting copy. It skips optimizer checkpoints and process state. Older training and analysis scripts may still expect their original working directories under `runs/`.
