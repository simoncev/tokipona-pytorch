# The Age of Algorithms incremental SFT v6 experiment

Trained 441 candidate examples for 882 CPU updates continuing the saved algorithms-v5 adapter.

240 questions from 120 source cards: 216 train, 24 held out on three pages; 75 replay examples each from Living by the Code, Second Age and Design and Analysis of Algorithms. Continues v5 adapter weights with a fresh optimizer. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.590255 | 2.469721 |
| new_held_out | 2.548255 | 2.517110 |
| v3_retention | 2.390792 | 2.437764 |
| v4_seen_retention | 1.469619 | 1.435556 |
| v5_seen_retention | 2.027728 | 1.994893 |

New seen-question loss uses exact training questions; held-out cards share no fact IDs but can share concepts. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

Post-completion assistant review: first-book development loss worsened. The user's dynamic-programming regression prompt is still answered incorrectly: “When the table entry is not needed again.” Several new-book diagnostics remain unsupported, including the program/computer and banknote questions. The lower new-book losses do not establish reliable factual recall. This qualitative review is not a scored benchmark.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

They see them in the way we communicate, work, and interact with the world.

**After:**

They see them in the way we communicate, work, and interact with the world.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

A practiced baker knows the process and can make bread without reinventing it.

**After:**

The baker must know the recipe and the process.

### age-algorithms-p028-f00-forward

In The Age of Algorithms: What other objects must be considered to explain the modern importance of algorithms?

**Before:**

Data structures, computational complexity, and the human experience.

**After:**

Data structures, computational complexity, and the human experience.

### age-algorithms-p057-f00-forward

In The Age of Algorithms: Why do the mechanic and traffic officer use different descriptions of a car?

**Before:**

The mechanic describes the car’s mechanical condition, while the traffic officer describes its behavior.

**After:**

The mechanic describes the car as having a problem, while the traffic officer describes the car as having a violation.

### age-algorithms-p057-f00-reverse

In The Age of Algorithms: Which viewpoint needs more internal car detail, the mechanic's or the traffic officer's?

**Before:**

The mechanic's view.

**After:**

The mechanic's view.

### age-algorithms-p057-f01-forward

In The Age of Algorithms: How can the same banknote have several accurate descriptions?

**Before:**

It can be a different banknote.

**After:**

It can be a different banknote.

### v6-retention-kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says a leader must be a good person, have a strong sense of responsibility, and be able to make good decisions.

**After:**

Britt Barak says leaders must be able to inspire and motivate people.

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

In the journal Computer Science.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The arithmetic operations are performed with the same cost, regardless of the arithmetic operation.

**After:**

The cost of arithmetic operations is assumed to be constant.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation holds for the sum of independent random variables.

**After:**

The linearity of expectation holds for the sum of independent random variables.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

Take breaks, learn from others, and focus on one task at a time.

**After:**

Take breaks, learn from others, and focus on one task at a time.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

A good leader must be able to inspire and motivate people, make tough decisions, and manage the team.

**After:**

A good leader must be able to inspire and motivate people.

### dynamic-programming-regression

In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?

**Before:**

When the table entry is not needed again, it is computed once and stored.

**After:**

When the table entry is not needed again.

