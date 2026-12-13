# The Age of Algorithms incremental SFT v6 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved algorithms-v5 adapter.

240 questions from 120 source cards: 216 train, 24 held out on three pages; 75 replay examples each from Living by the Code, Second Age and Design and Analysis of Algorithms. Continues v5 adapter weights with a fresh optimizer. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.746393 | 2.743891 |
| new_held_out | 1.591080 | 1.588865 |
| v3_retention | 1.882810 | 1.882110 |
| v4_seen_retention | 0.899294 | 0.897363 |
| v5_seen_retention | 1.293522 | 1.294561 |

New seen-question loss uses exact training questions; held-out cards share no fact IDs but can share concepts. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

They see them in the way we communicate, work, and interact with the world.

**After:**

They see them in the way we communicate, work, and interact with the world.

### age-algorithms-p057-f00-forward

In The Age of Algorithms: Why do the mechanic and traffic officer use different descriptions of a car?

**Before:**

The mechanic describes the car’s mechanical condition, while the traffic officer describes its behavior.

**After:**

The mechanic describes the car’s mechanical condition, while the traffic officer describes its behavior.

### age-algorithms-p057-f00-reverse

In The Age of Algorithms: Which viewpoint needs more internal car detail, the mechanic's or the traffic officer's?

**Before:**

The mechanic's view.

**After:**

The mechanic's view.

### v6-retention-kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a leader must be a good person, have a strong sense of responsibility, and be able to make good decisions.

**After:**

Britt Barak says a leader must be a good person, have a strong sense of responsibility, and be able to make good decisions.

### v6-retention-kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a topic that interests him.

**After:**

Hadi Hariri recommends starting with a topic that interests him.

### second-age-p030-f00-forward

In The Second Age of Computer Science: When was the original ALGOL 68 report published?

**Before:**

1968.

**After:**

1968.

### second-age-p030-f01-forward

In The Second Age of Computer Science: Where was the original ALGOL 68 report published?

**Before:**

The University of Cambridge.

**After:**

The University of Cambridge.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The arithmetic operations are performed with the same cost, regardless of the arithmetic operation.

**After:**

The arithmetic operations are performed with the same cost, regardless of the arithmetic operation.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation holds for the sum of independent random variables.

**After:**

The linearity of expectation holds for the sum of independent random variables.

