# Phase 1.1 — Python dependencies and module boundaries

**Decision proposed for the modular monolith.** Keep one repository. Training produces artifacts. Runtime consumes artifacts. Distribution connects them. Keep 0.1 launch commands, model outputs and retrieval scopes stable during Phase 1.

**Baseline** — Git commit `02ddff6`. A static scan of import statements, including function-local imports, covered 170 Git-tracked Python files across the package (17), applications (6), scripts (137) and tests (10). The tables distinguish observed dependencies from proposed ownership. Counts are distinct importing files per module and overlap. This review also inspected selected file reads, paths and hashes. It does not measure execution, dynamic imports, notebook use or installed dependencies on a clean PC.

## Implementation through Step 1.7

The tables below describe the 0.1 baseline. For new code, use these module paths.

| Responsibility | Implementation |
|---|---|
| Prompt formatting, CPU generation, model loading and common locations | [shared](../../tokipona_torch/shared/) |
| Dataset preparation, response masking, sampling, LoRA setup, pilot training and manifest resolution | [training](../../tokipona_torch/training/) |
| Full collection reader | [runtime.collection](../../tokipona_torch/runtime/collection.py) |
| Training-referenced evaluation reader | [research evaluation reader](../../applications/research/evidence/index.py) |
| Common ranking, excerpts and BM25 preparation | [runtime.search](../../tokipona_torch/runtime/search.py) |
| Query handling, quote selection and answer validation | [runtime.book_engine](../../tokipona_torch/runtime/book_engine.py) |
| MiniLM search and Ollama transport | [runtime.semantic_index](../../tokipona_torch/runtime/semantic_index.py) and [runtime.ollama_api](../../tokipona_torch/runtime/ollama_api.py) |

The server imports the selected reader on demand. Both readers extend PassageIndex independently. Keep the top-level compatibility imports for 0.1 callers. Importing the old combined book_engine still loads both evaluation and answer code.

Use `python -m tokipona_torch.training.pilot` for the CPU pilot. The original `python -m tokipona_torch.pilot` command forwards to the same implementation. The package dispatcher loads training code only for split and train. Generation and merging use the shared model loaders.

Eleven historical preparation scripts retain their 0.1 imports because the datasets record the SHA-256 hashes of those scripts. Editing even one import invalidates the frozen input check. Preserve these scripts and their manifests together. New training protocols use the [implementation file list](../../scripts/training_sources.py). For a checkpoint that requires exact 0.1 source hashes, resume with the matching original revision.

[Phase 4](04-runtime.md) replaced the original training-derived greetings and default adapter path. Training-referenced evaluation now lives under research.

### Checking module boundaries

Run the [architecture tests](../../tests/test_architecture.py) from the repository root with the standard library alone.

```powershell
.\.venv\Scripts\python.exe -S -m unittest discover -s tests -p test_architecture.py -v
```

The tests parse Python files under `tokipona_torch` and `applications`. They follow imports through package initializers, function bodies and compatibility re-exports. A failure lists the importing modules and line numbers along the path to the forbidden dependency. Fix the first inappropriate import in that chain. For example, Book CLI gets its adapter locations from `runtime.paths` because the old combined paths module also reaches training code.

[Phase 2](02-applications.md) adds separate rules for reading, research and common application code. Scripts and tests may orchestrate experiments outside the inner modules. Static checks include ordinary imports and literal calls to `__import__`, `import_module` and `importlib.import_module`. Computed module names, arbitrary aliases of dynamic import functions and file access require separate review.

## What crosses boundaries in 0.1

| Entry point | Observed path | Consequence |
|---|---|---|
| [Book Chat and Evidence](../../applications/server.py) | Full scope constructs FullBookIndex and optionally FullBookVectors. Evaluation constructs EvidenceIndex and optionally SemanticIndex. Both use EvidenceClient and LocalAPI. | Keep scope selection in the application. FullBookIndex inherits EvidenceIndex but supplies its own constructor. Full search does not need to load the evaluation dataset to build its index. |
| [Book CLI](../../applications/book_cli/main.py) | Default full search uses FullBookIndex. The PyTorch branch imports model.load_adapter and pilot.generate_answer, which calls data.chat_messages. | Moving pilot and data wholesale into training would leave a user application dependent on training. Extract the generation path first. |
| [Ollama Console](../../applications/ollama_console/main.py) | Imports book_catalog, ollama_api, paths and package version. | Keep direct model access independent of training and retrieval initialization. |
| [Package commands](../../tokipona_torch/__main__.py) | Train, generate and merge use different combinations of data and model helpers. | Keep command dispatch outside the three modules. Load each implementation only for its command. |
| [Pilot](../../tokipona_torch/pilot.py) | Uses data and model for training, validation and generation. | Training needs the same prompt formatting and generation semantics as local inference. |

The package currently has three reverse imports into applications. They are compatibility entry points. Keep them at the outer edge so the new modules never import application code.

## Ownership map

Paths below are relative to [tokipona_torch](../../tokipona_torch/). The middle column lists direct local dependencies today. The last column describes the target.

