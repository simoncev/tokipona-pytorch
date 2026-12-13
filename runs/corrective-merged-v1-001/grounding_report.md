# Source-assisted answers and additional retention checks

Passages were assigned using dataset evidence IDs. This tests use of a relevant passage, not search quality, unseen facts, or deployed RAG.

## probe-origin-0 (known_relevant_passage_supplied)

Reference: Muhammad ibn Musa al-Khwarizmi.

parent: The source of the word algorithm is Al-Khwārizmī.

checkpoint-192: The source of the word algorithm is Al-Khwārizmī.

## probe-dijkstra-0 (known_relevant_passage_supplied)

Reference: The vertex with the smallest tentative distance.

parent: Dijkstra can safely finalize the vertex with the minimum remaining shortest path length.

checkpoint-192: Dijkstra can safely finish the shortest path from the starting vertex to any other vertex.

## probe-gcd-0 (known_relevant_passage_supplied)

Reference: The greatest common divisor is the largest natural number dividing both given positive integers.

parent: The greatest common divisor is the largest positive integer that divides both numbers.

checkpoint-192: The greatest common divisor is the largest natural number dividing both input integers.

## merged-ea9ca2bfcd19d66f30e4 (known_relevant_passage_supplied)

Reference: One person's use need not reduce the amount available to another.

parent: A non-rival good is free for all users, whereas a rival good is exclusive to one user.

checkpoint-192: A non-rival good is free for all users, whereas a rival good is exclusive to one user.

## merged-613d154c3b6eb9933980 (known_relevant_passage_supplied)

Reference: On a negative instance a recognizer may reject or fail to return, but it must never accept that instance.

parent: A recognizer may return “no” on all negative instances.

checkpoint-192: A recognizer must return a positive answer.

## merged-7ae8c082ab6e958ecf14 (known_relevant_passage_supplied)

Reference: Start at the top, follow shortcut links, and descend through progressively finer lists.

parent: It searches for the desired element in a sorted list of candidate intervals and narrows the candidate interval to the desired element.

checkpoint-192: By choosing skip-list nodes at each level and linking them together.

## merged-96e7e957353c9b428f3c (known_relevant_passage_supplied)

Reference: Felix Krause says in the interview: everytimezone.com.

parent: Felix Krause uses Timezone.com.

checkpoint-192: Felix Krause says it is Everytimezone.com.

## merged-72e16f9c1435ee9a4279 (known_relevant_passage_supplied)

Reference: Two sorted lists are merged by repeatedly taking the smaller first remaining element, requiring linear time in their combined length.

parent: O(n log n).

checkpoint-192: O(n log n).

## merged-d3a18b1a82bc2304a315 (known_relevant_passage_supplied)

Reference: The legacy BIOS services are invoked with int and a service interrupt number, with routine choices and parameters supplied in the required registers.

parent: The BIOS service is called by the BIOS interrupt number.

checkpoint-192: The BIOS service is called by the BIOS interrupt number.

## merged-ef281e72f9f4e1c1db07 (known_relevant_passage_supplied)

Reference: A choice among alternative ways.

parent: According to Herbert Simon, Simon says, a style is a purposeful invention that describes a family of possible choices.

checkpoint-192: According to Herbert Simon, a style is a purposeful invention that describes a family of possible choices.

## merged-62a8268348a59297815d (known_relevant_passage_supplied)

Reference: If every one of n boxes held at most one object, there would be at most n objects, contradicting the presence of n plus one.

parent: An upper bound on the number of elements in a set shows that there must be at most that many elements.

checkpoint-192: ✐
✐
✐
✐
✐
✐
n ≥ 0, so n ≥ 0.

Answer: At most n elements.

## merged-eecd571800d1a56e1d44 (previously_correct_closed_book_control)

Reference: Logic gates implement Boolean functions that transform binary inputs into binary outputs.

parent: Logic gates implement Boolean functions that map inputs to Boolean outputs.

checkpoint-192: Logic gates implement Boolean functions that map inputs to Boolean outputs.

## algorithm (previously_correct_closed_book_control)

Reference: None

parent: An algorithm is a well-defined procedure for solving a problem or achieving a goal.

checkpoint-192: A computer program that solves a specific problem.

## algorithm-program (previously_correct_closed_book_control)

Reference: None

parent: A program is a set of instructions that a computer can execute, whereas an algorithm is a well-defined procedure for solving a problem.

checkpoint-192: A program is a set of instructions that a computer can execute.
