# Second Age incremental SFT v4 experiment

Trained 5 candidate examples for 2 CPU updates continuing the saved keyword-v3 adapter.

500 questions from 250 source cards: 450 train, 50 held out; 100 v3 replay examples. Training continues v3 weights with a fresh optimizer. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 0.469715 | 0.468125 |
| new_held_out | 2.236406 | 2.232504 |
| v3_retention | 1.967837 | 1.969925 |

New seen-question loss uses exact training questions; held-out cards share no fact IDs. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### second-age-p030-f00-forward

In The Second Age of Computer Science: When was the original ALGOL 68 report published?

**Before:**

1968.

**After:**

1968.

### second-age-p013-f00-forward

In The Second Age of Computer Science: What was Curriculum 68 intended to recommend?

**Before:**

To teach programming and computer science.

**After:**

To teach programming and computer science.

### second-age-p013-f00-reverse

In The Second Age of Computer Science: Which ACM report recommended an academic computer science curriculum around 1968?

**Before:**

The ACM Computer Science Education Report.

**After:**

The ACM Computer Science Education Report.

### v4-retention-kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Being a good listener, being able to admit when something is not working, and being willing to admit when you are wrong.

**After:**

Being a good listener, being able to admit when something is not working, and being willing to admit when you are wrong.

### v4-retention-kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a topic that interests him, such as a new programming language or a new technology.

**After:**

Hadi Hariri recommends starting with a topic that interests him, such as a new programming language or a new technology.

