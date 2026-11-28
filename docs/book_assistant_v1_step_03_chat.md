# Step 3 — Reviewed source-grounded chat dataset

Prepared on 28 November 2026. This step creates a **reviewed starter dataset**, not a complete book-wide dataset or a trained model.

| Split | Answerable | Missing evidence | Total | Interview groups |
|---|---:|---:|---:|---:|
| Training | 13 | 4 | 17 | 10 |
| Validation | 6 | 2 | 8 | 4 |
| Final test | Reserved | Reserved | Not exported here | 4 reserved |

The 25 chats use 19 selected excerpts. A missing-evidence question shares its excerpt with an answerable control, so these are correlated examples. They are not 25 independent passages. The original 33/4/4 interview partition is preserved; only 10 training interviews contribute to this starter set. Most of the 477 extracted candidates remain unapproved. Validation contributors have already been used during previous development and are not an untouched final benchmark.

## What changed

The 14 pairs accepted for dialogue boundaries in Step 2 now have explicitly reviewed questions, selected evidence, and attributed paraphrased answers. Three held candidates were repaired into five examples:

- Ellen Shapiro: separate the company-origin reply from the later portfolio reply; exclude the decorative teaching quote.
- Lara Martin: separate biology-to-QA from QA-to-Android; exclude the decorative quote between them.
- Huyen Tue Dao: exclude the trailing quote about “rockstar” listings from the reply about asking questions.

The selected excerpts have exact page offsets and page checksums. The repair does not rewrite or approve the original frozen candidates. Excerpts can be shorter than the original answers; the questions and targets are deliberately scoped to the evidence actually supplied. Targets describe the contributor's views rather than having the model claim the contributor's personal experiences.

Six missing-evidence questions request details absent from their specific excerpts: an issue tracker, podcast episode, code-analysis tool, workshop date, meetup URL, or benchmark accuracy. Their target is “The supplied excerpt does not provide that information.” This is a local evidence judgment, not a claim that the entire book lacks those details.

The reviewer was the assistant. This is not independent human approval, bibliographic verification, or comparison with rendered PDF pages. Historical accounts are attributed; their statements are not presented as verified current recommendations.

## Files and reproducibility

- `book_sources/book_assistant_v1_chat_review.json`: explicit excerpt anchors, rewritten questions, targets, and repair notes.
- `scripts/prepare_book_chat_v1.py`: checks the Step 2 candidate hashes, reconstructs exact evidence offsets, preserves split membership, applies the real local tokenizer, and rejects invalid masks or truncation.
- `data/book_assistant_v1/chat_v1/train.jsonl`: 17 training chats.
- `data/book_assistant_v1/chat_v1/validation.jsonl`: 8 validation chats, marked for validation use.
- `data/book_assistant_v1/chat_v1/review_examples.csv`: full readable questions, excerpts, targets, and token counts.
- `data/book_assistant_v1/chat_v1/token_audit.jsonl`: per-example length and response-mask checks.
- `data/book_assistant_v1/chat_v1/manifest.json`: source/specification/tokenizer/output hashes, split groups, counts, and limitations.
- `notebooks/03_book_chat_dataset.ipynb`: inspect real examples and individual token labels without starting training.

Run from the repository root using the project interpreter:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_book_chat_v1
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_book_chat_v1.py -v
```

Identical rebuilds preserve output bytes. A changed existing output causes an error; use a new dataset version for revisions. Book text and generated examples remain in ignored `data/`, so the tracked specification requires the local prepared source assets to rebuild.

## Tokenization and loss

With the actual SmolLM2 tokenizer, complete chats contain **158–419 tokens**, within the **512-token limit**. All 25 retain the full target and supervised end-of-answer marker; none is truncated. The system instruction, source excerpt, question, and assistant header have labels `-100`. The response, `<|im_end|>`, and the chat template's trailing newline contribute to loss. These examples are unpadded at export; batching must mask any added padding separately, as the existing training code does.

The causal model predicts each target token from the preceding tokens. Training will compare those predictions with the reviewed response tokens using cross-entropy. The supplied excerpt remains visible context even though its own tokens are masked from loss. Token-mask checks prove the encoding is correct; they do not prove a model will answer well.

Verification completed: three dataset integration tests passed (hashes, exact source reconstruction and split membership, full response labels and compatibility with both training/validation loaders). The four existing interview-boundary tests also passed. An identical builder rerun preserved all dataset bytes. All six notebook code cells executed successfully as Python using the actual local tokenizer; rich display falls back to text when IPython is unavailable. No notebook server or interactive UI was tested.

## Next step

Run a fresh CPU LoRA supervised training smoke run using these fixed files, a 512-token sequence limit, and response-only loss. Record baseline and after-training generations on identical development prompts, loss, elapsed time, and RAM. This small set can verify learning and generation behavior; a useful broad book assistant still requires expanding the reviewed coverage and evaluating a fixed final test set after development choices are settled. No weights were updated in Step 3, and no reinforcement learning was performed.
