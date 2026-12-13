# Algorithms incremental SFT v5 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved second-age-v4 adapter.

240 questions from 120 source cards: 216 train, 24 held out on three pages; 50 Living by the Code and 100 Second Age replay examples. Continues v4 adapter weights with a fresh optimizer. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.097674 | 2.095088 |
| new_held_out | 2.148860 | 2.147592 |
| v3_retention | 1.949915 | 1.950302 |
| v4_seen_retention | 0.963481 | 0.964010 |

New seen-question loss uses exact training questions; held-out cards share no fact IDs but can share concepts. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The cost of arithmetic operations is assumed to be constant.

**After:**

The cost of arithmetic operations is assumed to be constant.

### algorithms-p050-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: Which sign restriction is required for Markov's inequality?

**Before:**

The sign of the probability of the event.

**After:**

The sign of the probability of the event.

### algorithms-p050-f00-reverse

In Design and Analysis of Algorithms: A Contemporary Perspective: When is a mean alone insufficient for applying Markov's upper-tail bound?

**Before:**

When the distribution is not normal.

**After:**

The mean alone is not sufficient for applying Markov's upper-tail bound.

### v5-retention-kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a leader must be able to inspire and motivate people.

**After:**

Britt Barak says a leader must be able to inspire and motivate people.

### v5-retention-kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a topic that is familiar to the audience and then gradually expand.

**After:**

Hadi Hariri recommends starting with a topic that is familiar to the audience and then gradually expand.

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

