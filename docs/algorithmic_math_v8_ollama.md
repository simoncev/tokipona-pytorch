# Algorithmic Mathematics v8 in Ollama

Local model: `tokipona-algorithmic-math-v8`.

Verified deployment: ID `ea89f2c3a10e`, approximately 386 MB, Q8_0. The localhost chat test completed normally with 13 generated tokens. For “What does injective mean?” it answered “An injective function maps each input to a unique output.” This matches the recorded PyTorch response for that prompt but gives only the general function property; it omits the requirement that distinct inputs have distinct outputs. Loading and generation passed; the answer remains insufficient.

```powershell
ollama run tokipona-algorithmic-math-v8
```

In Ollama Desktop, select the same model name in a new chat.

Export verifies non-smoke completion at 1290 updates, run metadata, prior-adapter identity and changed-weight flags, saved-adapter reload/hash agreement, and the original base hash. The v8 adapter already contains continued earlier-stage weights; it is applied once to the unchanged SmolLM2-360M-Instruct base. Earlier Ollama tags and source adapters are preserved.

Artifacts are in `models/tokipona-algorithmic-math-v8/`: merged weights, Q8_0 GGUF, Modelfile, checksum metadata, converter revision and `ollama_smoke.json` once local verification succeeds. The model uses explicit ChatML, the training system instruction, temperature zero, CPU inference with four threads, a 4096-token context and a 256-token response limit.

Reproduce registration:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_algorithmic_math_ollama --create
```

Deployment verification establishes load and generation only. Training diagnostics still contain incorrect definitions and regression answers. Reduced loss does not establish factual accuracy, and quantized Ollama outputs may differ from PyTorch outputs. No retrieval is added.
