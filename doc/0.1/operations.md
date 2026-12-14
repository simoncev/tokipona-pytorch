# Installation, verification and recovery · Tokipona 0.1

[Handbook](README.md) · [Model card](model.md) · [Applications](applications.md)

## Start from a working copy

Run these examples in PowerShell at the project root. The reference workstation uses an Intel i7, 32 GB RAM and CPU execution. The recorded local environment contains Python 3.14.2, PyTorch 2.15.0+cpu, Transformers 4.57.6, PEFT 0.18.0, PyMuPDF 2.2, pypdf 7.3.1 and NumPy 2.5.5. These are observed versions, not tested minimums.

```powershell
Set-Location C:\Development\Genrep\tokipona-pytorch
$python = '.\.venv\Scripts\python.exe'
& $python -m tokipona_torch --version
& $python -c "import torch, transformers, peft, pymupdf, pypdf, numpy; print(torch.__version__)"
```

On a new machine, restore the assets below before running the applications. Create a virtual environment only if one is missing. Use the CPU build of PyTorch. The repository requirements do not list every runtime package, so the example installs the additional readers and numerical library explicitly.

```powershell
py -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
& $python -m pip install -r requirements.txt pypdf numpy
& $python -m pip check
```

Installation requires access to the package sources or a local wheel cache. The new browser launchers use the supplied JavaScript. Only rebuilding Book Chat from TypeScript requires `tsc.cmd`. The original `.\start-book-chat.ps1` performs that compilation.

## Files to restore

| Path from repository root | Purpose |
|---|---|
| `book_sources/` | Original PDF and EPUB files. Preserve the filenames and editions listed in the catalog. |
| `catalog/` | Full search reads `chat_catalog.json` for file names, hashes and edition limits. The original preparation script reads `living_by_the_code.json` for section boundaries. |
| `protocols/` | Preserve training policies, comparison settings and reviews for reproducibility. The browser apps do not need these files. Some frozen records retain historical paths under `book_sources/`. The scripts resolve those references in `protocols/` without modifying the records. |
| `data/merged_keyword_qa_v1/`, incremental datasets and manifests | Evaluation eligibility, question hints and provenance. Keep all of `data/` for reproducibility. |
| `models/SmolLM2-360M-Instruct/` | Original base model and tokenizer for PyTorch. |
| `models/tokipona-decoding-llms-v1/training/` | Final adapter, protocol, metrics and verification records. |
| `models/tokipona-decoding-llms-v1/` | Merged weights, tokenizer, GGUF, Modelfile and export/deployment records. Preserve the entire folder including `training/`. |
| `archive/training/` | Historical snapshots. The legacy interview CLI uses the adapter under `book-assistant-full-001/`. |
| `indexes/` | Reusable search assets and `final-book-indexes.json`. Preserve the report for comparison even if rebuilding caches. |
| `runs/` | Working states, request logs, older experiments and a separate project Ollama store. Review before deleting. |

A Git clone alone cannot restore the release. New files under `models/`, `archive/`, `indexes/` and `runs/` are ignored. Already tracked files may still appear in version control. Store a separate backup of the source editions, data, models, archive and index report. Check the applicable distribution terms before sharing texts, derived indexes or weights.

## Verify the model and service

Compare the hashes with the [model card](model.md). The example reads the files without modifying them.

```powershell
$model = 'models\tokipona-decoding-llms-v1'
Get-FileHash "$model\training\adapter\adapter_model.safetensors" -Algorithm SHA256
Get-FileHash "$model\tokipona-decoding-llms-v1-Q8_0.gguf" -Algorithm SHA256
.\applications\book_cli\start.ps1 --book decoding-llms --question "What is LoRA?"
```

For the browser and console, start local Ollama and inspect its installed models.

```powershell
ollama list
(Invoke-RestMethod 'http://127.0.0.1:11434/api/tags').models | Select-Object name,digest
```

Look for `tokipona-decoding-llms-v1:latest`. For hybrid search, install `all-minilm:22m` if needed with `ollama pull all-minilm:22m`. That download requires network access. Without the embedding model the browser can still rank with BM25 when the answer model is available.

### Restore an absent Ollama installation of the model

When the GGUF and verified export files already exist, check the `FROM` line in the Modelfile. It records an absolute path on the original machine. If the repository moved, update that path to the restored GGUF before creating the model. Keep the chat template and stop tokens intact.

```powershell
& $python -m scripts.deploy_decoding_llms
```

