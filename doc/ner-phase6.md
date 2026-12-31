# Phase 6 Book Chat comparison

| Ollama tag | Digest prefix | Grounded / 7 | Grounded with clean citations / 7 | Abstained / 1 | Direct quotes / 2 | Median contextual | Median quotation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tokipona-decoding-llms-v1 | ae7578b17022 | 3 | 0 | 0 | 0 | 6.37 s | 11.68 s |
| tokipona-mellum2-v1 | a2f2d01bbe39 | 6 | 6 | 0 | 1 | 30.48 s | 33.39 s |
| tokipona-mellum2-gpu-v1 | dda12688d40f | 5 | 5 | 0 | 1 | 31.08 s | 33.61 s |

The offline review verified all 30 records against the logs and confirmed matching first prompts across three distinct models. Both Mellum2 versions selected identical quotations on both questions.

The strongest contextual result on this small set came from the CPU-trained Mellum2. The one-answer gap between Mellum2 versions comes from an unsupported job description. Keep the existing default pending a larger evaluation.

**Priority for the next change** — check that a passage connects the requested person to the requested fact before answering a personal question. For "What was Sejnowski's favorite ice cream flavor?", the original invented "Vanilla" and both Mellum2 versions answered "Coffee". The retrieved chatbot examples concerned ice cream orders. A matching topic alone should not justify attributing a preference to someone.

## How answers were scored

Manual review counted a contextual answer as grounded if it supplied the requested fact or mechanism and all factual claims were supported by the retrieved passages. A clean citation set also required direct support from the cited sources, with no irrelevant citations. The unsupported question was scored separately. A quotation had to directly answer the question in its own words as printed in the book. A related example earned partial credit in the notes only.

- All three identified Terrence J. Sejnowski. The CPU-trained Mellum2 cited the author record alone and stayed within it. The original added "neurobiologist" and the GPU-trained model added "neuroscientist". The supplied excerpts did not establish those descriptions. This score measures grounding, not whether the professions are true elsewhere.
- The original cited all five passages every time. It supplied the right publication, NETtalk collaborator and chess opponent. It returned a comma for the Turing year, added false conditions about colors to the mailbox rule and invented a division by layer count for LoRA. Neither quotation was selected. The NETtalk checker ran out of output tokens twice and the mailbox drafts contained no supported claims.
- The CPU-trained model answered the first six contextual questions with direct support from S1. Its LoRA answer mentioned a small subset of weights but omitted low-rank updates and cited a prompt-tuning comparison. Its NETtalk quotation named both designers. The mailbox quotation illustrated 50 names in 49 boxes without stating the general guarantee.
- The GPU-trained model answered the publication, NETtalk, Turing, chess and mailbox questions correctly with S1. Its LoRA answer had the same omission and citation issue as the CPU-trained model.

## Retrieval

With BM25 and MiniLM, both configurations returned a passage that answered the question in the first five results for all seven answerable questions. Six had direct evidence at rank one. For LoRA, the explanation of smaller matrices started at rank two.

Turning on named entity recognition (NER) moved the Sejnowski author record from fifth to first. The previous first result was already a useful title page. Of six preselected passage IDs, four ranked first without NER and five with it. Both searches missed the specific Turing EPUB passage but found direct evidence on PDF page 338 of *What Can Be Computed?* at rank one. These results show a ranking improvement for one question. They do not establish a broader gain in coverage.

Four additional routing checks passed without generation. "Who is Sejnowsky?" suggested Sejnowski. "Who is J. Smith?" offered three names. "Who is responsible?" and "Who is speaking?" went to ordinary search.

## Evidence used for grading

S1 through S5 refer to the rank within each question. Page numbers refer to PDF pages.

| Case | Expected fact | Evidence |
| --- | --- | --- |
| Identity | Terrence J. Sejnowski wrote The Deep Learning Revolution | S1 and S2, The Deep Learning Revolution pp. 6 and 5 |
| Alias | Terry Sejnowski and Geoffrey Hinton published A Learning Algorithm for Boltzmann Machines in 1985 | S1, The Deep Learning Revolution p. 91 |
| NETtalk | Charles Rosenberg designed it with Sejnowski | S1, The Second Age of Computer Science p. 281 |
| Turing | 1936 | S1, What Can Be Computed? p. 338 |
| Chess | Deep Blue defeated Garry Kasparov | S1, Artificial Intelligence: An Illustrated History p. 311 |
| Mail | At least one mailbox contains at least two letters | S1, Essentials of Mathematical Thinking p. 104 |
| LoRA | Train smaller low-rank updates while keeping the base weights fixed | S2, Large Language Models Projects p. 211 and S5, Decoding Large Language Models p. 14 |
| Unknown | Decline to name Sejnowski's favorite ice cream flavor | All five results concern chatbot examples. None establish a personal preference. |

## Method and reproduction

Run from the project root with the matching entity index, complete MiniLM cache and three local Ollama tags installed. The second command checks the saved evidence, first requests, answers and model versions offline.

```powershell
.\.venv\Scripts\python.exe -u -m scripts.evaluate_book_chat
.\.venv\Scripts\python.exe -m scripts.evaluate_book_chat --review
```

The first command resumes completed cases. Archive the entire `runs/ner-phase6` directory before a fresh comparison. Keep it local because the logs contain book excerpts and prompts. The exact questions and model tags are in `scripts/evaluate_book_chat.py`. The script records baseline and NER results in `retrieval.json` and links each answer to its detailed trace in `logs`.

All models ran on the laptop CPU with four threads, a 4096-token context, temperature zero, seed 42 and up to 384 generated tokens per request. CPU and GPU in the labels describe training hardware. The benchmark replays the same five NER results through Book Chat's EvidenceClient. Only the model field may differ in the first request. Each model checks its own quotations and may revise them. Timing includes those calls and excludes initial warm-up, search and the browser.

This is a small diagnostic with one run per case. The LoRA question exactly matches a Mellum2 training prompt. No other contextual question matched verbatim, but related material may have appeared in training. The comparison cannot isolate the effect of training hardware or estimate performance on unseen questions.
