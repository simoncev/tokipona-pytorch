# Keyword v3 in Ollama

The 400-question, 1,600-update keyword experiment is exported as a separate
local model named `tokipona-keyword-v3`. It uses the saved adapter from
`runs/keyword-sft-v3-001/adapter`, merged with the unchanged original
SmolLM2-360M-Instruct base and converted to Q8_0 GGUF.

```powershell
ollama run tokipona-keyword-v3
```

In Ollama Desktop, select `tokipona-keyword-v3` in a new chat.
For the controlled console:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.ollama_console --model tokipona-keyword-v3
```

Example prompt:

```text
According to Hadi Hariri in Living by the Code, where should a developer start gaining public-speaking experience?
```

No excerpts or retrieval are inserted. The saved training system instruction
is included in the model. Configuration uses ChatML with LF line endings,
temperature zero, a 4,096-token context, a 256-token answer limit, CPU only,
and four threads. The older base, book-v1, and knowledge-v2 tags are retained.

Export files are in `models/tokipona-keyword-v3/`: merged Hugging Face weights,
`tokipona-keyword-v3-Q8_0.gguf`, `Modelfile`, `export.json`, and
`gguf_export.json`. Manifests preserve the adapter, base, merged-weight,
and GGUF hashes plus the llama.cpp converter revision. `ollama_smoke.json`
records a generation request and response after successful registration.

The exporter verifies full completion, step count, saved-adapter reload
verification, adapter hash, and original base hash before merging.

```powershell
.\.venv\Scripts\python.exe -u -m scripts.export_keyword_ollama --create
```

This remains an experimental model. Known-fact validation loss improved
from 3.457 to 2.332; unseen-interview loss worsened from 2.639 to 2.737.
Successful loading and generation do not establish factual accuracy.
