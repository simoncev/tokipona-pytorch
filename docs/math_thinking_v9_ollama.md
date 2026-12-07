# Essentials of Mathematical Thinking v9 in Ollama

Verified local deployment: `tokipona-math-thinking-v9:latest`, ID `b7482f3c990c`, approximately 386 MB, Q8_0.

```powershell
ollama run tokipona-math-thinking-v9
```

Select the same model in a new Ollama Desktop chat. Earlier model tags are preserved.

The exporter checks completed non-smoke training at 1440 steps, run metadata, incremental tensor identity and changed-weight flags, saved-adapter reload/hash agreement, and the original base hash. The v9 adapter contains continued earlier-stage weights and is applied once to the original SmolLM2-360M-Instruct base.

Reproduce export and registration:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_math_thinking_ollama --create
```

Artifacts: `models/tokipona-math-thinking-v9/`, including merged weights, Q8_0 GGUF, Modelfile, checksum metadata and `ollama_smoke.json`. Adapter SHA256: `698b214886ef170f71f8d1358fe57ad3c370e92eb4ff6eb46db1cbc548603014`. GGUF SHA256: `ace7875bc01592e985c2efe0bf9d4b7ebb5e5b4504d3f1de798d5a6f1e61d8c6`. Converter revision: `ec3dac26499ca2d5958d4560b4d76386d361b169`.

The localhost smoke request completed normally with 10 generated tokens. Asked what classical cake-division procedure the author suggests, it answered: "Two people divide a cake equally between them." This matches the recorded PyTorch answer but omits the actual cut-and-choose procedure. Loading and generation passed; the answer remains inadequate.

The model uses explicit ChatML, the training system instruction, temperature zero, CPU inference with four threads, a 4096-token context and a 256-token response limit. Deployment verification does not establish factual accuracy. No retrieval is added. Full losses and generated diagnostics are in `runs/math-thinking-incremental-v9-001/report.md`.
