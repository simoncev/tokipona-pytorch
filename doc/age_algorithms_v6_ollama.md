# The Age of Algorithms v6 in Ollama

Local model name: `tokipona-age-algorithms-v6`.

Deployment verified: Ollama model ID `0498f9130976`, approximately 386 MB, Q8_0. A localhost chat request returned 15 tokens and a normal stop. Its baker question received “The baker must have a stable skill and a steady supply of ingredients.” This fails to state the reference explanation about reusing a learned recipe. The load/generation check passed; the response does not demonstrate correct source recall.

```powershell
ollama run tokipona-age-algorithms-v6
```

In Ollama Desktop, select that name in a new chat.

The export applies the saved v6 adapter once to the original SmolLM2-360M-Instruct base. It already includes the continued earlier-stage weights. Completion at 882 updates, non-smoke status, incremental-training checks, reload verification and source hashes are checked before export. Earlier Ollama tags and source adapters are preserved.

Artifacts are stored in `models/tokipona-age-algorithms-v6/`: merged weights, Q8_0 GGUF, Modelfile, export checksums, converter revision, and the local generation-check record `ollama_smoke.json` when verification succeeds. The model uses explicit ChatML formatting, the training system instruction, temperature zero, CPU inference with four threads, a 4096-token context and a 256-token response limit.

Export and register:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_age_algorithms_ollama --create
```

Successful local generation verifies deployment, not factual accuracy or exact equivalence to unquantized PyTorch outputs. Training diagnostics show unsupported answers, a failed dynamic-programming regression prompt, and worsened first-book development loss. No retrieval is added.
