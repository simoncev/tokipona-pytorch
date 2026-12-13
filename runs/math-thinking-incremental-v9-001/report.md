# Essentials of Mathematical Thinking incremental SFT v9 experiment

Trained 480 candidate examples for 1440 CPU updates continuing the saved algorithmic-math-v8 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 300 total. Continues v8 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.467350 | 2.139957 |
| new_paraphrases | 2.809742 | 2.485154 |
| new_held_out | 2.669102 | 2.599518 |
| v3_retention | 2.513224 | 2.551134 |
| v4_seen_retention | 1.346505 | 1.264619 |
| v5_seen_retention | 1.921147 | 1.881967 |
| v6_seen_retention | 2.359879 | 2.335558 |
| v7_seen_retention | 2.066119 | 2.019439 |
| v8_seen_retention | 1.804828 | 1.757060 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### math-thinking-logical-thinking-q0

In Essentials of Mathematical Thinking: What is the chief feature of mathematical thinking according to the author?

**Before:**

The author says mathematical thinking is systematic and systematic thinking is systematic.

**After:**

The author says mathematical thinking is systematic and systematic.

### math-thinking-cut-and-choose-q0

In Essentials of Mathematical Thinking: What classical procedure does the author suggest for two people dividing cake?

**Before:**

They divide it equally.

**After:**

Two people divide a cake equally between them.

### math-thinking-random-mechanism-q0

In Essentials of Mathematical Thinking: Why does a random-chord problem need more detail than the word random?

**Before:**

A random-chord problem is a finite set of chords, not all of which are drawn.

**After:**

A random-chord problem is a finite set of chords, not necessarily randomly chosen, and its properties depend on the set.

### math-thinking-balanced-controls-q0

In Essentials of Mathematical Thinking: What does a balanced comparison of two pearls establish when exactly one pearl is abnormal?

**Before:**

The other pearl is normal.

**After:**

The two pearls are equally balanced, and the abnormal one is not heavier or lighter than the other.

### math-thinking-group-weighing-q0

In Essentials of Mathematical Thinking: How does the author begin organizing the nine pearls for efficient weighing?

**Before:**

The author starts by weighing the largest pearl against the smallest one, then proceeds to weigh the largest against the second-largest, and so on.

**After:**

The author begins by weighing the largest pearl against the smallest, then the next largest against the next largest, and so on.

### math-thinking-platonic-definition-q0

In Essentials of Mathematical Thinking: What regularity conditions define a classical convex Platonic solid?

**Before:**

A convex polyhedron is a convex polytope with no degenerate vertices.

**After:**

A convex polyhedron is regular if every face is convex and every edge is connected.

### math-thinking-platonic-count-q0

In Essentials of Mathematical Thinking: How many classical convex Platonic solids exist?

**Before:**

Six.

**After:**

Six.

### math-thinking-logical-thinking-q5

In Essentials of Mathematical Thinking: What makes mathematical thinking more than an unsupported guess?

**Before:**

A correct answer is supported by a proof.

**After:**

A correct answer is supported by the underlying mathematical structure.

### math-thinking-pigeonhole-q5

In Essentials of Mathematical Thinking: What follows when too many objects are assigned to too few separate containers?

**Before:**

A container is a container of objects.

**After:**

A box can contain more than one object, so it must have a capacity.

### math-thinking-borda-points-q5

In Essentials of Mathematical Thinking: What scoring process turns full preference rankings into a Borda total?

**Before:**

A Borda total is the average of the full preference rankings.

**After:**

The Borda total is the average of the full preference rankings, weighted by the number of preferences.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a good leader must possess a strong sense of responsibility and trust.

**After:**

Britt Barak says good leadership involves a combination of skills and qualities, including the ability to inspire and motivate people.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a small, well-known project and gradually expanding to more complex ones.

**After:**

Hadi Hariri suggested starting with a small, practical project and then gradually expanding to more complex topics.

### second-age-p030-f00-forward

In The Second Age of Computer Science: When was the original ALGOL 68 report published?

**Before:**

1968.

**After:**

1968.

### second-age-p030-f01-forward

In The Second Age of Computer Science: Where was the original ALGOL 68 report published?

**Before:**

In the journal Computer Systems Research and Development.

**After:**

In the Journal of the ACM.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The algorithm runs at the same cost for arithmetic operations of the same size.

**After:**

The algorithm runs at the same cost for each arithmetic operation, not necessarily at the same cost for each arithmetic operation.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation states that the expectation of a sum of independent random variables is the sum of their expectations.

**After:**

The linearity of expectation says the sum of independent random variables is also independent and has the same expectation.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

In their view, algorithms are ubiquitous and influence many aspects of modern life.

**After:**

In their book, they say algorithms are ubiquitous in modern life, from smartphones to smart homes.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

A baker does not reinvent bread making each day; he or she knows the process and can repeat it.

**After:**

A baker does not reinvent bread making each day; he or she knows the recipe and knows the ingredients.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

 tractable means computable; it means a problem can be solved by a computer.

**After:**

A tractable problem is one that can be solved by a finite number of steps, rather than requiring an infinite amount of time or memory.

### computability-computability-boundary-q0

In What Can Be Computed?: What boundary does computability theory study?

**Before:**

Computability theory studies the limits of what can be computed by a given formal system.

**After:**

Computability theory studies the limits of what can be computed by a given formal system.

### algorithmic-math-algorithm-prescription-q0

In Algorithmic Mathematics: What must an algorithm specify?

**Before:**

An algorithm specifies a finite set of well-defined steps.

**After:**

An algorithm specifies a finite finite-state finite-state transition table.

### algorithmic-math-injective-q0

In Algorithmic Mathematics: What does injective mean?

**Before:**

An injective function maps each input to a unique output.

**After:**

An injective function maps each input to a unique output, never mapping the same input to the same output.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

Joining a team and contributing to a shared codebase can help improve quality and communication.

**After:**

A junior programmer can improve code quality and communication by learning to write readable, maintainable, and testable code.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

Bill Gates says a good leader must possess strong communication skills, be able to make tough decisions, and be accountable for results.

**After:**

Bill Gates says a good leader must possess strong communication skills, vision, and the ability to make tough decisions.

### abstraction-regression

In The Age of Algorithms, why do the mechanic and the traffic officer describe the same car differently?

**Before:**

The traffic officer describes the car as having a red light, while the mechanic describes it as having a red light on.

**After:**

The traffic officer describes it as a red car with a red light, while the mechanic describes it as a red car with a red light and a red interior.

### dynamic-programming-regression

In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?

**Before:**

When the table entry is needed only once, it is computed once and stored.

**After:**

The table stores the results of subproblems and can avoid redundant computation.

