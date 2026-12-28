# Mellum2 Instruct | 30-book training run

This is a private dataset. Keep it on authorized machines. It contains book excerpts and previous training material. No weights or SMTP settings are included.

## Scope

The source is the completed SmolLM2 lineage ending at decoding-llms-incremental-v1-001. The first stage was a fresh eight-book merge. The correction stage added nine corrections and 32 replay records. The next 22 stages each added one book. Older abandoned branches and unrelated experiments are outside that lineage.

For all 24 stages, the builder checks the completion record, adapter hash against the next run's parent or the recorded final hash, and dataset manifest hash. It checks the training files against the original output hashes. For corrections it checks the 192 recorded draws against the progress log, confirms coverage, checks replay content against the base, and records fresh file hashes. The historical artifacts do not independently authenticate each correction's text.

| Content | Count |
|---|---:|
| Original training file rows including replay | 9,564 |
| Historical updates across runs | 21,549 |
| Unique message sequences retained | 4,657 |
| Additional grounded examples | 196 |
| Training examples | 4,853 |
| Held-out validation examples | 1,025 |
| Reserved final tests | 609 |

Each historical training conversation carries all of its previous stage and row identifiers. Each appears once per epoch. This preserves content and changes the original weighting and order. The pilot adds 98 grounded Q&A, 59 quotation exercises and 39 insufficient-evidence examples. These have automated evidence filters, without a full human review. Use the original held-out validation and test sets for this run. All 30 books have training and validation data. Ten have dedicated final tests. The 609 include the last book's 68 reserved prompts. Do not interpret the earlier inference challenges as unseen evaluation after training on the full corpus.

The trainer checks SHA-256 digests for the three splits, row counts, distinct books, source groups, normalized prompts and IDs. It never trains on held-out data or uses final tests for adapter selection. The archived 196-example pilot is a separate dataset. The repository builder is scripts.prepare_mellum2_full and needs the original project artifacts.

## GPU host

For Linux on Runpod use [the Runpod workflow](runpod.md) and its dedicated archive. The PowerShell instructions below describe the older Windows GPU ZIP.

Extract the ZIP. Open PowerShell in the extracted folder. Create an isolated Python environment and install a CUDA-enabled PyTorch build matching the GPU drivers. Install recent Transformers with native Mellum support, PEFT, Accelerate and bitsandbytes. The first run needs Hugging Face access to JetBrains/Mellum2-12B-A2.5B-Instruct or a populated cache.

~~~powershell
python -m pip install -U "transformers>=5.12,<6" peft accelerate bitsandbytes
python -m scripts.train_mellum2
python -c "import torch, transformers; print(torch.cuda.is_available(), torch.cuda.is_bf16_supported(), transformers.MellumForCausalLM)"
.\Start-Mellum2.ps1
~~~

The launcher tries a one-update NF4 QLoRA check first and proceeds to a fresh one-epoch run only on success. Use -BF16 on a larger GPU to use a frozen BF16 base instead. Neither path has been verified on CUDA. Four-bit quantization may leave MoE expert tensors uncompressed. A 16 GB GPU may run out of memory. The older Windows archive tests four samples. The new Runpod workflow tests the eight longest samples and verifies resume.

The model uses rank 8 on q_proj and v_proj, learning rate 0.00005, batch size one, accumulation four and 2,048 tokens maximum. It supervises the assistant response only. One full epoch is 1,214 optimizer updates. The trainer checks for finite losses and a nonzero first gradient. It records validation loss before and after the epoch, training metrics, model revision, package versions, dataset hashes and peak allocation. The older archive snapshots adapters every ten steps. The current repository trainer saves a rolling optimizer checkpoint after every update. No existing models are overwritten.

