# Large Language Models Projects incremental experiment

Continued the From Neuron to Brain adapter on source-linked questions and earlier-book replay.

Separate-page held cards, reserved wordings, seen examples and earlier-book retention are evaluated separately. Lower loss does not establish factual accuracy.

| Scope | Before loss | After loss |
|---|---:|---:|
| new_held_cards | 3.518564 | 3.496716 |
| new_paraphrases | 3.369954 | 3.320616 |
| new_seen | 3.225597 | 3.151192 |
| prior_retention | 2.672695 | 2.683022 |

## llm-projects-65-0 (new_seen)

In Large Language Models Projects, why does Martra set MAX_NEWS before processing articles?

Before: Martra sets MAX_NEWS to 1000 before processing articles. This threshold determines the maximum number of news articles to be processed at once.

After: Martra sets MAX_NEWS to 1000 before processing articles. This threshold determines the maximum number of news articles to be processed at once.

## llm-projects-86-0 (new_seen)

In Large Language Models Projects, where does the news example store the article text and its source link?

Before: The example stores the article text and its link.

After: The example stores the article text and its link in the same place.

## llm-projects-125-0 (new_held_cards)

In Large Language Models Projects, what kind of input does the chapter's data analysis agent work with?

Before: The data analysis agent works with text data from a chapter.

After: The data analysis agent works with text data from a chapter.

## llm-projects-125-1 (new_held_cards)

Which file format is used by Martra's data analysis agent?

Before: The data analysis agent uses a text-based format.

After: The data analysis agent uses the Martra data format.

## llm-projects-65-2 (new_paraphrases)

How does the news example keep data loading manageable on a small machine?

Before: The example loads data in chunks, so it can handle a small machine. It can also handle a large machine.

After: The example loads data in chunks, so it can handle a large number of requests without overwhelming the machine.

## llm-projects-86-2 (new_paraphrases)

How does the news document preserve its provenance alongside the text?

Before: The news document contains the author's name and the date. The author's name is the author's real name, and the date is the date of publication.

After: The news document preserves the author's name and the date of publication.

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

Before: An algorithm is a set of well-defined instructions that transforms a problem into a solution. It describes the steps needed to solve the problem.

After: An algorithm is a set of well-defined instructions that transforms a problem into a solution. It describes the steps needed to solve the problem.

## algorithm-program (prior_general_diagnostic)

How does an algorithm differ from a computer program?

Before: An algorithm is a procedure that solves a problem by transforming input into output. A computer program is a sequence of instructions that a computer can execute.

After: An algorithm is a procedure that solves a problem by transforming input into output. A computer program is a sequence of instructions that a computer can execute.
