# Algorithmic Mathematics incremental SFT v8 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved computability-v7 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 250 total. Continues v7 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.646418 | 2.617005 |
| new_paraphrases | 2.368733 | 2.352309 |
| new_held_out | 3.115042 | 3.111425 |
| v3_retention | 1.831207 | 1.831644 |
| v4_seen_retention | 0.794989 | 0.795008 |
| v5_seen_retention | 1.211889 | 1.213717 |
| v6_seen_retention | 2.503554 | 2.504356 |
| v7_seen_retention | 1.813488 | 1.813005 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### algorithmic-math-algorithm-prescription-q0

In Algorithmic Mathematics: What must an algorithm specify?

**Before:**

An algorithm specifies a finite set of inputs and a finite set of outputs.

**After:**

An algorithm specifies a finite set of inputs and a finite set of outputs.

### algorithmic-math-rounded-result-q0

In Algorithmic Mathematics: What result does an elementary machine operation return under the book's assumption?

**Before:**

An elementary machine operation returns the result of the operation.

**After:**

An elementary machine operation returns the result of the operation.

### algorithmic-math-algorithm-prescription-q5

In Algorithmic Mathematics: What does a complete algorithmic prescription tell its executor?

**Before:**

A complete algorithmic prescription tells its executor what to do exactly, without ambiguity or uncertainty.

**After:**

A complete algorithmic prescription tells its executor what to do exactly, without ambiguity or uncertainty.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a good leader must possess a positive character and be able to inspire others.

**After:**

Britt Barak says a good leader must possess a positive character and be able to inspire others.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a small project or a small team to build confidence and experience.

**After:**

Hadi Hariri recommends starting with a small project or a small team to build confidence and experience.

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

In the same volume.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The algorithm runs in time proportional to the number of arithmetic operations, not the number of operations.

**After:**

The algorithm runs in time proportional to the number of arithmetic operations, not the number of operations.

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

They see them in the places where people interact with computers, such as on smartphones, in cars, and in homes.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

A baker does not reinvent bread making each day; he does it once and then repeats it.

**After:**

A baker does not reinvent bread making each day; he does it once and then repeats it.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

A tractable problem is one that can be solved by a computer program, not necessarily by human computation.

**After:**

A tractable problem is one that can be solved by a computer program, not necessarily by human computation.

### computability-computability-boundary-q0

In What Can Be Computed?: What boundary does computability theory study?

**Before:**

Computability theory studies the limits of what can be computed by a given formal system.

**After:**

Computability theory studies the limits of what can be computed by a given formal system.

