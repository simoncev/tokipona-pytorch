# Operating Systems: From 0 to 1 incremental SFT v10 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved math-thinking-v9 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 350 total. Continues v9 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.436150 | 2.403620 |
| new_paraphrases | 2.975270 | 2.953162 |
| new_held_out | 2.186843 | 2.186383 |
| v3_retention | 1.709073 | 1.712344 |
| v4_seen_retention | 0.644952 | 0.644826 |
| v5_seen_retention | 1.171803 | 1.175978 |
| v6_seen_retention | 2.482564 | 2.480350 |
| v7_seen_retention | 1.652300 | 1.652012 |
| v8_seen_retention | 1.785728 | 1.787396 |
| v9_seen_retention | 2.173131 | 2.168932 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### operating-system-problem-domain-q0

In Operating Systems: From 0 to 1: What is a problem domain?

**Before:**

A problem domain is a set of well-defined problems to be solved, rather than a general category of problems.

**After:**

A problem domain is a set of well-defined problems to be solved, rather than a general category of problems.

### operating-system-section-hex-dump-q0

In Operating Systems: From 0 to 1: How can readelf show a section as a hex dump?

**Before:**

Readelf displays the section's contents as a hex dump, allowing the reader to inspect its contents.

**After:**

Readelf displays the section's contents as a hex dump, allowing the reader to inspect its contents.

### operating-system-problem-domain-q5

In Operating Systems: From 0 to 1: What does the author mean by the world in which software produces effects?

**Before:**

The author means that software effects the world around it, not just the computer.

**After:**

The author means that software effects the world around it, not just the computer.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says good leadership involves a combination of skills and qualities, including the ability to inspire and motivate people.

**After:**

Britt Barak says good leadership involves a combination of skills and qualities, including the ability to inspire and motivate people.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri suggested starting with a small, practical project and then gradually expanding to more complex topics.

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

In the Journal of the ACM.

**After:**

In the Journal of the ACM.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The algorithm runs at the same cost for each arithmetic operation, not necessarily at the same cost for each arithmetic operation.

**After:**

The algorithm runs at the same cost for each arithmetic operation, not necessarily at the same cost for each arithmetic operation.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation says the sum of independent random variables is also independent and has the same expectation.

**After:**

The linearity of expectation says the sum of independent random variables is also independent and has the same expectation.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

In their book, they say algorithms are ubiquitous in modern life, from smartphones to smart homes.

**After:**

In their book, they say algorithms are ubiquitous in modern life, from smartphones to smart homes.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

A baker does not reinvent bread making each day; he or she knows the recipe and knows the ingredients.

**After:**

A baker does not reinvent bread making each day; he or she knows the recipe and knows the ingredients.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

A tractable problem is one that can be solved by a finite number of steps, rather than requiring an infinite amount of time or memory.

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

An algorithm specifies a finite finite-state finite-state transition table.

**After:**

An algorithm specifies a finite finite-state finite-state transition table.

### algorithmic-math-injective-q0

In Algorithmic Mathematics: What does injective mean?

**Before:**

An injective function maps each input to a unique output, never mapping the same input to the same output.

**After:**

An injective function maps each input to a unique output, never mapping the same input to the same output.

### math-thinking-logical-thinking-q0

In Essentials of Mathematical Thinking: What is the chief feature of mathematical thinking according to the author?

**Before:**

The author says mathematical thinking is systematic and systematic.

**After:**

The author says mathematical thinking is systematic and systematic.

### math-thinking-cut-and-choose-q0

In Essentials of Mathematical Thinking: What classical procedure does the author suggest for two people dividing cake?

**Before:**

Two people divide a cake equally between them.

**After:**

Two people divide a cake equally between them.

