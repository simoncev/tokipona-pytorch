# Phase 3 — Portable knowledge collections

Book Chat and Book CLI can now read a prepared directory without the original catalog, training examples, protocols or source extraction tools. The collection contains searchable text and publication files. It contains no model weights, adapter, Python code, prompts, labels, question sets or embedding cache. Generation still needs a configured local model.

## Use the local collection

Run from the project root in PowerShell. The first command verifies files without changing them. The second opens a terminal session for Book Chat. Visit [Book Chat](http://127.0.0.1:3000/chat) with Ollama running.

```powershell
.\.venv\Scripts\python.exe -m scripts.build_collection collections/books-v1 --verify
.\applications\end_user\book_chat\start.ps1 -Collection .\collections\books-v1
```

For the terminal reader, use a separate PowerShell window.

```powershell
.\applications\end_user\book_cli\start.ps1 --collection collections/books-v1 --backend ollama --book decoding-llms --question "What is LoRA?"
```

The reader loads only the selected collection. A missing or damaged collection stops startup. Since Phase 4 the default is `collections/books-v1`. Evidence and the historical interview reader keep their separate evaluation and training sources. Stop the old server before switching collections. Check the collection name in the Book Chat header and its manifest digest in `/api/config`.

## Build a new snapshot

The [builder](../../scripts/build_collection.py) accepts the existing catalog schema. It verifies the SHA-256 of each original, applies PDF page limits, and extracts passages from the packaged files in catalog order. It validates a staging directory before publishing and refuses to replace an existing destination. Choose a fresh output directory for each revision.

```powershell
.\.venv\Scripts\python.exe -m scripts.build_collection collections/books-next --name "Reading collection" --catalog catalog/chat_catalog.json --sources book_sources
```

Copy the entire resulting folder to move a collection. The local `collections/` folder is ignored by Git. A Git clone alone therefore does not transfer the books. Treat the collection as a copy of the books and keep it private unless sharing is authorized.

## Version 1 contract

The [shared reader](../../tokipona_torch/shared/collection.py) validates UTF-8 metadata, record structure, source checksums and passage ordering before the [runtime index](../../tokipona_torch/runtime/collection.py) builds searchable rows.

| Entry | Contents |
|---|---|
| `manifest.json` | Format `tokipona.collection`, integer version `1`, display name, ordered `books` array and `passages_sha256` |
| Each book | Unique lowercase `key`, title, type (`pdf` or `epub`), positive passage count, original and packaged SHA-256 values, and page count for PDFs |
| `passages.jsonl` | One object per line grouped in manifest order. Each has a unique `id`, `book_key`, text and either a one-based PDF `page` or EPUB `chapter` and `epub_href` |
| `sources/<key>.pdf` or `sources/<key>.epub` | The packaged publication. A page-limited PDF contains only the selected pages. Its original and packaged digests may differ. |

The manifest digest identifies the snapshot. Compare it with a trusted copy when transferring the directory. Internal checksums detect accidental changes but cannot authenticate a rewritten manifest. Runtime caches stay outside the collection. BM25 uses the manifest digest. MiniLM uses the search fingerprint and embedding model digest, allowing identical passages to reuse existing vectors.

## Verification record

The local `collections/books-v1` snapshot contains 27 PDFs, 3 EPUBs and 13,102 passages. The packed directory totals 367,944,123 bytes. The manifest SHA-256 is `30e1587c950f94a2653adb6111157c3aab04dc6f76b20914799915c825789460`.

- All 13,102 reconstructed rows, including text and citations, matched the existing full-book index. The semantic verification matched the saved 52,098-window report, including EPUB chapter 5 and PDF page 118.
- The PDF with key `ai-history` ends at page 391. MuPDF reported missing graphics resources during extraction. No text differences were found. PDF graphics were not visually inspected.
- An isolated standard-library run loaded the collection and searched it with the project data and original catalog absent. A live Book Chat request returned the cited PDF and Book CLI returned an EPUB citation.
- The full suite passed 74 tests, including [collection tests](../../tests/test_collection.py) for relocation, clipping, cache reuse, corruption, version rejection and preserving an existing snapshot.

[Phase 4](04-runtime.md) makes the prepared directory the default for both readers. Clean-PC installation and packaging remain separate milestones.
