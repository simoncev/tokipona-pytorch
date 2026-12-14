# Application manual · Tokipona 0.1

[Handbook](README.md) · [Book keys](catalog.md) · [Installation and recovery](operations.md) · [Source map](../../applications/README.md)

## Choose a tool

| Question | Application | Evidence available |
|---|---|---|
| Where does a book discuss an idea? | Book Chat | Up to five passages from full editions by default |
| What did the model receive and how was the answer checked? | Evidence | One training-linked passage by default, request trace and review |
| Can the local adapter answer without Ollama? | Book CLI | One BM25 passage plus generated text |
| What does the model say without a retrieved passage? | Ollama Console | Direct generation and a request journal |

Run commands from the repository root in PowerShell. The browser clients use local Ollama, even in Quotation mode. The CLI defaults to PyTorch. Use `--version` on either terminal launcher to confirm the project release.

## Book Chat

```powershell
.\applications\book_chat\start.ps1
```

1. Open [Book Chat](http://127.0.0.1:3000/chat). Check the number of books, retrieval method and selected model. The server can select an earlier installed model when the final tag is absent.
2. Choose *How to Think about Algorithms* or leave **All books** selected. Choose **Quotation** and ask “What is a loop invariant?”
3. Inspect the cited passage and page. A matching sentence can still answer a different question. If necessary, narrow the book filter or reuse terminology from the source.
4. Switch to **Contextual**. Ask “How does a loop invariant help establish correctness?” Compare the explanation with the cited evidence.
5. Use **New chat** to clear the visible conversation. Each request contains the current question and controls. Repeat relevant names and constraints in follow-up questions. Clearing the page leaves existing request logs on disk.

Enter `hello` to display the catalog. This special response bypasses passage ranking and model generation. It is a poor test of model quality.

## Evidence

```powershell
.\applications\evidence\start.ps1
```

Open [Evidence](http://127.0.0.1:8766/). Choose a book, answer model, review model and answer style. Ask “How does LoRA reduce the number of trainable parameters?” in *Decoding Large Language Models*. Inspect the source location, supporting words, status and trace. To compare against unrestricted reading, start Book Chat in a separate terminal and open [the full Evidence view](http://127.0.0.1:3000/).

**The server controls the scope.** Both interfaces are available on each server. Switching pages on the same port keeps the same search corpus. Either PowerShell launcher accepts `-Scope full` or `-Scope evaluation`. Stop a server with Ctrl+C in its terminal.

| Scope | Default port | Passages | MiniLM windows | Source eligibility |
|---|---:|---:|---:|---|
| Full | 3000 | 13,102 | 52,098 | Cataloged PDF and EPUB text within edition limits |
| Evaluation | 8766 | 1,494 | 5,844 | Approved training references, excluding replay duplicates in incremental extraction |

### Answer construction

**Quotation.** The engine prepares candidate quotations. The language model selects an identifier or declines. The application looks up the original wording, checks its source and asks the review model whether the passage supports the answer. It can request one revision. The review model defaults to the answer model. A second call to the same model can repeat the same mistake.

**Contextual.** The engine labels excerpts S1, S2 and so on. The model returns an explanation and a list of source labels. The application checks that labels exist, removes duplicates and appends references such as [S1]. The separate reviewer is disabled. Valid labels alone cannot establish that the explanation follows from the passages.

| Status | How to interpret it |
|---|---|
| `catalog` | The application returned its book list. |
| `source_selected` | The reviewer accepted a source quotation. Check its relevance. |
| `contextual` | Generated prose cites known sources. Compare each claim with the excerpts. |
| `unverified` | A quotation is visible but the checker did not confirm it answers the question. |
| `excerpts_only` | No accepted answer. Look for an empty source list, a warning, or rejected model output. |

### Retrieval details

- Full indexing extracts PDF pages and EPUB sections, splitting longer text into blocks of up to 3,300 characters with a 3,000-character stride. Evaluation indexing validates references and uses source anchors. Training questions can improve retrieval. Target answers are excluded from indexed hints.
- BM25 tokenizes text, removes common words and simplifies some plurals. It uses `k1 = 1.5` and `b = 0.75`. An exact match to a stored question adds 12 to the lexical score.
- MiniLM embeds overlapping windows up to 640 characters long. The best window cosine represents a passage. During full-index preparation, semantic reranking uses up to 16 positive BM25 candidates. After loading, semantic search covers the complete index.
- With vectors, ranking combines 45% normalized BM25 and 55% cosine, plus a bonus of 1 for an exact question match. A passage can qualify with a positive lexical score or cosine of at least 0.4. The score is relative to the query and conveys no probability of correctness.
- If the embedding service fails, the server can use lexical ranking. The browser still needs Ollama for model selection and answer generation.

## Book CLI

```powershell
.\applications\book_cli\start.ps1
.\applications\book_cli\start.ps1 --book decoding-llms --question "What is LoRA?"
.\applications\book_cli\start.ps1 --backend ollama --book think-algorithms --question "What is a loop invariant?"
```

The client prints the source attribution and supplies a single excerpt to the chosen model. It does not run the browser quotation checker. If nothing matches, it reports that outcome. Enter `/exit` or `/quit` to finish.

| Option | Use |
|---|---|
| `--question` | Run one prompt and exit. Omit for interactive mode. |
| `--book` | Limit retrieval to a [catalog key](catalog.md). |
| `--backend torch` or `--backend ollama` | Choose local adapter inference or the Ollama API. |
| `--adapter` | Override the PyTorch adapter directory. Keep the compatible base model. |
| `--model` and `--host` | Set the Ollama model and endpoint. |
| `--threads` and `--max-new-tokens` | Set positive CPU thread and generation limits. |
| `--source` | Select the legacy interview JSONL reader. Use separately from `--book`. |

## Ollama Console

```powershell
.\applications\ollama_console\start.ps1
.\applications\ollama_console\start.ps1 --prompt "What is dynamic programming?" --compare
```

The default comparison uses `tokipona-base-v1`. Both models must be installed. Set `--compare-model` to choose a different baseline. Use the same prompt, system message and settings for a meaningful comparison. The console begins with independent requests.

| Command | Effect |
|---|---|
| `/settings`, `/system`, `/request` | Inspect configuration, system instruction and most recent request. |
| `/paste` then `/send` | Submit multiline input. Use `/cancel` to discard it. |
| `/compare` | Repeat the last prompt independently on both models. |
| `/history on`, `/history off`, `/reset` | Control conversational context. |
| `/model NAME`, `/set OPTION VALUE` | Change model or generation settings. GPU use stays disabled. |
| `/exit` | Close the journal and quit. |

## Local HTTP interface

Use the configured loopback port. `GET /api/config` returns the project version, scope, installed model list, default model, catalog, source count, answer modes and retrieval state. `GET /books/{key}.pdf` serves a mapped PDF when available. EPUB citations use chapter information.

```powershell
$base = 'http://127.0.0.1:3000'
$config = Invoke-RestMethod "$base/api/config"
$config | Select-Object version, scope, sources, retrieval, default_model
$body = @{
    question = 'How does LoRA reduce the number of trainable parameters?'
    book = 'decoding-llms'
    model = $config.default_model
    mode = 'contextual'
} | ConvertTo-Json
$result = Invoke-RestMethod "$base/api/ask" -Method Post -ContentType 'application/json' -Body $body
$result | Select-Object status, answer, caveat, elapsed_seconds
$result.sources | Select-Object id, book, pages, chapter, bm25, cosine
```

`POST /api/ask` accepts a JSON object. Supply `question` with 1–2,000 characters after trimming. Optional fields are `book` (empty searches all), `model`, `checker` and `mode` (`quote` by default or `contextual`). The body limit is 16,000 bytes. Only one question can run at a time per server.

A successful HTTP request can still produce `excerpts_only`. Inspect `status`, `warning` and `trace`. Use `id` to find the corresponding log. The response also records model digests and `index_sha256` for reproducibility.

| HTTP status | Action |
|---|---|
| 400 | Check input length, JSON, book key, mode and installed model names. |
| 403 | Use the same local origin and port as the server. |
| 404 | Check the route or PDF mapping. |
| 409 | Wait for the active question to finish. |
| 415 | Send JSON with the correct content type. |
| 503 | Check local Ollama availability and the server terminal. |
