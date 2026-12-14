# Phase 5 - Inference and embedding backends

The [published collection](03-collection.md) stays the same when you switch models. Inference produces an answer. Embeddings rank passages alongside BM25 keyword search. Either can use local PyTorch or local Ollama. Selecting `off` for embeddings keeps BM25 only.

## Start a reader

Use Python 3.11 or later and the [runtime inputs](04-runtime.md). Run these examples from the repository root. Stop the current web server with Ctrl+C before changing its profile.

```powershell
.\applications\end_user\book_chat\start.ps1 -Config .\config\torch-bm25.toml
.\applications\research\evidence\start.ps1 -Config .\config\ollama-minilm.toml
.\applications\end_user\book_cli\start.ps1 --config .\config\ollama-minilm.toml --question "What is LoRA?"
```

[PyTorch with BM25](../../config/torch-bm25.toml) runs without Ollama. [Ollama with MiniLM](../../config/ollama-minilm.toml) requires both named models. With no profile, web applications use Ollama and optional MiniLM (`auto`). Book CLI uses the merged PyTorch model and BM25. Evidence still needs its research data. The historical interview CLI uses lexical retrieval only. The dedicated Ollama console retains its native options.

## Mix backends

For example, keep generation on CPU PyTorch and use Ollama for embedding only.

```powershell
.\applications\end_user\book_cli\start.ps1 --backend torch --embeddings ollama --embedding-model embeddinggemma:latest --book decoding-llms --question "What is LoRA?"
```

For web flags, invoke the Python module directly.

```powershell
.\.venv\Scripts\python.exe -m applications.end_user.book_chat.main --backend ollama --embeddings off
```

Command-line flags override TOML values, then application defaults apply. Paths inside TOML are relative to that file. Command-line paths use the Python process working directory. Use exact installed Ollama tags including their suffix.

| TOML key | Python option | Meaning |
| --- | --- | --- |
| inference.backend | --backend | torch or ollama |
| inference.model_dir | --model-dir | Local merged model and tokenizer for PyTorch |
| inference.model | --model | Ollama answer tag |
| inference.host | --host or --ollama | Local HTTP origin, default http://localhost:11434 |
| inference.threads | --threads | Positive CPU thread count shared by both backends, default 4 |
| embeddings.backend | --embeddings | off, auto, ollama or torch |
| embeddings.host | --embedding-host | Local Ollama origin, defaults to inference.host |
| embeddings.model | --embedding-model | Ollama tag (default all-minilm:22m) or local PyTorch encoder directory |

PyTorch inference uses the existing SmolLM2/Llama or Gemma 2 loader and a merged model.safetensors file. For a local embedding encoder use a Transformers directory containing a tokenizer, configuration and safetensors weights suitable for attention-masked mean pooling. No model download occurs. For example, in a profile under config/ use the following section after installing an appropriate encoder.

```toml
[embeddings]
backend = "torch"
model = "../models/my-encoder"
```

## Verification and fallback

- Inspect /api/config on the running server for the active inference backend, default model, embedding backend, model, dimension and progress. An unavailable explicit embedding provider produces a startup error. With auto, initialization failures fall back to BM25. Query-time embedding failures log a warning and use lexical results.
- Book Chat builds resumable vector batches in the background. While warming up it reranks up to 16 BM25 matches. Book CLI uses this shortlist only, so a single question never starts a full index build. Evidence builds its smaller index before serving.
- Existing MiniLM caches remain usable. Other embedding models use separate caches keyed by collection fingerprint and provider identity, including a model digest and vector width. A new full index may take substantial CPU time and disk space. MiniLM uses 384 dimensions. EmbeddingGemma was checked on a small sample with 768 dimensions.
- Web PyTorch generation restricts source choices to the supplied labels and allows abstention. Both providers use the same quotation and citation checks. When a model supplies insufficient evidence the reader may display excerpts only. A generated contextual answer still requires review against the passages.
- Run `.\.venv\Scripts\python.exe -m unittest discover -s tests` for offline regression tests. The local encoder test creates temporary small BERT weights for integration testing. It does not measure retrieval quality.
