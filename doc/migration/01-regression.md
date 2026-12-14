# Phase 1.8 — Regression results

**Phase 1 passed on 14 December 2026.** The working tree on main was compared with tag `v0.1` at `02ddff6`. The package still reports 0.1. This check covers Python module separation and leaves application roles and distribution for later phases.

## Automated checks

All 64 tests passed, including the five [architecture tests](../../tests/test_architecture.py). The suite exercises a small CPU training run, response masking, split guards, LoRA updates, cache creation, recovery and reuse. The original suite contained 53 tests.

A comparison with the tagged source found that the opening curly double quote had been misencoded during extraction. This prevented the quote selector from treating some quoted sentences as separate candidates. The original rule was restored and [a regression test](../../tests/test_evidence_client.py) now covers it. After the fix, all 69 distinct baseline function definitions had matching Python syntax trees in the migrated package when ignoring from-imports.

## CPU comparison

The original and migrated loaders used the same local SmolLM2-360M-Instruct base and final Decoding Large Language Models adapter with four CPU threads. Each case used the system message “Answer briefly.” and greedy generation capped at 24 new tokens. Both implementations produced identical prompt and output IDs, masking records, loss values, decoded text and stopping metadata.

| Question | Synthetic target for loss | Loss rounded to six places | Generated tokens |
|---|---|---:|---:|
| What is an algorithm? | A sequence of steps. | 1.342270 | 14 |
| What is a loop invariant? | A property preserved by each iteration. | 1.576503 | 21 |
| What does LoRA stand for? | Low-rank adaptation. | 2.143568 | 13 |

These are regression probes. The synthetic targets were supplied for comparison only. No held-out factual accuracy score was computed.

## Search and applications

Both live BM25 and MiniLM indexes matched every field in the existing local index report, including fingerprints, book counts, embedding digest and citation checks. Both reused their BM25 caches.

| Scope | Books | Passages | Vector windows | LoRA citation | Loop invariant citation |
|---|---:|---:|---:|---|---|
| Full | 30 | 13,102 | 52,098 | Chapter 5 | PDF page 118 |
| Evaluation | 30 | 1,494 | 5,844 | Chapter 5 | PDF page 23 |

- All nine Python entry points accepted `--help`, including the legacy commands.
- Book CLI with PyTorch and Ollama returned the same answer and EPUB chapter 5 citation for “How does LoRA reduce the number of trainable parameters?” The direct Ollama console returned a response and wrote a four-entry journal.
- Local HTTP checks covered HTML, CSS, JavaScript, configuration, answer submission and trace logging on both scopes. The default model was `tokipona-decoding-llms-v1:latest`. Visual rendering and browser interaction were outside this check.
- For the same LoRA question, contextual mode returned cited answers in both scopes. Quote mode returned `excerpts_only` in both scopes. Replaying each live Ollama exchange through the tagged answer client with the same retrieved context reproduced the requests, statuses, answers, sources and claims. The fallback was also present in 0.1. Generated answers were not independently graded.

## Repeatable checks

Run from the repository root. The live checks require the local models and Ollama. The index command refreshes the local report, so preserve any comparison copy first.

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -m unittest discover -s tests
& $python -m scripts.verify_final_indexes
& $python -m applications.book_cli.main --backend torch --book decoding-llms --question "How does LoRA reduce the number of trainable parameters?"
& $python -m applications.book_cli.main --backend ollama --book decoding-llms --question "How does LoRA reduce the number of trainable parameters?"
& $python -m applications.ollama_console.main --prompt "What is an algorithm?"
```

See the [module map](01-python-boundaries.md) for compatibility imports and frozen scripts. Phase 2 can now separate research and end-user applications. Training-derived greetings and evaluation sources remain scheduled for Phase 4.