The deployment script checks the GGUF and adapter hashes, creates the tag if absent, verifies the installed GGUF digest and sends two smoke questions. It updates deployment records on success. If the tag already points to different weights, inspect that installation before replacing it. A successful smoke check establishes that the service answered. It does not grade the answers.

### Re-export from the saved adapter

Use `& $python -m scripts.export_decoding_llms_ollama` only when rebuilding the export or regenerating its metadata. It checks the completed 2,096-step run, adapter and base. The exporter merges LoRA into the base when needed and invokes `tools/llama.cpp/convert_hf_to_gguf.py` for Q8_0 conversion if the GGUF is absent. It reads the local llama.cpp Git revision and writes the Modelfile. The release record names converter commit `ec3dac26499ca2d5958d4560b4d76386d361b169`. Preserve the original export first. A conflicting or partial export can stop the operation.

## Verify search and applications

```powershell
& $python -m unittest discover -s tests
& $python -m scripts.verify_final_indexes
```

The second command requires a reachable Ollama service with MiniLM. It checks book coverage, approved source IDs for the last two books and example citations for LoRA and loop invariants. It can populate missing vectors and rewrites `indexes/final-book-indexes.json`. Compare with the [release catalog](catalog.md).

| Check | Expected for 0.1 |
|---|---|
| Full scope | 30 books, 13,102 passages, 52,098 windows |
| Evaluation scope | 30 books, 1,494 passages, 5,844 windows |
| Browser smoke test | Open both launchers, check header version and model, submit one question in each mode |
| CLI smoke test | Book 30 example prints an EPUB citation and generated answer |
| Console smoke test | A direct prompt returns a response and creates a journal |

Stop the affected servers before changing cached files. Preserve the old folder outside `indexes/` if diagnosing a problem. Relaunch both scopes after the change.

- `indexes/bm25/` contains `full.json.gz`, `evaluation.json.gz` and approved incremental passage caches. Missing or damaged BM25 caches are rebuilt. The cache key includes source rows and implementation fingerprints.
- `indexes/full-books/` contains extracted source records, any clipped PDF and `vectors/` batches. `indexes/embeddings/` contains evaluation vectors. The vector keys depend on passage order and the embedding model digest.
- A source hash failure requires checking the original edition against its manifest. Rebuilding a cache cannot repair an edition mismatch.

## Training records and recovery

The released applications need no training job. If reproducing the last experiment, inspect [the trainer](../../scripts/train_decoding_llms_incremental.py) and the dataset manifest first. The original parent is `runs/think-algorithms-incremental-v1-001/`. The script also uses correction probes and merged-run examples in their original working directories. Restore those inputs from the matching snapshots if necessary.

Use a new output directory for a deliberate reproduction. This command starts CPU training and can occupy the machine for an extended period.

```powershell
& $python -m scripts.train_decoding_llms_incremental --output runs/reproduce-book30-001
```

Monitor `progress.jsonl` and `heartbeat.json`. The trainer checks for a `STOP` file in the output folder. For an interrupted run with a valid checkpoint, repeat the same command with `--resume`. Preserve the checkpoint and original protocol. A completed run is protected against reuse. A new experiment does not automatically become the default application model.

The archive command `& $python -m scripts.archive_training` copies completed non-smoke run records and standard adapter directories and compares file hashes. It omits optimizer and process state. The corrective stage stored its adapter under `runs/corrective-merged-v1-001/checkpoint-192/`. Preserve that directory separately for an exact rollback. Keep the original project Ollama store if still used. Never assume a snapshot can resume an interrupted optimizer.

## Troubleshooting and data handling

| Symptom | First check |
|---|---|
| Browser shows an earlier model or version | Stop the existing server, confirm the final tag in Ollama, restart and refresh. Check `/api/config`. |
| Ollama times out | Check the local service on port 11434. Use Book CLI with PyTorch to isolate service problems from source or adapter problems. |
| Book missing from results | Confirm scope, edition hash and book filter. The evaluation server excludes passages outside its approved references. |
| BM25 appears instead of hybrid search | Check MiniLM availability, the server terminal and vector progress. |
| Quote appears unrelated | Inspect the cited passage and review status. Narrow the question and compare against full search. |
| Module import fails | Use the project interpreter from the repository root and run `pip check`. |
| Old training script cannot locate an adapter | Check the original paths in the lineage and restore the relevant working files. |

The server binds to loopback. Keep access local. Full requests go to `runs/full-book-logs/` and restricted requests to `runs/evidence-client/`. Console journals default to `runs/ollama-console/`. These files may contain personal questions, book excerpts, exact prompts and generated answers. Review and redact them before sharing diagnostics. A browser reset does not erase logs.
