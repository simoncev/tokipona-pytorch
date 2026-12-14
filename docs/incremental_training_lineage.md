# Incremental training lineage

Last verified 2026-12-14. The suffix `v1` is local to each model name. Use the recorded parent and book number to follow training order.

## Next training

- **Book 31** continues from Book 30, Decoding Large Language Models by Irena Cronin.
- Load the original `models/SmolLM2-360M-Instruct` and the saved adapter in `runs/decoding-llms-incremental-v1-001/adapter`. The Ollama GGUF is for inference.
- Parent `adapter_model.safetensors` SHA-256 is `39cfe77e0fd3100ecdc006432ce0c565f50fe8360932aebf76341f8d99409ef5`.
- Continue the extended keyword Q&A dataset with prior-book replay, held-out topics, reserved paraphrases and retention checks.

## Current chain

Read from top to bottom. Each row continues the preceding row. The merged run started a fresh adapter from the original base using data from eight books. The correction stage added no book.

| Books | Training stage | Ollama model | Saved adapter under `runs/` |
|---|---|---|---|
| 8 | Merged keyword dataset | `tokipona-merged-keyword-base-v1` | `merged-keyword-base-v1-001/adapter` |
| 8 | Corrective training | `tokipona-merged-keyword-corrected-v1` | `corrective-merged-v1-001/checkpoint-192` |
| 9 | Learn to Code by Solving Problems: A Python Programming Primer | `tokipona-learn-to-code-v1` | `learn-to-code-incremental-v1-001/adapter` |
| 10 | The Secret Life of Programs | `tokipona-secret-life-v1` | `secret-life-incremental-v1-001/adapter` |
| 11 | Operating System Concepts, 10th Edition | `tokipona-os-concepts-v1` | `os-concepts-incremental-v1-001/adapter` |
| 12 | The Programmer's Brain | `tokipona-programmers-brain-v1` | `programmers-brain-incremental-v1-001/adapter` |
| 13 | Quantum Computing Concepts | `tokipona-quantum-concepts-v1` | `quantum-concepts-incremental-v1-001/adapter` |
| 14 | We, Programmers | `tokipona-we-programmers-v1` | `we-programmers-incremental-v1-001/adapter` |
| 15 | The Creativity Code | `tokipona-creativity-code-v1` | `creativity-code-incremental-v1-001/adapter` |
| 16 | The Ruby Programming Language | `tokipona-ruby-language-v1` | `ruby-language-incremental-v1-001/adapter` |
| 17 | Programming with Rust | `tokipona-rust-language-v1` | `rust-language-incremental-v1-001/adapter` |
| 18 | From Neuron to Brain, Fifth Edition | `tokipona-neuron-brain-v1` | `neuron-brain-incremental-v1-001/adapter` |
| 19 | Large Language Models Projects | `tokipona-llm-projects-v1` | `llm-projects-incremental-v1-001/adapter` |
| 20 | AI and Machine Learning for Coders | `tokipona-ai-coders-v1` | `ai-coders-incremental-v1-001/adapter` |
| 21 | Prompt Engineering for Generative AI | `tokipona-prompt-engineering-v1` | `prompt-engineering-incremental-v1-001/adapter` |
| 22 | Beyond Vibe Coding | `tokipona-beyond-vibe-v1` | `beyond-vibe-incremental-v1-001/adapter` |
| 23 | Clean C++20 | `tokipona-clean-cpp20-v1` | `clean-cpp20-incremental-v1-001/adapter` |
| 24 | The Deep Learning Revolution | Adapter only | `deep-learning-revolution-incremental-v1-001/adapter` |
| 25 | Deep Thinking: What Mathematics Can Teach Us About the Mind | `tokipona-deep-thinking-v1` | `deep-thinking-incremental-v1-001/adapter` |
| 26 | Living Computers: Replicators, Information Processing, and the Evolution of Life | `tokipona-living-computers-v1` | `living-computers-incremental-v1-001/adapter` |
| 27 | A Mathematical Foundation for Computer Science, Preliminary Edition | `tokipona-math-foundation-v1` | `math-foundation-incremental-v1-001/adapter` |
| 28 | Artificial Intelligence: An Illustrated History from Medieval Robots to Neural Networks | `tokipona-ai-history-v1` | `ai-history-incremental-v1-001/adapter` |
| 29 | How to Think about Algorithms, Second Edition | `tokipona-think-algorithms-v1` | `think-algorithms-incremental-v1-001/adapter` |
| 30 | Decoding Large Language Models | `tokipona-decoding-llms-v1` | `decoding-llms-incremental-v1-001/adapter` |

Book 24 has no separate local Ollama tag. Its adapter was used to train Book 25. Book counts describe training history and do not guarantee recall.

## Earlier experiments

`tokipona-base-v1` is the original baseline. `tokipona-book-v1` and `tokipona-knowledge-v2` are separate experiments. The earlier keyword chain began with a fresh adapter and ran in this order.

1. `tokipona-keyword-v3`
2. `tokipona-second-age-v4`
3. `tokipona-algorithms-v5`
4. `tokipona-age-algorithms-v6`
5. `tokipona-computability-v7`
6. `tokipona-algorithmic-math-v8`
7. `tokipona-math-thinking-v9`
8. `tokipona-operating-system-v10`

The v10 weights were not the parent of the merged run.

## Updating this note

For each new book, check the latest completed run, reload verification and adapter SHA-256 against the saved weights. Confirm the new run records that parent. After verified training, append a row even if deployment is pending, then update the next book number, parent path, hash and verification date. After deployment, match `deployment.json` to the adapter hash and record the actual Ollama tag. Keep independent experiments in separate branches.
