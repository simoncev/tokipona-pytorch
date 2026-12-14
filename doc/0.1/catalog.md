# Collection catalog · Tokipona 0.1

[Handbook](README.md) · [Application manual](applications.md) · [Source catalog](../../book_sources/chat_catalog.json)

Use the key with Book CLI `--book` or the HTTP `book` field. The browser shows titles. Full passages come from the cataloged editions. Evaluation passages come from approved training references. The two extraction methods use different boundaries, so dividing these counts does not measure training coverage.

| Title | Key | Format | Full | Evaluation |
|---|---|---|---:|---:|
| A Mathematical Foundation for Computer Science, Preliminary Edition | `math-foundation` | PDF | 400 | 92 |
| AI and Machine Learning for Coders | `ai-coders` | PDF | 374 | 12 |
| Algorithmic Mathematics | `math` | PDF | 167 | 24 |
| Artificial Intelligence: An Illustrated History from Medieval Robots to Neural Networks | `ai-history` | PDF through page 391 | 332 | 85 |
| Beyond Vibe Coding | `beyond-vibe` | EPUB | 207 | 14 |
| Clean C++20 | `clean-cpp20` | PDF | 504 | 19 |
| Decoding Large Language Models | `decoding-llms` | EPUB | 302 | 110 |
| Deep Thinking: What Mathematics Can Teach Us About the Mind | `deep-thinking` | PDF | 262 | 78 |
| Design and Analysis of Algorithms: A Contemporary Perspective | `design` | PDF | 413 | 78 |
| Essentials of Mathematical Thinking | `thinking` | PDF | 341 | 26 |
| From Neuron to Brain, Fifth Edition | `neuron-brain` | PDF | 1,300 | 12 |
| How to Think about Algorithms, Second Edition | `think-algorithms` | PDF | 619 | 105 |
| Large Language Models Projects | `llm-projects` | PDF | 369 | 12 |
| Learn to Code by Solving Problems: A Python Programming Primer | `learn-code` | PDF | 336 | 30 |
| Living by the Code | `living` | PDF | 450 | 275 |
| Living Computers: Replicators, Information Processing, and the Evolution of Life | `living-computers` | PDF | 454 | 76 |
| Operating System Concepts, 10th Edition | `os-concepts` | PDF | 1,506 | 12 |
| Operating Systems: From 0 to 1 | `os` | PDF | 296 | 16 |
| Programming with Rust | `rust-language` | PDF | 401 | 12 |
| Prompt Engineering for Generative AI | `prompt-engineering` | PDF | 419 | 12 |
| Quantum Computing Concepts | `quantum-concepts` | PDF | 568 | 12 |
| The Age of Algorithms | `age` | PDF | 165 | 81 |
| The Creativity Code | `creativity-code` | PDF | 314 | 12 |
| The Deep Learning Revolution | `deep-learning-revolution` | PDF | 336 | 72 |
| The Programmer's Brain | `programmers-brain` | PDF | 250 | 12 |
| The Ruby Programming Language | `ruby-language` | PDF | 436 | 12 |
| The Second Age of Computer Science: From ALGOL Genes to Neural Nets | `second` | PDF | 392 | 157 |
| The Secret Life of Programs | `steinhart` | PDF | 508 | 12 |
| We, Programmers | `we-programmers` | EPUB | 271 | 12 |
| What Can Be Computed? | `compute` | PDF | 410 | 12 |
| **30 titles** | | | **13,102** | **1,494** |

## Index identity

The snapshot comes from `indexes/final-book-indexes.json`. Each fingerprint identifies the ordered passage records, including their metadata. A changed source edition or extraction rule may require a new snapshot.

- Evaluation has 5,844 MiniLM windows and fingerprint `bf29ca014c1ed8ddff38a18234e80126b7a727b442dba09e5e95204c622dc028`.
- Full has 52,098 MiniLM windows and fingerprint `00baf32c5dcb768e2c63bbbd4a99e7cd6152ddf3c547fb0b6587ed0342a32956`.
