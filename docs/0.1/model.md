# Model card · Tokipona 0.1

[Handbook](README.md) · [Collection](catalog.md) · [Operations](operations.md)

## Intended use

A local English-language assistant for exploring technical books, comparing source-backed and closed-book answers, and studying incremental supervised fine-tuning. Use the supplied passages to check names, numbers and attribution. The model can confidently give an incomplete or incorrect answer, especially when a question needs exact recall or combines several books.

## Model identity

| Property | Recorded value |
|---|---|
| Base | `HuggingFaceTB/SmolLM2-360M-Instruct` |
| Architecture | LlamaForCausalLM, 32 layers, hidden size 960, intermediate size 2,560 |
| Attention | 15 query heads, 5 key/value heads, head size 64 |
| Position limit in configuration | 8,192 tokens |
| Adapter | PEFT LoRA, rank 16, alpha 32, dropout 0, no bias |
| Adapted modules | `q_proj` and `v_proj` in layers 16 through 31 inclusive |
| Trainable parameters | 819,200 |
| Final parent | *How to Think about Algorithms*, Book 29 |
| Final stage | *Decoding Large Language Models*, Book 30 |
| PyTorch execution | Base weights plus the final adapter, CPU float32 |
| Ollama execution | Merged model converted to Q8_0 GGUF, `tokipona-decoding-llms-v1:latest` |

Training examples use at most 512 tokens. The Ollama Modelfile sets a 4,096-token context and a 256-token output limit. The browser server requests up to 384 output tokens for structured responses. Those are separate limits. Quantization, prompt formatting and retrieval can change the result even when the question is identical.

## How the model was trained

The current chain began with a fresh adapter trained on a merged eight-book keyword dataset. A corrective stage followed. Books 9 through 30 each continued the preceding adapter. The earlier v10 series is a separate experiment. See the [ordered lineage](../incremental_training_lineage.md) for the parent of each stage.

1. **Prepare source-linked examples.** The [final preparation script](../../scripts/prepare_decoding_llms.py) builds questions, answers, locations and evidence anchors. The dataset manifest records input and output hashes. The evidence anchor lets the retrieval code locate the original wording later.
2. **Separate the splits.** The last book has 15 chapters and 145 topics. Chapters 8 and 12 supply held-out validation material. Chapters 10 and 14 supply the reserved final test. Other validation sets measure paraphrases, familiar material and earlier-book retention.
3. **Mix new questions with replay.** Each final-stage epoch contains 330 new and 718 earlier examples. Replay exposes the adapter to previous material during the update. It cannot guarantee retention.
4. **Render and mask.** [The encoder](../../tokipona_torch/data.py) renders the chat example, tokenizes it and uses character offsets to find the response boundary. Prompt tokens remain visible to attention. Their labels are set to `-100` so they contribute no direct loss. Examples with no usable response labels after truncation are rejected.
5. **Optimize.** [The trainer](../../scripts/train_decoding_llms_incremental.py) loads the parent adapter, verifies its identity and starts a fresh AdamW optimizer. The training objective is next-token cross-entropy on the supervised response. The recorded series uses supervised training. No reinforcement learning stage is included.
6. **Verify.** The trainer compares validation loss and selected generations, checks that adapter weights changed and reloads the saved adapter to reproduce a recorded generation. The final adapter contains the cumulative update. Inference requires the original base and this adapter alone.

## Final-stage measurements

| Training setting | Value |
|---|---:|
| Examples per epoch | 1,048 |
| Epochs / batch size | 2 / 1 |
| Completed optimizer steps | 2,096 |
| Learning rate | 0.00002 |
| CPU threads | 4 |
| Trainer runtime | 6,086 seconds, about 1 h 41 min |
| Reported training loss | 2.492363 |

Loss is lower when the model assigns greater probability to the reference response tokens. The comparison below uses the Book 29 parent and the Book 30 adapter. These measurements apply to the final stage only.

| Evaluation set | Examples | Before | After | Change |
|---|---:|---:|---:|---:|
| Held-out chapter questions | 72 | 3.282391 | 3.199363 | −0.083028 |
| Reserved paraphrases | 110 | 3.555576 | 3.465086 | −0.090490 |
| Seen material | 110 | 3.137212 | 2.973753 | −0.163459 |
| Earlier-book retention | 59 | 2.652206 | 2.664828 | +0.012622 |
| Reserved final test | 68 | — | — | Unused |

The largest decrease occurred on familiar material. Earlier-book loss increased slightly. The retention set contains 59 examples and cannot establish how all earlier books changed. A held-out question about assessing integration compatibility elicited the same narrow translation-related answer before and after training. This example illustrates why validation loss alone cannot establish correctness.

### Keep evaluation conditions separate

- **Closed-book evaluation** measures the model with the prompt alone. Keep the system instruction, backend and decoding settings fixed when comparing adapters.
- **Restricted retrieval** searches approved training-linked passages. It can expose supporting text even when a particular question wording was held out.
- **Full retrieval** searches original editions, including material outside training. An answer found there is evidence of retrieval performance. It cannot establish that the adapter memorized the fact.

Keep the reserved test sealed until the evaluation protocol and model selection are fixed. Report retrieval-assisted results separately.

## Artifact identity and audit trail

| Artifact | SHA-256 |
|---|---|
| Base weights | `e6bffe7435d7ddc10fd3b9a9efd429dafbacb1cb17015fb5562664e7532bf86e` |
| Parent adapter | `d2fbdfa0af02ca13ba1f299543d6cbe9b0ce3a51d4cdffaaefc320489a9c54e8` |
| Final adapter | `39cfe77e0fd3100ecdc006432ce0c565f50fe8360932aebf76341f8d99409ef5` |
| Merged weights | `bafdc0f8e6b3ef046ad0939308dfcf9f06951159d7404e155a7a0ec203b657da` |
| Q8_0 GGUF | `1055f47844b9aadea49f25532a40419f1fbbc4bf3b792e6181f0c65be9f15995` |

Under `models/tokipona-decoding-llms-v1/training/`, inspect `protocol.json` for inputs, `run.json` for metrics, `before_after.json` for generations and `reload_verification.json` for the saved adapter check. The completion record describes training at the time it ended. Later `export.json`, `gguf_export.json` and `deployment.json` live one level above it. An Ollama manifest digest identifies the packaged model and differs from the GGUF file hash.
