# Operating Systems v10 in Ollama

Verified deployment: `tokipona-operating-system-v10:latest`, ID `c6ed2e4a587b`, approximately 386 MB, Q8_0.

```powershell
ollama run tokipona-operating-system-v10
```

In Ollama Desktop, select the same model in a new chat.

Export verified full non-smoke completion at 1590 steps, run metadata, incremental tensor-identity and weight-change flags, saved-adapter reload/hash agreement, and original base hash. The saved v10 adapter contains continued earlier-stage weights and is applied once to the original SmolLM2-360M-Instruct base. Earlier source adapters and Ollama tags are preserved.

Reproduce export and registration:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_operating_system_ollama --create
```

Artifacts: `models/tokipona-operating-system-v10/`, including merged weights, Q8_0 GGUF, Modelfile, export metadata and `ollama_smoke.json`. Adapter SHA256: `7181723fec9d76c238850be32af04ae03fdbae14934cc789b1250382be2af875`. Merged weights SHA256: `ee992b2881570fc9521c612e68ab4e1d1a533f958c9ee0fc2242ce47eecdcb0b`. GGUF SHA256: `07a9f14ef7b3acec06fc150d64add1d19e21e2fdcbfe66e14cc19ec889690fd3`. Converter revision: `ec3dac26499ca2d5958d4560b4d76386d361b169`.

The localhost chat smoke test finished normally with 18 generated tokens. Asked "In Operating Systems: From 0 to 1: What mathematical functions do logic gates implement?", it answered "Logic gates implement Boolean functions, which are functions from Boolean inputs to Boolean outputs." This matches the recorded PyTorch answer for that prompt. The test verifies loading and generation only; it is not an accuracy benchmark or a general equivalence check.

The Modelfile uses explicit ChatML, the training system instruction, temperature zero, CPU inference with four threads, 4096 context tokens and a 256-token response limit. No retrieval is added. Training diagnostics still contain errors on other prompts; reduced loss does not establish factual accuracy. See `runs/operating-system-incremental-v10-001/report.md` for all losses and recorded generated answers.
