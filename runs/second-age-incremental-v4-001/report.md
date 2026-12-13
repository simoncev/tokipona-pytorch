# Second Age incremental SFT v4 experiment

Trained 550 candidate examples for 1100 CPU updates continuing the saved keyword-v3 adapter.

500 questions from 250 source cards: 450 train, 50 held out; 100 v3 replay examples. Training continues v3 weights with a fresh optimizer. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 1.677114 | 1.520872 |
| new_held_out | 2.471178 | 2.229731 |
| v3_retention | 2.379111 | 2.391190 |

New seen-question loss uses exact training questions; held-out cards share no fact IDs. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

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

### second-age-p056-f00-forward

In The Second Age of Computer Science: Who wrote Goto Statement Considered Harmful?

**Before:**

Stevenaturing, a computer science professor.

**After:**

Bjarne Stroustrup.

### second-age-p056-f01-forward

In The Second Age of Computer Science: When was Dijkstra’s goto letter published?

**Before:**

1972.

**After:**

1972.

### second-age-p013-f00-forward

In The Second Age of Computer Science: What was Curriculum 68 intended to recommend?

**Before:**

To teach programming and computer science.

**After:**

To teach programming.

### second-age-p013-f00-reverse

In The Second Age of Computer Science: Which ACM report recommended an academic computer science curriculum around 1968?

**Before:**

The ACM Computer Science Education Report.

**After:**

The ACM Computer Science Education Report.

### second-age-p013-f01-forward

In The Second Age of Computer Science: Which organization published Curriculum 68?

**Before:**

The Computer Science Education Foundation.

**After:**

The National Curriculum Committee.

### second-age-p013-f01-reverse

In The Second Age of Computer Science: What curriculum report did the ACM sponsor in 1968?

**Before:**

The ACM sponsored a curriculum report on computer science education.

**After:**

The ACM sponsored a curriculum report on the computer science curriculum for the 1968-1969 academic year.

### v4-retention-kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Being a good listener, being able to admit when something is not working, and being willing to admit when you are wrong.

**After:**

Britt Barak says a leader must be able to inspire and motivate people.

### v4-retention-kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a topic that interests him, such as a new programming language or a new technology.

**After:**

Hadi Hariri recommends starting with a topic that is familiar to the audience and then gradually expand.

### v4-retention-kwv2-prior-dev-02

In Living by the Code: What reassurance does Hadi Hariri offer someone who doubts they have anything to share?

**Before:**

Hadi Hariri says they can share their experience and help others.

**After:**

Hadi Hariri says they can share their experience and be confident in their story.

### v4-retention-kwv2-prior-dev-03

In Living by the Code: Why do written books suit Sarah Olson better than audio podcasts?

**Before:**

Sarah Olson says written books are more engaging and easier to read, while audio podcasts are more portable and easier to listen to on the go.

**After:**

Sarah Olson says written books are more engaging and easier to read.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

Take breaks, learn from others, and focus on one task at a time.

**After:**

Take breaks, learn from others, and focus on one task at a time.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

Effective leadership requires strong communication, vision, and the ability to inspire and motivate others.

**After:**

A good leader must be able to inspire and motivate people, make tough decisions, and manage a team.