| Current file | Local imports | Proposed owner and responsibility |
|---|---|---|
| __init__.py | None | Package metadata only |
| __main__.py | Package version, data, model | Outer command dispatcher |
| book_chat_cli.py | applications.book_cli.main | Legacy launcher |
| book_server.py | applications.server | Legacy launcher |
| ollama_console.py | applications.ollama_console.main | Legacy launcher |
| book_sampling.py | None | Training owns BookBalancedSampler |
| data.py | None | Training owns dataset I/O, splits, encoding and response masking. Shared owns chat_messages and any formatting helpers it needs. |
| pilot.py | data, model | Training owns orchestration, loss and validation. Shared owns generate_answer, including optional metadata, for both callers. |
| model.py | None | Training owns add_lora and preparation for training. An optional shared PyTorch module owns device_for, load_base and load_adapter. Runtime owns inference defaults and training/export callers own merge options. |
| paths.py | None | Shared provides a stable root resolver. Training owns archives and manifest_input. Runtime receives cache, log and model locations. Outer configuration maps 0.1 paths to these inputs. |
| book_text.py | None | Runtime owns words, used by retrieval and Book CLI. No training caller was found. |
| bm25_cache.py | None | Runtime owns lexical cache I/O and checksums |
| ollama_api.py | None | Runtime owns LocalAPI |
| book_catalog.py | paths | Runtime owns greetings and title display. Outer configuration supplies model defaults and adapter location. Replace training-derived titles in Phase 4. |
| book_engine.py | bm25_cache, book_text, book_catalog, ollama_api, paths | Runtime owns ranking, attribution and answer checks. Isolate evaluation dataset selection, validation and passage loading behind a research reader. |
| book_index.py | book_engine, paths | Runtime owns full collection loading and extraction. Factor common ranking out of EvidenceIndex before moving the evaluation reader. |
| semantic_index.py | None | Runtime owns vector search. Preserve separate full-book and evaluation caches. |

Keep optional PyTorch, PEFT and Transformers imports out of shared package initialization. A caller using Ollama should not initialize a training environment. Keep model names, book lists and experiment policy out of shared.

## Import rules for the target

| Importer | Permitted project dependencies |
|---|---|
| Shared | Shared only |
| Training | Training and shared |
| Runtime | Runtime and shared |
| End-user applications | Runtime, shared and package metadata |
| Research applications and scripts | Modules required by the experiment. Keep orchestration here when comparing trained outputs through runtime. |
| Distribution | Artifact contracts and packaging utilities. Pass files and configuration to runtime without invoking training. |

Apply these rules transitively, including deferred imports and re-exports. The three inner modules must never reach launchers, applications, scripts or tests. Old import paths may forward to new implementations during migration. Inner code must use the new paths directly. Phase 2 assigns application roles. Phases 3–4 define the independent collection and remove legacy file dependencies.

## Files and artifacts that imports alone miss

| Consumer | Current dependency | Migration safeguard |
|---|---|---|
| FullBookIndex | catalog/chat_catalog.json, book_sources PDFs and EPUBs, indexes/full-books | Preserve catalog keys, SHA-256 checks, page limits, citations and source path validation. Use this reader as the starting point for Phase 3. |
| book_catalog.greeting | data/merged_keyword_qa_v1/train.jsonl and *_sft_v1/manifest.json | Even full chat can touch training data on a greeting. Later supply collection titles and preserve the distinction between catalogued and searchable books. |
| EvidenceIndex and incremental_passages | Merged QA data, latest complete *_sft_v* datasets, train_new.jsonl, manifests and original sources | Preserve approval, train-only, replay exclusion and hash checks. Keep evaluation isolated from full search. |
| Book CLI | Local SmolLM2 base and final adapter under models. Legacy --source mode uses an archived adapter by default and supports interview passages and QA. | Supply explicit model paths. Preserve the legacy split guard. Do not require the training tree for packaged inference. |
| paths and book_catalog | Both derive directories using parents[1]. manifest_input also maps historical paths to catalog or protocols. | A deeper package changes parent depth. Verify resolution from outside the repository root and leave frozen manifests unchanged. No direct protocol read was identified in the full index constructor. |
| book_engine | ENGINE_VERSION hashes its own file. LEXICAL_VERSION also opens adjacent book_text.py. | Move both together or resolve the text module by its actual location. Check cache invalidation on cold and warm starts. |
| Server | Separate log directories under runs and vector caches under indexes | Preserve distinct writable locations. Runtime logs are separate from training checkpoints even though both use runs. |

## Migration impact and verification

Direct script imports concentrate in data (56), pilot (49) and model (46). Eleven scripts also contain literal package source paths, including [train_book_assistant_v1.py](../../scripts/train_book_assistant_v1.py), which hashes source files. A forwarding module can preserve imports while recording the wrong implementation hash. For new runs, record the actual implementation files. Preserve historical hashes and use the baseline revision when reproducing old runs.

Review [export_book_ollama.py](../../scripts/export_book_ollama.py) and [finalize_full_book.py](../../scripts/finalize_full_book.py) before removing CLI re-exports. They import application helpers through book_chat_cli. Retrieval comparison, smoke and index verification scripts also consume runtime APIs. Keep those as external callers.

1. **1.2** Confirm and tag the 0.1 code baseline separately. Capture existing test outcomes before moving files.
2. **1.3** Extract shared formatting, optional model loading, generation and stable path resolution. Verify prompt tokens, generated tokens and metadata against the baseline on CPU.
3. **1.4** Move runtime leaves first, then retrieval and client code. Preserve lexical hashing, both retrieval scopes and the full-book greeting. Check the Ollama path without importing training.
4. **1.5–1.6** Move training logic, update callers and source hash lists, then verify package commands, application launchers and legacy imports.
5. **1.7** Add import checks covering relative imports, local imports inside functions and transitive paths through compatibility modules. Include a deliberately forbidden dependency in the test fixtures.
6. **1.8** Run the [test suite](../../tests/) and compare against baseline results. Exercise full and evaluation searches, both CLI backends, console, split guards, masking and cache rebuilds. Record missing local services or model files separately from failures.

To repeat the inventory, enumerate files with `git ls-files '*.py'`, parse each with Python's ast module, resolve relative imports against the containing package and count unique source files per imported module. Search scripts for literal package paths with `git grep -n 'tokipona_torch/.*\.py' -- 'scripts/*.py'`. Review file accesses separately from import edges.
