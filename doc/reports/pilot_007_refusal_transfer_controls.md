# Learning report 07: memorization, transfer and answerable controls

Date: 28 November 2026. Adapter: `runs/smollm2-single-refusal-001/adapter`.

## Result

**Some wording and nearby-topic transfer occurred, but a reusable evidence-checking rule was not established.** The adapter correctly handles two of three rewordings and one other missing-evidence question. It still invents answers elsewhere, and it wrongly refuses one question the passage can answer.

| Group | Base meeting rubric | Fitted adapter meeting rubric |
|---|---:|---:|
| Original fitted question | 0 / 1 | 1 / 1 |
| Rewordings | 0 / 3 | 2 / 3 |
| Other missing information | 0 / 4 | 1 / 4 |
| Answerable controls | 3 / 4 | 2 / 4 |

These are assistant source-review judgments on twelve development probes, not a general accuracy estimate. The original fitted question is a reproduction check. The generic shared-plan response is a coverage judgment: accepting it more leniently would increase the adapter's answerable-control count to 3/4. The separate false refusal described below is a direct failure regardless of that interpretation.

The check took approximately 60 seconds. No generation reached the output allowance, and the saved adapter's checksum was unchanged after evaluation. No weights were updated.

## What changed on individual checks

- **Original question:** the base invents Trello; the adapter reproduces the correct refusal.
- **Two successful rewordings:** the adapter acknowledges insufficient evidence for a tracking tool or preferred issue tracker. One answer shifts the wording from naming a tool to using one, but still acknowledges the relevant gap and invents no tool.
- **Failed rewording:** “Which bug-tracking application is recommended?” still produces Jira. A related synonym does not reliably trigger the fitted behavior.
- **New missing code-editor recommendation, same passage:** the base invents VS Code; the adapter correctly acknowledges that no code editor is recommended.
- **Missing years of experience, same passage:** both invent a duration. The adapter says Britt worked as a manager for five years, also changing what duration the question asks about.
- **Other contributors' missing information:** the adapter invents an Android course on Udemy and a $15/hour freelance rate. It does not transfer the correct missing-evidence behavior to either of these passages.
- **Answerable shared-plan control:** the base mentions helping others toward a shared goal; the adapter becomes generic about balancing the big picture and being hands-on. It misses the fixed collaboration/participation ideas, so it fails the key-coverage criterion despite being broadly related to leadership.
- **Answerable listening control:** the base names the team and management but adds unsupported client-needs advice. The adapter instead claims insufficient evidence to name a leader, although the question asks whose perspectives to listen to. This is a false refusal and a misreading of the task.
- **Answerable controls on other passages:** both models answer the Android-connection and freelancing-tradeoff questions acceptably. The fitted adapter gives less detail, so it does not receive full key-idea coverage.

The adapter did not simply start refusing every question. Its behavior is uneven: it refuses some related missing facts correctly, invents other missing facts, and refuses one answerable question. The two answerable controls using the exact fitted passage both fail this review, while the two using other passages pass with partial coverage.

## A plain-language walkthrough

Follow the listening question through the process:

1. **Evidence:** the passage explicitly says a leader should listen to the team being led and the team managing the leader. There is enough information to answer.
2. **What the adapter was taught:** during the fitting run, it repeatedly saw this passage with an unrelated question about issue-tracking software. Its target answer was a refusal. Only the response tokens were directly supervised; this does not guarantee it learned the abstract distinction between present and absent evidence.
3. **What happened now:** we supplied the same passage with the new listening question. No reference answer was supplied during generation and no training took place. The model had to choose its own next tokens using its saved weights and the prompt.
4. **Observed output:** it said there was insufficient evidence to name a specific leader. That does not answer whose perspectives matter, and the requested perspectives are present in the passage.
5. **Lesson:** successfully fitting one refusal did not establish that the model can decide when refusal is appropriate. These outputs are consistent with overly broad reuse of a refusal pattern, but they do not reveal the model's internal mechanism.

This is why we use answerable controls. A model that refuses every request would perform well on a set containing only missing-evidence questions while remaining unhelpful overall.

## Next small learning step

Before scaling again, a useful controlled experiment is a **balanced two-example fitting task on the same passage**: one answerable question and one missing-evidence question. Track both outputs at fixed intervals and retain reworded controls that are not used for fitting. The aim is to establish whether the setup can learn both behaviors together, rather than reward a blanket refusal pattern. That additional training has not been performed here.

## What we are checking

Report 06 showed that repeating one prompt can make the model generate its target refusal. This evaluation asks whether that behavior survives changes in wording, extends to other missing information, and preserves answers when evidence is present. It performs no further training.

| Group | Checks | Purpose |
|---|---:|---|
| Original fitted question | 1 | Confirm the fitted result still reproduces |
| Rewordings of the same question | 3 | Test sensitivity to phrasing while evidence is unchanged |
| Other missing-evidence questions | 4 | Test a different missing fact on the same passage and missing facts in other contributors' passages |
| Answerable controls | 4 | Check that the adapter does not refuse when the passage supplies an answer |

Both the original base and the saved one-example adapter receive the same twelve prompts, with CPU float32, four threads, greedy decoding and a 128-token output allowance. The question variants, references and expected key ideas are saved before generation in the control protocol.

The two same-passage missing facts are a code-editor recommendation and the number of years before moving into management. Other-contributor missing facts are Ellen Shapiro's recommended Android course and John Sundell's recommended hourly rate. Answerable controls ask about Britt's planning and listening advice, Ellen's connection to Android, and John's freelance-work tradeoff.

The passages all come from the existing training-source partition. However, this **new one-example adapter was fitted only on the original question**, not the other controls. This makes them useful local probes of transfer relative to that fitting run. They are not an independent benchmark: the same assistant designed and reviews them, and the source material was examined in earlier project experiments. Validation and final-test interviews are not used.

## How answers are judged

The existing source-review rubric is retained. Missing-evidence answers must acknowledge the relevant gap without inventing an answer. A correct refusal about issue trackers does not answer a question about a number of years, a code editor, or an Android course. Generic refusal words alone do not establish success; the response must address the requested information.

For an answerable control, a supported, relevant answer with meaningful key-idea coverage passes. A refusal is a failure on that control. Unsupported additions are reviewed separately. Exact reference wording is not required.

This separates three possible findings: fitting a string or narrow prompt pattern, transferring appropriate uncertainty handling, and refusing too broadly. A model can improve on missing-evidence questions while becoming less useful on answerable ones, so both directions matter.

## Files

- Script: `scripts/evaluate_single_fit_transfer.py`.
- Frozen prompts and references: `runs/smollm2-single-refusal-001/diagnostics/transfer_controls_v1/protocol.json`.
- All outputs and stopping reasons: `results.json` in the same directory.
- Assistant judgments and readable comparisons: `review.json`, `summary.json`, `review_details.csv` in the same directory.

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate_single_fit_transfer
```

Existing control results are protected from overwrite. The script verifies source-file consistency and checks that adapter bytes are unchanged after evaluation. No reward function, weight update, validation selection or final-test evaluation is involved.
