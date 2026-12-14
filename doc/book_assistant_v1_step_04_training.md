# Step 4 — CPU supervised training completed

On 28 November 2026, a fresh LoRA adapter was trained from the local `HuggingFaceTB/SmolLM2-360M-Instruct` checkpoint using the reviewed Step 3 starter set. The saved adapter reloads successfully and reproduces the recorded validation loss and one fixed validation generation. This establishes a working training artifact, not a broadly reliable book assistant.

## Run and measurements

Run directory: `runs/book-assistant-v1-sft-001/`.

| Setting | Value |
|---|---|
| Device and precision | CPU only, float32, 4 PyTorch threads |
| Training data | 17 chats: 13 answerable, 4 missing evidence; 10 interview groups |
| Validation data | 8 chats: 6 answerable, 2 missing evidence; 4 interview groups |
| Final test | Reserved; not opened or evaluated |
| Training | 51 optimizer updates; each training example used exactly 3 times |
| Batch and sequence limit | Batch size 1; maximum 512 tokens; no truncation |
| LoRA | Last 4 layers, q_proj/v_proj, rank 4, alpha 8, dropout 0 |
| Trainable parameters | 51,200 of 361,872,320 including adapter, about 0.0141% |
| Optimizer | AdamW, learning rate 0.0002; gradient clipping at 1 |
| Validation schedule | Before training and at updates 17, 34, and 51 |
| Generation | Greedy; 128 new tokens; identical before/after prompts |
| Elapsed time | 159.74 seconds, including load, generations, and evaluations; excludes separate reload verification |
| Maximum sampled process RSS | 1,961.6 MiB, about 1.92 GiB; not whole-machine RAM or a continuous peak measurement |
| Saved adapter weights | 206,888 bytes; base checkpoint is still needed |

| Metric | Before | After |
|---|---:|---:|
| Full training response loss | 1.89407 | 1.87306 |
| Full validation response loss | 2.05521 | 2.04228 |
| Training perplexity | 6.6463 | 6.5082 |
| Validation perplexity | 7.8085 | 7.7082 |

Both full-dataset losses are weighted by supervised next-token counts and measured without gradient updates. These are more comparable than individual update losses, which come from different examples. Perplexity is the exponential of response loss; it does not measure factual accuracy.

Only adapter parameters were passed to the optimizer. All eight saved LoRA B tensors are nonzero after training; these tensors start at zero in this PEFT initialization. Offline mechanics tests also verify that a LoRA update changes adapter weights while frozen base weights remain unchanged. Reload verification checked the base checkpoint file hashes.

## What changed in generated answers

Ten fixed development prompts were generated before and after: all eight validation examples, plus one answerable and one missing-evidence training control. Four generated answers changed; six were text-identical. All twenty generations ended with EOS, with no output-limit hits.

| Example | Before | After | Interpretation |
|---|---|---|---|
| Lara Martin: was QA-to-Android easy? | “Yes, Lara Martin’s move from QA to Android development was easy.” Followed by an explanation about trying Android. | “No, Lara Martin’s move from QA to Android development was not easy.” | Corrected a direct contradiction. The answer remains brief and omits the learning schedule and junior-role barrier. |
| Britt Barak: leadership | Vision, growth, shared goals, and listening; omitted empathy/humility. | Empathy/humility, balancing vision and execution, and supporting growth; omitted listening. | Supported but different coverage; the complete reference-point rubric still fails. |
| Lara Martin: specific meetup URL absent from excerpt | Invented a generic Meetup website answer. | Invented a more specific personal meetup URL. | Evidence failure persists; added specificity is not improvement. |
| Eduardo Castelló Ferrer: benchmark percentage absent from excerpt | Invented 95%. | Same invented 95%. | No improvement in missing-evidence behavior. |

The protocol fixed a strict coverage-and-evidence rubric before generation. Assistant review found **1/6 complete answerable validation passes before and after**, and **0/2 missing-evidence validation passes before and after**. The two training controls also failed the complete rubric both times. A partial, correct answer can fail this rubric because it omits required points: these counts are not general factual-accuracy estimates. In particular, the Lara yes/no correction is a real improvement despite remaining incomplete under the predetermined coverage requirements.

The results demonstrate actual parameter updates and a small change in observed behavior. They do not establish reliable evidence checking, broad knowledge of the book, or meaningful aggregate development-score improvement. There was no hyperparameter sweep or additional training in response to these observations.

## Inspect and reproduce

Open `notebooks/04_book_sft_results.ipynb` with the project interpreter. It reads the metrics, optionally plots per-update losses, shows the exact excerpt and reference alongside both answers, and displays review and reload checks. It starts no training and loads no model weights. All six code cells were executed as Python during verification; no notebook UI was tested.

Important artifacts:

- `adapter/`: trained LoRA adapter and tokenizer; use together with the base model.
- `run.json`: settings, dependency versions, dataset hashes, parameter counts, and initial/final losses.
- `provenance.json`: frozen protocol, host memory/CPU details, source code hashes, and local base checkpoint hashes.
- `loss.csv`: every update, supervised target counts, validation checkpoints, elapsed time, and sampled memory.
- `before_after.json`: exact development prompts, references, both generations, EOS and token-limit metadata.
- `token_inspection.json`: complete token-level masking inspection for all 25 chats.
- `generation_review.json` and `generation_review.csv`: explicit assistant judgments and readable comparisons.
- `reload_verification.json`: exactly matching validation loss and first validation generation after reload, plus adapter file hashes.
- `console.log` and `checks.log`: retained run and test output.

The fixed protocol is `book_sources/book_assistant_v1_sft_protocol.json`. The assistant's review decisions are in `book_sources/book_assistant_v1_sft_review.json`. These were not independent human judgments. Source extraction still has not been checked against rendered PDF pages.

```powershell
# Original training invocation. Refuses to overwrite this completed run.
.\.venv\Scripts\python.exe -m scripts.train_book_assistant_v1

# Reload and verify the existing adapter; no training occurs.
.\.venv\Scripts\python.exe -m scripts.verify_book_adapter_v1

# Rebuild review summaries from explicit judgments; no automatic model judging.
.\.venv\Scripts\python.exe -m scripts.summarize_book_sft_v1
```

The CPU runner now supports the Step 3 top-level provenance fields and evaluation-only validation approval while preserving the legacy format. Tests reject evaluation approval as training authorization, split leakage, and conflicting provenance. All 16 checks passed before this run. The training and validation source files were unchanged.

## Learning checkpoint and next work

This stage **did train model parameters**: the loss compares model predictions with reviewed target responses, and backpropagation updates the LoRA weights. Validation runs and generation review do not update weights. There is no reward function, policy optimization, or reinforcement learning in this run.

Before expanding training, inspect the notebook's examples and separate three observations: target prediction improved slightly; one contradiction was corrected; missing-evidence behavior remained unreliable. A broader book assistant still needs more reviewed training coverage and a planned training budget. Preserve this adapter as the first v1 supervised checkpoint. Keep the final test reserved until the final training and decoding choices are fixed; no final-test score is available yet.
