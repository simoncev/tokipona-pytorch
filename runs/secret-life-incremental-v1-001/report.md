# The Secret Life of Programs incremental experiment

Continued the Learn to Code adapter on source-linked questions and earlier-book replay.

Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.

| Scope | Before loss | After loss |
|---|---:|---:|
| new_held_cards | 2.640477 | 2.634390 |
| new_paraphrases | 2.876035 | 2.824794 |
| new_seen | 2.703463 | 2.630418 |
| prior_retention | 2.596398 | 2.603300 |

## steinhart-66-0 (new_seen)

In The Secret Life of Programs, how does quoted-printable represent an escaped byte?

Before: A quoted-printable byte is represented by a backslash-escaped printable character, which is a printable character surrounded by backslashes.

After: A quoted-printable byte is represented by a backslash-escaped character, not by a literal backslash.

## steinhart-96-0 (new_seen)

In The Secret Life of Programs, why can differential signaling reject noise shared by both wires?

Before: A differential signaling pair uses a differential voltage to represent a logic-on-off signal, eliminating noise that can be shared between wires.

After: Differential signaling uses a differential voltage, where both wires have a positive voltage and a negative voltage, and the difference between them is used to represent the signal.

## steinhart-126-0 (new_held_cards)

In The Secret Life of Programs, why can reading a nearby sector of a spinning disk still take time?

Before: The disk spins at constant angular velocity, so the distance traveled in time t remains constant.

After: The disk spins at constant speed, so reading a sector takes the same time as reading the next one.

## steinhart-126-1 (new_held_cards)

When is the rotational wait for a target sector almost a full turn?

Before: A sector is rotated one full turn when the sector number is one more than the sector number of the target.

After: A sector is waiting for a target when it has rotated one full revolution.

## steinhart-66-2 (new_paraphrases)

What allows quoted-printable to carry eight-bit values over a seven-bit path?

Before: A byte can hold eight bits, and the quoted-printable character can be represented as a byte.

After: A byte can hold eight bits, and the quoted-printable character can be represented as a byte.

## steinhart-96-2 (new_paraphrases)

What quantity lets a differential receiver suppress interference common to both inputs?

Before: The differential input multiplies the sum of the two inputs, dividing the sum by two.

After: The differential input multiplies the sum of the two inputs, dividing the sum by two.

## probe-origin-0 (prior_corrected_fact)

Which mathematician's name is the source of the word algorithm?

Before: Muhammad ibn Musa al-Khwarizmi.

After: Muhammad ibn Musa al-Khwarizmi.

## probe-origin-1 (prior_corrected_fact)

Identify the mathematician behind the name algorithm.

Before: Muhammad Ali Jaffari.

After: Muhammad ibn Musa al-Khwarizmi.

## probe-origin-2 (prior_corrected_fact)

The word algorithm derives from which person's name?

Before: Alan Turing.

After: Alan Turing.

## algorithm (prior_general_diagnostic)

What is algorithm?

Before: An algorithm is a procedure for solving a problem by transforming given input into a corresponding output.

After: An algorithm is a set of well-defined instructions that transforms input into output.

## algorithm-program (prior_general_diagnostic)

How does an algorithm differ from a computer program?

Before: A program is a set of instructions that a computer can execute, whereas an algorithm is a procedure that solves a problem.

After: A program is a set of instructions that a computer can execute, whereas an algorithm is a procedure that solves a problem.
