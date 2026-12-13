# Essentials of Mathematical Thinking incremental SFT v9 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved algorithmic-math-v8 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 300 total. Continues v8 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 1.860968 | 1.834828 |
| new_paraphrases | 3.100688 | 3.071467 |
| new_held_out | 3.310816 | 3.310408 |
| v3_retention | 1.757454 | 1.758006 |
| v4_seen_retention | 0.713296 | 0.712809 |
| v5_seen_retention | 1.146144 | 1.151844 |
| v6_seen_retention | 2.481587 | 2.483031 |
| v7_seen_retention | 1.728596 | 1.726970 |
| v8_seen_retention | 1.850526 | 1.853326 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### math-thinking-logical-thinking-q0

In Essentials of Mathematical Thinking: What is the chief feature of mathematical thinking according to the author?

**Before:**

The author says mathematical thinking is systematic and systematic thinking is systematic.

**After:**

The author says mathematical thinking is systematic and systematic thinking is systematic.

### math-thinking-balanced-controls-q0

In Essentials of Mathematical Thinking: What does a balanced comparison of two pearls establish when exactly one pearl is abnormal?

**Before:**

The other pearl is normal.

**After:**

The other pearl is normal.

### math-thinking-logical-thinking-q5

In Essentials of Mathematical Thinking: What makes mathematical thinking more than an unsupported guess?

**Before:**

A correct answer is supported by a proof.

**After:**

A correct answer is supported by a proof.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a good leader must possess a strong sense of responsibility and trust.

**After:**

Britt Barak says a good leader must possess a strong sense of self and be able to manage his or her own emotions.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a small, well-known project and gradually expanding to more complex ones.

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

In the journal Computer Systems Research and Development.

**After:**

In the journal Computer Systems Research and Development.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The algorithm runs at the same cost for arithmetic operations of the same size.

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

A baker does not reinvent bread making each day; he or she knows the process and can repeat it.

**After:**

A baker does not reinvent bread making each day; he or she knows the process and can repeat it.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

 tractable means computable; it means a problem can be solved by a computer.

**After:**

A tractable problem is one that can be solved by a computer program.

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

An algorithm specifies a finite set of well-defined steps.

### algorithmic-math-injective-q0

In Algorithmic Mathematics: What does injective mean?

**Before:**

An injective function maps each input to a unique output.

**After:**

An injective function maps each input to a unique output.

