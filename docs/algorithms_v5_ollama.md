# Algorithms v5 in Ollama

Deployed local model: **tokipona-algorithms-v5:latest** (ID `a4fb9f0894cf`, approximately 386 MB, Q8_0).

```powershell
ollama run tokipona-algorithms-v5
```

In Ollama Desktop, select `tokipona-algorithms-v5` in a new chat.

This export applies the completed v5 adapter once to the original SmolLM2-360M-Instruct base. The adapter already contains the continued v4 and v3 weights. The original base, adapters, and existing Ollama tags were preserved. No training was performed during deployment.

The export checked non-smoke completion at 732 updates, saved-adapter reload verification, incremental-start and changed-weight flags, and source model hashes. The merged model was converted locally through the existing llama.cpp checkout and registered using explicit ChatML formatting, the training system instruction, temperature zero, CPU inference with four threads, a 4096-token context, and a 256-token response limit.

Artifacts: `models/tokipona-algorithms-v5/`, including the merged weights, GGUF, Modelfile, export checksums, converter revision and `ollama_smoke.json`. The GGUF SHA256 is `2828bcc783683f9dbac900730934b590fca85eb24cc541ecdfe218065846dbac`.

The localhost Ollama chat smoke test returned a nonempty answer, 10 generated tokens, and a normal stop. Its prompt was: “In Design and Analysis of Algorithms: A Contemporary Perspective: Why does dynamic programming avoid repeated work?” The answer was: “It reduces the number of subproblems solved.” This establishes local load and generation only; it is incomplete as an explanation and does not establish accuracy or exact equivalence to unquantized PyTorch generation. Training diagnostics already contain incorrect answers. No retrieval was added.

To reproduce export and registration:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_algorithms_ollama --create
```
