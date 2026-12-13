# Corrective incremental training: reviewed result

The experiment repaired the original three questions but remained sensitive to wording and damaged other answers. Do not promote this checkpoint as a factual-accuracy improvement across the books.

## What ran

Continued the completed merged-model adapter once, as trainable, on the original unmodified SmolLM2-360M-Instruct base. Used a fresh AdamW optimizer, learning rate 0.00002 (previous run: 0.00005), batch size one, CPU float32, four threads, and 192 updates. Windows requested system/display wakefulness during training. The parent adapter, base, and existing Ollama deployment were preserved.

Training used nine forms of three already-trained facts and 32 replay examples (four per book). There were 96 correction draws and 96 replay draws. Source IDs were inherited from the original training rows and the supporting pages were inspected. No development answers, new-test answers, or original final-test answers were used for training.

Milestones were 0, 48, 96, and 192. Six new question wordings tested recall of taught facts, not unseen-fact generalization. Eight old-training facts excluded from this run's replay supplied additional checks; most were already wrong at baseline, limiting their value for detecting forgetting. A subsequent comparison added three previously correct questions.

Completed 2026-12-08 10:17:54 Europe/Warsaw. Saved checkpoint-192 was reloaded and exactly reproduced the original algorithm-origin answer. Reload verifies persistence, not accuracy. See completed.json, reload_verification.json, evaluations.json, label_audit.json, progress.jsonl, and checkpoint directories.

## Reviewed answers

| Question | Parent, closed book | Step 192, closed book | Assessment |
|---|---|---|---|
| Which mathematician's name is the source of the word algorithm? | Alan Turing. | Muhammad ibn Musa al-Khwarizmi. | Repaired |
| Identify the mathematician behind the name algorithm. | Alan Turing. | Muhammad ibn Musa al-Khwarizmi. | Reserved wording repaired |
| The word algorithm derives from which person's name? | Alan Turing. | Alan Turing. | Still wrong |
| Which unsettled vertex can Dijkstra safely finalize? | The vertex with the shortest remaining edge. | The vertex with the smallest tentative distance. | Repaired |
| What is the greatest common divisor of two positive integers? | A statement defining coprime numbers. | The largest natural number dividing both given positive integers. | Repaired |
| Which positive number is called the greatest common divisor of two integers? | Largest positive integer dividing both numbers exactly. | The larger one. | Regressed; was also correct at steps 48 and 96 |
| What is algorithm? | A well-defined procedure for solving a problem or achieving a goal. | A computer program that solves a specific problem. | Regressed: conflates algorithm and program |
| How does an algorithm differ from a computer program? | Explicitly distinguishes the two. | A program is a set of instructions that a computer can execute. | Regressed: omits the comparison |
| What mathematical functions do logic gates implement? | Boolean functions mapping inputs to Boolean outputs. | Same answer. | Retained |

The automatic rule-match count rose from 3/9 to 7/9, but it is NOT a factual accuracy score. For example, a vague distance answer can match the Dijkstra rule without clearly identifying tentative distance. Manual inspection of actual outputs takes priority. Other replay-excluded answers remained wrong or incomplete.

## Relevant source passages supplied

A separate inference-only audit supplied passages automatically by existing evidence ID to both parent and checkpoint-192. This is an oracle-passage experiment: it does not test whether a search system retrieves the right evidence.

The parent correctly named al-Khwarizmi and defined gcd with the passage supplied. Errors nevertheless remained on other questions: merge complexity stayed O(n log n), and the parent named the wrong time-zone website. The corrected model named everytimezone.com with context but also made a false claim that a recognizer must return a positive answer on the negative-instance question. Its source-assisted Dijkstra answer did not state the requested selection rule. Source access alone did not make this model reliable.

See grounding_report.md for every answer and grounding_audit.json for prompts, source references, and generation metadata. Responses are greedy, in separate contexts; this is a small diagnostic sample, not a representative benchmark.

## Recommendation

Do not deploy this correction checkpoint. Per-fact patches can repair individual prompts, but this trial does not support scaling them as the main accuracy strategy. More updates were not uniformly better.

Automate the repeatable work: build examples from traceable passages, generate natural question variants, retain a fixed regression suite, and compare checkpoints on generated answers. Keep trained recall, reserved wordings, old-knowledge retention, source-assisted answering, and genuinely unseen material separate. Automatic string checks are useful triage and cannot replace source-backed judgment.

The next useful experiment is a small source-grounded Q&A training pilot (question plus passage to supported answer, including insufficient-evidence cases), compared against an instruction model that can already use the same passages reliably. Keep the final test sealed. Choose whether to invest in a larger dataset only after this gate passes. Do not assume adding retrieval, additional epochs, or a lower loss will solve factual errors.

## Execution notes

The initial process was blocked by automatic approval review after an unexpected Visual Studio telemetry connection, after baseline collection and before any recorded update. The user explicitly approved continuing. Baseline-only recovery verified the original experiment parameters and recorded script hashes in baseline_resume.json. A JSON tuple/list comparison issue was fixed before any update. The inference audit recovered from a Windows console Unicode error using its already-saved partial results. Neither recovery launched a duplicate trainer.
