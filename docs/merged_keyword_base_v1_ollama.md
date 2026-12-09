# Merged keyword fresh-base model in Ollama

Verified deployment: **tokipona-merged-keyword-base-v1:latest**, model ID `55dcf0abded1`, approximately 386 MB, Q8_0.

```powershell
ollama run tokipona-merged-keyword-base-v1
```

Select the same model name in a new Ollama Desktop chat. This is the merged eight-book experiment trained with a fresh adapter from the original SmolLM2-360M-Instruct base. Earlier source adapters and Ollama tags are preserved.

Exporter: `scripts/export_merged_keyword_ollama.py`. It verifies non-smoke completion at 6933 steps, matching run metadata, original-base initialization and changed-weight flags, sampling verification (2311 unique training rows), completion audit, saved-adapter reload/hash agreement and the unchanged base weights. This adapter is applied once to the original base.

Reproduce registration:

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.export_merged_keyword_ollama --create
```

Artifacts are under `models/tokipona-merged-keyword-base-v1/`: merged weights, Q8_0 GGUF, Modelfile, export/checksum metadata and `ollama_smoke.json`. Adapter SHA256: `0ea9a2a7603d242ad9291d9989fb2f5aa437e03400b0fb7c242e6a212a4cd0f5`. Merged weights SHA256: `4600ec05993915997d7e089e14728cc7ea78390f35d080bab9ba636ec4bb4eb2`. GGUF SHA256: `d2e99ea9f36f0e53b7c999696261a03060ac6283f495ccc32c6e35e74638f8dc`. Converter revision: `ec3dac26499ca2d5958d4560b4d76386d361b169`.

## Local generation checks

| Prompt | Deployed response | Observation |
|---|---|---|
| What is algorithm? | An algorithm is a well-defined procedure for solving a problem or achieving a goal. | Clear basic definition; matches recorded PyTorch response. |
| Which mathematician's name is the source of the word algorithm? | Alan Turing. | Incorrect; the reference target is Muhammad ibn Musa al-Khwarizmi. Matches the recorded PyTorch failure. |

Both localhost requests completed normally, with 18 and 5 generated tokens. These previously used development prompts verify model loading and generation; they are not a new held-out accuracy benchmark. Full requests and original responses are preserved in ollama_smoke.json. Reduced loss does not establish factual accuracy, and training diagnostics contain additional errors.

The Modelfile uses LF ChatML formatting, the merged dataset's system instruction, temperature zero, CPU inference with four threads, a 4096-token inference context and a 256-token response limit. The smoke requests used a 128-token limit and seed 42. No retrieval is added. Training report: `runs/merged-keyword-base-v1-001/report.md`; completion review: `docs/merged_keyword_base_training_v1.md`.
