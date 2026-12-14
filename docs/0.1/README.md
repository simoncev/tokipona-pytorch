# Tokipona on PyTorch 0.1

**14 December 2026 · Local CPU release · 30 books**

Tokipona combines an instruction-tuned language model with local book search. A reader can find a passage, request a cited explanation, or run the model on its own to see how much the retrieved text contributes.

| Your goal | Start here |
|---|---|
| Ask a question, check a quotation or compare models | [Application manual](applications.md) |
| Understand the weights, training splits and measured results | [Model card](model.md) |
| Find a title, book key or passage count | [Collection catalog](catalog.md) |
| Install, verify, back up or recover the system | [Operations guide](operations.md) |
| Trace an earlier model | [Training lineage](../incremental_training_lineage.md) |
| Find the implementation of a feature | [Application source map](../../applications/README.md) |

## First question

From the repository root in PowerShell, on a machine with the saved base model, final adapter, book files and Python environment, run this offline example.

```powershell
.\applications\book_cli\start.ps1 --book decoding-llms --question "What is LoRA?"
```

Look for the book title and chapter before the answer. Next, start [Book Chat](applications.md) and ask the same question in Quotation mode. Compare the source text with the generated answer. For a closed-book comparison, enter the same question in Ollama Console.

## What 0.1 identifies

This release describes the final 30-book model, four applications, two retrieval scopes, disk-based BM25 indexes and reusable MiniLM vectors. The project version comes from [the Python package](../../tokipona_torch/__init__.py). Both browser headers, the server configuration and the command-line version flags use that value.

The deployed model retains `tokipona-decoding-llms-v1:latest`. Several incremental stages used `v1` for different titles. Use the [weight hashes](model.md) and the parent chain when comparing runs. The project release number does not change the weights.

## Evidence and limits

The saved deployment record reports a successful desktop Ollama smoke test. A later live verification timed out. Offline checks loaded both BM25 indexes, 57,942 MiniLM windows and the PyTorch adapter. The [operations guide](operations.md) includes a live check for the current machine.

The final stage improved loss on the new book and slightly increased loss on the earlier-book retention set. The 68 final-test prompts remain reserved. No final-test accuracy or independent factual accuracy score is claimed.
