# Computability v7 in Ollama

Local model name: `tokipona-computability-v7`.

Verified deployment: model ID `1b7303bc35b1`, approximately 386 MB, Q8_0. The localhost chat test completed normally with 16 generated tokens. For the decision-program output question, it answered “A decision program accepts a set of inputs and returns a set of outputs.” This matches the recorded PyTorch answer for this prompt but is substantively incorrect: the definition restricts defined outputs to yes or no. Deployment verification passed; factual correctness did not.

```powershell
ollama run tokipona-computability-v7
```

Select the same model name in a new Ollama Desktop chat.

The exporter checks the non-smoke completed v7 run at 1140 updates, exact prior-adapter identity and changed-weight flags, saved-adapter reload/hash agreement, and unchanged original base hash. It applies the v7 adapter once to that base; v7 already contains the continued earlier adapters. Existing model tags are preserved.

Artifacts: `models/tokipona-computability-v7/`, including merged weights, Q8_0 GGUF, Modelfile, export/checksum metadata and converter revision. The local generation verification is recorded in `ollama_smoke.json` when it succeeds. Inference uses explicit ChatML, the training system instruction, temperature zero, CPU with four threads, a 4096-token context and a 256-token response limit. No retrieval is added.

Reproduce export and registration:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_computability_ollama --create
```

A load/generation smoke check verifies deployment only. Training diagnostics still show incorrect answers to exact trained questions and regression prompts. Lower loss does not establish factual accuracy, and quantized Ollama output need not exactly match PyTorch output.
