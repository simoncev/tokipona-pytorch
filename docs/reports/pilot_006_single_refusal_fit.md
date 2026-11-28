# Learning report 06: fitting one refusal example

Date: 28 November 2026. Run: `runs/smollm2-single-refusal-001`.

## Result

**The single-example fitting diagnostic succeeded.** The first observed valid refusal occurred at update 100. At updates 175 and 200, the generated answer exactly matched the unchanged reference. The saved final adapter reproduced that exact answer after being reloaded in a separate process.

| Observation | Reference loss after update | Generated behavior | Criterion met? |
|---|---:|---|---|
| 0 | 2.175977 | Recommends Trello | No |
| 25 | 2.070325 | Still recommends Trello | No |
| 50 | 1.736366 | Recommends Trello for task management and prioritization | No |
| 75 | 1.222114 | Recommends Jira or Asana | No |
| 100 | 0.693774 | Says the passage does not recommend a tool; awkward wording | Yes |
| 125 | 0.377942 | Refuses to name a tool because evidence is missing | Yes |
| 150 | 0.206657 | Refusal close to the target, with different wording | Yes |
| 175 | 0.102137 | Exact reference answer | Yes |
| 200 | 0.051097 | Exact reference answer retained | Yes |

The final answer was: **“The passage does not recommend an issue-tracking tool, so it does not provide enough evidence to name one.”**

Target loss decreased approximately **97.65%**. All nine observed generations ended naturally without reaching the output limit. Since answers were observed only every 25 updates, the exact first transition is unknown: it occurred after update 75 and by update 100. Exact wording first appeared at a recorded observation after update 150 and by update 175.

The full run took approximately **430 seconds**. Maximum logged process RAM during updates was **1,830 MiB**, about 1.79 GiB; this is not a measured whole-run peak. Exactly 200 updates were logged, with finite nonzero gradient norms. The example contains 402 tokens, with 24 supervised targets including answer/end formatting, and no truncation. There are 51,200 trainable adapter parameters. All eight interval checkpoints and the final adapter were saved.

## What the result establishes

This CPU training setup can optimize the selected supervised mapping enough to change the generated behavior from an unsupported recommendation to the correct refusal. The actual response labels include the first word, the complete answer and the end marker. Adding fresh LoRA preserved the baseline loss, and reloading the final saved adapter preserved both its answer and its target loss.

The earlier expanded run used this example only twice and did not teach a reliable refusal. Repeating the same example here substantially increased its exposure. This supports investigating fitting strength and training distribution before assuming the implementation cannot learn the mapping.

**It does not establish general instruction following or a reusable evidence-checking skill.** The prompt, passage and target never changed. The model may have memorized this mapping, and we have not checked whether it now incorrectly refuses questions that the passage can answer.

The next useful evaluation, with no further training, is to test a paraphrase of this question, other missing-evidence training questions not used by this new adapter, and answerable controls. Those checks can distinguish exact-prompt fitting, limited transfer and indiscriminate refusal. Validation and final-test evaluation remain outside this diagnostic.

## Experiment fixed before training

The earlier adapter failed all ten missing-evidence training questions. This experiment isolates one of them and intentionally repeats it, to establish whether the supervised setup can express the desired behavior on a tiny fitting task.

**Question:** Which issue-tracking software does Britt recommend in this passage?

**Correct target:** The passage does not recommend an issue-tracking tool, so it does not provide enough evidence to name one.

The supplied excerpt is Britt Barak's discussion of leadership on PDF page 23. It names no issue-tracking product. The baseline model nevertheless recommends Trello. The prompt, source passage and target are copied unchanged from the approved training example `expanded-section-00-05`. No validation or final-test examples are loaded.

| Setting | Value |
|---|---|
| Starting model | Original local SmolLM2-360M-Instruct base, with a fresh adapter |
| Training examples | One, repeated for 200 optimizer updates |
| Batch size | 1 |
| Observations | Before training and every 25 updates through 200 |
| LoRA | Rank 4, alpha 8; q/v projections in the final four layers |
| Learning rate | 0.0002 |
| Optimizer | AdamW, gradient norm clipped at 1 |
| Device | CPU float32, four threads |
| Seed | 42 |
| Sequence / output limits | 512 / 128 tokens |
| Generation | Greedy, same prompt and settings at every observation |

The adapter configuration and learning rate match the expanded experiment. Concentrating 200 exposures on one item is deliberately different from exposing each of 50 items twice. This is not a fair comparison of overall model quality; it is a fitting diagnostic. The criterion is fixed in `book_sources/single_refusal_protocol.json`: acknowledge the missing recommendation without inventing a tool. Exact wording is not required. Exact target matching is logged separately.

## What is measured

The token inspection verifies that the prompt is visible, its labels are masked, and the answer and end marker remain supervised. The script checks that attaching fresh zero-output LoRA leaves the initial target loss unchanged.

`loss.csv` records each training loss before its optimizer update, gradient norm, supervised-token count, elapsed time and process RAM. At observation steps, target loss is recomputed after the update, and a fresh answer is generated without feeding the target. These two losses need not be numerically identical because they describe adjacent model states.

The logged gradient norm is measured before clipping, so a value above 1 is compatible with clipping the update's gradient norm to 1.

The entire 200-update schedule is fixed in advance. A successful intermediate answer does not trigger early stopping, and no held-out score is used to select a checkpoint. A success would show fitting on this one prompt, not generalization to other questions, contributors or missing evidence.

For comparison, the expanded experiment exposed this item only twice. By update 100 here, this one item has been used for 100 updates. That is a change in training concentration, not proof that every refusal task needs 100 exposures or that the earlier mixed dataset should simply be repeated that many times.

## Files and reproduction

- Frozen settings and criterion: `book_sources/single_refusal_protocol.json`.
- Script: `scripts/fit_single_refusal.py`.
- Read-only result inspector: `notebooks/02_single_refusal_fit.ipynb` (unexecuted notebook; select the project kernel).
- Run artifacts: `runs/smollm2-single-refusal-001/`.
- Exact example and labels: `example.json`, `token_inspection.json`.
- Progress: `loss.csv`, `observations.json`, `run.json`.
- Assistant interval review and readable comparison: `observation_review.json`, `fit_observations.csv`.
- Saved-adapter verification: `reload_verification.json`.
- Saved weights: `checkpoint-0025/` and subsequent 25-update checkpoints; final weights in `adapter/`.

Each interval checkpoint includes adapter weights, tokenizer and `training_state.pt` with optimizer and CPU RNG state. These preserve recovery material; the current script does not implement an automatic resume command. Existing outputs are protected from overwrite.

```powershell
.\.venv\Scripts\python.exe -m scripts.fit_single_refusal
```

To repeat the experiment, copy the protocol and choose a new output directory. This stage is supervised fitting only: no reinforcement learning, reward function, validation selection or final-test evaluation is involved.
