# Incremental v4 in Ollama

Model: `tokipona-second-age-v4`.

```powershell
ollama run tokipona-second-age-v4
```

In Ollama Desktop, select that model in a new chat. For the controlled console:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.ollama_console --model tokipona-second-age-v4
```

This model continues the v3 adapter with the second book. The saved v4 adapter
already includes the updated v3 weights; export applies it once to the original
SmolLM2-360M-Instruct base, without also applying the old v3 adapter.

The completed run is `runs/second-age-incremental-v4-001`, with 1,100 updates.
Full completion, incremental-start verification, actual weight changes, adapter
reload matching, and source weight checksums are checked before export.

Export artifacts are in `models/tokipona-second-age-v4/`, including merged
weights, Q8_0 GGUF, the Modelfile, checksum manifests, converter revision,
and the local Ollama generation smoke check in `ollama_smoke.json`.
Configuration uses the saved v4 system instruction, explicit ChatML formatting,
temperature zero, CPU only, four threads, a 4,096-token context, and a 256-token
response limit. No retrieval is added. Existing model tags remain available.

Reproduce registration:

```powershell
.\.venv\Scripts\python.exe -u -m scripts.export_second_age_ollama --create
```

Example question:

```text
In The Second Age of Computer Science, how does information hiding preserve an implementer's flexibility?
```

This is experimental. Lower new-book loss and successful export do not establish
factual accuracy. First-book retention loss increased slightly after training.
