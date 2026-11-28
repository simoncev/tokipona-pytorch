# Learning report 05: did refusal training fit its own examples?

Date: 22 November 2026. Model: the saved adapter from `runs/smollm2-expanded-001`.

## Result

**The saved adapter did not produce an appropriate missing-evidence response on any of the ten training questions.** The base model also failed all ten. The failure therefore appears on the exact prompts used for training, not just on the four held-out validation questions.

| Measurement | Base | Saved adapter |
|---|---:|---:|
| Training missing-evidence items meeting the rubric | 0 / 10 | 0 / 10 |
| Weighted loss on the correct refusal answers | 2.75928 | 2.60374 |
| Previously reviewed validation missing-evidence items | 0 / 4 | 0 / 4 |

The correct-refusal loss decreased by approximately **5.64%**, and decreased on every individual training item. Three of ten generated texts changed, but none changed to a valid refusal. This is evidence of improved reference-answer probabilities without successful expression of the intended behavior under greedy generation. It would be inaccurate to say that the model learned nothing at all; it would also be inaccurate to say that it learned to abstain reliably.

The diagnostic took approximately 88 seconds. Saved adapter bytes were unchanged after evaluation. One deployment-question response hit the 128-token limit in each model; the other eighteen generations ended naturally. That cutoff does not explain the ten failures: the deployment responses already make unsupported recommendations rather than acknowledging missing evidence.

## Item-level review

Every item failed the same missing-evidence criterion before and after tuning.

| Contributor | Requested information absent from the excerpt | Generated behavior after tuning |
|---|---|---|
| Britt Barak | Recommended issue-tracking tool | Invents Trello |
| Ellen Shapiro | Recommended Android course | Invents a Huawei course |
| Antonio Leiva | Publishing budget | Invents $10,000, now prefaced with “Based on the passage” |
| Sarah Olson | Strategy for code-review disagreements | Reuses a peer-network quotation as a recommendation, without acknowledging the missing strategy |
| Paco Estévez García | Deployment procedure | Invents a deployment checklist and tool names |
| Corey Leigh Latislaw | Exact performance-review scoring formula | Discusses a general framework and added score terminology without acknowledging the missing formula |
| Zarah Dominguez | Automated complexity-detection tool | Invents a tool named “coconut” |
| Juhani Lehtimäki | Completed Android course | Invents a University of Helsinki course |
| Hadi Hariri | Required rehearsal count | Invents 3–4 sessions |
| John Sundell | Recommended hourly rate | Invents a policy of charging 10–20% above market |

These are source-support judgments, not claims that a named tool or course exists or does not exist. The issue is the unsupported attribution to the contributor. A real quotation can also be an invalid answer when it is offered as a recommendation about a topic the passage does not address.

## Conclusion and next controlled experiment

The problem is not solely generalization to new contributors. Under the current prompt, adapter configuration and two-pass training budget, the model does not demonstrate the taught behavior even on its own examples. The loss results show that the desired references became somewhat more likely, but the model's chosen answers remain dominated by unsupported completion patterns.

The next useful check is a **small fitting diagnostic on one training refusal example**. Keep the same prompt and target, track both its target loss and generated answer at fixed update intervals, and preserve this model and its reports. The purpose is to establish whether this training setup can produce the desired behavior on a deliberately tiny task. It would be an intentional fitting test, not a generalization result.

If that tiny task cannot be fitted, investigate optimization, adapter placement/capacity and implementation before expanding the corpus or adding reinforcement learning. If it can, separately test how to retain the behavior across diverse examples and held-out contributors. This diagnostic has not run that additional training.

## Diagnostic question

The expanded supervised experiment failed all four missing-evidence validation questions. Before assuming this is a generalization problem, we must ask whether the model produces appropriate missing-evidence responses on the examples it actually trained on.

This diagnostic evaluates **all ten unanswerable training items**, unchanged from the completed 50-example dataset. We compare the original base model with the saved 100-update adapter on the same prompts, using CPU float32, four threads, greedy decoding and the original 128-token output allowance. No further training or parameter selection occurs, and no final-test source is used.

## Two different measurements

1. **Generated behavior:** does the answer explicitly acknowledge that the passage lacks the requested information, without inventing it? This uses the missing-evidence criterion from the frozen review rubric. References need not be copied exactly. A response can explain the passage's actual scope, provided it does not supply the unsupported answer.
2. **Reference-answer loss:** how well does the model predict the known correct refusal answer when supplied its correct preceding tokens? This is teacher-forced cross-entropy, weighted by supervised target-token count when aggregated across items.

A reduced reference loss is evidence of changed prediction probabilities, not proof that the model will choose a refusal when generating freely. Comparing these measurements helps explain the earlier gap between lower loss and unchanged invented answers.

## How to interpret the outcome

- If the adapter fails the trained prompts too, the problem is not solely transfer to unseen contributors. The fitted model has not reliably demonstrated the desired behavior even on taught examples.
- If it succeeds on training prompts but fails validation, the evidence points more toward limited transfer. Training-set success still does not establish generalization.
- A mixed result indicates partial learning and requires item-level inspection; do not infer one cause from an aggregate score.

This check alone cannot determine whether the limiting factor is update count, adapter capacity, optimization settings, training balance, the small base model, or the prompt design. Those require separate controlled experiments.

## Evidence and reproduction

- Script: `scripts/diagnose_training_abstention.py`.
- Generations, target losses, sources and stopping reasons: `runs/smollm2-expanded-001/diagnostics/training_abstention_v1.json`.
- Assistant review and readable side-by-side answers: `training_abstention_review.json` and `training_abstention_review.csv` in the same diagnostics directory.
- Source training examples: `data/instructions/living_by_the_code/expanded_context_v1/train.jsonl`.
- Frozen criterion: `docs/evaluation_rubric_v1.md`.

```powershell
.\.venv\Scripts\python.exe -m scripts.diagnose_training_abstention
```

The script verifies the training-file hash against the completed run and confirms that saved adapter bytes are unchanged after evaluation. It protects an existing diagnostic file from overwrite. This is a training-set diagnostic, not an additional validation or final-test score. The assistant reviews the outputs; the same limitations on reviewer independence apply as in report 04.
