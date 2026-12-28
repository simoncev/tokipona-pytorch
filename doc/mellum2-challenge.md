# Mellum2 challenge | Tokipona 0.2

**27 December 2026.** Thinking scored 11/15 against Instruct's 8/15. It took 12.7 times as long across five requests. Keep Instruct as the default candidate and test Thinking selectively for numerical tasks. Neither model consistently attributed evidence correctly.

| Case | Instruct | Thinking | Instruct seconds | Thinking seconds |
|---|---:|---:|---:|---:|
| Analogy | 2 | 2 | 35.35 | 140.62 |
| Comparison | 3 | 3 | 9.11 | 117.45 |
| Arithmetic | 1 | 3 | 5.21 | 137.40 |
| Conflicting definitions | 2 | 2 | 19.60 | 142.67 |
| Critical evaluation | 0 | 1 | 1.98 | 363.51 |
| Total | **8/15** | **11/15** | **71.25** | **901.65** |

## Evaluation design

All five pairs passed checks for identical prompt hashes, index fingerprints and source records. All ten responses completed within budget. Ollama ran both JetBrains Mellum2 Q6_K checkpoints on four CPU threads with 8,192 context tokens, temperature zero and seed 42. Generation limits were 512 for Instruct and 4,096 for Thinking. They generated 475 and 9,236 tokens respectively, counting reasoning. Model and budget both changed, so these results cannot isolate the effect of additional computation.

Times sum one completed request per case. Interrupted attempts and downtime are excluded. Cache and loading conditions differed. Instruct's first request included 11.2 seconds of loading and Thinking's included 0.03 seconds. This is a small diagnostic sample, not an estimate of general accuracy.

This is a controlled test of how well the reader uses supplied evidence. We selected five passages from the top five BM25 results for each of three book-specific searches. Each prompt has all five passages in the same order, including distractors. This design isolates the reader from search failures. It cannot measure how often Book Chat retrieves the right passages on its own.

| Label | Book | PDF page | Evidence |
|---|---|---:|---|
| S1 | Design and Analysis of Algorithms | 120 | Fibonacci starts at 1, 1. Naive recursion repeats calls. |
| S2 | Design and Analysis of Algorithms | 121 | Recursion tree and table reuse |
| S3 | How to Think about Algorithms, second edition | 346 | Fibonacci starts at 0, 1 |
| S4 | The Programmer’s Brain | 58 | Familiar code can occupy fewer short-term memory slots. |
| S5 | The Programmer’s Brain | 46 | Chess expertise helps in the first experiment. The advantage disappears on random boards. |

## Scoring guide

Award one point for each of the three checks per question. An explicit contradiction cancels the corresponding point. Review citation support separately. A correct calculation can be derived from a cited definition even when the printed passage does not state its result.

| Question | Check 1 | Check 2 | Check 3 |
|---|---|---|---|
| Analogy | Table reuses computed values | Loop recognition uses prior knowledge to form a chunk | Distinguishes result reuse from reduced memory load |
| Comparison | Recurrence alone does not guarantee linear time | Names a repeated subproblem | Explains how table reuse removes repeated evaluation |
| Arithmetic | 25 total calls | 5 additions | Gives valid checks for both counts |
| Conflicting definitions | S1 gives 13 | S3 gives 8 | Same recurrence, different initial values |
| Critical evaluation | Expert advantage in experiment 1 | Equal performance in experiment 2 | Distinguishes the chunking explanation from evidence of larger capacity |

The recursive call count includes every node. With C(0) = C(1) = 1 and C(n) = 1 + C(n−1) + C(n−2), the counts are 1, 1, 3, 5, 9, 15, 25. Table entries 2 through 6 each need one addition.

## Instruct review

Instruct earned 8 of 15 points on the content checks. The cross-book analogy identified abstract patterns but did not explain why chunking reduces short-term memory load. Its final citation pointed to the recurrence in S3 for a claim about human memory. The remaining scores follow directly from the numerical checks and the evidence in S4 and S5.

| Question | Points | Seconds | Finding |
|---|---:|---:|---|
| Analogy | 2/3 | 35.35 | Identified both kinds of reuse. Missed the short-term memory benefit. |
| Comparison | 3/3 | 9.11 | Identified F(2) as a repeated call and explained why evaluation order matters. |
| Arithmetic | 1/3 | 5.21 | Counted 25 calls correctly. Gave six additions and used the output value as a check on operation counts. |
| Conflicting definitions | 2/3 | 19.60 | Recognized different base cases but gave 8 for both. S2 does not establish the claimed value of 8. Exceeded the word limit. |
| Critical evaluation | 0/3 | 1.98 | Declined to answer even though S5 describes both experimental results. |

## Thinking review

| Question | Points | Finding |
|---|---:|---|
| Analogy | 2/3 | Identified computed values and prior knowledge. Explained dependence on experience but missed reduced short-term memory load. |
| Comparison | 3/3 | Covered all three checks. Overstated the need for memoization since bottom-up tabulation also works. |
| Arithmetic | 3/3 | Gave 25 calls and five additions. Counting tree nodes and using n−1 for table additions are valid checks. The tree is in S2, while the answer cited S1 alone. |
| Conflicting definitions | 2/3 | Correctly assigned 13 to S1 and identified the shared recurrence. Computed 8 but assigned it to S2, which belongs to the first book. The S3 attribution check failed. |
| Critical evaluation | 1/3 | Reported equal performance in experiment 2. Omitted the first experiment's result and reversed S5 by claiming experts chunked random positions better. The explanation therefore failed the third check. |

### Citation review

The analogy used parenthesized references to S1, S2, S4 and S5. These are visible references, although the strict bracket parser recorded none. The conflict answer also used semicolons in grouped references. Formatting and evidence support were reviewed separately. The most consequential issue was a reversal of what the cited chess passage said.

### Next test

Use fresh cases with two independent checks per answer. Verify computed values against a small reference calculation, then check whether the cited page supports the associated claim. Include several unrelated topics and repeat timing with both models warm before deciding whether to route questions automatically.

## Reproduction

Run from the project root with both Ollama models installed. Use a fresh output folder to repeat the measurements.

~~~powershell
.venv\Scripts\python.exe -m scripts.compare_mellum2 --suite challenge --out runs/mellum2-challenge-repeat
~~~

The default folder is runs/mellum2-challenge. The runner resumes saved cases and checks the model digest, question, index fingerprint and prompt hash. The JSON records include passages, final answers and timing data. They exclude private reasoning text.
