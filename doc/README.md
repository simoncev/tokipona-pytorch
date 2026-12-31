# Tokipona documentation

Start with the [0.1 release handbook](0.1/README.md) for the current model and applications. Earlier experiment reports describe the configuration used at the time.

## Book search

- [Named entity evaluation and persistent index](entity-index.md)
- [Phase 6 Book Chat model comparison](ner-phase6.md)

## Migration planning

- [Phase 1.1 — Python dependencies and module boundaries](migration/01-python-boundaries.md)
- [Phase 1.8 — Regression results and Phase 1 closure](migration/01-regression.md)
- [Phase 2 — Reading and research applications](migration/02-applications.md)
- [Phase 3 — Portable knowledge collections](migration/03-collection.md)
- [Phase 4 — Independent runtime](migration/04-runtime.md)
- [Phase 5 - Inference and embedding backends](migration/05-backends.md)
- [Phase 6 - Windows reader distribution and installer](migration/06-distribution.md)
- [Phase 6.1 - Windows CPU server with llama.cpp](migration/06-windows-server.md)
- [Phase 6.2 - HTTPS server with Caddy and an event password](migration/06-https.md)

## Version 0.1

- [Model card](0.1/model.md)
- [Application manual](0.1/applications.md)
- [Application source map](0.1/source-map.md)
- [Installation, verification and recovery](0.1/operations.md)
- [Collection catalog](0.1/catalog.md)

## Training and application history

- [The Age of Algorithms incremental v6](age_algorithms_incremental_v6.md)
- [The Age of Algorithms v6 in Ollama](age_algorithms_v6_ollama.md)
- [Algorithmic Mathematics incremental v8](algorithmic_math_incremental_v8.md)
- [Algorithmic Mathematics v8 in Ollama](algorithmic_math_v8_ollama.md)
- [Algorithms incremental training v5](algorithms_incremental_v5.md)
- [Algorithms v5 in Ollama](algorithms_v5_ollama.md)
- [Book assistant v1 — step 01: source preparation](book_assistant_v1_step_01_sources.md)
- [Book assistant v1 — step 02: natural question/answer candidates](book_assistant_v1_step_02_qa.md)
- [Step 3 — Reviewed source-grounded chat dataset](book_assistant_v1_step_03_chat.md)
- [Step 4 — CPU supervised training completed](book_assistant_v1_step_04_training.md)
- [Computability incremental training v7](computability_incremental_v7.md)
- [Computability v7 in Ollama](computability_v7_ollama.md)
- [Source-grounded review rubric v1](evaluation_rubric_v1.md)
- [Book Chat and Evidence](evidence_client.md)
- [Full interview corpus — verified training and local delivery](full_book_run_result.md)
- [Full interview training, local chat, and Ollama](full_book_training_and_chat.md)
- [Incremental training lineage](incremental_training_lineage.md)
- [Expanded keyword questions: version 2](keyword_expansion.md)
- [Keyword question dataset v1](keyword_questions.md)
- [Keyword SFT v3 training](keyword_training_v3.md)
- [Keyword v3 in Ollama](keyword_v3_ollama.md)
- [Experimental knowledge SFT v2: 1,500 candidates](knowledge_sft_v2.md)
- [Knowledge v2 in Ollama](knowledge_v2_ollama.md)
- [Learn to Code by Solving Problems: incremental training](learn_to_code_incremental_v1.md)
- [Essentials of Mathematical Thinking incremental v9](math_thinking_incremental_v9.md)
- [Essentials of Mathematical Thinking v9 in Ollama](math_thinking_v9_ollama.md)
- [Fresh-base merged keyword Q&A training](merged_keyword_base_training_v1.md)
- [Merged keyword fresh-base model in Ollama](merged_keyword_base_v1_ollama.md)
- [Merged keyword Q&A v1](merged_keyword_qa_v1.md)
- [Controlled Ollama console](ollama_console.md)
- [Operating Systems: From 0 to 1 incremental v10](operating_system_incremental_v10.md)
- [Operating Systems v10 in Ollama](operating_system_v10_ollama.md)
- [Pilot source review and execution](pilot_review.md)
- [Second Age: incremental keyword training from v3](second_age_incremental_v4.md)
- [Incremental v4 in Ollama](second_age_v4_ollama.md)

## Pilot reports

- [Instruction-tuning learning report 01](reports/pilot_001_review.md)
- [Instruction-tuning learning report 02: supplying the source](reports/pilot_002_context_control.md)
- [Instruction-tuning learning report 03: training with source passages](reports/pilot_003_context_training.md)
- [Instruction-tuning learning report 04: broader examples and missing evidence](reports/pilot_004_expanded_training.md)
- [Learning report 05: did refusal training fit its own examples?](reports/pilot_005_training_abstention.md)
- [Learning report 06: fitting one refusal example](reports/pilot_006_single_refusal_fit.md)
- [Learning report 07: memorization, transfer and answerable controls](reports/pilot_007_refusal_transfer_controls.md)

## Model comparisons

- [base vs book 16 (HTML)](comparisons/base_vs_book_16.html)
- [Base versus trained SmolLM2 — 16-prompt comparison](comparisons/base_vs_book_16.md)
- [Hadi prompt: fresh-session diagnostic](comparisons/hadi_fresh_session_check.md)
