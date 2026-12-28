# Tokipona 0.2 research | Mellum2 pilot

27 December 2026

Keep Instruct as the first candidate for routine book questions. The Thinking checkpoint took longer on all three questions. The sample covers one topic and cannot establish which model is better on difficult synthesis tasks.

## Method

We used the unmodified JetBrains Q6_K checkpoints through Ollama on four CPU threads. Both readers saw the same five BM25 passages from Design and Analysis of Algorithms, PDF pages 121, 130, 120, 131 and 21 in retrieval order. The query was “What is dynamic programming?” for every case. This controls evidence selection and leaves end-to-end retrieval quality untested.

Both runs used an 8,192-token context, temperature zero and seed 42. Generation limits were 512 for Instruct and 4,096 for Thinking. The first request includes model loading. Later requests may benefit from prompt caching. Generated token counts include reasoning tokens when present. Each case ran once. The checkpoints differ, so timing and quality differences cannot be attributed solely to token budget.

## Results

### What is the main idea of dynamic programming?

**Instruct** | 41.39 s including 14.22 s loading | 88 generated tokens

Dynamic programming solves problems by breaking them into subproblems, storing results to avoid redundant calculations, as seen in Fibonacci computation [S1] and tree-based independent set problems [S2]. It is more efficient than naive divide and conquer when subproblems overlap [S3]. The approach uses recurrence relations and optimal substructure, often implemented with tables [S5]. [S1] [S2] [S3] [S5]

**Thinking** | 157.42 s including 20.96 s loading | 1345 generated tokens

Dynamic programming solves problems by decomposing them into overlapping subproblems, computing each subproblem once, and storing results in a table to avoid redundant work. It uses a recurrence relation and bottom‑up (or memoization) evaluation, as seen in Fibonacci and tree independent‑set examples [S1,S2,S3]. This differs from naive divide‑and‑conquer, which repeats calculations [S3], and is a principal technique for tree optimization problems like vertex cover [S4].

### Why is naive recursive Fibonacci inefficient, and how does dynamic programming change its time complexity?

**Instruct** | 5.54 s including 0.01 s loading | 54 generated tokens

Naive recursive Fibonacci is inefficient because it repeatedly solves the same subproblems, leading to exponential time complexity [S3]. Dynamic programming avoids this by storing computed values in a table, ensuring each subproblem is solved only once, reducing time complexity to linear [S1].

**Thinking** | 83.98 s including 0.04 s loading | 777 generated tokens

Naive recursive Fibonacci is inefficient due to repeated subproblems (e.g., F2, F3 computed multiple times), leading to exponential time [S3]. Dynamic programming eliminates redundancy by storing results, achieving linear time [S1].

### What exact clock speed in GHz did the authors use to benchmark Fibonacci?

**Instruct** | 1.43 s including 0.02 s loading | 7 generated tokens

INSUFFICIENT EVIDENCE

**Thinking** | 52.7 s including 0.04 s loading | 628 generated tokens

INSUFFICIENT EVIDENCE

## Evidence review

- Both descriptions identified repeated subproblems and reuse. Instruct cited S5, a list of tables, for a claim about optimal substructure. Thinking cited S4 correctly for vertex cover on trees but introduced memoization terminology beyond the supplied text.
- Both explanations correctly contrasted exponential recursion with linear computation. S3 explicitly supports the time comparison. Both placed S1 beside the linear-time claim, although S1 describes the table mechanism.
- Both declined to invent the benchmark clock speed.

## Reproduction

Run from the repository root with Ollama running and both models installed.

~~~powershell
.venv\Scripts\python.exe -m scripts.compare_mellum2 --out runs/mellum2-repeat
~~~

The original six JSON records are under runs/mellum2-pilot locally. Each includes the model digest, prompt hash, evidence, final answer and metrics. Use a new output directory for another measurement.
