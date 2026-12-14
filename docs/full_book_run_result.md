# Full interview corpus — verified training and local delivery

The run `book-assistant-full-001` completed one CPU supervised epoch over **742 training examples** from all 33 training interviews. The **94 validation examples** remained separate. Final-test interviews were not opened or evaluated.

| Measurement | Result |
|---|---:|
| Completed optimizer updates | 742 |
| Trainable LoRA parameters | 204,800 |
| Initial validation loss | 0.482553 |
| Final validation loss | 0.152802 |
| Maximum sampled process RSS | 2026.2 MiB |
| Fixed validation generations compared | 8 |
| Changed generated answers | 7 |
| After-training answers reaching the 128-token cap | 0 |

These validation losses average per-example response losses, unlike the old pilot's token-weighted metric. Many tasks quote supplied text, so lower loss is not evidence of closed-book recall or broad reasoning. Changed answer text is not automatically an improvement. No automated correctness score is claimed here.

The dataset contains 426 attributed source-quotation tasks, 192 automatically screened natural interview Q/A quotation tasks, 107 narrow checksum/commit absence controls, and 17 existing assistant-reviewed starter tasks. Tasks reuse source text and are correlated. Ambiguous Q/A, five quarantined fragments, no-text PDF pages, front matter, and unattributed Further Reading essays remain excluded. Automatic checks are not independent human semantic review.

Connection interruptions were recovered from checkpoints 100 and 500, including optimizer and RNG state. Previously unsaved updates were repeated; recovered step-120 and step-510 losses and gradient norms matched their original observations. Heartbeat and duplicate-writer checks were added to recovery. Recent recovery checkpoints and the original starter adapter are stored separately from this final adapter.

## Answer quality: assistant review

The fixed, strict reference-point rubric found 1/6 complete answerable validation passes before and after training, and 0/2 missing-evidence passes before and after. These judgments assess coverage and evidence fidelity, not general accuracy; a brief correct answer can fail for omitted points. The reviewer was the assistant, not an independent human evaluator.

The model still asserts that an absent URL is supplied, invents a benchmark of 95.5%, and repeats the false statement that Lara Martin's difficult transition was easy. Some answers improve in coverage or remove extra wording, but aggregate rubric passes do not improve. Lower quotation-heavy validation loss has not produced reliable evidence checking. See `generation_review.json` for every decision and its reason.

The same retrieved public-speaking question was also tested through both local engines. Both mention user groups and meetups; the Ollama Q8_0 answer quotes the supplied advice. That successful example does not override the failures above.

## Verified artifacts

- `runs/book-assistant-full-001/adapter/`: the full-run LoRA adapter and tokenizer; requires the original base checkpoint.
- `runs/book-assistant-full-001/before_after.json` and `comparisons.csv`: exact prompts, references, generated answers, and output-cap status.
- `runs/book-assistant-full-001/reload_verification.json`: adapter reload reproduced a recorded generation.
- `models/tokipona-book-v1/`: merged Safetensors checkpoint, Q8_0 GGUF, export hashes, and Modelfile.
- `runs/book-assistant-full-001/delivery.json`: both local engines answered the same retrieved question, and Ollama reported zero VRAM usage.
- `notebooks/05_full_book_results.ipynb`: read-only inspection of data scope, training progress, and generations.

GGUF quantization and different inference kernels can change wording. Exact parity between the engines is not asserted. Direct Safetensors import failed on this Windows Ollama installation because it requested a missing MLX library; the GGUF route was tested successfully. No model was published remotely.

## Use the model

From the project directory:

```powershell
# Interactive local PyTorch model with automatic book-excerpt retrieval
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli

# The same source-grounded chat flow through Ollama
.\.venv\Scripts\python.exe -m tokipona_torch.book_chat_cli --backend ollama

# Ollama directly; this command does not attach the book index
ollama run tokipona-book-v1
```

Enter `/exit` to leave the Python chat. Each question selects its own evidence independently. Check answers against the contributor and PDF-page citations shown. Training does not replace source retrieval. A final-test score is still pending; this run is supervised LoRA training, with no reinforcement-learning stage.

See [full scope and recovery instructions](full_book_training_and_chat.md).
