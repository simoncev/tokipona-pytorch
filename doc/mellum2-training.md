# Mellum2 Instruct | GPU training pilot

This is a private research dataset. It includes book passages. Keep the archive on authorized machines. No model, SMTP credentials, server configuration or runtime installation is included.

## Status

Prepared only. No training or download has been started. The target is JetBrains/Mellum2-12B-A2.5B-Instruct from Hugging Face. The Ollama files remain inference baselines. The pilot trains a new rank-8 LoRA adapter on attention query and value projections. It uses a frozen BF16 base, one GPU, 2,048-token examples, batch size one, four accumulated examples per update, and a learning rate of 0.00005. One epoch has 49 updates. Use a BF16-capable CUDA GPU with generous memory, preferably 48 GB for the first trial. Actual peak usage is unmeasured.

## Dataset

| Split | Q&A | Quote completion | Missing evidence | Total | Books |
|---|---:|---:|---:|---:|---:|
| Training | 98 | 59 | 39 | 196 | 20 |
| Validation | 20 | 36 | 14 | 70 | 14 |
| Final test | 2 | 30 | 8 | 40 | 2 |

The builder selects approved training cards, finds the anchor on the source page or EPUB section, and supplies five excerpts. If the existing response has weak word overlap, a long enough anchor can provide an exact ten-word completion instead. Negative cases remove the target evidence under an explicit phrase condition. Such cases measure evidence availability, not general factual abstention. Source locations and card groups are separated across splits. Earlier pilot, challenge and new evaluation pages are excluded. Overlap checks cannot guarantee semantic support for paraphrases. Review them before scaling up.

The test set is weighted toward quotation and covers only two books. Reserve it until adapter selection is finished. The training script validates split structure but never passes final test examples through the model. Use the separate arithmetic and attribution evaluation for reasoning. One completed Instruct response cited S1 correctly but returned 21 instead of 23 for 36-bit addresses with 8192-byte pages. Remaining paired cases are pending.

## Running on the GPU host

Use a clean Python environment with a CUDA-enabled PyTorch build for the GPU host. Install recent Transformers with native Mellum support, PEFT and Accelerate in that environment. Avoid reusing the older SmolLM2 environment. The first training invocation needs access to the Hugging Face checkpoint or a populated cache. Run from the extracted directory or the repository root.

~~~sh
python -m scripts.train_mellum2 --data runs/mellum2-grounded-v1
python -m pip install -U "transformers>=5.12,<6" peft accelerate
python -c "import torch, transformers; print(torch.cuda.is_available(), torch.cuda.is_bf16_supported(), transformers.MellumForCausalLM)"
python -m scripts.train_mellum2 --data runs/mellum2-grounded-v1 --train --steps 1 --out runs/mellum2-smoke
~~~

Inspect runs/mellum2-smoke/metrics.jsonl for a nonzero gradient, finite losses and peak allocation. The smoke check uses four training and four validation examples. If successful, start a fresh run.

~~~sh
python -m scripts.train_mellum2 --data runs/mellum2-grounded-v1 --train --out runs/mellum2-instruct-v1
~~~

The run writes metadata and dataset hashes in run.json, step losses and validation metrics in metrics.jsonl, adapter snapshots every ten updates, the final adapter and tokenizer. Snapshots omit optimizer state. Each run requires a new output path. The trainer rejects overlong examples instead of clipping answers. If necessary, increase --max-length within GPU capacity.

## Local reproducibility

The full repository provides scripts.prepare_mellum2 for rebuilding from private sources, and scripts.evaluate_mellum2_grounding for the separate Ollama experiment. The portable archive includes only the standalone trainer, these instructions and the generated splits. The actual Mellum2 tokenizer, GPU memory requirements and gradient updates remain unverified.
