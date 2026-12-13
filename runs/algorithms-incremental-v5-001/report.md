# Algorithms incremental SFT v5 experiment

Trained 366 candidate examples for 732 CPU updates continuing the saved second-age-v4 adapter.

240 questions from 120 source cards: 216 train, 24 held out on three pages; 50 Living by the Code and 100 Second Age replay examples. Continues v4 adapter weights with a fresh optimizer. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.148240 | 2.027728 |
| new_held_out | 2.271156 | 2.209948 |
| v3_retention | 2.391190 | 2.390792 |
| v4_seen_retention | 1.520872 | 1.469619 |

New seen-question loss uses exact training questions; held-out cards share no fact IDs but can share concepts. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

Post-completion assistant review: lower loss did not translate into consistently correct answers. The tuned model still answers the Markov sign-condition question incorrectly and produces `1/2k` instead of the reference `1/k`. Its answer about linearity of expectation adds an unnecessary independence condition. This is an experimental candidate, not evidence of reliable algorithms knowledge. This qualitative review is not a scored accuracy benchmark.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The cost of arithmetic operations is assumed to be constant.

**After:**

The arithmetic operations are performed with the same cost, regardless of the arithmetic operation.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation says that the expectation of the sum of random variables is equal to the sum of their expectations.

**After:**

The linearity of expectation holds for the sum of independent random variables.

### algorithms-p066-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What counts as a good random splitter in the selection analysis?

**Before:**

A random element.

**After:**

A random element chosen uniformly from the set of possible elements.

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

When the probability of the tail is small.

### algorithms-p050-f01-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What upper bound does Markov give for Pr(X >= k E[X])?

**Before:**

1/2.

**After:**

1/2k.

### v5-retention-kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a leader must be able to inspire and motivate people.

**After:**

Britt Barak says a leader must be a good person, have a strong sense of responsibility, and be able to make good decisions.

### v5-retention-kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a topic that is familiar to the audience and then gradually expand.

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

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

Take breaks, learn from others, and focus on one task at a time.

**After:**

Take breaks, learn from others, and focus on one task at a time.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

A good leader must be able to inspire and motivate people, make tough decisions, and manage a team.

**After:**

A good leader must be able to inspire and motivate people, make tough decisions, and manage the team.

