# Knowledge v2 in Ollama

The completed 3,000-step adapter from `runs/knowledge-sft-v2-001` is merged
with the original SmolLM2-360M-Instruct base and exported in Q8_0 format.
The separate local model name is `tokipona-knowledge-v2`.

```powershell
ollama run tokipona-knowledge-v2
```

Or use the controlled console with fresh requests:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.ollama_console --model tokipona-knowledge-v2
```

Use a new chat when switching from the old model. This model uses the
knowledge-training system instruction, rather than requiring supplied excerpts.
It performs no retrieval. Known factual errors and repetitive outputs remain;
successful export and generation do not establish factual accuracy.

The export lives under `models/tokipona-knowledge-v2/`: merged weights,
`tokipona-knowledge-v2-Q8_0.gguf`, `Modelfile`, source checksums in `export.json`,
converter revision and GGUF checksum in `gguf_export.json`, and the local
generation smoke-check request/response in `ollama_smoke.json`.

Settings: CPU only, four threads, temperature zero, 4,096-token context,
256-token response limit, explicit ChatML template with LF line endings.
The base and book-v1 model tags remain unchanged.

To reproduce or register this export again:

```powershell
.\.venv\Scripts\python.exe -m scripts.export_knowledge_ollama --create
```

The exporter checks completion, saved-adapter reload verification, and base
weight hashes before exporting. Existing partial or changed merged exports
are preserved and rejected for inspection.
