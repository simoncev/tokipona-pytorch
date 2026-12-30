# Tokipona on PyTorch 0.1

[Documentation index](doc/README.md) | **[Release handbook](doc/0.1/README.md)** | [Model card](doc/0.1/model.md) | [Application manual](doc/0.1/applications.md) | [Operations](doc/0.1/operations.md) | [Book catalog](doc/0.1/catalog.md)

Start with the [application guide](doc/migration/02-applications.md) for the current launch commands and the [0.1 source map](doc/0.1/source-map.md) for compatibility commands and storage locations.

The [30-book training series](doc/incremental_training_lineage.md) ended with Irena Cronin’s *Decoding Large Language Models*. The final Ollama model is **`tokipona-decoding-llms-v1:latest`**. Book Chat searches all 30 books. Evaluation searches only source passages referenced by the training examples.

For a separate Windows installation, follow the [reader distribution guide](doc/migration/06-distribution.md). The packaged reader includes its own Python runtime, CPU model and collection. It defaults to offline BM25 search.

For a remote CPU-only Windows host, use the [HTTPS server edition](doc/migration/06-https.md) with Caddy and llama.cpp. The earlier [HTTP presentation edition](doc/migration/06-windows-server.md) has no login.

For development with local Ollama running, start [Book Chat](http://127.0.0.1:3000/chat) from PowerShell.

```powershell
.\applications\end_user\book_chat\start.ps1
```

In Book Chat, use **Answer model** beside the book selector to switch between the installed GPU-trained (`tokipona-mellum2-gpu-v1`) and CPU-trained (`tokipona-mellum2-v1`) Mellum2 models and the configured reader. The labels describe training hardware. Both run through local Ollama. The standard launcher prefers the GPU-trained model when available. The browser remembers your choice. To compare replies, keep the book and answer mode unchanged and submit the same question with each model. Each reply shows which model was selected.

For [Evidence](http://127.0.0.1:8766/), run `.\applications\research\evidence\start.ps1` in a separate terminal. The original combined server remains available through `python -m applications.server`.

Book Chat and Book CLI now require a prepared [knowledge collection](doc/migration/03-collection.md). The default is `collections/books-v1`. For another directory use `-Collection` in Book Chat or `--collection` in Book CLI. See [runtime requirements](doc/migration/04-runtime.md) for model files and setup.

[Phase 5 backend settings](doc/migration/05-backends.md) let you choose generation and embeddings independently. Book Chat still defaults to Ollama with optional MiniLM. Book CLI still defaults to PyTorch and BM25. To run Book Chat without Ollama, use the merged CPU model and lexical search.

```powershell
.\applications\end_user\book_chat\start.ps1 -Config .\config\torch-bm25.toml
```

The earlier [knowledge SFT v2](doc/knowledge_sft_v2.md) experiment used
**1,500 closed-book candidates**, built as five prompt forms of 300 seed pairs,
with a fresh adapter from the unchanged original instruction-tuned base. It has
separate checks for recall of training facts and transfer to unseen interviews.
The trainer saves checkpoints and requests temporary Windows wakefulness:

```powershell
.\.venv\Scripts\python.exe -u -m scripts.train_knowledge_1500
```

Run state is recorded under `runs/knowledge-sft-v2-001/`; `completed.json` marks
successful completion. Both existing Ollama models remain unchanged.

For direct model testing without automatic book retrieval, use the
[controlled Ollama console](doc/ollama_console.md):

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.ollama_console
```

It defaults to fresh requests, shows the system instruction and CPU settings,
supports multiline prompts (`/paste`, then `/send`) and same-prompt comparisons
(`/compare`), and saves exact requests and responses under `runs/ollama-console/`.

An interactive experiment for understanding instruction tuning in Python/PyTorch on an **Intel i7 CPU with 32 GB RAM**. The starting model is `HuggingFaceTB/SmolLM2-360M-Instruct`.

The goal is to turn an English PDF into traceable instruction/answer examples, train a small LoRA adapter, and inspect exactly what changes before and after training. GPU training is outside the current experiment.

## Book assistant v1: current status

**Completed:** one CPU supervised epoch over **742 examples from all 33 training interviews**, with 94 separate validation examples. The adapter, merged model, and local Ollama model **`tokipona-book-v1` (Q8_0, about 386 MB)** are saved and verified. Final-test interviews remain reserved. Validation response loss fell from 0.482553 to 0.152802, but the strict generation-review pass counts did not improve and missing-evidence failures persist. See the [verified result and limitations](doc/full_book_run_result.md), [scope and commands](doc/full_book_training_and_chat.md), and `notebooks/05_full_book_results.ipynb`.

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --backend ollama
ollama run tokipona-book-v1
```

The Python commands retrieve book excerpts and show source citations. Direct `ollama run` does not attach the book index. The full dataset includes every eligible training passage as an attributed quotation task, screened natural Q/A, and reviewed starter examples. Automatic checks are distinct from independent semantic review. Training and verified export are marked by `completed.json` and `delivery.json` under `runs/book-assistant-full-001/`.

For a controlled comparison, the original **HuggingFaceTB/SmolLM2-360M-Instruct**, without our adapter, is imported locally as **`tokipona-base-v1`**. It uses the same Q8_0 quantization, converter revision, ChatML template, evidence-only system instruction, decoding parameters, context size, and CPU settings as `tokipona-book-v1`. The original checkpoint weights are checked against the training run's hash. Files are under `models/tokipona-base-v1/`; rebuild/import with `python -m scripts.export_base_ollama`.

```powershell
ollama run tokipona-base-v1
ollama run tokipona-book-v1

# Compare with the same automatic book retrieval:
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --backend ollama --model tokipona-base-v1
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --backend ollama --model tokipona-book-v1
```

Use the same question and excerpt for both models. Matching configuration checks and a two-prompt smoke comparison are saved in `runs/base-vs-book-ollama-001/comparison.json`. This baseline is the original instruction-tuned model, not the separate non-instruct SmolLM2 checkpoint. Both models are registered locally; neither was pushed to a public registry.

The [16-prompt comparison report](doc/comparisons/base_vs_book_16.md) includes all 32 answers, task-specific assistant judgments, provenance, and limitations. A [side-by-side HTML report](doc/comparisons/base_vs_book_16.html) and `runs/base-vs-book-16-001/comparison.csv` are also available. On this small development set, the base model wins 5 cases, the trained model wins 3, and 8 tie; there is no consistent quality upgrade. Four format tasks use training-source excerpts, ten cases reuse validation sources, and two test the deployed no-excerpt policy. The final test remains reserved. Frozen prompts and grading rules are in `protocols/comparison_16_protocol.json`; raw responses and review hashes are in the run directory. Reproduce saved report artifacts with `python -m scripts.report_ollama_16`; the comparison runner preserves existing responses.

We are moving from small mechanics experiments to a repeatable book-based assistant. [Step 01: source preparation](doc/book_assistant_v1_step_01_sources.md) is complete: 426 training, 42 validation and 46 reserved final-test source passages, preserving the original 33/4/4 interview split. Five short fragments are quarantined. The ten Further Reading essays remain outside version 1 pending attribution review.

These files are source text rather than instruction targets. Subsequent stages recover and screen interview Q/A, prepare attributed chat tasks, and train the full interview adapter described above. Final-test performance has not been measured.

The policy is `protocols/book_assistant_v1.json`; outputs are in `data/book_assistant_v1/sources/`. Verify or reproduce them with `python -m scripts.prepare_book_sources_v1`. The script preserves source provenance, enforces token budgets and checks cross-split text duplicates; changed frozen output is rejected.

[Step 02: natural Q/A candidates](doc/book_assistant_v1_step_02_qa.md) is complete: 382 training, 47 validation and 48 reserved test candidates. Of 477 total pairs, 180 are structurally eligible and 297 carry review flags. A targeted assistant review accepted 14 dialogue boundaries and held three cases for repair. The boundary-review export itself does not grant training approval; later stages create separate qualified instruction files. Inspect `data/book_assistant_v1/qa_pairs_v1/boundary_reviewed/reviewed_pair_examples.csv` for readable examples and decisions.

Extract with `python -m scripts.extract_book_qa_v1`, then apply the recorded boundary review with `python -m scripts.apply_book_qa_review_v1`. Subsequent stages prepare attributed source-grounded chat data with complete token budgeting. Original first-person interview replies remain explicitly quoted rather than claims about the assistant itself.

## Current implementation

This project began as a standalone port of the Slavic Prism training path from the Tokipona source archive at commit `29b46d647b3b7c62caf5e9437408358b1e86ac89`.

**SmolLM2/Llama support and a CPU pilot notebook are implemented. The local SmolLM2 model is now available and the first real CPU pilot completed. Offline mechanics tests additionally use a tiny random Llama and synthetic tokenizer. See the learning reports for observed results and limitations.**

| Component | Current behavior |
|---|---|
| `tokipona_torch/data.py` | Model chat templates, response-only labels, token/mask inspection, draft rejection |
| `tokipona_torch/model.py` | SmolLM2/Llama and Gemma 2 loading, CPU float32, checked q/v LoRA targets |
| `tokipona_torch/pilot.py` | CPU-only supervised pilot, loss/RAM/time logs, validation, saved adapter and before/after generations |
| `notebooks/01_instruction_pilot.ipynb` | Interactive data, chat, token, masking, baseline, training and comparison cells |
| PDF preparation | Extracted pages, source sections, grouped splits, draft and reviewed pilot examples |
| Reinforcement learning | Separate future stage; not implemented |

Response-only labels mask prompt tokens and padding with `-100`. Only the final assistant answer is supervised, including its end marker. The CPU pilot rejects truncation or a missing supervised end marker. The general CLI retains legacy full-sequence loss and raw Gemma response detection; use structured `messages` for SmolLM2.

## Start the instruction pilot

Use the existing CPU PyTorch environment. Install notebook support when network access is available:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
```

Open `notebooks/01_instruction_pilot.ipynb` in VS Code and select the project's `.venv` interpreter as its kernel. The notebook is unexecuted and does not claim results on the book. The first tokenizer/model load downloads `HuggingFaceTB/SmolLM2-360M-Instruct` unless it is cached. For an offline copy, set `config.model` to a complete local Hugging Face checkpoint directory.

The same experiment can run without a notebook kernel:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.pilot
```

Defaults: CPU float32, 4 CPU threads, batch size 1, 256-token sequences, 10 optimizer steps, rank-4 LoRA on q/v projections in the last 4 layers. Only the reviewed 7 training examples update weights; the 3 validation examples guide development. Final test data is never opened. This is a mechanics experiment, not enough data to demonstrate useful improvement.

Outputs in `runs/smollm2-pilot-001/`:

- `token_inspection.json`: rendered chats, token pieces, IDs, attention masks, labels, supervised target counts and EOS/truncation checks.
- `loss.csv`: step, example, training loss, periodic validation loss, elapsed seconds and process RAM.
- `before_after.json`: fixed greedy generations before and after tuning, with references and development split labels.
- `run.json`: settings, model revision when available, dependency versions, dataset hashes, parameter counts and validation results.
- `adapter/`: PEFT adapter weights and tokenizer.

Choose a new output path for another run (`--output runs/smollm2-pilot-002`). The runner refuses to overwrite a nonempty run directory. Loss is shifted next-token cross-entropy on answer tokens; validation NLL is weighted by the number of supervised tokens. It is not a reward function.

See [pilot source review](doc/pilot_review.md) for the review scope and dataset limitations.

## Local environment baseline

Inspection on 22 November 2026 found:

| Dependency | Project `.venv` |
|---|---|
| Python | 3.14.2 |
| PyTorch | 2.15.0+cpu |
| Transformers | 4.57.6 |
| PEFT | 0.18.0 |
| Accelerate | 1.12.0 |
| SentencePiece | 0.2.3 |
| PDF extraction / notebook support | `pypdf`, `ipykernel` and `notebook` were absent |

PyTorch, Transformers, PEFT and Accelerate imported successfully. A CPU tensor operation succeeded and `pip check` reported no broken requirements. This verifies basic environment operation, not a completed model-training run.

The default shell `python` resolves to `C:\Python314\python.exe`, where PEFT was not available. Use the project interpreter explicitly:

```powershell
.\.venv\Scripts\python.exe -c "import sys, torch, peft; print(sys.executable); print(torch.__version__); print(peft.__version__)"
.\.venv\Scripts\python.exe -m pip check
```

In VS Code, select **Python: Select Interpreter** and choose:

```text
C:\Development\Genrep\tokipona-pytorch\.venv\Scripts\python.exe
```

Select that same environment as the notebook kernel once kernel support is installed. The active VS Code interpreter was not independently confirmed during inspection.

`requirements.txt` declares Transformers/PEFT and process-memory inspection. PyTorch is already installed in this project environment; install a CPU build separately for a fresh environment. `requirements-notebook.txt` adds kernel support and notebook validation. PDF extraction remains a separate dependency and is not needed to train on the existing JSONL. `requirements-cuda.txt` belongs to the earlier GPU workflow and is not used for this experiment.

## Dataset status and policy

No original `train.jsonl`, dataset, PDF, notebook or model weights were found during the initial inspection. The original `train.jsonl` may exist elsewhere; its location still needs to be supplied or identified. Missing data must not be treated as recovered. The subsequent book preparation below creates a new dataset; it does not recover the original one.

The existing `.gitignore` excludes `.venv/`, `data/`, `runs/`, `models/`, Python caches and GGUF files. Keep source PDFs and generated datasets under `data/` so they remain local by default.

Planned layout:

```text
data/
  source/          English PDF
  extracted/       Page text and extraction metadata
  instructions/    Reviewed examples with provenance
  splits/
    train.jsonl
    valid.jsonl
    test.jsonl
notebooks/         Interactive inspection notebook
runs/              Adapters, loss logs and comparison outputs
models/            Local base or merged checkpoints
```

Each generated example should carry the source document, page or passage identifier, and task type. Answers must be supported by the source; extraction alone does not create reliable question/answer pairs. Review the extracted text and generated examples before training. Scanned PDFs may require a separate OCR step.

Use distinct datasets with distinct purposes:

| Split | Purpose |
|---|---|
| Training | Updates adapter weights |
| Validation | Guides experiment settings and checkpoint selection |
| Final test | Reserved for final evaluation after settings are fixed |

Split by source passage or section **before** generating related questions. Keep overlapping passages, duplicates and paraphrases in the same split. Record the split seed, source membership and counts. The current ordered 90/10 splitter does not provide these protections or produce a final test set.

## Summary plan

1. **Prepare the CPU environment.** Resolve VS Code/Pylance to the project interpreter, add PDF and notebook dependencies, and explicitly use CPU execution. Avoid automatic GPU selection and CUDA quantization. Begin with float32, batch size 1 and short sequences; measure runtime and RAM before scaling.
2. **Adapt model loading and chat formatting.** Support `HuggingFaceTB/SmolLM2-360M-Instruct`, use its tokenizer chat template, preserve supported system messages, and verify the LoRA target modules. Do not reuse literal Gemma turn markers for SmolLM2.
3. **Prepare the English PDF dataset.** Extract page text, inspect extraction quality, group source passages into train/validation/test splits, then create and review instruction examples with provenance.
4. **Make tokenization and masking visible.** Show the original example, rendered chat, token IDs, decoded token pieces, attention mask and labels. Identify prompt, answer and padding tokens; explain `-100` and the shifted next-token prediction used by causal language models. Check whether truncation removes answer tokens or the end-of-answer marker.
5. **Run an observable supervised fine-tuning experiment.** Record baseline generation on fixed development prompts, train a small LoRA adapter with response-only loss, and log training loss, validation loss, supervised token counts, trainable parameter counts, settings and elapsed time. Start with a short smoke run before a longer experiment.
6. **Compare and evaluate.** Generate again with the same prompts and decoding settings; display before/after answers side by side. Use validation results while developing. Evaluate the untouched final test set only after the configuration is fixed. Lower training loss alone is not evidence of improved instruction following.
7. **Consider reinforcement learning separately.** Start only after the supervised baseline is understood. Define a reward function, its inputs, scoring rules and limitations, and separate reward-training data from evaluation data. Supervised response loss is not a reward function; the existing training command does not perform reinforcement learning.

The notebook should expose these steps as separate cells so data preparation, encoding, baseline generation, training and evaluation can be inspected independently. Save the seed, model revision, dependency versions, dataset identifiers and generation settings with each run.

## Existing command-line interface

The main CLI defaults to SmolLM2 and CPU, while retaining legacy Gemma support. For the observable book experiment, prefer `python -m tokipona_torch.pilot`.

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch --help
.\.venv\Scripts\python.exe -m tokipona_torch train --help
.\.venv\Scripts\python.exe -m tokipona_torch generate --help
```

- `split`: ordered 90/10 JSONL split; retained for the legacy workflow.
- `train --loss all`: full-sequence continuation training.
- `train --loss response`: supervise the final answer with the prompt retained as context.
- `generate`: generate from a base model or a PEFT adapter; greedy decoding by default.
- `merge`: merge an adapter into a full Hugging Face checkpoint.

Training and generation now default to `--device cpu`; omit `--four-bit` for this CPU experiment. The default model is `HuggingFaceTB/SmolLM2-360M-Instruct`. Raw continuation training is available but is not a prerequisite for the planned instruction-tuning experiment starting from an instruction model.

## Verification scope

The inherited README reported a synthetic CPU smoke test using a tiny randomly initialized Gemma 2 checkpoint, covering splitting, labels, training, validation, resume, adapter generation and merged generation. That historical test was not rerun during the current inspection, and no test suite is present in this folder.

Six offline checks exercise system messages, final-answer masking, real EOS versus padding, truncation and draft rejection, shifted cross-entropy, LoRA updates with frozen base weights, PDF discretionary-hyphen cleanup, and a complete tiny CPU pilot including adapter reload. They use a synthetic tokenizer with the published SmolLM2 chat-template structure and a randomly initialized tiny Llama, not the real SmolLM2 vocabulary or weights. The real tokenizer and locally downloaded model have also been used for CPU training. Reports below distinguish mechanics checks from observed model behavior. GGUF/Ollama export is deferred until the supervised experiment is working and understood.

## Living by the Code: first preparation pass

The uploaded 520-page book was extracted through the uploaded-document text service. Text was returned for 450 pages; 70 pages returned no text and need visual review before assuming they are blank. The original PDF could not be downloaded locally, and installing `pypdf` failed because network name resolution was unavailable. This pass does not use local PDF parsing or OCR.

- `data/extracted/living_by_the_code/pages.jsonl`: all 520 page records, preserving original extraction text and explicit no-text status.
- `catalog/living_by_the_code.json`: table-of-contents section boundaries. Printed Arabic page numbers map to PDF pages by adding 18.
- `scripts/prepare_book.py`: standard-library preparation script; cleans discretionary hyphens and common running headers without changing the raw records.
- `data/prepared/living_by_the_code/sections.jsonl`: 41 interviews and 10 Further Reading sections, with contributor and page metadata. Further Reading contributors remain unset pending review.
- `data/prepared/living_by_the_code/manifest.json`: source checksum, extraction limitations, seed and split membership. Each interview and its following Further Reading stay together: 33 interview groups for training, 4 validation, 4 final test.
- `data/instructions/living_by_the_code/pilot.draft.jsonl`: 10 assistant-authored paraphrased examples grounded in source pages. These remain **unapproved drafts**. Separate assistant-reviewed copies are available in `data/instructions/living_by_the_code/reviewed/train.jsonl` (7) and `valid.jsonl` (3).
- `data/prepared/living_by_the_code/drafts/`: separate draft files assigned using the source manifest. An empty test draft file is intentional; final test source groups are reserved for later evaluation preparation.

Rebuild sections and assign draft examples with:

```powershell
.\.venv\Scripts\python.exe scripts/prepare_book.py
```

The script checks complete page-record coverage, unique draft IDs, contributor identity and cited-page membership. Human review must still check answers against the cited pages, extraction quality, and near-duplicate content across groups. Source-level grouping alone cannot prevent repeated ideas across interviews. Advice is attributed to its speaker; historical technology predictions should not become unqualified present-day recommendations.

Raw book text and generated examples remain in ignored `data/`; only preparation code, metadata and documentation are tracked. The assistant reviewed the pilot against its cited source pages; see `doc/pilot_review.md`. Keep the draft unchanged and edit reviewed copies deliberately. `scripts/prepare_book.py` rebuilds source sections and draft assignments, not the reviewed examples. A larger dataset still needs further review. The training implementation accepts SmolLM2. Subsequent supervised runs and the saved book-assistant starter adapter are documented below.

Run the offline verification suite with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Architecture and chat-template references: [model config](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct/blob/main/config.json) and [tokenizer config](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct/blob/main/tokenizer_config.json). The runtime loads the actual model tokenizer; the offline fixture does not substitute for it.

## Learning reports

- [01: First supervised pilot](doc/reports/pilot_001_review.md): training completed; generated validation answers were unchanged.
- [02: Source-context controls](doc/reports/pilot_002_context_control.md): compare longer output, explicit instructions and supplied passages without training.
- [03: Training with source passages](doc/reports/pilot_003_context_training.md): completed run `smollm2-context-003`; validation loss 2.64823 to 2.62605, with no clear substantive validation-generation improvement.
- [04: Expanded training and missing evidence](doc/reports/pilot_004_expanded_training.md): completed `smollm2-expanded-001` with 50 training and 12 validation examples. Loss fell 2.72935 to 2.64784, but the frozen assistant-review rubric found one regression and no improved pass/fail outcomes. Missing-evidence responses remained incorrect on 4/4 validation questions.
- [05: Training-set refusal diagnostic](doc/reports/pilot_005_training_abstention.md): the same adapter also failed all 10 missing-evidence training prompts. Loss on the correct refusal targets decreased 5.64%, but generated behavior did not become reliable. This is not solely a held-out transfer failure.
- [06: Fitting one refusal example](doc/reports/pilot_006_single_refusal_fit.md): a fresh adapter trained 200 times on one unchanged training example. A correct refusal first appeared at observation 100; the exact target appeared at observations 175 and 200. Loss fell 2.17598 to 0.05110. Saved-adapter reload reproduced the result. This demonstrates fitting of one prompt, not generalization.
- [07: Refusal transfer and answerable controls](doc/reports/pilot_007_refusal_transfer_controls.md): read-only evaluation of that adapter. It handles 2/3 rewordings and 1/4 other missing facts, but falsely refuses one answerable question. Local transfer is uneven; broader evidence checking is not established.

The corrected context dataset is `data/instructions/living_by_the_code/context_reviewed_v2/`. Prepare it with `python -m scripts.prepare_context_pilot`. Full examples reach 601 tokens, so use the recommended 640-token sequence limit. The desired answers and interview-level splits are preserved. The preparation script will not overwrite a modified dataset.

The expanded dataset is `data/instructions/living_by_the_code/expanded_context_v1/`, built by `python -m scripts.prepare_expanded_pilot` from assistant-reviewed local specifications. It contains 40 answerable and 10 unanswerable training items across 10 source excerpts, plus 8 answerable and 4 unanswerable validation items across four held-out contributors. Questions sharing an excerpt are correlated; this is not 62 independent passages. Final-test interviews remain unused.

Settings and data hashes are fixed in `protocols/expanded_pilot_protocol.json`. Review criteria are in `doc/evaluation_rubric_v1.md`. The completed run has `review_before.json`, `review_after.json`, `review_summary.json` and `review_details.csv`, in addition to the adapter and ordinary logs. The review summary can be rebuilt with `python -m scripts.summarize_review`; this aggregates explicit assistant judgments and does not automatically judge answer text.

The CPU runner accepts `--eval-every` (default 5); the expanded experiment uses 25. Saved comparisons now include generation token counts, end-token and output-limit status. Every validation example is compared, plus two training examples.

The single-example fitting diagnostic uses `protocols/single_refusal_protocol.json` and `python -m scripts.fit_single_refusal`. It is separate from the train/validation pilot and never opens validation or final-test examples. Interval checkpoints include optimizer/RNG recovery material, but there is no automatic resume command. Inspect the saved trajectory with `notebooks/02_single_refusal_fit.ipynb`; that notebook only reads artifacts and does not start training.

## Book assistant v1: reviewed dataset preparation

The next pipeline uses interview questions and answers from the prepared book source. [Step 2](doc/book_assistant_v1_step_02_qa.md) exports 477 **unapproved candidates** across the existing source splits. Structural checks and dialogue-boundary review are separate from approving training targets.

[Step 3](doc/book_assistant_v1_step_03_chat.md) prepares a reviewed **starter set** at `data/book_assistant_v1/chat_v1/`: 17 training chats (13 answerable, 4 missing evidence) and 8 validation chats (6 answerable, 2 missing evidence). Three problematic candidates are repaired into five source-grounded examples. Advice is attributed, evidence has exact page offsets, and all 25 chats fit within 512 tokens with complete response labels and EOS. Most book candidates still require review. Final-test groups remain reserved; no new model training occurs in this preparation step.

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_book_chat_v1
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_book_chat_v1.py -v
```

Inspect source text, targets, and actual token masks with `notebooks/03_book_chat_dataset.ipynb`. The explicit review specification is `protocols/book_assistant_v1_chat_review.json`; the builder records source and tokenizer hashes and refuses changed outputs. These local book data and model assets are ignored by Git and are required to rebuild. The completed CPU supervised run on this fixed starter set is documented below; broader reviewed coverage remains pending.

[Step 4: CPU supervised training completed](doc/book_assistant_v1_step_04_training.md). The fresh adapter is saved at `runs/book-assistant-v1-sft-001/adapter/`. It trained for 51 updates (3 passes over 17 examples), taking 159.74 seconds, with maximum sampled process RSS of 1,961.6 MiB. Full training loss fell from 1.89407 to 1.87306 and validation loss from 2.05521 to 2.04228. One career-transition contradiction was corrected; missing-evidence hallucinations persisted. Saved-adapter reload reproduced validation loss and one fixed generation. Inspect `notebooks/04_book_sft_results.ipynb`. This is supervised LoRA training; reinforcement learning and final-test evaluation have not occurred.
