# Full interview training, local chat, and Ollama

The dataset covers all **426 eligible training passages from all 33 training interviews**: 742 training examples and 94 validation examples. The four final-test interviews stay reserved.

| Task | Training | Validation | Qualification |
|---|---:|---:|---|
| Attributed verbatim source quotation | 426 | 42 | Source checksums and complete target checks |
| Missing checksum/commit identifier | 107 | 11 | Requested hexadecimal identifier absent from excerpt |
| Natural interview Q/A quotation | 192 | 33 | Automatic extraction screening; ambiguous flags rejected |
| Reviewed answerable starter task | 13 | 6 | Existing assistant-reviewed targets and repairs |
| Reviewed missing-evidence starter task | 4 | 2 | Existing assistant-reviewed controls |
| **Total** | **742** | **94** | |

“All” means all eligible passages in the current interview-body corpus. No-text PDF pages, five quarantined fragments, front matter, and ten Further Reading essays with unresolved attribution remain excluded. Of the raw Q/A pairs, 190 training and 14 validation pairs are excluded as Q/A; their eligible source text remains covered by the quotation task. Original unapproved candidates are preserved.

Quotation tasks reproduce the supplied passage with an interview citation. They do not claim that every line is the contributor's own speech or invent a summary. Automatic source checking is explicitly distinguished from semantic review. The synthetic missing-detail controls are narrow and do not establish general abstention ability. The longest complete chat is 1,141 tokens, within the 1,536-token limit; all retain their complete response and EOS.

Several tasks reuse or overlap the same source text. The 742 rows are not 742 independent questions or facts. Validation rows also share source passages within their held-out contributor groups.

## Training and recovery

Run: `runs/book-assistant-full-001/`. Dataset: `data/book_assistant_v1/full_v1/`.

Training starts from the original SmolLM2 checkpoint and makes one complete epoch over all 742 examples. Settings: CPU float32, four threads, batch size one, response-only loss, LoRA q_proj/v_proj on the last eight layers, rank 8, alpha 16, AdamW, learning rate 0.0003. There is no reward function or reinforcement learning.

Checkpoints are saved every 100 updates, keeping the latest two with optimizer and RNG state. After confirming the old process has stopped, resume with:

```powershell
.\.venv\Scripts\python.exe -m scripts.train_full_book --resume --finish
```

Settings, dependency versions, model/data hashes, and initial/final metrics are recorded in `run.json`; update logs are in `progress.jsonl`. Fixed starter validation prompts are generated before and after training in `before_after.json`. The final adapter is saved in `adapter/`. `completed.json` is written only after training, adapter saving, and after-training generations finish.

The `--finish` option then performs reload verification, export, Ollama inference checks, and report generation automatically. The process temporarily requests that Windows stay awake; it does not change the user's power plan or keep the screen on. A per-step heartbeat and a file lease help distinguish a stalled connection from an active trainer. Final validation uses the epoch evaluation already performed by Trainer, avoiding a duplicate pass.

This run's validation loss averages per-example response losses. The earlier pilot weighted target tokens. Do not compare their absolute values directly. Many new tasks quote visible source text, so low loss does not establish closed-book recall or broad reasoning.

## Local chat

From the project directory, after training finishes:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli
```

For a single question:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --question "What makes a good leader according to Britt Barak?"
```

Enter `/exit` to finish. Each question retrieves its own source independently; conversational history is not retained. Retrieval uses training sources only and favors focused Q/A evidence. Contributor names and PDF page references are printed. No matching passage means the model is not called.

The command automatically supplies excerpts. Training does not replace the source index. Check generated answers against the printed citations.

## Ollama

After export, use the same retrieval flow with Ollama:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --backend ollama
```

Or open the model directly:

```powershell
ollama run tokipona-book-v1
```

Direct `ollama run` does not attach the book index: paste an excerpt for grounded answers or use the Python command above.

The export merges the trained adapter into the base checkpoint at `models/tokipona-book-v1/`, converts it to Q8_0 GGUF, and registers `tokipona-book-v1` in local Ollama. Merged Safetensors and quantized GGUF are separate artifacts. Different inference kernels and quantization can change generated wording.

This Windows Ollama installation requested a missing MLX library on direct Safetensors import. Compatibility tests confirmed that GGUF import and CPU inference work. The official llama.cpp converter is checked out under ignored `tools/llama.cpp/`, and its exact commit is saved in `gguf_export.json`.

To prepare the converter on a fresh checkout:

```powershell
git clone --depth 1 --filter=blob:none --sparse https://github.com/ggml-org/llama.cpp.git tools/llama.cpp
git -C tools/llama.cpp sparse-checkout set conversion gguf-py requirements
```

After training completes, finalization performs adapter reload verification, merge, conversion, Ollama registration, and an inference check with zero VRAM usage:

```powershell
.\.venv\Scripts\python.exe -m scripts.finalize_full_book
```

A successful sequence writes `delivery.json`. An export or verification failure leaves an error log without that success marker. Export alone is available through `python -m scripts.export_book_ollama --create`. The Modelfile uses SmolLM2 ChatML, greedy decoding, a 4,096-token context, and CPU settings; the chat API also explicitly sets `num_gpu=0`. Nothing is published remotely.

References: [Ollama import](https://docs.ollama.com/import), [Modelfile](https://docs.ollama.com/modelfile), [llama.cpp](https://github.com/ggml-org/llama.cpp).
