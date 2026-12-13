# Algorithmic Mathematics incremental SFT v8 experiment

Trained 430 candidate examples for 1290 CPU updates continuing the saved computability-v7 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 250 total. Continues v7 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.104595 | 1.804828 |
| new_paraphrases | 2.136555 | 1.862406 |
| new_held_out | 2.645870 | 2.597949 |
| v3_retention | 2.474828 | 2.513224 |
| v4_seen_retention | 1.397341 | 1.346505 |
| v5_seen_retention | 1.946696 | 1.921147 |
| v6_seen_retention | 2.421331 | 2.359879 |
| v7_seen_retention | 2.076818 | 2.066119 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

Post-completion assistant review: reduced loss does not establish reliable generated explanations. The exact injectivity prompt receives only a general function definition. Held-out weak and strong connectivity are still confused, and the regrouping answer incorrectly states that the numerical result is unchanged. The partial-order paraphrase is correct both before and after, so that sample does not demonstrate new learning. The mechanic/traffic-officer and dynamic-programming regressions remain incorrect. First-book development loss worsened. These are qualitative development observations, not a scored accuracy benchmark.

### algorithmic-math-algorithm-prescription-q0

In Algorithmic Mathematics: What must an algorithm specify?

**Before:**

An algorithm specifies a finite set of inputs and a finite set of outputs.

**After:**

An algorithm specifies a finite set of well-defined steps.

### algorithmic-math-injective-q0

In Algorithmic Mathematics: What does injective mean?

**Before:**

An injective function is one where each output value is a unique input value.

**After:**

An injective function maps each input to a unique output.

### algorithmic-math-induction-base-q0

In Algorithmic Mathematics: Why does mathematical induction need an initial step?

**Before:**

The first statement is true only if the first statement is true.

**After:**

A base case proves the statement holds for the trivial case and then shows it holds for all cases.

### algorithmic-math-rounded-result-q0

In Algorithmic Mathematics: What result does an elementary machine operation return under the book's assumption?

**Before:**

An elementary machine operation returns the result of the operation.

**After:**

An elementary machine operation returns its result.

### algorithmic-math-nonassociative-q0

In Algorithmic Mathematics: Why can regrouping machine-arithmetic operations change a result?

**Before:**

The result is the same, but the machine-arithmetic operations are performed differently.

**After:**

The result is the same, but the machine-arithmetic operation is performed differently.

### algorithmic-math-weak-connectivity-q0

In Algorithmic Mathematics: What does weak connectivity mean for a digraph?

**Before:**

A digraph is weakly connected if there is a path from every vertex to every other vertex.

**After:**

A digraph is weakly connected if there is a directed path from every vertex to every other vertex.

### algorithmic-math-strong-connectivity-q0

In Algorithmic Mathematics: What does strong connectivity require?

**Before:**

A graph must have a connected component, and the graph must be connected.

**After:**

Strong connectivity means a graph can be drawn with no two vertices connected by a path of length greater than one.

### algorithmic-math-algorithm-prescription-q5

In Algorithmic Mathematics: What does a complete algorithmic prescription tell its executor?

**Before:**

A complete algorithmic prescription tells its executor what to do exactly, without ambiguity or uncertainty.

**After:**

An executable algorithm specifies the steps to solve a problem.

### algorithmic-math-forward-error-q5

In Algorithmic Mathematics: What numerical-analysis approach asks how much the computed answer deviates?

**Before:**

The residual method.

**After:**

The least-squares method seeks the solution that minimizes the sum of squared errors.

### algorithmic-math-partial-order-q5

In Algorithmic Mathematics: What structural requirements apply to a partial order without requiring total comparability?

**Before:**

A partial order must satisfy a binary relation that is reflexive, antisymmetric, and transitive.

**After:**

A partial order is a binary relation that is reflexive, antisymmetric, and transitive.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a good leader must possess a positive character and be able to inspire others.

**After:**

Britt Barak says a good leader must possess a strong sense of responsibility and trust.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a small project or a small team to build confidence and experience.

**After:**

Hadi Hariri recommends starting with a small, well-known project and gradually expanding to more complex ones.

### second-age-p030-f00-forward

In The Second Age of Computer Science: When was the original ALGOL 68 report published?

**Before:**

1968.

**After:**

1968.

### second-age-p030-f01-forward

In The Second Age of Computer Science: Where was the original ALGOL 68 report published?

**Before:**

In the same volume.

**After:**

In the journal Computer Systems Research and Development.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The algorithm runs in time proportional to the number of arithmetic operations, not the number of operations.

**After:**

The algorithm runs at the same cost for arithmetic operations of the same size.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation states that the expectation of a sum of independent random variables is the sum of their expectations.

**After:**

The linearity of expectation states that the expectation of a sum of independent random variables is the sum of their expectations.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

In their view, algorithms are ubiquitous and influence many aspects of modern life.

**After:**

In their view, algorithms are ubiquitous and influence many aspects of modern life.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

A baker does not reinvent bread making each day; he does it once and then repeats it.

**After:**

A baker does not reinvent bread making each day; he or she knows the process and can repeat it.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

A tractable problem is one that can be solved by a computer program, not necessarily by human computation.

**After:**

 tractable means computable; it means a problem can be solved by a computer.

### computability-computability-boundary-q0

In What Can Be Computed?: What boundary does computability theory study?

**Before:**

Computability theory studies the limits of what can be computed by a given formal system.

**After:**

Computability theory studies the limits of what can be computed by a given formal system.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

Jobs and projects can be stressful, and a junior programmer may feel pressure to deliver.

**After:**

Joining a team and contributing to a shared codebase can help improve quality and communication.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

Bill Gates says a good leader must possess strong communication skills, be able to make tough decisions, and be willing to take risks.

**After:**

Bill Gates says a good leader must possess strong communication skills, be able to make tough decisions, and be accountable for results.

### abstraction-regression

In The Age of Algorithms, why do the mechanic and the traffic officer describe the same car differently?

**Before:**

The mechanic describes the car as a car, while the traffic officer describes it as a car with a specific number of wheels.

**After:**

The traffic officer describes the car as having a red light, while the mechanic describes it as having a red light on.

### dynamic-programming-regression

In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?

**Before:**

A table entry is computed only when its value is needed for the first time.

**After:**

When the table entry is needed only once, it is computed once and stored.

