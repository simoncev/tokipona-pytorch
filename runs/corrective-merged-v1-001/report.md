# Incremental correction experiment

Three already-trained facts; reserved wording tests recall, not unseen-fact generalization.
Lexical rule counts are screening results, not factual accuracy scores.

| Step | Rule matches / 9 |
|---|---|
| 0 | 3 |
| 48 | 5 |
| 96 | 6 |
| 192 | 7 |

## Which mathematician's name is the source of the word algorithm?

Scope: trained_wording

Reference: Muhammad ibn Musa al-Khwarizmi.

Step 0: Alan Turing.

Step 48: Alan Turing.

Step 96: Alan Turing.

Step 192: Muhammad ibn Musa al-Khwarizmi.

## Identify the mathematician behind the name algorithm.

Scope: reserved_wording_of_taught_fact

Reference: Muhammad ibn Musa al-Khwarizmi.

Step 0: Alan Turing.

Step 48: Alan Turing.

Step 96: Richard Bellman.

Step 192: Muhammad ibn Musa al-Khwarizmi.

## The word algorithm derives from which person's name?

Scope: reserved_wording_of_taught_fact

Reference: Muhammad ibn Musa al-Khwarizmi.

Step 0: Alan Turing.

Step 48: Alan Turing.

Step 96: Alan Turing.

Step 192: Alan Turing.

## Which unsettled vertex can Dijkstra safely finalize?

Scope: trained_wording

Reference: The vertex with the smallest tentative distance.

Step 0: The vertex with the shortest remaining edge.

Step 48: The vertex with the shortest remaining shortest-path cost.

Step 96: The vertex with the smallest distance.

Step 192: The vertex with the smallest tentative distance.

## How does Dijkstra choose the next vertex whose distance becomes final?

Scope: reserved_wording_of_taught_fact

Reference: The vertex with the smallest tentative distance.

Step 0: Dijkstra visits the first unvisited vertex and updates its distance to zero.

Step 48: He stops at the vertex with the smallest remaining distance.

Step 96: He stops at the vertex with the smallest remaining distance.

Step 192: He stops at the vertex with the smallest distance.

## Among unsettled vertices, which distance determines Dijkstra's next choice?

Scope: reserved_wording_of_taught_fact

Reference: The vertex with the smallest tentative distance.

Step 0: The shortest unvisited vertex distance.

Step 48: The vertex with the smallest remaining distance.

Step 96: The vertex with the smallest remaining distance.

Step 192: The vertex with the smallest tentative distance.

## What is the greatest common divisor of two positive integers?

Scope: trained_wording

Reference: The greatest common divisor is the largest natural number dividing both given positive integers.

Step 0: Two positive integers are coprime if their greatest common divisor is one.

Step 48: The greatest common divisor is the largest positive integer dividing both numbers.

Step 96: The greatest common divisor is the largest natural number dividing both given positive integers.

Step 192: The greatest common divisor is the largest natural number dividing both given positive integers.

## Which positive number is called the greatest common divisor of two integers?

Scope: reserved_wording_of_taught_fact

Reference: The greatest common divisor is the largest natural number dividing both given positive integers.

Step 0: The greatest common divisor is the largest positive integer that divides both numbers exactly.

Step 48: The greatest common divisor is the largest positive integer dividing both given integers.

Step 96: The greatest common divisor is the largest positive integer dividing both given integers.

Step 192: The larger one.

## Explain what gcd(a, b) represents for positive integers a and b.

Scope: reserved_wording_of_taught_fact

Reference: The greatest common divisor is the largest natural number dividing both given positive integers.

Step 0: The greatest common divisor is the largest positive integer dividing both a and b.

Step 48: The greatest common divisor is the largest positive integer dividing both a and b.

Step 96: The greatest common divisor is the largest positive integer dividing both given positive integers.

Step 192: The greatest common divisor is the largest natural number dividing both given positive integers.

## How does a non-rival good differ from a rival one?

Scope: old_training_retention

Reference: One person's use need not reduce the amount available to another.

Step 0: A non-rival good is one that cannot be used by others to increase their own consumption.

Step 48: A non-rival good is one that cannot be used by others to increase their own consumption.

Step 96: A non-rival good is one that cannot be used by others to increase their own consumption.

Step 192: A non-rival good is one that cannot be used by more than one person at the same time.

## In What Can Be Computed?: What may a recognizer do on a negative instance?

Scope: old_training_retention

Reference: On a negative instance a recognizer may reject or fail to return, but it must never accept that instance.

Step 0: A recognizer may fail to recognize the instance and report that it is not in the training set.

Step 48: The recognizer may fail to recognize the instance.

Step 96: The recognizer may fail to recognize the instance.

Step 192: The recognizer may fail to recognize the instance.

## How does a skip-list search narrow the candidate interval?

Scope: old_training_retention

Reference: Start at the top, follow shortcut links, and descend through progressively finer lists.

Step 0: A skip-list stores intervals in a linked list, allowing them to be searched in linear time.

Step 48: By dividing the interval into smaller intervals and selecting the first candidate within each interval.

Step 96: By dividing the interval into smaller intervals and selecting the first candidate within each interval.

Step 192: By dividing the interval into smaller intervals and selecting the first candidate within each interval.

## In Living by the Code: Which website does Felix Krause use to visualize time zones?

Scope: old_training_retention

Reference: Felix Krause says in the interview: everytimezone.com.

Step 0: Felix Krause uses the World Time Zone Database.

Step 48: Felix Krause uses the World Time Zone Database.

Step 96: Felix Krause uses the World Time Zone Database.

Step 192: Felix Krause says on the interview: The World Time Zone Database.

## How much time is required to merge already sorted lists?

Scope: old_training_retention

Reference: Two sorted lists are merged by repeatedly taking the smaller first remaining element, requiring linear time in their combined length.

Step 0: O(n log n) in the worst case, where n is the number of elements in the lists.

Step 48: O(n log n) for merge sort.

Step 96: O(n), where n is the number of elements in the lists.

Step 192: O(n) for merge sort on already sorted lists.

## How does the bootloader call a BIOS service?

Scope: old_training_retention

Reference: The legacy BIOS services are invoked with int and a service interrupt number, with routine choices and parameters supplied in the required registers.

Step 0: The bootloader invokes the BIOS service, which is a routine that the BIOS can call to perform a specified function.

Step 48: The bootloader invokes the BIOS service.

Step 96: The BIOS service is invoked by the bootloader and passes parameters to the BIOS.

Step 192: The BIOS service is invoked by the bootloader and passes parameters to the BIOS.

## What precondition makes style possible according to Simon?

Scope: old_training_retention

Reference: A choice among alternative ways.

Step 0: A style is a way of using language, including the choice of words, syntax, and structure.

Step 48: A style is a way of using language.

Step 96: A style is a way of using language.

Step 192: A style is a linguistic feature that distinguishes one language from another.

## In Essentials of Mathematical Thinking: How does an upper bound on total contents establish the collision?

Scope: old_training_retention

Reference: If every one of n boxes held at most one object, there would be at most n objects, contradicting the presence of n plus one.

Step 0: An upper bound on the total contents of a set says that there is at most one element greater than the bound.

Step 48: An upper bound on the total contents shows that there is at most one more than that number of elements.

Step 96: The first collision is with the second-largest element, so the second-largest element must be at most the first-largest element.

Step 192: The first collision is with the second-largest element, so the second-largest element must be at most the first-largest element.
