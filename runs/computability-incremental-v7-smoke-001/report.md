# Computability incremental SFT v7 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved age-algorithms-v6 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 200 total. Continues v6 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.792852 | 2.765712 |
| new_paraphrases | 2.564077 | 2.550805 |
| new_held_out | 2.294773 | 2.291549 |
| v3_retention | 1.925831 | 1.923266 |
| v4_seen_retention | 0.841934 | 0.841250 |
| v5_seen_retention | 1.279801 | 1.280678 |
| v6_seen_retention | 2.505205 | 2.507611 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

It means that a problem can be solved by a finite number of steps.

**After:**

It means that a problem can be solved by a finite number of steps.

### computability-configuration-q0

In What Can Be Computed?: What information makes up a Turing-machine configuration?

**Before:**

The tape, the current state of the tape, the current symbol on the tape, and the current symbol on the head.

**After:**

The tape, the current state of the tape, the current symbol on the tape, and the current symbol on the head.

### computability-tractable-q5

In What Can Be Computed?: What is meant by saying that a computational problem is practically manageable?

**Before:**

It is possible to solve it by breaking it down into smaller, more manageable parts.

**After:**

It is possible to solve it by breaking it down into smaller, more manageable parts.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says leaders must be able to inspire and motivate people.

**After:**

Britt Barak says leaders must be able to inspire and motivate people.

### kwv2-prior-dev-01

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

In the journal Computer Science.

**After:**

In the journal Computer Science.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The cost of arithmetic operations is assumed to be constant.

**After:**

The cost of arithmetic operations is assumed to be constant.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation holds for the sum of independent random variables.

**After:**

The linearity of expectation holds for the sum of independent random variables.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

They see them in the way we communicate, work, and interact with the world.

**After:**

They see them in the way we communicate, work, and interact with the world.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

The baker must know the recipe and the process.

**After:**

The baker must know the recipe and the process.

