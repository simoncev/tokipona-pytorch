# Phase 4 — Independent runtime

Book Chat and Book CLI open the published collection by default. They can run without the source catalog, original input directory, training datasets, protocols, training package, research applications or archived runs. The CLI uses the merged model for local CPU inference. Training and research still have their own input requirements.

## Start the readers

From the repository root, start Book Chat with local Ollama running and open [Book Chat](http://127.0.0.1:3000/chat). Run the CLI in another terminal.

```powershell
.\applications\end_user\book_chat\start.ps1
.\applications\end_user\book_cli\start.ps1 --book decoding-llms --question "How does LoRA reduce the number of trainable parameters?"
```

| Component | Required inputs |
|---|---|
| Both readers | [Collection v1](03-collection.md) at `collections/books-v1`, or a selected directory supplied via `-Collection` for Chat or `--collection` for CLI |
| Chat and CLI with `--backend ollama` | Local Ollama with the answer model. The configured default is `tokipona-decoding-llms-v1:latest`. |
| Chat semantic retrieval | NumPy and Ollama's `all-minilm:22m`. BM25 remains available without them. |
| Default CLI | CPU PyTorch and Transformers, merged weights and tokenizer under `models/tokipona-decoding-llms-v1` |
| Optional CLI `--adapter` | Explicit adapter directory, PEFT and the original base at `models/SmolLM2-360M-Instruct`. This compatibility path is opt-in. |

The isolated CPU check used only these files from the merged export: `model.safetensors`, `config.json`, `generation_config.json`, `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json`, `chat_template.jinja`, `merges.txt` and `vocab.json`. There is no need to copy the adjacent training directory. The model and collection are ignored by Git, so a source checkout alone is insufficient.

If the default collection is absent, supply another prepared directory or follow the [build instructions](03-collection.md) on a machine with the original books. The readers never silently rebuild a collection. The local `indexes/` and `runs/` directories hold generated caches and logs. No historical contents are required.

## Ownership

- [Runtime](../../tokipona_torch/runtime/) validates published files, ranks passages, answers questions and lists the active index's titles. Titles for the standalone console come from the default collection when available.
- [Collection preparation](../../scripts/collection_sources.py) owns PDF and EPUB extraction and the historical raw-source reader.
- [Evidence](../../applications/research/evidence/index.py) owns approved training references, their manifests, split checks and the restricted evaluation index. [Interview CLI](../../applications/research/interview_cli/main.py) owns historical interview inputs and the archived adapter. These research tools still require development data.
- The combined 0.1 compatibility launchers remain in the repository. For a reader-only installation use the end-user entry points above.

## Verification

The full suite passed 76 tests. [Isolation tests](../../tests/test_collection.py) exercise the default reader with a small collection, no training or research packages, and no third-party packages. A separate temporary installation with the actual collection and merged model answered a CPU CLI question from EPUB chapter 5. Chat listed 30 books, retrieved passages and served the cited PDF without project data or development modules. Ollama still ran on the host.

Both saved index reports matched, including 13,102 full passages and 1,494 evaluation passages. With MiniLM, Chat generated contextual responses for the loop invariant and LoRA questions. BM25 alone returned excerpts for the loop invariant question. The merged and adapter models matched on three direct prompts, including an incorrect expansion of LoRA. The comparison checks migration behavior, not factual accuracy.

This verifies isolation on the development PC. Distribution packaging and testing on a clean PC remain Phases 6 and 7.
