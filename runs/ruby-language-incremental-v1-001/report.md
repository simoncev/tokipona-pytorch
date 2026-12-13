# The Ruby Programming Language incremental experiment

Continued the The Creativity Code adapter on source-linked questions and earlier-book replay.

Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.

| Scope | Before loss | After loss |
|---|---:|---:|
| new_held_cards | 2.200369 | 2.186855 |
| new_paraphrases | 3.063239 | 3.009124 |
| new_seen | 2.583866 | 2.516697 |
| prior_retention | 2.654042 | 2.657233 |

## ruby-language-24-0 (new_seen)

In The Ruby Programming Language, how does the book add a stepping iterator to Ruby's existing Range class?

Before: A stepping iterator is a class that returns a range of steps. The book adds a stepping iterator to the Range class, which returns a Range with a step of 1.

After: A stepping iterator is a class that returns a range of steps. Ruby's Range class uses a stepping iterator to return steps.

## ruby-language-41-0 (new_seen)

In The Ruby Programming Language, where must the markers for a Ruby embedded document appear?

Before: A Ruby embedded document must appear at the beginning of a file.

After: A Ruby embedded document must appear at the beginning of a Ruby program.

## ruby-language-75-0 (new_held_cards)

In The Ruby Programming Language, which Ruby method checks two strings for compatible encodings?

Before: The Encoding.default method.

After: require 'encodings' then require 'rubygems' then require 'encodings/unicode' then require 'encodings/unicode/unicode_compatibility' then require 'encodings/unicode/unicode_compatibility/compatibility_table' then require 'encodings/unicode/unicode_compatibility/compatibility_table.rb' then require 'encodings/unicode/unicode_compatibility/compatibility_table.

## ruby-language-75-1 (new_held_cards)

What does Encoding.compatible? return when two strings have incompatible encodings?

Before: Encoding.compatible returns a boolean indicating whether the input strings can be encoded.

After: Encoding.compatible returns a boolean indicating whether the two strings can be encoded together.

## ruby-language-24-2 (new_paraphrases)

What does it mean for Ruby's Range class to be open?

Before: Ruby's Range class is an immutable sequence of numbers. Its values are not changed.

After: Ruby's Range class is an instance of the Range class, which is an immutable sequence of numbers. It is an open class, meaning it can be created with a finite range and can be used to create instances of that range.

## ruby-language-41-2 (new_paraphrases)

How should a programmer align the two embedded-document markers?

Before: The programmer should align the two markers with the same line number.

After: The programmer should align the two markers with the same line number.

## probe-origin-0 (prior_corrected_fact)

Which mathematician's name is the source of the word algorithm?

Before: Muhammad ibn Musa al-Khwarizmi.

After: Muhammad ibn Musa al-Khwarizmi.

## probe-origin-1 (prior_corrected_fact)

Identify the mathematician behind the name algorithm.

Before: Muhammad ibn Musa al-Khwarizmi.

After: Muhammad ibn Musa al-Khwarizmi.

## probe-origin-2 (prior_corrected_fact)

The word algorithm derives from which person's name?

Before: Alan Turing.

After: Alan Turing.

## algorithm (prior_general_diagnostic)

What is algorithm?

Before: An algorithm is a set of well-defined instructions that transforms a problem into a solution. It describes the steps needed to solve the problem and is often expressed in a programming language.

After: An algorithm is a set of well-defined instructions that transforms a problem into a solution. It describes the steps needed to solve the problem and can be implemented in any programming language.

## algorithm-program (prior_general_diagnostic)

How does an algorithm differ from a computer program?

Before: A program is a set of instructions that a computer can execute. An algorithm is a step-by-step procedure that a computer can follow.

After: A program is a set of instructions that a computer can execute. An algorithm is a step-by-step procedure that a computer can follow.
