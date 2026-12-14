# How to Think about Algorithms, Second Edition

Jeff Edmonds  /  Expanded question set

142 topics across 42 chapters. Page numbers refer to the PDF.

Each training topic has one reserved wording. All questions on the held pages are reserved.

## Train New

### Chapter 1 / [PDF page 23](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=23)

Source excerpt: the world. A compromise between these two is to have a loop invariant, which defines a road (or region) that you may not leave. As you travel, worry about one step at a time. You must

It is a statement about the computation that must hold at the start of every iteration, including the final exit check.

- In How to Think about Algorithms, what is a loop invariant?

- What is a loop invariant?

- How does Jeff Edmonds explain the purpose of a loop invariant?

### Chapter 1 / [PDF page 27](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=27)

Source excerpt: variables that must be true at the start of every iteration and when the loop terminates. If it is true, then the computation is still on the road. If it is false, then the algorithm has

Describe what must already be true at each iteration, then choose actions that advance the computation while restoring that description.

- In How to Think about Algorithms, why design an iterative algorithm in terms of states?

- Why design an iterative algorithm in terms of states?

- How does Jeff Edmonds explain state-based iterative design?

### Chapter 1 / [PDF page 28](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=28)

Source excerpt: them a number of times, adjusting what you have done, until they all fit together as required. Define Problem Define Loop Invariants Define Step Make Progress Initial Conditions Ending Exit Define Exit Condition Maintain Loop Inv

At the loop head, check the exit condition. If it is false, execute a progress step that preserves the invariant.

- In How to Think about Algorithms, when does the loop body run?

- When does the loop body run?

- How does Jeff Edmonds explain the order of a loop's exit check and body?

### Chapter 1 / [PDF page 29](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=29)

Source excerpt: to be taken during the middle of the computation. 6) Make Progress: Each iteration of your main step must make progress according to your measure of progress. 7) Maintain Loop Invariant: Each iteration of your main

Choose a bounded measure and prove that every iteration advances it enough to reach the exit condition in finitely many steps.

- In How to Think about Algorithms, how do you show that a loop terminates?

- How do you show that a loop terminates?

- How does Jeff Edmonds explain a measure of progress?

### Chapter 1 / [PDF page 31](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=31)

Source excerpt: algorithm 14) Formal Proof: The correctness of the algorithm follows from the above steps. A New Way of Thinking: You may be tempted to believe that measures of progress and loop invariants are theoretical irrelevancies. But

Combine the invariant with the exit condition and show that any final cleanup produces the promised result.

- In How to Think about Algorithms, how does a loop establish its postcondition?

- How does a loop establish its postcondition?

- How does Jeff Edmonds explain the final step of a loop proof?

### Chapter 1 / [PDF page 32](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=32)

Source excerpt: 14 1 Iterative Algorithms: Measures of Progress and Loop Invariants Preconditions: The input is a list of n values, including possible repeata- tions. Postconditions: The output is a list consisting of the same n values in

Sorting must preserve the multiplicity of each input value. A sorted list that drops duplicates can violate the specification.

- In How to Think about Algorithms, why mention repeated values in a sorting specification?

- Why mention repeated values in a sorting specification?

- How does Jeff Edmonds explain duplicates in a sorted output?

### Chapter 1 / [PDF page 35](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=35)

Source excerpt: 1.3 More about the Steps 17 number currently being pointed at has been encountered already. The loop invariant also assumes that the numbers in the list have not changed from their original values. The Starry Night:

A claim about values encountered earlier may depend on the list retaining its original contents. State that assumption and show it remains true.

- In How to Think about Algorithms, what hidden assumption can invalidate a proof about visited values?

- What hidden assumption can invalidate a proof about visited values?

- How does Jeff Edmonds explain unchanged input values in a loop proof?

### Chapter 1 / [PDF page 39](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=39)

Source excerpt: of iterative algorithms. Hence, we will consider it in more detail. Induction Hypothesis: For each n ≥0, let S(n) be the statement “If the loop has not yet exited, then the loop invariant is true when

Establish the invariant initially and prove that one more iteration preserves it. Induction then covers every reached loop head.

- In How to Think about Algorithms, why is induction useful for iterative algorithms?

- Why is induction useful for iterative algorithms?

- How does Jeff Edmonds explain induction over loop iterations?

### Chapter 1 / [PDF page 40](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=40)

Source excerpt: a path), a natural thing to try is to construct the solution one piece at a time. Measure of Progress: The amount of the output constructed. Loop Invariant: The output constructed so far is correct. More

It describes a growing part of the final output that is already correct and can be extended.

- In How to Think about Algorithms, what does a more-of-the-output invariant track?

- What does a more-of-the-output invariant track?

- How does Jeff Edmonds explain building a solution one piece at a time?

### Chapter 1 / [PDF page 47](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=47)

Source excerpt: measure of progress, then to make progress the computation only needs to increase i. This gives that codeloop contains the code i = i + 1. Reestablishing the Loop Invariant: A Zen master will tell that

Use the invariant to work out initialization, the changes required after each progress step and the condition that allows the loop to finish.

- In How to Think about Algorithms, how can an invariant guide code generation?

- How can an invariant guide code generation?

- How does Jeff Edmonds explain deriving code from an invariant?

### Chapter 1 / [PDF page 49](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=49)

Source excerpt: computing. S is the value returned. We can make s = S true with the codepost−loop by converting the math statement s = S into the code S = s. Establish Loop Invariant: We now must

Check it at the designated loop head. Intermediate statements may temporarily break it if the body restores it before the next check.

- In How to Think about Algorithms, where must a loop invariant hold?

- Where must a loop invariant hold?

- How does Jeff Edmonds explain the timing of invariant checks?

### Chapter 3 / [PDF page 65](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=65)

Source excerpt: 3 Abstract Data Types Abstract data types (ADTs) provide both a language for talking about and tools for operating on complex data structures. Each is defined by the types of objects that it can store and

It describes the values and permitted operations through their behavior, leaving the representation and implementation open.

- In How to Think about Algorithms, what does an abstract data type specify?

- What does an abstract data type specify?

- How does Jeff Edmonds explain the interface of an abstract data type?

### Chapter 3 / [PDF page 68](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=68)

Source excerpt: 50 3 Abstract Data Types Linked List Implementation: Again, see Section 3.2. The Priority Queue ADT Specification: A priority queue is still analogous to a line-up for movie tickets. However, in these queues the more important

The item selected for removal has the most favorable priority according to the ordering, regardless of when it arrived.

- In How to Think about Algorithms, how does a priority queue choose the next item?

- How does a priority queue choose the next item?

- How does Jeff Edmonds explain priority queue removal?

### Chapter 3 / [PDF page 74](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=74)

Source excerpt: 56 3 Abstract Data Types Hidden Invariants: In a linked list, each node contains the information for one element and a pointer to the next. The variable first points to the first node, and last to

A first pointer identifies the initial node. Each node stores one element and a link to its successor.

- In How to Think about Algorithms, how are successive elements connected in a singly linked list?

- How are successive elements connected in a singly linked list?

- How does Jeff Edmonds explain the first pointer and next links?

### Chapter 3 / [PDF page 79](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=79)

Source excerpt: linked list. 3.3 Merging with a Queue Merging consists of combining two sorted lists, A and B, into one completely sorted list, C. Here A,B, and C are each implemented as queues. The loop invariant maintained

Compare the front elements and transfer the smaller one to the output. Once a queue empties, append the remainder of the other.

- In How to Think about Algorithms, how can two sorted queues be merged?

- How can two sorted queues be merged?

- How does Jeff Edmonds explain merging sorted queues?

### Chapter 3 / [PDF page 80](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=80)

Source excerpt: Initially, nothing has been read and the stack is empty. Ending: If the stack is empty after the last bracket has been read, then the string has been parsed. Code: algorithm Parsing(s) ⟨pre-cond⟩: s is a

The most recently opened unfinished structure must be completed first. A stack stores these structures in that order.

- In How to Think about Algorithms, why is a stack useful for parsing nested expressions?

- Why is a stack useful for parsing nested expressions?

- How does Jeff Edmonds explain last-in first-out parsing?

### Chapter 5 / [PDF page 92](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=92)

Source excerpt: the input to sorting needs to be restricted. Bucket sort requires the inputs chosen uniformly at random in Section 5.1 and radix/counting sort in Sections 5.2 and 5.3 requires having the values within a small range

Distribute items into buckets according to their keys, order items within each bucket as needed and collect the buckets in key order.

- In How to Think about Algorithms, how does bucket sorting organize input values?

- How does bucket sorting organize input values?

- How does Jeff Edmonds explain bucket sorting by hand?

### Chapter 5 / [PDF page 93](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=93)

Source excerpt: 5.2 Counting Sort (a Stable Sort) 75 Humans, on the other hand, tend to be good at quickly determining which of five buckets an element belongs in. I first partition the papers based on which of

Counts determine how much space belongs to each key. Cumulative counts identify the output positions assigned to each group.

- In How to Think about Algorithms, why count occurrences before placing elements?

- Why count occurrences before placing elements?

- How does Jeff Edmonds explain the role of counts in counting sort?

### Chapter 5 / [PDF page 94](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=94)

Source excerpt: values in nonde- creasing order. The sort is stable, meaning that if two elements have the same value, then they must appear in the same order in the output as in the input. (This is important

Records with equal keys appear in the same relative order in the output as in the input.

- In How to Think about Algorithms, what makes a sorting algorithm stable?

- What makes a sorting algorithm stable?

- How does Jeff Edmonds explain equal keys in a stable sort?

### Chapter 5 / [PDF page 96](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=96)

Source excerpt: completely wrong. Even so, this is what the algorithm does. The Algorithm: Loop through the digits from low to high order. For each, use a stable sort to sort the elements according to the current digit,

For equal current digits, a stable pass preserves the ordering already established by less significant digits.

- In How to Think about Algorithms, why does least-significant-digit radix sort need stable passes?

- Why does least-significant-digit radix sort need stable passes?

- How does Jeff Edmonds explain stability across radix passes?

### Chapter 5 / [PDF page 97](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=97)

Source excerpt: 5.3 Radix Sort 79 Example Sorted by first 3 digits Considering 4th digit Stably sorted by 4th digit 184 3184 1195 192 5192 1243 195 1195 1311 243 1243 3184 271 3271 3271 311 1311 5192

The records are ordered by the suffix of digits processed so far. More significant digits can still change their overall order.

- In How to Think about Algorithms, what is guaranteed after processing several low-order digits?

- What is guaranteed after processing several low-order digits?

- How does Jeff Edmonds explain the partial order achieved by radix sort?

### Chapter 7 / [PDF page 106](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=106)

Source excerpt: Algorithm: An upper bound for P is obtained by constructing an algorithm A that outputs the correct answer, namely, A(I) = P(I), within the bounded time, i.e., Time(A,I) ≤Tupper(|I|), on every input instance I. A Lower

An upper bound needs one correct algorithm that meets the bound on every input. A worst-case lower bound must apply to every correct algorithm on some hard input of the relevant size.

- In How to Think about Algorithms, how do the quantifiers differ for upper and lower time bounds?

- How do the quantifiers differ for upper and lower time bounds?

- How does Jeff Edmonds explain upper and lower bounds for a problem?

### Chapter 7 / [PDF page 107](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=107)

Source excerpt: and has done nothing. Maintaining the Loop Invariant: The loop invariant is maintained as follows. Assume that it is true at time t −1. Though we do not know which input instance I from S will

Each reply must remain consistent with some possible inputs. The adversary can keep several candidates alive and select a compatible instance later.

- In How to Think about Algorithms, why can an adversary postpone choosing the input?

- Why can an adversary postpone choosing the input?

- How does Jeff Edmonds explain maintaining possible inputs in a lower-bound proof?

### Chapter 8 / [PDF page 115](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=115)

Source excerpt: Algorithms 8.1 Loop Invariants and Iterative Algorithms If you are designing, describing, and proving correct an algorithm using loop invari- ants, the following is the list of the things you must consider. This step order is

Each legal iteration must advance the progress measure and reestablish the loop invariant.

- In How to Think about Algorithms, what two obligations must a loop body satisfy?

- What two obligations must a loop body satisfy?

- How does Jeff Edmonds explain progress and preservation together?

### Chapter 8 / [PDF page 117](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=117)

Source excerpt: 8.2 System Invariants 99 Panic: Another good exit condition is the reason that that you can no longer maintain the loop invariant. Note that defining such an exit condition makes it easier to do the previous

Identify the state in which the proposed step becomes impossible, then check whether the invariant lets you finish correctly in that state.

- In How to Think about Algorithms, how can difficulty making another step suggest an exit condition?

- How can difficulty making another step suggest an exit condition?

- How does Jeff Edmonds explain discovering an exit condition?

### Chapter 8 / [PDF page 118](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=118)

Source excerpt: 100 8 Key Concepts Summary: Loop Invariants and Iterative Algorithms Relationship to Loop Invariants: “Loop” through Time: The system does not have an internal loop like an iterative algorithm that repeatedly executes its step until the

Treat successive events as steps. Establish the property initially and show that each allowed event preserves it.

- In How to Think about Algorithms, how does a system invariant apply outside a program loop?

- How does a system invariant apply outside a program loop?

- How does Jeff Edmonds explain system invariants over time?

### Chapter 9 / [PDF page 120](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=120)

Source excerpt: (a) What is a loop invariant? (b) What is the formal statement that an algorithm is correct for a problem? (c) What are the formal mathematical things involving loop invariants that must be proved to prove

For every input satisfying the precondition, initialization must produce a state satisfying the invariant before the first exit check.

- In How to Think about Algorithms, what must be proved when initializing a loop?

- What must be proved when initializing a loop?

- How does Jeff Edmonds explain the entry proof obligation?

### Chapter 10 / [PDF page 142](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=142)

Source excerpt: 10 Partial Solutions to Additional Exercises: Part I I.1. Loop Invariants (a) A picture of what must be true at the top of the loop (b) If for every legal input instance, the required output is

The contract guarantees the required result for legal inputs. It makes no promise for inputs outside its precondition.

- In How to Think about Algorithms, what does correctness promise for inputs outside the precondition?

- What does correctness promise for inputs outside the precondition?

- How does Jeff Edmonds explain the scope of an algorithm's contract?

### Chapter 11 / [PDF page 151](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=151)

Source excerpt: each friend an instance of the same computational problem that is smaller than your own. We refer to these as subinstances. Your friends magically provide you with the solutions to these. You then combine these subsolutions

Choose smaller instances, specify what their solutions provide and work out how to combine those results into the required answer.

- In How to Think about Algorithms, how should a designer approach a recursive problem?

- How should a designer approach a recursive problem?

- How does Jeff Edmonds explain decomposing a recursive instance?

### Chapter 11 / [PDF page 152](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=152)

Source excerpt: 134 11 Abstractions, Techniques, and Theory I refer to this as the friends level of abstraction. If you prefer, you can call it the strong induction level of abstraction and use the word “recursion” instead of

Treat each smaller call as a helper that fulfills a contract. Focus on which questions to ask and how to use the answers.

- In How to Think about Algorithms, why think at the friends level of abstraction?

- Why think at the friends level of abstraction?

- How does Jeff Edmonds explain hiding the internal steps of recursive calls?

### Chapter 11 / [PDF page 153](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=153)

Source excerpt: 11.3 With a Little Help from Your Friends 135 Working Forward vs. Backward: An iterative algorithm works forward. It knows about house i −1. It uses a loop invariant to show that this house has been

Start with the result you need and ask which smaller answers would let you construct it.

- In How to Think about Algorithms, how can working backward help design recursion?

- How can working backward help design recursion?

- How does Jeff Edmonds explain working backward from the desired output?

### Chapter 11 / [PDF page 154](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=154)

Source excerpt: reality, the friend is simply a mirror image of yourself.) Subinstances: From the original instance, construct one or more subinstances, which are smaller instances of the same problem. Be sure that the preconditions are met for

The subinstance must be smaller under the chosen measure and satisfy the same input requirements as the original problem.

- In How to Think about Algorithms, what must be checked before trusting a recursive helper?

- What must be checked before trusting a recursive helper?

- How does Jeff Edmonds explain the preconditions of a recursive call?

### Chapter 11 / [PDF page 156](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=156)

Source excerpt: to move the stack over to the last pole. See the first and the last parts of Figure 11.1. Fig. 11.1 The towers of Hanoi problem. You are only allowed to take one disk from the

Move the top n minus one disks to the spare peg, move the largest disk to its destination, then move the smaller tower onto it.

- In How to Think about Algorithms, how can n disks be moved in the Towers of Hanoi?

- How can n disks be moved in the Towers of Hanoi?

- How does Jeff Edmonds explain the recursive Hanoi construction?

### Chapter 11 / [PDF page 157](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=157)

Source excerpt: move all but the largest disk from the middle to the last pole. This is specified by giving n = N −1, pegsource = middle, pegdestination = last, and pegspare = first. Code: algorithm TowersOfHanoi(n,source,destination,spare) ⟨pre-cond⟩:

Each subcall changes which peg is the source, destination or spare. Explicit roles let the same routine perform each move.

- In How to Think about Algorithms, why specify all three peg roles in a Hanoi call?

- Why specify all three peg roles in a Hanoi call?

- How does Jeff Edmonds explain changing roles in recursive Hanoi calls?

### Chapter 11 / [PDF page 162](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=162)

Source excerpt: + n Smallest(rightSub(tree)) end while return (element) end algorithm Exercise 11.5.2 (See solution in Exercise Solutions.) In the friends level of abstracting recursion, you can give your friend any legal instance that is smaller than yours

A frame retains the invocation's arguments, local values and return information while a smaller call executes.

- In How to Think about Algorithms, why does a recursive invocation need its own stack frame?

- Why does a recursive invocation need its own stack frame?

- How does Jeff Edmonds explain local state across nested calls?

### Chapter 11 / [PDF page 164](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=164)

Source excerpt: makes a subroutine call to a routine with some input values, a stack frame is created for this new instance. This frame denoted B is pushed onto the stack after that for A. In addition to

The most recent unfinished caller resumes after its callee returns, using its saved state and the returned result.

- In How to Think about Algorithms, when is a suspended recursive call resumed?

- When is a suspended recursive call resumed?

- How does Jeff Edmonds explain returning through the call stack?

### Chapter 11 / [PDF page 165](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=165)

Source excerpt: of size n.” Goal: Our goal is to prove that ∀n ≥0, S(n), i.e., that the recursive algorithm works for every instance. Proof Outline: The proof is by strong induction on n. Base Case: Proving S(0)

A call may use several smaller sizes. Strong induction lets the proof assume correctness for every strictly smaller legal instance.

- In How to Think about Algorithms, why use strong induction for recursive correctness?

- Why use strong induction for recursive correctness?

- How does Jeff Edmonds explain the induction hypothesis for smaller instances?

### Chapter 12 / [PDF page 168](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=168)

Source excerpt: required to sort a list of n elements. This total time consists of the time for two subinstances of half the size to be sorted, plus (n) time for merging the two sublists together. This gives

Split a nontrivial list into smaller lists, recursively sort them and merge their sorted outputs. Lists of size zero or one are already sorted.

- In How to Think about Algorithms, how does merge sort make recursive progress?

- How does merge sort make recursive progress?

- How does Jeff Edmonds explain splitting and merging in merge sort?

### Chapter 12 / [PDF page 169](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=169)

Source excerpt: recursively have a friend sort those elements before the pivot and those after it. Finally, (without effort) put the sublists together, forming one completely sorted list. The first step in the algorithm is to choose one

It separates smaller and larger values around a pivot without requiring the values within each side to be sorted yet.

- In How to Think about Algorithms, what does partitioning around a pivot accomplish?

- What does partitioning around a pivot accomplish?

- How does Jeff Edmonds explain the partition step in quicksort?

### Chapter 12 / [PDF page 170](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=170)

Source excerpt: than or equal to the pivot element and the second those that are greater than it. Let l be the number of elements in the first sublist. If l≥k, then we know that the kth smallest

The pivot's rank tells which side contains the desired rank. If the answer is on the right, subtract the number of discarded smaller positions.

- In How to Think about Algorithms, why can selection ignore one side of a partition?

- Why can selection ignore one side of a partition?

- How does Jeff Edmonds explain finding the kth smallest element?

### Chapter 12 / [PDF page 173](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=173)

Source excerpt: are 1 10n = 1 2|Smedian| elements within Smedian that are less than or equal to the pivot. Consider any such element xi ∈Smedian. Because xi is the median within its group of five elements, there

Taking the median of group medians guarantees a substantial fraction of elements on each side, allowing a constant fraction of candidates to be discarded.

- In How to Think about Algorithms, how does the median of medians help selection?

- How does the median of medians help selection?

- How does Jeff Edmonds explain guaranteeing a useful pivot?

### Chapter 12 / [PDF page 176](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=176)

Source excerpt: 158 12 Some Simple Examples of Recursive Algorithms begin if(N = 0) then return(l) else half = ⌊N 2 ⌋ p = Power(b,half) if(2 · half = N) then return(p · p) % if N is

Compute the power for the halved exponent once and square it. For an odd exponent multiply by the base once more.

- In How to Think about Algorithms, how does recursive exponentiation avoid duplicate work?

- How does recursive exponentiation avoid duplicate work?

- How does Jeff Edmonds explain raising a number to a power by squaring?

### Chapter 16 / [PDF page 226](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=226)

Source excerpt: a base case. 5. Construct one or more subinstances. (a) It must be an instance to the same problem, i.e., meet the precondition. (b) It must be smaller according to some definition of size. 6. Assume

Each dependency goes to a strictly smaller instance, and the smallest instances have direct solutions. This makes the chain of dependencies finite.

- In How to Think about Algorithms, how can a recursive definition avoid circular reasoning?

- How can a recursive definition avoid circular reasoning?

- How does Jeff Edmonds explain the role of a decreasing instance size?

### Chapter 17 / [PDF page 229](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=229)

Source excerpt: 17 Additional Exercises: Part II II.1. Short Answers: What is the four-sentence generic reason to explain why a recursive algorithm works? II.2. Trace Eval: Running Eval (Recursion page 365) on tree fB and x = 1

Handle every smallest legal instance correctly without making another recursive call.

- In How to Think about Algorithms, what must a recursive base case accomplish?

- What must a recursive base case accomplish?

- How does Jeff Edmonds explain direct solutions at the bottom of recursion?

### Chapter 18 / [PDF page 248](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=248)

Source excerpt: II.1. Short Answers: The generic reason a recursive algorithm works is: i) When our instance meets the precondition, the instances that we give our friends meet the precondition and are smaller. ii) We then trust our

Even if every smaller answer is correct, you must show that your use of those answers satisfies the original postcondition.

- In How to Think about Algorithms, why is checking only the recursive calls insufficient?

- Why is checking only the recursive calls insufficient?

- How does Jeff Edmonds explain the combination step in a recursive proof?

### Chapter 19 / [PDF page 259](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=259)

Source excerpt: solutions. Some of these problems can be solved in polynomial time using network flow, linear programming, greedy algorithms, or dynamic programming. When not, recursive backtracking can sometimes find an optimal solution for some instances in some

A feasible solution satisfies the constraints. An optimal solution has the best objective value among all feasible solutions.

- In How to Think about Algorithms, what distinguishes a feasible solution from an optimal one?

- What distinguishes a feasible solution from an optimal one?

- How does Jeff Edmonds explain feasibility and optimality?

### Chapter 19 / [PDF page 260](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=260)

Source excerpt: instance consists of two sequences, e.g., X = ⟨A,B,C,B,D,A,B⟩and Y = ⟨B,D,C,A,B,A⟩. Solutions: A subsequence of a sequence is a subset of the elements taken in the same order. For example, Z = ⟨B,C,A⟩is a subsequence

Yes. A subsequence may omit elements but must retain the relative order of those it keeps.

- In How to Think about Algorithms, can a subsequence skip characters?

- Can a subsequence skip characters?

- How does Jeff Edmonds explain the order requirement for a subsequence?

### Chapter 20 / [PDF page 261](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=261)

Source excerpt: from nodes that have already been found. We also consider the more specific orders of depth-first and breadth-first search to traverse the graph. Using these ideas, we are able to solve the optimization problem of discovering

Mark a node when it is discovered. Keep it pending until its outgoing possibilities have been examined, then mark it handled.

- In How to Think about Algorithms, how can graph search avoid repeatedly discovering the same node?

- How can graph search avoid repeatedly discovering the same node?

- How does Jeff Edmonds explain the distinction between found and handled nodes?

### Chapter 20 / [PDF page 266](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=266)

Source excerpt: g h 2 s 1 Fig. 20.2 An example graph used in Exercise 20.1.1 to run breadth-first search, shortest weighted paths, and depth-first search. of this method is that we find for each node v the

A queue expands vertices in order of increasing edge distance. The first discovery of a vertex therefore uses a minimum number of edges.

- In How to Think about Algorithms, why does breadth-first search find shortest paths in an unweighted graph?

- Why does breadth-first search find shortest paths in an unweighted graph?

- How does Jeff Edmonds explain breadth-first distance layers?

### Chapter 20 / [PDF page 267](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=267)

Source excerpt: 20.2 Breadth-First Search for Shortest Paths 249 2. The shortest-path or breadth-first search tree is defined using a function π as follows: s is the root of the tree. π(v) is the parent of v in

Follow the destination's parent pointers back to the source, then reverse the resulting sequence.

- In How to Think about Algorithms, how is a path recovered from a breadth-first search tree?

- How is a path recovered from a breadth-first search tree?

- How does Jeff Edmonds explain parent links in a shortest-path tree?

### Chapter 20 / [PDF page 271](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=271)

Source excerpt: 20.3 Dijkstra’s Shortest-Weighted-Path Algorithm 253 not handled. The other nodes have not been found, and hence their d(v) and π(v) are irrelevant. The loop invariants follow easily. Exiting Loop (⟨LI⟩& ⟨exit⟩→⟨post⟩): The general-search postconditions from Section

Choose the unsettled vertex with the smallest tentative distance from the source and use its outgoing edges to improve other estimates.

- In How to Think about Algorithms, which vertex does Dijkstra's algorithm settle next?

- Which vertex does Dijkstra's algorithm settle next?

- How does Jeff Edmonds explain the selection rule for Dijkstra's algorithm?

### Chapter 20 / [PDF page 272](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=272)

Source excerpt: 254 20 Graph Search Algorithms Not Closer: Unlike the breadth-first search shortest-path algorithm from Section 20.2, the algorithm does not find the nodes in the order of length of the shortest path to them from s.

Another route may use more edges but cost less. With nonnegative weights the estimate becomes final when the minimum-distance unsettled vertex is selected.

- In How to Think about Algorithms, why can a weighted shortest path change after a node is first discovered?

- Why can a weighted shortest path change after a node is first discovered?

- How does Jeff Edmonds explain tentative distances in weighted graph search?

### Chapter 20 / [PDF page 277](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=277)

Source excerpt: 20.4 Depth-First Search 259 4. Consider a computation of Dijkstra’s algorithm on Figure 20.10 when the circled nodes have been handled. The start node is a. On the left, give the current values of d. d=

Explore an unvisited neighbor of the current vertex and continue down that branch. Backtrack when no unvisited neighbor remains.

- In How to Think about Algorithms, how does depth-first search choose where to go next?

- How does depth-first search choose where to go next?

- How does Jeff Edmonds explain the order of exploration in depth-first search?

### Chapter 20 / [PDF page 281](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=281)

Source excerpt: Search I now present a recursive implementation of a depth-first search algorithm, which directly mirrors the iterative version. The only difference is that the iterative version uses a stack to keep track of the route back

A cycle could otherwise lead straight back into an unfinished call. Marking on entry lets subsequent calls recognize an already discovered vertex.

- In How to Think about Algorithms, why mark a vertex before recursively visiting its neighbors?

- Why mark a vertex before recursively visiting its neighbors?

- How does Jeff Edmonds explain preventing repeated visits during recursive graph search?

### Chapter 20 / [PDF page 283](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=283)

Source excerpt: 20.6 Linear Ordering of a Partial Order 265 Definition of Partial Order: A partial order of a set of objects V supplies only some of the information of a total order. For each pair of objects

Every required precedence relation must remain true in the sequence. Incomparable objects may be placed in either order consistent with the other constraints.

- In How to Think about Algorithms, what does a linear extension of a partial order preserve?

- What does a linear extension of a partial order preserve?

- How does Jeff Edmonds explain arranging partially ordered objects in a sequence?

### Chapter 21 / [PDF page 286](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=286)

Source excerpt: directed graph as a network of pipes starting at a source node s and ending at a sink node t. Through each pipe water can flow in one direction at some rate up to some maximum

Maximize the net flow from source to sink while respecting edge capacities and conserving flow at intermediate vertices.

- In How to Think about Algorithms, what is maximized in a network flow problem?

- What is maximized in a network flow problem?

- How does Jeff Edmonds explain the maximum flow objective?

### Chapter 21 / [PDF page 287](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=287)

Source excerpt: l Fig. 21.1 (a) A network with its edge capacities labeled. (b) A maximum flow in this network. The first value associated with each edge is its flow, and the second is its capacity. The total

All net flow from source to sink must cross the cut. Its value cannot exceed the sum of the forward capacities crossing it.

- In How to Think about Algorithms, why does a cut bound the value of a flow?

- Why does a cut bound the value of a flow?

- How does Jeff Edmonds explain cut capacity as an upper bound?

### Chapter 21 / [PDF page 288](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=288)

Source excerpt: are large, then they can take lots of flow. Further down the network, however, the capacities may be smaller, in which case the flow that we started will get stuck. To avoid causing capacity violation

Earlier choices can occupy capacity needed by a better route. Adding flow only on unused forward capacity may miss improvements that reroute existing flow.

- In How to Think about Algorithms, why can a simple flow improvement strategy get stuck?

- Why can a simple flow improvement strategy get stuck?

- How does Jeff Edmonds explain local maxima in flow construction?

### Chapter 21 / [PDF page 294](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=294)

Source excerpt: 276 21 Network Flows and Linear Programming 21.2 The Primal–Dual Hill-Climbing Method We will now define larger step that the hill-climbing algorithm may take in hopes of avoiding a local maximum. The (Correct) Algorithm The Augmentation

A feasible flow gives a lower bound on the maximum and a cut gives an upper bound. Equal values prove both are optimal.

- In How to Think about Algorithms, how can a flow and a cut certify optimality together?

- How can a flow and a cut certify optimality together?

- How does Jeff Edmonds explain a primal and dual certificate for maximum flow?

### Chapter 21 / [PDF page 295](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=295)

Source excerpt: s a 0/10 Fig. 21.6 A trace of the correct algorithm on the instance from Figure 21.4. The current flow is given on the left, the corresponding augmentation graph in the middle, the augmentation path on

It allows an augmentation to reduce flow on an original edge, freeing capacity to reroute flow through a better combination of paths.

- In How to Think about Algorithms, what does a backward edge in an augmentation graph allow?

- What does a backward edge in an augmentation graph allow?

- How does Jeff Edmonds explain canceling previously assigned flow?

### Chapter 21 / [PDF page 302](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=302)

Source excerpt: you are lucky, it finds the optimal solution faster. In our network flow algorithm, the choice of what step to take next involves choosing which path in the augmentation graph to take. The amount the flow

A path with a small bottleneck may increase the flow very little. Choosing a larger bottleneck can reduce the number of improvements needed.

- In How to Think about Algorithms, why does augmenting path choice affect running time?

- Why does augmenting path choice affect running time?

- How does Jeff Edmonds explain the amount gained per flow augmentation?

### Chapter 21 / [PDF page 307](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=307)

Source excerpt: to minimize the cost. This is an example of a general class of problems referred to as linear programs. Formal Specification: A linear program is an optimization problem whose constraints and objective functions are linear functions.

Use a variable for each ingredient quantity. Express requirements as linear constraints and optimize a linear objective such as total cost.

- In How to Think about Algorithms, how can an ingredient mixture be expressed as a linear program?

- How can an ingredient mixture be expressed as a linear program?

- How does Jeff Edmonds explain variables and constraints in a mixture problem?

### Chapter 22 / [PDF page 312](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=312)

Source excerpt: 22 Greedy Algorithms “Every two-year-old knows the greedy algorithm. In order to get what you want, just start grabbing what looks best.” 22.1 Abstractions, Techniques, and Theory Specifications: A very select number of optimization problems can

It commits to a choice that looks best by a local rule and continues with the remaining problem. Correctness requires showing that the commitments allow an optimum.

- In How to Think about Algorithms, what makes an algorithm greedy?

- What makes an algorithm greedy?

- How does Jeff Edmonds explain irrevocable local choices?

### Chapter 22 / [PDF page 316](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=316)

Source excerpt: has made these irrevocable decisions, it still has the possibility of producing this solution. The Second Step: After the “best” object has been chosen and committed to, the algorithm must choose the next objects in the

At least one globally optimal solution must still agree with every choice the algorithm has committed to so far.

- In How to Think about Algorithms, what must remain possible after each greedy commitment?

- What must remain possible after each greedy commitment?

- How does Jeff Edmonds explain the optimal-extension invariant?

### Chapter 22 / [PDF page 325](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=325)

Source excerpt: Algorithms 22.2.1 Example: The Job/Event Scheduling Problem Suppose that many people want to use your conference room for events and you must schedule as many of these as possible. (The version in which some events are

Select as many mutually nonoverlapping events as possible. Each selected event contributes equally to the objective.

- In How to Think about Algorithms, what is the objective in unweighted interval scheduling?

- What is the objective in unweighted interval scheduling?

- How does Jeff Edmonds explain selecting compatible events?

### Chapter 22 / [PDF page 326](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=326)

Source excerpt: to scheduling it would be a mistake. Event Conflicting with the Fewest Other Events: Scheduling an event that conflicts with other events prevents you from scheduling these events. Hence a reasonable criterion would be to first

A short event can overlap two longer events that are compatible with each other. Choosing it can reduce the number of events scheduled.

- In How to Think about Algorithms, why can the shortest event be a poor first choice?

- Why can the shortest event be a poor first choice?

- How does Jeff Edmonds explain the failure of shortest-duration scheduling?

### Chapter 22 / [PDF page 330](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=330)

Source excerpt: right as possible of those that start to the left of Pi, must extend at least as far to the right as Ij′, and hence Ij covers as many points to the right as Ij′ covers.

Among intervals containing that point, take one reaching farthest right. It covers at least as many remaining points as an alternative covering the same point.

- In How to Think about Algorithms, which interval should cover the leftmost uncovered point?

- Which interval should cover the leftmost uncovered point?

- How does Jeff Edmonds explain the greedy rule for covering points?

### Chapter 23 / [PDF page 339](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=339)

Source excerpt: 23 Recursive Backtracking The brute force algorithm for an optimization problem is to simply compute the cost or value of each of the exponential number of possible solutions and return the best. A key problem with

Choose a decision with several possible answers, solve the remaining problem for each legal answer and compare the resulting complete solutions.

- In How to Think about Algorithms, how does recursive backtracking explore possible solutions?

- How does recursive backtracking explore possible solutions?

- How does Jeff Edmonds explain branching on a decision?

### Chapter 23 / [PDF page 343](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=343)

Source excerpt: what problem needs to be solved. For an optimization problem, we need to be clear about what the set of instances is; for each instance, what its set of solutions is; and for each solution, what

The cases must collectively include an optimal candidate. A clear interpretation of each case explains which smaller problem must be solved.

- In How to Think about Algorithms, why specify what each recursive branch represents?

- Why specify what each recursive branch represents?

- How does Jeff Edmonds explain covering candidate solutions in backtracking?

### Chapter 23 / [PDF page 347](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=347)

Source excerpt: time can be reduced by pruning offbranches of the recursion tree. 23.3 Pruning Branches The following are typical reasons why an entire branch of the solution classification tree can be pruned off. Invalid Solutions: Recall that

Discard a branch when it has no feasible completion or a valid bound proves that it cannot improve the best solution already found.

- In How to Think about Algorithms, when can a search branch be pruned safely?

- When can a search branch be pruned safely?

- How does Jeff Edmonds explain discarding unpromising branches?

### Chapter 23 / [PDF page 348](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=348)

Source excerpt: 330 23 Recursive Backtracking Queens: Before we try placing a queen on the square ⟨r + 1,k⟩, we should check to make sure that this does not conflict with the locations of any of the queens

A queen attacking an earlier queen already violates the constraints. Adding more queens cannot undo that conflict.

- In How to Think about Algorithms, why check a queen's position before searching the next row?

- Why check a queen's position before searching the next row?

- How does Jeff Edmonds explain early conflict detection in the queens problem?

### Chapter 23 / [PDF page 349](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=349)

Source excerpt: Goal: Given the constraints, the goal is to find a satisfying assignment. Iterating through the Solutions: The brute force algorithm simply tries each of the 2n assignments of the variables. Before reading on, think about how

It assigns truth values to the variables so the entire formula evaluates to true. In conjunctive normal form each clause must have a true literal.

- In How to Think about Algorithms, what is a satisfying truth assignment?

- What is a satisfying truth assignment?

- How does Jeff Edmonds explain the goal of Boolean satisfiability?

### Chapter 24 / [PDF page 354](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=354)

Source excerpt: an exponentially large tree of subinstances. Sometimes, however, a solution is needed for the same subinstance many times. Dynamic programming reduces the total computation time using memoization to solve each subinstance only once. Which subproblems are

Break a problem into overlapping subproblems, solve each distinct state once and reuse the stored answers to construct the desired solution.

- In How to Think about Algorithms, what is dynamic programming?

- What is dynamic programming?

- How does Jeff Edmonds explain the central idea of dynamic programming?

### Chapter 24 / [PDF page 355](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=355)

Source excerpt: the shortest-weighted-path problem from Chapter 20. We generalize the problem by allowing negative weights on the edges and simplify it by requiring the input graph to be leveled. 1) Specification: The first step is to be

Try each outgoing edge. Add its weight to the optimal remaining cost from its endpoint and choose the minimum, with zero remaining cost at the destination.

- In How to Think about Algorithms, how can a shortest path in a leveled graph be described recursively?

- How can a shortest path in a leveled graph be described recursively?

- How does Jeff Edmonds explain the first edge of an optimal path?

### Chapter 24 / [PDF page 358](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=358)

Source excerpt: then return ⟨∅,0⟩ else % General case: % Try each possible bird answer. for each of the d edges ⟨s,vk⟩ % The bird-and-friend algorithm: The bird tells us that the first edge in an optimal path

Prepend the chosen edge to the returned path and add its weight to the returned cost. Compare these candidates to choose the cheapest path.

- In How to Think about Algorithms, what must be combined after choosing a first edge?

- What must be combined after choosing a first edge?

- How does Jeff Edmonds explain building a path and its cost from a smaller answer?

### Chapter 24 / [PDF page 359](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=359)

Source excerpt: instance ⟨G,s,t⟩, the complete set of subinstances called will be {⟨G,vi,t⟩|vi above t}. See Figure 24.2.b. Redundancy: We can speed up the recursive backtracking algorithm only when it solves the same subinstance many times. Leveled Graph:

Use a key identifying the subinstance. Compute and store its answer on the first request and return the stored result on later requests.

- In How to Think about Algorithms, how does memoization speed up recursive backtracking?

- How does memoization speed up recursive backtracking?

- How does Jeff Edmonds explain caching answers to repeated subinstances?

### Chapter 24 / [PDF page 364](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=364)

Source excerpt: 346 24 Dynamic Programming Algorithms optSolk = ⟨vi,vk⟩+ optSol[k] optCostk = w⟨vi,vk⟩+ optCost[k] end for % Having the best, optSolk, for each bird’s answer k, we keep the best of these best. kmin = a k

Store the winning choice or a pointer to the relevant subproblem with each optimum. Follow the choices from the requested state to a base case.

- In How to Think about Algorithms, how can a dynamic program recover a solution as well as its value?

- How can a dynamic program recover a solution as well as its value?

- How does Jeff Edmonds explain remembering which choice achieved a table optimum?

### Chapter 24 / [PDF page 382](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=382)

Source excerpt: Y = ⟨A,B,C,B,D,A,B⟩. Solutions: A subsequence of a sequence is a subset of the elements taken in the same order. A solution is a subsequence Z = ⟨z1, . . . ,zl⟩that is common to both

Find a longest sequence appearing in both inputs in the same relative order. Its elements need not be consecutive in either input.

- In How to Think about Algorithms, what is the longest common subsequence problem?

- What is the longest common subsequence problem?

- How does Jeff Edmonds explain finding an LCS?

### Chapter 24 / [PDF page 383](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=383)

Source excerpt: known character to give us Z. Case xn = zl̸ = ym: Suppose that the bird assures us that the last character of X is the last character of an optimal Z. This will tell us

An optimal subsequence can use the matching character. Append it to an LCS of the two shorter prefixes, increasing the length by one.

- In How to Think about Algorithms, what happens when the last characters of two sequences match in LCS?

- What happens when the last characters of two sequences match in LCS?

- How does Jeff Edmonds explain the matching-endpoint case of the LCS recurrence?

### Chapter 24 / [PDF page 386](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=386)

Source excerpt: More-of-the-Input Iterative Loop Invariant Algorithms A dynamic program can be thought of from two very different perspectives: as an optimized recursive backtracking algorithm and as an iterative loop invariant algorithm that fills in a table. From

The processed portion of the table already contains correct answers. Fill the next entry using completed dependencies to extend the invariant.

- In How to Think about Algorithms, how can a table-filling algorithm be viewed as an iterative algorithm?

- How can a table-filling algorithm be viewed as an iterative algorithm?

- How does Jeff Edmonds explain a loop invariant for dynamic programming?

### Chapter 24 / [PDF page 389](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=389)

Source excerpt: original greedy algorithm won’t work, but dynamic programming will. The Weighted Event Scheduling Problem: Suppose that many events want to use your conference room. Some of these events are given a higher priority than others. Your

Each event has a value. Maximize the total value of compatible events, which may favor a smaller number of higher-value events.

- In How to Think about Algorithms, how does weighted event scheduling differ from its unweighted version?

- How does weighted event scheduling differ from its unweighted version?

- How does Jeff Edmonds explain the objective in weighted scheduling?

### Chapter 24 / [PDF page 390](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=390)

Source excerpt: Earliest Finishing Time: The greedy algorithm used in Section 22.2.1 for the unweighted version greedily selects the event with the earliest finishing time fi. This algorithm fails when the events have weights. The following is a

An early event may block a much more valuable one. Compare skipping an event with taking its value plus the best compatible schedule.

- In How to Think about Algorithms, why can earliest finish fail for weighted scheduling?

- Why can earliest finish fail for weighted scheduling?

- How does Jeff Edmonds explain the include-or-skip decision for weighted events?

### Chapter 25 / [PDF page 393](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=393)

Source excerpt: 25 Designing Dynamic Programming Algorithms via Reductions Sometimes, when trying to develop an algorithm for a new problem, it is easier to look for the similarities between your new problem and a problem that you already

Look for a correspondence between the new problem and a solved one. Translate instances and answers while checking that feasibility and the objective are preserved.

- In How to Think about Algorithms, how can a known algorithm help design a new dynamic program?

- How can a known algorithm help design a new dynamic program?

- How does Jeff Edmonds explain design by reduction?

### Chapter 28 / [PDF page 420](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=420)

Source excerpt: these similarities between different optimization problems. Reduction P1 ≤poly P2: We say that we can reduce problem P1 to problem P2 if we can write a polynomial-time (n(1)) algorithm for P1 using a supposed algorithm for

An algorithm for B can be used to solve A through the reduction. With efficient translations, an efficient solution for B gives one for A.

- In How to Think about Algorithms, what does reducing problem A to problem B show?

- What does reducing problem A to problem B show?

- How does Jeff Edmonds explain the direction of a computational reduction?

### Chapter 28 / [PDF page 422](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=422)

Source excerpt: equivalent to the halting problem. 28.1 Satisfiability Is at Least as Hard as Any Optimization Problem In Chapter 19 we saw that optimization problems involve searching through the exponential set of solutions for an instance to

Use variables to represent the choices and impose constraints so that satisfying assignments correspond to valid solutions meeting the required conditions.

- In How to Think about Algorithms, how can satisfiability encode a search for a valid solution?

- How can satisfiability encode a search for a valid solution?

- How does Jeff Edmonds explain expressing constraints with Boolean variables?

### Chapter 28 / [PDF page 425](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=425)

Source excerpt: of an optimization problem P, we will now design a fast algorithm AlgP for the optimization problem and use it to prove that the problem CIR-SAT is at least as hard as the optimization problem, i.e.,

Reduce a known hard problem to the new problem in polynomial time. This shows that an efficient solver for the new problem would solve the known hard problem.

- In How to Think about Algorithms, which direction should a reduction go when proving a new problem hard?

- Which direction should a reduction go when proving a new problem hard?

- How does Jeff Edmonds explain the direction of an NP-hardness proof?

### Chapter 28 / [PDF page 426](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=426)

Source excerpt: 408 28 Reductions and NP-Completeness Completeness for Nondeterministic Polynomial-Time Decision Problems: The set of computational problems that are complete (universally hard) for optimization problems is extremely rich and varied. Studying them has become a fascinating field

Show that yes instances have polynomially verifiable certificates and that a known NP-hard problem reduces to the target in polynomial time.

- In How to Think about Algorithms, what two properties establish NP-completeness for a decision problem?

- What two properties establish NP-completeness for a decision problem?

- How does Jeff Edmonds explain membership in NP and NP-hardness?

### Chapter 28 / [PDF page 433](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=433)

Source excerpt: pair ⟨u,c⟩.) Exercise 28.2.2 3-SAT is a subset of the CIR-SAT problem in which the input circuit must be a big AND of clauses, each clause must be the OR of at most three literals, and

Each vertex must receive one of three colors, and the two endpoints of every edge must have different colors.

- In How to Think about Algorithms, what must a proposed three-coloring satisfy?

- What must a proposed three-coloring satisfy?

- How does Jeff Edmonds explain checking a graph coloring certificate?

### Chapter 28 / [PDF page 437](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=437)

Source excerpt: 28.4 An Algorithm for Bipartite Matching Using the Network Flow Algorithm 419 remaining to consider is the extra edge. As the colors percolate down the graph, node vout must have color corresponding to the output of

Connect a source to the left vertices and the right vertices to a sink with unit capacities. Orient allowed pairs left to right. An integral maximum flow selects a maximum matching.

- In How to Think about Algorithms, how does a flow network enforce a bipartite matching?

- How does a flow network enforce a bipartite matching?

- How does Jeff Edmonds explain unit capacities in the matching reduction?

### Chapter 30 / [PDF page 449](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=449)

Source excerpt: answers on the randomly chosen training data without simply memorizing, then we can prove with high probability this same machine will also work well on never-seen-before instances. Coding: When writing computer code, the instructions are painstakingly

The designer supplies a learning procedure and examples. Training adjusts the model so it can infer outputs for new instances.

- In How to Think about Algorithms, how does training a model differ from writing explicit rules for every case?

- How does training a model differ from writing explicit rules for every case?

- How does Jeff Edmonds explain learning behavior from examples?

### Chapter 31 / [PDF page 457](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=457)

Source excerpt: solution? What is the measure according to which the solution is optimal? When writing your answer, be sure to use the details of the question at hand. The Greedy Choice: Each iteration, the algorithm grabs the

Start from an optimal solution and replace part of it to include the greedy choice. Show that feasibility is preserved and the objective is no worse.

- In How to Think about Algorithms, how can an exchange argument justify a greedy choice?

- How can an exchange argument justify a greedy choice?

- How does Jeff Edmonds explain transforming an optimum to respect a greedy decision?

### Chapter 31 / [PDF page 462](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=462)

Source excerpt: about every object in the instance. Hence, the algorithm has a full solution. By the loop invariant, this extends an optimal valid solution. Hence, the algorithm must have an optimal valid solution. 31.2 Dynamic Programming 31.2.1

When one choice cannot be justified greedily, evaluate the alternatives using optimal answers to their smaller problems and retain the best result.

- In How to Think about Algorithms, why compare several choices in a dynamic program?

- Why compare several choices in a dynamic program?

- How does Jeff Edmonds explain keeping alternatives open during optimization?

### Chapter 32 / [PDF page 472](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=472)

Source excerpt: (a) What are the generic loop invariants used for searching a graph starting from some node s? (b) What are the extra loop invariants used for Breadth First Search. See Exercise 20.7.1 for tracing it on

Beyond marking reachable vertices, breadth-first search maintains shortest edge distances by processing the frontier in distance order.

- In How to Think about Algorithms, what extra information distinguishes breadth-first search from generic reachability search?

- What extra information distinguishes breadth-first search from generic reachability search?

- How does Jeff Edmonds explain the additional distance guarantee in BFS?

### Chapter 33 / [PDF page 500](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=500)

Source excerpt: Search is that the nodes in the stack form a path starting at s going to the current node u being considered. (d) The preconditions for the Recursive Depth First Search algorithm is that a graph

A vertex can be undiscovered, discovered but awaiting processing, or discovered and already processed.

- In How to Think about Algorithms, which three statuses can a node have during graph exploration?

- Which three statuses can a node have during graph exploration?

- How does Jeff Edmonds explain the states of a graph search?

### Chapter 35 / [PDF page 526](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=526)

Source excerpt: Functions T(n) and S(n): The time complexity of an algorithm is not a single number, but is a function indicating how the running time depends on the size of the input. We often denote this by

For each input size, take the largest number of computation steps used by the algorithm on any legal input of that size.

- In How to Think about Algorithms, what does worst-case time complexity measure?

- What does worst-case time complexity measure?

- How does Jeff Edmonds explain running time as a function of input size?

### Chapter 35 / [PDF page 531](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=531)

Source excerpt: Chapter 34. The Time Complexity of a Problem: The time complexity of a computational problem P is the minimum time needed by an algorithm to solve it. Upper Bound: Problem P is said to be computable

A particular algorithm provides an upper bound. The problem's complexity concerns the resources required by the best possible correct method.

- In How to Think about Algorithms, how does the complexity of a problem differ from that of one algorithm?

- How does the complexity of a problem differ from that of one algorithm?

- How does Jeff Edmonds explain the best achievable cost of solving a problem?

### Chapter 37 / [PDF page 536](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=536)

Source excerpt: 37 Asymptotic Growth Classes of Growth Rates: It is important to be able to classify functions f (n) based on how quickly they grow: The following table outlines the few easy rules with which to classify

Growth classes describe how costs scale for large inputs while suppressing constant factors and lower-order terms.

- In How to Think about Algorithms, why classify functions by their growth rates?

- Why classify functions by their growth rates?

- How does Jeff Edmonds explain the purpose of asymptotic analysis?

### Chapter 37 / [PDF page 537](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=537)

Source excerpt: When classifying functions, complexity theorists decided to not consider its behavior for small values of n or even whether it is monotone increasing, but how quickly it grows when its input n grows really big. This

Use the highest nonzero power for a polynomial with positive leading coefficient. Lower powers become negligible relative to it as the input grows.

- In How to Think about Algorithms, how can a polynomial be classified asymptotically?

- How can a polynomial be classified asymptotically?

- How does Jeff Edmonds explain the dominant term of a polynomial?

### Chapter 37 / [PDF page 543](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=543)

Source excerpt: be a class of functions, so I ought to use the set notation, f (n) ∈(g(n)), to denote membership. On the other hand, ignoring constant multiplicative factors, f (n) has the same asymptotic growth as g(n).

Big O gives an eventual upper bound up to a constant factor. Theta requires both an upper and a lower bound of the same order.

- In How to Think about Algorithms, how does a Theta bound differ from a Big O bound?

- How does a Theta bound differ from a Big O bound?

- How does Jeff Edmonds explain one-sided and two-sided asymptotic bounds?

### Chapter 38 / [PDF page 547](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=547)

Source excerpt: n i=1 (i2) = (n3). end loop end loop end algorithm Sums arise often in the study of computer algorithms. For example, if the ith iteration of a loop takes time f (i) and it loops

Sum the innermost work over the legal values of each enclosing index, keeping any dependence on the outer indices in the limits.

- In How to Think about Algorithms, how do you count work in nested loops with dependent limits?

- How do you count work in nested loops with dependent limits?

- How does Jeff Edmonds explain writing nested sums for loop costs?

### Chapter 38 / [PDF page 548](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=548)

Source excerpt: techniques for computing n i=1 2i, n i=1 i, and n i=1 1 i , we do not study how to evaluate sums exactly, but only how to approximate them to within a constant factor. We

Find upper and lower estimates within fixed positive constant factors of the same function. An exact closed form is unnecessary.

- In How to Think about Algorithms, how accurate must a sum estimate be for a tight asymptotic bound?

- How accurate must a sum estimate be for a tight asymptotic bound?

- How does Jeff Edmonds explain constant-factor approximation of a sum?

### Chapter 38 / [PDF page 552](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=552)

Source excerpt: 534 38 Adding-Made-Easy Approximations • In n i= n 2 1 i2 , the terms are decreasing fast enough to be bounded by the first term. Here, however, the first term is not (1), but is

If successive positive terms shrink by a fixed factor below one, the infinite geometric series bounds their sum by a constant times the first term.

- In How to Think about Algorithms, why can a rapidly decreasing sum be dominated by its first terms?

- Why can a rapidly decreasing sum be dominated by its first terms?

- How does Jeff Edmonds explain bounding a decreasing geometric sum?

### Chapter 40 / [PDF page 567](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=567)

Source excerpt: need to know precisely what it is supposed to do. Preconditions: Assertions that are promised be true about the input instance. Postconditions: Assertions that must be true about the output. Correctness: Consider some instance. If this

For every legal input the computation must terminate and the returned output must satisfy the postcondition.

- In How to Think about Algorithms, what must a total correctness proof establish?

- What must a total correctness proof establish?

- How does Jeff Edmonds explain termination and the output guarantee?

### Chapter 41 / [PDF page 569](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=569)

Source excerpt: 41 Additional Exercises: Part IV 41.1 Existential and Universal Quantifiers IV.1. Logic: α and β are each statements that are either true or false. For each of the following theorems, explain what it means, argue that

No. Being divisible by four implies being even, but an even integer such as six need not be divisible by four.

- In How to Think about Algorithms, does an implication guarantee its converse?

- Does an implication guarantee its converse?

- How does Jeff Edmonds explain the direction of logical implication?

### Chapter 42 / [PDF page 574](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=574)

Source excerpt: can evaluate α ∧β = T. We call it a build rule because if both α and β are in your list of statements that you know are true, you can add the larger statement α

Either individual statement can be concluded from their conjunction. For example, knowing A and B permits us to infer A.

- In How to Think about Algorithms, what follows from knowing that both statements in a conjunction hold?

- What follows from knowing that both statements in a conjunction hold?

- How does Jeff Edmonds explain the rule for separating a conjunction?

## Validation Paraphrases

### Chapter 1 / [PDF page 23](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=23)

Source excerpt: the world. A compromise between these two is to have a loop invariant, which defines a road (or region) that you may not leave. As you travel, worry about one step at a time. You must

It is a statement about the computation that must hold at the start of every iteration, including the final exit check.

- What should I understand about the purpose of a loop invariant according to Edmonds?

### Chapter 1 / [PDF page 27](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=27)

Source excerpt: variables that must be true at the start of every iteration and when the loop terminates. If it is true, then the computation is still on the road. If it is false, then the algorithm has

Describe what must already be true at each iteration, then choose actions that advance the computation while restoring that description.

- What should I understand about state-based iterative design according to Edmonds?

### Chapter 1 / [PDF page 28](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=28)

Source excerpt: them a number of times, adjusting what you have done, until they all fit together as required. Define Problem Define Loop Invariants Define Step Make Progress Initial Conditions Ending Exit Define Exit Condition Maintain Loop Inv

At the loop head, check the exit condition. If it is false, execute a progress step that preserves the invariant.

- What should I understand about the order of a loop's exit check and body according to Edmonds?

### Chapter 1 / [PDF page 29](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=29)

Source excerpt: to be taken during the middle of the computation. 6) Make Progress: Each iteration of your main step must make progress according to your measure of progress. 7) Maintain Loop Invariant: Each iteration of your main

Choose a bounded measure and prove that every iteration advances it enough to reach the exit condition in finitely many steps.

- What should I understand about a measure of progress according to Edmonds?

### Chapter 1 / [PDF page 31](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=31)

Source excerpt: algorithm 14) Formal Proof: The correctness of the algorithm follows from the above steps. A New Way of Thinking: You may be tempted to believe that measures of progress and loop invariants are theoretical irrelevancies. But

Combine the invariant with the exit condition and show that any final cleanup produces the promised result.

- What should I understand about the final step of a loop proof according to Edmonds?

### Chapter 1 / [PDF page 32](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=32)

Source excerpt: 14 1 Iterative Algorithms: Measures of Progress and Loop Invariants Preconditions: The input is a list of n values, including possible repeata- tions. Postconditions: The output is a list consisting of the same n values in

Sorting must preserve the multiplicity of each input value. A sorted list that drops duplicates can violate the specification.

- What should I understand about duplicates in a sorted output according to Edmonds?

### Chapter 1 / [PDF page 35](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=35)

Source excerpt: 1.3 More about the Steps 17 number currently being pointed at has been encountered already. The loop invariant also assumes that the numbers in the list have not changed from their original values. The Starry Night:

A claim about values encountered earlier may depend on the list retaining its original contents. State that assumption and show it remains true.

- What should I understand about unchanged input values in a loop proof according to Edmonds?

### Chapter 1 / [PDF page 39](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=39)

Source excerpt: of iterative algorithms. Hence, we will consider it in more detail. Induction Hypothesis: For each n ≥0, let S(n) be the statement “If the loop has not yet exited, then the loop invariant is true when

Establish the invariant initially and prove that one more iteration preserves it. Induction then covers every reached loop head.

- What should I understand about induction over loop iterations according to Edmonds?

### Chapter 1 / [PDF page 40](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=40)

Source excerpt: a path), a natural thing to try is to construct the solution one piece at a time. Measure of Progress: The amount of the output constructed. Loop Invariant: The output constructed so far is correct. More

It describes a growing part of the final output that is already correct and can be extended.

- What should I understand about building a solution one piece at a time according to Edmonds?

### Chapter 1 / [PDF page 47](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=47)

Source excerpt: measure of progress, then to make progress the computation only needs to increase i. This gives that codeloop contains the code i = i + 1. Reestablishing the Loop Invariant: A Zen master will tell that

Use the invariant to work out initialization, the changes required after each progress step and the condition that allows the loop to finish.

- What should I understand about deriving code from an invariant according to Edmonds?

### Chapter 1 / [PDF page 49](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=49)

Source excerpt: computing. S is the value returned. We can make s = S true with the codepost−loop by converting the math statement s = S into the code S = s. Establish Loop Invariant: We now must

Check it at the designated loop head. Intermediate statements may temporarily break it if the body restores it before the next check.

- What should I understand about the timing of invariant checks according to Edmonds?

### Chapter 3 / [PDF page 65](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=65)

Source excerpt: 3 Abstract Data Types Abstract data types (ADTs) provide both a language for talking about and tools for operating on complex data structures. Each is defined by the types of objects that it can store and

It describes the values and permitted operations through their behavior, leaving the representation and implementation open.

- What should I understand about the interface of an abstract data type according to Edmonds?

### Chapter 3 / [PDF page 68](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=68)

Source excerpt: 50 3 Abstract Data Types Linked List Implementation: Again, see Section 3.2. The Priority Queue ADT Specification: A priority queue is still analogous to a line-up for movie tickets. However, in these queues the more important

The item selected for removal has the most favorable priority according to the ordering, regardless of when it arrived.

- What should I understand about priority queue removal according to Edmonds?

### Chapter 3 / [PDF page 74](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=74)

Source excerpt: 56 3 Abstract Data Types Hidden Invariants: In a linked list, each node contains the information for one element and a pointer to the next. The variable first points to the first node, and last to

A first pointer identifies the initial node. Each node stores one element and a link to its successor.

- What should I understand about the first pointer and next links according to Edmonds?

### Chapter 3 / [PDF page 79](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=79)

Source excerpt: linked list. 3.3 Merging with a Queue Merging consists of combining two sorted lists, A and B, into one completely sorted list, C. Here A,B, and C are each implemented as queues. The loop invariant maintained

Compare the front elements and transfer the smaller one to the output. Once a queue empties, append the remainder of the other.

- What should I understand about merging sorted queues according to Edmonds?

### Chapter 3 / [PDF page 80](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=80)

Source excerpt: Initially, nothing has been read and the stack is empty. Ending: If the stack is empty after the last bracket has been read, then the string has been parsed. Code: algorithm Parsing(s) ⟨pre-cond⟩: s is a

The most recently opened unfinished structure must be completed first. A stack stores these structures in that order.

- What should I understand about last-in first-out parsing according to Edmonds?

### Chapter 5 / [PDF page 92](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=92)

Source excerpt: the input to sorting needs to be restricted. Bucket sort requires the inputs chosen uniformly at random in Section 5.1 and radix/counting sort in Sections 5.2 and 5.3 requires having the values within a small range

Distribute items into buckets according to their keys, order items within each bucket as needed and collect the buckets in key order.

- What should I understand about bucket sorting by hand according to Edmonds?

### Chapter 5 / [PDF page 93](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=93)

Source excerpt: 5.2 Counting Sort (a Stable Sort) 75 Humans, on the other hand, tend to be good at quickly determining which of five buckets an element belongs in. I first partition the papers based on which of

Counts determine how much space belongs to each key. Cumulative counts identify the output positions assigned to each group.

- What should I understand about the role of counts in counting sort according to Edmonds?

### Chapter 5 / [PDF page 94](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=94)

Source excerpt: values in nonde- creasing order. The sort is stable, meaning that if two elements have the same value, then they must appear in the same order in the output as in the input. (This is important

Records with equal keys appear in the same relative order in the output as in the input.

- What should I understand about equal keys in a stable sort according to Edmonds?

### Chapter 5 / [PDF page 96](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=96)

Source excerpt: completely wrong. Even so, this is what the algorithm does. The Algorithm: Loop through the digits from low to high order. For each, use a stable sort to sort the elements according to the current digit,

For equal current digits, a stable pass preserves the ordering already established by less significant digits.

- What should I understand about stability across radix passes according to Edmonds?

### Chapter 5 / [PDF page 97](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=97)

Source excerpt: 5.3 Radix Sort 79 Example Sorted by first 3 digits Considering 4th digit Stably sorted by 4th digit 184 3184 1195 192 5192 1243 195 1195 1311 243 1243 3184 271 3271 3271 311 1311 5192

The records are ordered by the suffix of digits processed so far. More significant digits can still change their overall order.

- What should I understand about the partial order achieved by radix sort according to Edmonds?

### Chapter 7 / [PDF page 106](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=106)

Source excerpt: Algorithm: An upper bound for P is obtained by constructing an algorithm A that outputs the correct answer, namely, A(I) = P(I), within the bounded time, i.e., Time(A,I) ≤Tupper(|I|), on every input instance I. A Lower

An upper bound needs one correct algorithm that meets the bound on every input. A worst-case lower bound must apply to every correct algorithm on some hard input of the relevant size.

- What should I understand about upper and lower bounds for a problem according to Edmonds?

### Chapter 7 / [PDF page 107](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=107)

Source excerpt: and has done nothing. Maintaining the Loop Invariant: The loop invariant is maintained as follows. Assume that it is true at time t −1. Though we do not know which input instance I from S will

Each reply must remain consistent with some possible inputs. The adversary can keep several candidates alive and select a compatible instance later.

- What should I understand about maintaining possible inputs in a lower-bound proof according to Edmonds?

### Chapter 8 / [PDF page 115](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=115)

Source excerpt: Algorithms 8.1 Loop Invariants and Iterative Algorithms If you are designing, describing, and proving correct an algorithm using loop invari- ants, the following is the list of the things you must consider. This step order is

Each legal iteration must advance the progress measure and reestablish the loop invariant.

- What should I understand about progress and preservation together according to Edmonds?

### Chapter 8 / [PDF page 117](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=117)

Source excerpt: 8.2 System Invariants 99 Panic: Another good exit condition is the reason that that you can no longer maintain the loop invariant. Note that defining such an exit condition makes it easier to do the previous

Identify the state in which the proposed step becomes impossible, then check whether the invariant lets you finish correctly in that state.

- What should I understand about discovering an exit condition according to Edmonds?

### Chapter 8 / [PDF page 118](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=118)

Source excerpt: 100 8 Key Concepts Summary: Loop Invariants and Iterative Algorithms Relationship to Loop Invariants: “Loop” through Time: The system does not have an internal loop like an iterative algorithm that repeatedly executes its step until the

Treat successive events as steps. Establish the property initially and show that each allowed event preserves it.

- What should I understand about system invariants over time according to Edmonds?

### Chapter 9 / [PDF page 120](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=120)

Source excerpt: (a) What is a loop invariant? (b) What is the formal statement that an algorithm is correct for a problem? (c) What are the formal mathematical things involving loop invariants that must be proved to prove

For every input satisfying the precondition, initialization must produce a state satisfying the invariant before the first exit check.

- What should I understand about the entry proof obligation according to Edmonds?

### Chapter 10 / [PDF page 142](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=142)

Source excerpt: 10 Partial Solutions to Additional Exercises: Part I I.1. Loop Invariants (a) A picture of what must be true at the top of the loop (b) If for every legal input instance, the required output is

The contract guarantees the required result for legal inputs. It makes no promise for inputs outside its precondition.

- What should I understand about the scope of an algorithm's contract according to Edmonds?

### Chapter 11 / [PDF page 151](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=151)

Source excerpt: each friend an instance of the same computational problem that is smaller than your own. We refer to these as subinstances. Your friends magically provide you with the solutions to these. You then combine these subsolutions

Choose smaller instances, specify what their solutions provide and work out how to combine those results into the required answer.

- What should I understand about decomposing a recursive instance according to Edmonds?

### Chapter 11 / [PDF page 152](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=152)

Source excerpt: 134 11 Abstractions, Techniques, and Theory I refer to this as the friends level of abstraction. If you prefer, you can call it the strong induction level of abstraction and use the word “recursion” instead of

Treat each smaller call as a helper that fulfills a contract. Focus on which questions to ask and how to use the answers.

- What should I understand about hiding the internal steps of recursive calls according to Edmonds?

### Chapter 11 / [PDF page 153](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=153)

Source excerpt: 11.3 With a Little Help from Your Friends 135 Working Forward vs. Backward: An iterative algorithm works forward. It knows about house i −1. It uses a loop invariant to show that this house has been

Start with the result you need and ask which smaller answers would let you construct it.

- What should I understand about working backward from the desired output according to Edmonds?

### Chapter 11 / [PDF page 154](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=154)

Source excerpt: reality, the friend is simply a mirror image of yourself.) Subinstances: From the original instance, construct one or more subinstances, which are smaller instances of the same problem. Be sure that the preconditions are met for

The subinstance must be smaller under the chosen measure and satisfy the same input requirements as the original problem.

- What should I understand about the preconditions of a recursive call according to Edmonds?

### Chapter 11 / [PDF page 156](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=156)

Source excerpt: to move the stack over to the last pole. See the first and the last parts of Figure 11.1. Fig. 11.1 The towers of Hanoi problem. You are only allowed to take one disk from the

Move the top n minus one disks to the spare peg, move the largest disk to its destination, then move the smaller tower onto it.

- What should I understand about the recursive Hanoi construction according to Edmonds?

### Chapter 11 / [PDF page 157](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=157)

Source excerpt: move all but the largest disk from the middle to the last pole. This is specified by giving n = N −1, pegsource = middle, pegdestination = last, and pegspare = first. Code: algorithm TowersOfHanoi(n,source,destination,spare) ⟨pre-cond⟩:

Each subcall changes which peg is the source, destination or spare. Explicit roles let the same routine perform each move.

- What should I understand about changing roles in recursive Hanoi calls according to Edmonds?

### Chapter 11 / [PDF page 162](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=162)

Source excerpt: + n Smallest(rightSub(tree)) end while return (element) end algorithm Exercise 11.5.2 (See solution in Exercise Solutions.) In the friends level of abstracting recursion, you can give your friend any legal instance that is smaller than yours

A frame retains the invocation's arguments, local values and return information while a smaller call executes.

- What should I understand about local state across nested calls according to Edmonds?

### Chapter 11 / [PDF page 164](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=164)

Source excerpt: makes a subroutine call to a routine with some input values, a stack frame is created for this new instance. This frame denoted B is pushed onto the stack after that for A. In addition to

The most recent unfinished caller resumes after its callee returns, using its saved state and the returned result.

- What should I understand about returning through the call stack according to Edmonds?

### Chapter 11 / [PDF page 165](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=165)

Source excerpt: of size n.” Goal: Our goal is to prove that ∀n ≥0, S(n), i.e., that the recursive algorithm works for every instance. Proof Outline: The proof is by strong induction on n. Base Case: Proving S(0)

A call may use several smaller sizes. Strong induction lets the proof assume correctness for every strictly smaller legal instance.

- What should I understand about the induction hypothesis for smaller instances according to Edmonds?

### Chapter 12 / [PDF page 168](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=168)

Source excerpt: required to sort a list of n elements. This total time consists of the time for two subinstances of half the size to be sorted, plus (n) time for merging the two sublists together. This gives

Split a nontrivial list into smaller lists, recursively sort them and merge their sorted outputs. Lists of size zero or one are already sorted.

- What should I understand about splitting and merging in merge sort according to Edmonds?

### Chapter 12 / [PDF page 169](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=169)

Source excerpt: recursively have a friend sort those elements before the pivot and those after it. Finally, (without effort) put the sublists together, forming one completely sorted list. The first step in the algorithm is to choose one

It separates smaller and larger values around a pivot without requiring the values within each side to be sorted yet.

- What should I understand about the partition step in quicksort according to Edmonds?

### Chapter 12 / [PDF page 170](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=170)

Source excerpt: than or equal to the pivot element and the second those that are greater than it. Let l be the number of elements in the first sublist. If l≥k, then we know that the kth smallest

The pivot's rank tells which side contains the desired rank. If the answer is on the right, subtract the number of discarded smaller positions.

- What should I understand about finding the kth smallest element according to Edmonds?

### Chapter 12 / [PDF page 173](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=173)

Source excerpt: are 1 10n = 1 2|Smedian| elements within Smedian that are less than or equal to the pivot. Consider any such element xi ∈Smedian. Because xi is the median within its group of five elements, there

Taking the median of group medians guarantees a substantial fraction of elements on each side, allowing a constant fraction of candidates to be discarded.

- What should I understand about guaranteeing a useful pivot according to Edmonds?

### Chapter 12 / [PDF page 176](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=176)

Source excerpt: 158 12 Some Simple Examples of Recursive Algorithms begin if(N = 0) then return(l) else half = ⌊N 2 ⌋ p = Power(b,half) if(2 · half = N) then return(p · p) % if N is

Compute the power for the halved exponent once and square it. For an odd exponent multiply by the base once more.

- What should I understand about raising a number to a power by squaring according to Edmonds?

### Chapter 16 / [PDF page 226](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=226)

Source excerpt: a base case. 5. Construct one or more subinstances. (a) It must be an instance to the same problem, i.e., meet the precondition. (b) It must be smaller according to some definition of size. 6. Assume

Each dependency goes to a strictly smaller instance, and the smallest instances have direct solutions. This makes the chain of dependencies finite.

- What should I understand about the role of a decreasing instance size according to Edmonds?

### Chapter 17 / [PDF page 229](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=229)

Source excerpt: 17 Additional Exercises: Part II II.1. Short Answers: What is the four-sentence generic reason to explain why a recursive algorithm works? II.2. Trace Eval: Running Eval (Recursion page 365) on tree fB and x = 1

Handle every smallest legal instance correctly without making another recursive call.

- What should I understand about direct solutions at the bottom of recursion according to Edmonds?

### Chapter 18 / [PDF page 248](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=248)

Source excerpt: II.1. Short Answers: The generic reason a recursive algorithm works is: i) When our instance meets the precondition, the instances that we give our friends meet the precondition and are smaller. ii) We then trust our

Even if every smaller answer is correct, you must show that your use of those answers satisfies the original postcondition.

- What should I understand about the combination step in a recursive proof according to Edmonds?

### Chapter 19 / [PDF page 259](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=259)

Source excerpt: solutions. Some of these problems can be solved in polynomial time using network flow, linear programming, greedy algorithms, or dynamic programming. When not, recursive backtracking can sometimes find an optimal solution for some instances in some

A feasible solution satisfies the constraints. An optimal solution has the best objective value among all feasible solutions.

- What should I understand about feasibility and optimality according to Edmonds?

### Chapter 19 / [PDF page 260](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=260)

Source excerpt: instance consists of two sequences, e.g., X = ⟨A,B,C,B,D,A,B⟩and Y = ⟨B,D,C,A,B,A⟩. Solutions: A subsequence of a sequence is a subset of the elements taken in the same order. For example, Z = ⟨B,C,A⟩is a subsequence

Yes. A subsequence may omit elements but must retain the relative order of those it keeps.

- What should I understand about the order requirement for a subsequence according to Edmonds?

### Chapter 20 / [PDF page 261](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=261)

Source excerpt: from nodes that have already been found. We also consider the more specific orders of depth-first and breadth-first search to traverse the graph. Using these ideas, we are able to solve the optimization problem of discovering

Mark a node when it is discovered. Keep it pending until its outgoing possibilities have been examined, then mark it handled.

- What should I understand about the distinction between found and handled nodes according to Edmonds?

### Chapter 20 / [PDF page 266](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=266)

Source excerpt: g h 2 s 1 Fig. 20.2 An example graph used in Exercise 20.1.1 to run breadth-first search, shortest weighted paths, and depth-first search. of this method is that we find for each node v the

A queue expands vertices in order of increasing edge distance. The first discovery of a vertex therefore uses a minimum number of edges.

- What should I understand about breadth-first distance layers according to Edmonds?

### Chapter 20 / [PDF page 267](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=267)

Source excerpt: 20.2 Breadth-First Search for Shortest Paths 249 2. The shortest-path or breadth-first search tree is defined using a function π as follows: s is the root of the tree. π(v) is the parent of v in

Follow the destination's parent pointers back to the source, then reverse the resulting sequence.

- What should I understand about parent links in a shortest-path tree according to Edmonds?

### Chapter 20 / [PDF page 271](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=271)

Source excerpt: 20.3 Dijkstra’s Shortest-Weighted-Path Algorithm 253 not handled. The other nodes have not been found, and hence their d(v) and π(v) are irrelevant. The loop invariants follow easily. Exiting Loop (⟨LI⟩& ⟨exit⟩→⟨post⟩): The general-search postconditions from Section

Choose the unsettled vertex with the smallest tentative distance from the source and use its outgoing edges to improve other estimates.

- What should I understand about the selection rule for Dijkstra's algorithm according to Edmonds?

### Chapter 20 / [PDF page 272](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=272)

Source excerpt: 254 20 Graph Search Algorithms Not Closer: Unlike the breadth-first search shortest-path algorithm from Section 20.2, the algorithm does not find the nodes in the order of length of the shortest path to them from s.

Another route may use more edges but cost less. With nonnegative weights the estimate becomes final when the minimum-distance unsettled vertex is selected.

- What should I understand about tentative distances in weighted graph search according to Edmonds?

### Chapter 20 / [PDF page 277](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=277)

Source excerpt: 20.4 Depth-First Search 259 4. Consider a computation of Dijkstra’s algorithm on Figure 20.10 when the circled nodes have been handled. The start node is a. On the left, give the current values of d. d=

Explore an unvisited neighbor of the current vertex and continue down that branch. Backtrack when no unvisited neighbor remains.

- What should I understand about the order of exploration in depth-first search according to Edmonds?

### Chapter 20 / [PDF page 281](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=281)

Source excerpt: Search I now present a recursive implementation of a depth-first search algorithm, which directly mirrors the iterative version. The only difference is that the iterative version uses a stack to keep track of the route back

A cycle could otherwise lead straight back into an unfinished call. Marking on entry lets subsequent calls recognize an already discovered vertex.

- What should I understand about preventing repeated visits during recursive graph search according to Edmonds?

### Chapter 20 / [PDF page 283](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=283)

Source excerpt: 20.6 Linear Ordering of a Partial Order 265 Definition of Partial Order: A partial order of a set of objects V supplies only some of the information of a total order. For each pair of objects

Every required precedence relation must remain true in the sequence. Incomparable objects may be placed in either order consistent with the other constraints.

- What should I understand about arranging partially ordered objects in a sequence according to Edmonds?

### Chapter 21 / [PDF page 286](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=286)

Source excerpt: directed graph as a network of pipes starting at a source node s and ending at a sink node t. Through each pipe water can flow in one direction at some rate up to some maximum

Maximize the net flow from source to sink while respecting edge capacities and conserving flow at intermediate vertices.

- What should I understand about the maximum flow objective according to Edmonds?

### Chapter 21 / [PDF page 287](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=287)

Source excerpt: l Fig. 21.1 (a) A network with its edge capacities labeled. (b) A maximum flow in this network. The first value associated with each edge is its flow, and the second is its capacity. The total

All net flow from source to sink must cross the cut. Its value cannot exceed the sum of the forward capacities crossing it.

- What should I understand about cut capacity as an upper bound according to Edmonds?

### Chapter 21 / [PDF page 288](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=288)

Source excerpt: are large, then they can take lots of flow. Further down the network, however, the capacities may be smaller, in which case the flow that we started will get stuck. To avoid causing capacity violation

Earlier choices can occupy capacity needed by a better route. Adding flow only on unused forward capacity may miss improvements that reroute existing flow.

- What should I understand about local maxima in flow construction according to Edmonds?

### Chapter 21 / [PDF page 294](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=294)

Source excerpt: 276 21 Network Flows and Linear Programming 21.2 The Primal–Dual Hill-Climbing Method We will now define larger step that the hill-climbing algorithm may take in hopes of avoiding a local maximum. The (Correct) Algorithm The Augmentation

A feasible flow gives a lower bound on the maximum and a cut gives an upper bound. Equal values prove both are optimal.

- What should I understand about a primal and dual certificate for maximum flow according to Edmonds?

### Chapter 21 / [PDF page 295](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=295)

Source excerpt: s a 0/10 Fig. 21.6 A trace of the correct algorithm on the instance from Figure 21.4. The current flow is given on the left, the corresponding augmentation graph in the middle, the augmentation path on

It allows an augmentation to reduce flow on an original edge, freeing capacity to reroute flow through a better combination of paths.

- What should I understand about canceling previously assigned flow according to Edmonds?

### Chapter 21 / [PDF page 302](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=302)

Source excerpt: you are lucky, it finds the optimal solution faster. In our network flow algorithm, the choice of what step to take next involves choosing which path in the augmentation graph to take. The amount the flow

A path with a small bottleneck may increase the flow very little. Choosing a larger bottleneck can reduce the number of improvements needed.

- What should I understand about the amount gained per flow augmentation according to Edmonds?

### Chapter 21 / [PDF page 307](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=307)

Source excerpt: to minimize the cost. This is an example of a general class of problems referred to as linear programs. Formal Specification: A linear program is an optimization problem whose constraints and objective functions are linear functions.

Use a variable for each ingredient quantity. Express requirements as linear constraints and optimize a linear objective such as total cost.

- What should I understand about variables and constraints in a mixture problem according to Edmonds?

### Chapter 22 / [PDF page 312](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=312)

Source excerpt: 22 Greedy Algorithms “Every two-year-old knows the greedy algorithm. In order to get what you want, just start grabbing what looks best.” 22.1 Abstractions, Techniques, and Theory Specifications: A very select number of optimization problems can

It commits to a choice that looks best by a local rule and continues with the remaining problem. Correctness requires showing that the commitments allow an optimum.

- What should I understand about irrevocable local choices according to Edmonds?

### Chapter 22 / [PDF page 316](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=316)

Source excerpt: has made these irrevocable decisions, it still has the possibility of producing this solution. The Second Step: After the “best” object has been chosen and committed to, the algorithm must choose the next objects in the

At least one globally optimal solution must still agree with every choice the algorithm has committed to so far.

- What should I understand about the optimal-extension invariant according to Edmonds?

### Chapter 22 / [PDF page 325](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=325)

Source excerpt: Algorithms 22.2.1 Example: The Job/Event Scheduling Problem Suppose that many people want to use your conference room for events and you must schedule as many of these as possible. (The version in which some events are

Select as many mutually nonoverlapping events as possible. Each selected event contributes equally to the objective.

- What should I understand about selecting compatible events according to Edmonds?

### Chapter 22 / [PDF page 326](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=326)

Source excerpt: to scheduling it would be a mistake. Event Conflicting with the Fewest Other Events: Scheduling an event that conflicts with other events prevents you from scheduling these events. Hence a reasonable criterion would be to first

A short event can overlap two longer events that are compatible with each other. Choosing it can reduce the number of events scheduled.

- What should I understand about the failure of shortest-duration scheduling according to Edmonds?

### Chapter 22 / [PDF page 330](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=330)

Source excerpt: right as possible of those that start to the left of Pi, must extend at least as far to the right as Ij′, and hence Ij covers as many points to the right as Ij′ covers.

Among intervals containing that point, take one reaching farthest right. It covers at least as many remaining points as an alternative covering the same point.

- What should I understand about the greedy rule for covering points according to Edmonds?

### Chapter 23 / [PDF page 339](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=339)

Source excerpt: 23 Recursive Backtracking The brute force algorithm for an optimization problem is to simply compute the cost or value of each of the exponential number of possible solutions and return the best. A key problem with

Choose a decision with several possible answers, solve the remaining problem for each legal answer and compare the resulting complete solutions.

- What should I understand about branching on a decision according to Edmonds?

### Chapter 23 / [PDF page 343](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=343)

Source excerpt: what problem needs to be solved. For an optimization problem, we need to be clear about what the set of instances is; for each instance, what its set of solutions is; and for each solution, what

The cases must collectively include an optimal candidate. A clear interpretation of each case explains which smaller problem must be solved.

- What should I understand about covering candidate solutions in backtracking according to Edmonds?

### Chapter 23 / [PDF page 347](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=347)

Source excerpt: time can be reduced by pruning offbranches of the recursion tree. 23.3 Pruning Branches The following are typical reasons why an entire branch of the solution classification tree can be pruned off. Invalid Solutions: Recall that

Discard a branch when it has no feasible completion or a valid bound proves that it cannot improve the best solution already found.

- What should I understand about discarding unpromising branches according to Edmonds?

### Chapter 23 / [PDF page 348](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=348)

Source excerpt: 330 23 Recursive Backtracking Queens: Before we try placing a queen on the square ⟨r + 1,k⟩, we should check to make sure that this does not conflict with the locations of any of the queens

A queen attacking an earlier queen already violates the constraints. Adding more queens cannot undo that conflict.

- What should I understand about early conflict detection in the queens problem according to Edmonds?

### Chapter 23 / [PDF page 349](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=349)

Source excerpt: Goal: Given the constraints, the goal is to find a satisfying assignment. Iterating through the Solutions: The brute force algorithm simply tries each of the 2n assignments of the variables. Before reading on, think about how

It assigns truth values to the variables so the entire formula evaluates to true. In conjunctive normal form each clause must have a true literal.

- What should I understand about the goal of Boolean satisfiability according to Edmonds?

### Chapter 24 / [PDF page 354](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=354)

Source excerpt: an exponentially large tree of subinstances. Sometimes, however, a solution is needed for the same subinstance many times. Dynamic programming reduces the total computation time using memoization to solve each subinstance only once. Which subproblems are

Break a problem into overlapping subproblems, solve each distinct state once and reuse the stored answers to construct the desired solution.

- What should I understand about the central idea of dynamic programming according to Edmonds?

### Chapter 24 / [PDF page 355](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=355)

Source excerpt: the shortest-weighted-path problem from Chapter 20. We generalize the problem by allowing negative weights on the edges and simplify it by requiring the input graph to be leveled. 1) Specification: The first step is to be

Try each outgoing edge. Add its weight to the optimal remaining cost from its endpoint and choose the minimum, with zero remaining cost at the destination.

- What should I understand about the first edge of an optimal path according to Edmonds?

### Chapter 24 / [PDF page 358](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=358)

Source excerpt: then return ⟨∅,0⟩ else % General case: % Try each possible bird answer. for each of the d edges ⟨s,vk⟩ % The bird-and-friend algorithm: The bird tells us that the first edge in an optimal path

Prepend the chosen edge to the returned path and add its weight to the returned cost. Compare these candidates to choose the cheapest path.

- What should I understand about building a path and its cost from a smaller answer according to Edmonds?

### Chapter 24 / [PDF page 359](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=359)

Source excerpt: instance ⟨G,s,t⟩, the complete set of subinstances called will be {⟨G,vi,t⟩|vi above t}. See Figure 24.2.b. Redundancy: We can speed up the recursive backtracking algorithm only when it solves the same subinstance many times. Leveled Graph:

Use a key identifying the subinstance. Compute and store its answer on the first request and return the stored result on later requests.

- What should I understand about caching answers to repeated subinstances according to Edmonds?

### Chapter 24 / [PDF page 364](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=364)

Source excerpt: 346 24 Dynamic Programming Algorithms optSolk = ⟨vi,vk⟩+ optSol[k] optCostk = w⟨vi,vk⟩+ optCost[k] end for % Having the best, optSolk, for each bird’s answer k, we keep the best of these best. kmin = a k

Store the winning choice or a pointer to the relevant subproblem with each optimum. Follow the choices from the requested state to a base case.

- What should I understand about remembering which choice achieved a table optimum according to Edmonds?

### Chapter 24 / [PDF page 382](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=382)

Source excerpt: Y = ⟨A,B,C,B,D,A,B⟩. Solutions: A subsequence of a sequence is a subset of the elements taken in the same order. A solution is a subsequence Z = ⟨z1, . . . ,zl⟩that is common to both

Find a longest sequence appearing in both inputs in the same relative order. Its elements need not be consecutive in either input.

- What should I understand about finding an LCS according to Edmonds?

### Chapter 24 / [PDF page 383](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=383)

Source excerpt: known character to give us Z. Case xn = zl̸ = ym: Suppose that the bird assures us that the last character of X is the last character of an optimal Z. This will tell us

An optimal subsequence can use the matching character. Append it to an LCS of the two shorter prefixes, increasing the length by one.

- What should I understand about the matching-endpoint case of the LCS recurrence according to Edmonds?

### Chapter 24 / [PDF page 386](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=386)

Source excerpt: More-of-the-Input Iterative Loop Invariant Algorithms A dynamic program can be thought of from two very different perspectives: as an optimized recursive backtracking algorithm and as an iterative loop invariant algorithm that fills in a table. From

The processed portion of the table already contains correct answers. Fill the next entry using completed dependencies to extend the invariant.

- What should I understand about a loop invariant for dynamic programming according to Edmonds?

### Chapter 24 / [PDF page 389](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=389)

Source excerpt: original greedy algorithm won’t work, but dynamic programming will. The Weighted Event Scheduling Problem: Suppose that many events want to use your conference room. Some of these events are given a higher priority than others. Your

Each event has a value. Maximize the total value of compatible events, which may favor a smaller number of higher-value events.

- What should I understand about the objective in weighted scheduling according to Edmonds?

### Chapter 24 / [PDF page 390](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=390)

Source excerpt: Earliest Finishing Time: The greedy algorithm used in Section 22.2.1 for the unweighted version greedily selects the event with the earliest finishing time fi. This algorithm fails when the events have weights. The following is a

An early event may block a much more valuable one. Compare skipping an event with taking its value plus the best compatible schedule.

- What should I understand about the include-or-skip decision for weighted events according to Edmonds?

### Chapter 25 / [PDF page 393](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=393)

Source excerpt: 25 Designing Dynamic Programming Algorithms via Reductions Sometimes, when trying to develop an algorithm for a new problem, it is easier to look for the similarities between your new problem and a problem that you already

Look for a correspondence between the new problem and a solved one. Translate instances and answers while checking that feasibility and the objective are preserved.

- What should I understand about design by reduction according to Edmonds?

### Chapter 28 / [PDF page 420](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=420)

Source excerpt: these similarities between different optimization problems. Reduction P1 ≤poly P2: We say that we can reduce problem P1 to problem P2 if we can write a polynomial-time (n(1)) algorithm for P1 using a supposed algorithm for

An algorithm for B can be used to solve A through the reduction. With efficient translations, an efficient solution for B gives one for A.

- What should I understand about the direction of a computational reduction according to Edmonds?

### Chapter 28 / [PDF page 422](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=422)

Source excerpt: equivalent to the halting problem. 28.1 Satisfiability Is at Least as Hard as Any Optimization Problem In Chapter 19 we saw that optimization problems involve searching through the exponential set of solutions for an instance to

Use variables to represent the choices and impose constraints so that satisfying assignments correspond to valid solutions meeting the required conditions.

- What should I understand about expressing constraints with Boolean variables according to Edmonds?

### Chapter 28 / [PDF page 425](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=425)

Source excerpt: of an optimization problem P, we will now design a fast algorithm AlgP for the optimization problem and use it to prove that the problem CIR-SAT is at least as hard as the optimization problem, i.e.,

Reduce a known hard problem to the new problem in polynomial time. This shows that an efficient solver for the new problem would solve the known hard problem.

- What should I understand about the direction of an NP-hardness proof according to Edmonds?

### Chapter 28 / [PDF page 426](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=426)

Source excerpt: 408 28 Reductions and NP-Completeness Completeness for Nondeterministic Polynomial-Time Decision Problems: The set of computational problems that are complete (universally hard) for optimization problems is extremely rich and varied. Studying them has become a fascinating field

Show that yes instances have polynomially verifiable certificates and that a known NP-hard problem reduces to the target in polynomial time.

- What should I understand about membership in NP and NP-hardness according to Edmonds?

### Chapter 28 / [PDF page 433](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=433)

Source excerpt: pair ⟨u,c⟩.) Exercise 28.2.2 3-SAT is a subset of the CIR-SAT problem in which the input circuit must be a big AND of clauses, each clause must be the OR of at most three literals, and

Each vertex must receive one of three colors, and the two endpoints of every edge must have different colors.

- What should I understand about checking a graph coloring certificate according to Edmonds?

### Chapter 28 / [PDF page 437](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=437)

Source excerpt: 28.4 An Algorithm for Bipartite Matching Using the Network Flow Algorithm 419 remaining to consider is the extra edge. As the colors percolate down the graph, node vout must have color corresponding to the output of

Connect a source to the left vertices and the right vertices to a sink with unit capacities. Orient allowed pairs left to right. An integral maximum flow selects a maximum matching.

- What should I understand about unit capacities in the matching reduction according to Edmonds?

### Chapter 30 / [PDF page 449](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=449)

Source excerpt: answers on the randomly chosen training data without simply memorizing, then we can prove with high probability this same machine will also work well on never-seen-before instances. Coding: When writing computer code, the instructions are painstakingly

The designer supplies a learning procedure and examples. Training adjusts the model so it can infer outputs for new instances.

- What should I understand about learning behavior from examples according to Edmonds?

### Chapter 31 / [PDF page 457](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=457)

Source excerpt: solution? What is the measure according to which the solution is optimal? When writing your answer, be sure to use the details of the question at hand. The Greedy Choice: Each iteration, the algorithm grabs the

Start from an optimal solution and replace part of it to include the greedy choice. Show that feasibility is preserved and the objective is no worse.

- What should I understand about transforming an optimum to respect a greedy decision according to Edmonds?

### Chapter 31 / [PDF page 462](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=462)

Source excerpt: about every object in the instance. Hence, the algorithm has a full solution. By the loop invariant, this extends an optimal valid solution. Hence, the algorithm must have an optimal valid solution. 31.2 Dynamic Programming 31.2.1

When one choice cannot be justified greedily, evaluate the alternatives using optimal answers to their smaller problems and retain the best result.

- What should I understand about keeping alternatives open during optimization according to Edmonds?

### Chapter 32 / [PDF page 472](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=472)

Source excerpt: (a) What are the generic loop invariants used for searching a graph starting from some node s? (b) What are the extra loop invariants used for Breadth First Search. See Exercise 20.7.1 for tracing it on

Beyond marking reachable vertices, breadth-first search maintains shortest edge distances by processing the frontier in distance order.

- What should I understand about the additional distance guarantee in BFS according to Edmonds?

### Chapter 33 / [PDF page 500](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=500)

Source excerpt: Search is that the nodes in the stack form a path starting at s going to the current node u being considered. (d) The preconditions for the Recursive Depth First Search algorithm is that a graph

A vertex can be undiscovered, discovered but awaiting processing, or discovered and already processed.

- What should I understand about the states of a graph search according to Edmonds?

### Chapter 35 / [PDF page 526](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=526)

Source excerpt: Functions T(n) and S(n): The time complexity of an algorithm is not a single number, but is a function indicating how the running time depends on the size of the input. We often denote this by

For each input size, take the largest number of computation steps used by the algorithm on any legal input of that size.

- What should I understand about running time as a function of input size according to Edmonds?

### Chapter 35 / [PDF page 531](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=531)

Source excerpt: Chapter 34. The Time Complexity of a Problem: The time complexity of a computational problem P is the minimum time needed by an algorithm to solve it. Upper Bound: Problem P is said to be computable

A particular algorithm provides an upper bound. The problem's complexity concerns the resources required by the best possible correct method.

- What should I understand about the best achievable cost of solving a problem according to Edmonds?

### Chapter 37 / [PDF page 536](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=536)

Source excerpt: 37 Asymptotic Growth Classes of Growth Rates: It is important to be able to classify functions f (n) based on how quickly they grow: The following table outlines the few easy rules with which to classify

Growth classes describe how costs scale for large inputs while suppressing constant factors and lower-order terms.

- What should I understand about the purpose of asymptotic analysis according to Edmonds?

### Chapter 37 / [PDF page 537](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=537)

Source excerpt: When classifying functions, complexity theorists decided to not consider its behavior for small values of n or even whether it is monotone increasing, but how quickly it grows when its input n grows really big. This

Use the highest nonzero power for a polynomial with positive leading coefficient. Lower powers become negligible relative to it as the input grows.

- What should I understand about the dominant term of a polynomial according to Edmonds?

### Chapter 37 / [PDF page 543](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=543)

Source excerpt: be a class of functions, so I ought to use the set notation, f (n) ∈(g(n)), to denote membership. On the other hand, ignoring constant multiplicative factors, f (n) has the same asymptotic growth as g(n).

Big O gives an eventual upper bound up to a constant factor. Theta requires both an upper and a lower bound of the same order.

- What should I understand about one-sided and two-sided asymptotic bounds according to Edmonds?

### Chapter 38 / [PDF page 547](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=547)

Source excerpt: n i=1 (i2) = (n3). end loop end loop end algorithm Sums arise often in the study of computer algorithms. For example, if the ith iteration of a loop takes time f (i) and it loops

Sum the innermost work over the legal values of each enclosing index, keeping any dependence on the outer indices in the limits.

- What should I understand about writing nested sums for loop costs according to Edmonds?

### Chapter 38 / [PDF page 548](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=548)

Source excerpt: techniques for computing n i=1 2i, n i=1 i, and n i=1 1 i , we do not study how to evaluate sums exactly, but only how to approximate them to within a constant factor. We

Find upper and lower estimates within fixed positive constant factors of the same function. An exact closed form is unnecessary.

- What should I understand about constant-factor approximation of a sum according to Edmonds?

### Chapter 38 / [PDF page 552](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=552)

Source excerpt: 534 38 Adding-Made-Easy Approximations • In n i= n 2 1 i2 , the terms are decreasing fast enough to be bounded by the first term. Here, however, the first term is not (1), but is

If successive positive terms shrink by a fixed factor below one, the infinite geometric series bounds their sum by a constant times the first term.

- What should I understand about bounding a decreasing geometric sum according to Edmonds?

### Chapter 40 / [PDF page 567](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=567)

Source excerpt: need to know precisely what it is supposed to do. Preconditions: Assertions that are promised be true about the input instance. Postconditions: Assertions that must be true about the output. Correctness: Consider some instance. If this

For every legal input the computation must terminate and the returned output must satisfy the postcondition.

- What should I understand about termination and the output guarantee according to Edmonds?

### Chapter 41 / [PDF page 569](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=569)

Source excerpt: 41 Additional Exercises: Part IV 41.1 Existential and Universal Quantifiers IV.1. Logic: α and β are each statements that are either true or false. For each of the following theorems, explain what it means, argue that

No. Being divisible by four implies being even, but an even integer such as six need not be divisible by four.

- What should I understand about the direction of logical implication according to Edmonds?

### Chapter 42 / [PDF page 574](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=574)

Source excerpt: can evaluate α ∧β = T. We call it a build rule because if both α and β are in your list of statements that you know are true, you can add the larger statement α

Either individual statement can be concluded from their conjunction. For example, knowing A and B permits us to infer A.

- What should I understand about the rule for separating a conjunction according to Edmonds?

## Validation Held Cards

### Chapter 2 / [PDF page 51](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=51)

Source excerpt: the input consisting solely of these first i objects (and maybe some additional information).” In Section 2.3, we also encounter some algorithms that use the more-of-the-output type of loop invariant. 2.1 Coloring the Plane See Figure

After processing some lines, the regions they define must already have a valid coloring. Adding a line extends the problem by one input.

- In How to Think about Algorithms, what does a prefix invariant mean for coloring the plane?

- What does a prefix invariant mean for coloring the plane?

- How does Jeff Edmonds explain incremental plane coloring?

- What should I understand about incremental plane coloring according to Edmonds?

### Chapter 2 / [PDF page 53](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=53)

Source excerpt: 2.2 Deterministic Finite Automaton 35 Line i + 1 cuts the plane in half. On one half, the new coloring C′ is the same as the old one C. On the other half, the new coloring

Switch the colors on one side of the new line. Old neighboring regions on that side both switch, while newly separated pieces acquire opposite colors.

- In How to Think about Algorithms, how can a new line be added to a two-colored plane?

- How can a new line be added to a two-colored plane?

- How does Jeff Edmonds explain flipping colors on one side of a line?

- What should I understand about flipping colors on one side of a line according to Edmonds?

### Chapter 2 / [PDF page 54](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=54)

Source excerpt: is to either accept or reject the input. 2) Basic Steps: The characters of the input instance are read one at a time. Because the computation will never be able to read a character again, it

Read one character at a time. The current state and next character determine the next state, and the final state determines acceptance.

- In How to Think about Algorithms, how does a deterministic finite automaton process a string?

- How does a deterministic finite automaton process a string?

- How does Jeff Edmonds explain the state of a finite automaton?

- What should I understand about the state of a finite automaton according to Edmonds?

### Chapter 2 / [PDF page 60](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=60)

Source excerpt: 42 2 Examples Using More-of-the-Input Loop Invariants saving the optimal solution for the prefix A[1. . . i] and its cost. This amounts to a deterministic nonfinite automaton. The maximum-block-of-ones problem is a trivial example of

The saved solution and its cost summarize work on the prefix so that the next input can be incorporated without starting over.

- In How to Think about Algorithms, why keep an optimal solution for a prefix?

- Why keep an optimal solution for a prefix?

- How does Jeff Edmonds explain storing information about a processed prefix?

- What should I understand about storing information about a processed prefix according to Edmonds?

### Chapter 6 / [PDF page 98](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=98)

Source excerpt: do this too. The following is an amazing algorithm that does this. It finds the greatest common divisor (GCD) of two integers. For example, GCD(18,12) = 6. It was first done by Euclid, an ancient Greek

Every divisor shared by x and y also divides x minus y. Conversely, a divisor of x minus y and y divides their sum x.

- In How to Think about Algorithms, why does replacing x by x minus y preserve the GCD when x exceeds y?

- Why does replacing x by x minus y preserve the GCD when x exceeds y?

- How does Jeff Edmonds explain the common-divisor invariant in Euclid's algorithm?

- What should I understand about the common-divisor invariant in Euclid's algorithm according to Edmonds?

### Chapter 6 / [PDF page 99](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=99)

Source excerpt: 6.1 Euclid’s GCD Algorithm 81 its running time. A loop executing only x = x −y will iterate a b times. However, even if b = 1, this is only a iterations. This looks like it

When the smaller number is one, the number of subtractions can grow with the larger value, which is exponential in its bit length.

- In How to Think about Algorithms, why can repeated subtraction be slow in Euclid's algorithm?

- Why can repeated subtraction be slow in Euclid's algorithm?

- How does Jeff Edmonds explain the cost of subtracting one divisor at a time?

- What should I understand about the cost of subtracting one divisor at a time according to Edmonds?

### Chapter 6 / [PDF page 103](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=103)

Source excerpt: progress, then to make progress the computation only needs to decrease x. This gives that codeloop contains the code x = x −1. Reestablishing the Loop Invariant: What remains for our computation is to fix the

The original product equals x times y plus s throughout the loop. At x equal to zero, only s remains.

- In How to Think about Algorithms, why does the running sum equal the product when x reaches zero?

- Why does the running sum equal the product when x reaches zero?

- How does Jeff Edmonds explain the multiplication invariant involving x, y and s?

- What should I understand about the multiplication invariant involving x, y and s according to Edmonds?

### Chapter 14 / [PDF page 210](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=210)

Source excerpt: 14 Recursive Images Recursion can be used to construct very complex and beautiful pictures. We begin by combining the same two fixed images recursively over and over again. This produces fractal-like images whose substructures are identical

Replace designated parts of a figure with smaller transformed copies of the same design until a base figure is used.

- In How to Think about Algorithms, how can a simple rule produce a complex recursive image?

- How can a simple rule produce a complex recursive image?

- How does Jeff Edmonds explain recursive images and base figures?

- What should I understand about recursive images and base figures according to Edmonds?

### Chapter 14 / [PDF page 214](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=214)

Source excerpt: 14.6 A maze containing cheese. Subinstances: If the indicated room has height and width of at least 3, then the routine AddWalls will choose a single location (i,j) uniformly at random from all those in the

Choose an interior row and column, build crossing walls and recursively process the four smaller rooms, leaving passages for connectivity.

- In How to Think about Algorithms, how does AddWalls split a room in the maze example?

- How does AddWalls split a room in the maze example?

- How does Jeff Edmonds explain random subdivision of a maze?

- What should I understand about random subdivision of a maze according to Edmonds?

### Chapter 15 / [PDF page 216](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=216)

Source excerpt: 15 Parsing with Context-Free Grammars An important computer science problem is parsing a string according a given context- free grammar. A context-free grammar is a means of describing which strings of characters are contained within a

Parsing determines whether a grammar can generate the string and can provide a tree showing how the derivation works.

- In How to Think about Algorithms, what does parsing a string establish?

- What does parsing a string establish?

- How does Jeff Edmonds explain the purpose of grammatical parsing?

- What should I understand about the purpose of grammatical parsing according to Edmonds?

### Chapter 15 / [PDF page 217](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=217)

Source excerpt: 15 Parsing with Context-Free Grammars 199 fact ⇒int ⇒(exp) Nonterminals, Terminals, and Rules: More generally, a grammar is defined by a set of nonterminals, a set of terminals, a start nonterminal, and a set of rules.

A grammar has terminals, nonterminals, a start symbol and production rules that replace one nonterminal with a sequence of symbols.

- In How to Think about Algorithms, what components define a context-free grammar?

- What components define a context-free grammar?

- How does Jeff Edmonds explain the ingredients of a grammar?

- What should I understand about the ingredients of a grammar according to Edmonds?

### Chapter 26 / [PDF page 398](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=398)

Source excerpt: bird algorithm. Trying all bird answers and recursing produced a recursive backtracking algorithm. Memorization produced a dynamic programming algorithm. In Chapter 28, we instead reduced our optimization problem to finding the optimal path though a graph

Represent each distinct subinstance by a vertex and link it to the smaller instances it needs. Multiple incoming requests reveal reusable answers.

- In How to Think about Algorithms, how does a computation graph reveal repeated work?

- How does a computation graph reveal repeated work?

- How does Jeff Edmonds explain the graph representation of recursive dependencies?

- What should I understand about the graph representation of recursive dependencies according to Edmonds?

### Chapter 26 / [PDF page 400](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=400)

Source excerpt: ignore this problem. Form a graph whose nodes are the states that you might be in during this computation. These nodes also represent subinstances to the problem in question. For each such node/state/subproblem, the edges leaving

A state summarizes the past information needed to determine future choices and costs. Edges represent the choices that lead to subsequent states.

- In How to Think about Algorithms, what does a state in the graph of life capture?

- What does a state in the graph of life capture?

- How does Jeff Edmonds explain representing a sequence of decisions as a graph?

- What should I understand about representing a sequence of decisions as a graph according to Edmonds?

### Chapter 26 / [PDF page 403](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=403)

Source excerpt: not change, we make the weight of this action/edge be zero. A solution does not need to totally fill the knapsack. Hence, there should be an edge with zero weight from each state state[n+1,v] in which

The index identifies which items remain. The capacity information determines which of those items still fit, so the index alone is insufficient.

- In How to Think about Algorithms, why does knapsack need a capacity coordinate as well as an item index?

- Why does knapsack need a capacity coordinate as well as an item index?

- How does Jeff Edmonds explain the state variables for knapsack?

- What should I understand about the state variables for knapsack according to Edmonds?

### Chapter 29 / [PDF page 441](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=441)

Source excerpt: these ideas further. 29.1 Using Randomness to Hide the Worst Cases The standard way of measuring the running time and correctness of a deterministic algorithm is based on the worst case input instance chosen by some

Random choices can prevent a fixed input from consistently forcing a bad sequence of decisions. Analyze the expected cost over the algorithm's random choices.

- In How to Think about Algorithms, why can randomized decisions help with worst-case inputs?

- Why can randomized decisions help with worst-case inputs?

- How does Jeff Edmonds explain using randomness to hide bad choices?

- What should I understand about using randomness to hide bad choices according to Edmonds?

### Chapter 29 / [PDF page 442](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=442)

Source excerpt: the outcomes of the random coin flips. The goal is to prove that on every input instance, the expected running time is small: ∀I,[∀r,Ar(I) = P(I) and Expr[Time(Ar,I)] ≤Tupper(|I|)]. Monte Carlo: The algorithm is said to

For each fixed input average over the algorithm's internal random choices, then take the worst such expectation among inputs of that size.

- In How to Think about Algorithms, what is held fixed in a worst-case expected running time analysis?

- What is held fixed in a worst-case expected running time analysis?

- How does Jeff Edmonds explain random choices versus random inputs?

- What should I understand about random choices versus random inputs according to Edmonds?

### Chapter 29 / [PDF page 445](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=445)

Source excerpt: a ∈[1,x − 1]. We will say that there is a prize behind this door if ax−1̸ ≡(mod x) 1. Fermat’s little theorem says that if x is pseudoprime, then none of the doors have prizes

Each trial misses with probability at most one half. Independence bounds the probability of missing every time by two to the power minus t.

- In How to Think about Algorithms, how likely is it to miss every prize after t independent uniform trials if at least half the doors have prizes?

- How likely is it to miss every prize after t independent uniform trials if at least half the doors have prizes?

- How does Jeff Edmonds explain repeated independent trials in the door analogy?

- What should I understand about repeated independent trials in the door analogy according to Edmonds?

### Chapter 34 / [PDF page 517](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=517)

Source excerpt: 34 Existential and Universal Quantifiers Existential and universal quantifiers provide an extremely useful language for making formal statements. You must understand them. A game between a prover and a verifier is a level of abstraction within

An existential statement needs at least one witness. A universal statement must hold for every member of the specified domain.

- In How to Think about Algorithms, how do existential and universal claims differ?

- How do existential and universal claims differ?

- How does Jeff Edmonds explain the meanings of existence and universality?

- What should I understand about the meanings of existence and universality according to Edmonds?

### Chapter 34 / [PDF page 518](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=518)

Source excerpt: Loves(Sam,Bob) AND . . .]. Combining Quantifiers: Quantifiers can be combined. The order of operations is such that ∀p1∃p2 Loves(p1,p2) is understood to be bracketed as ∀p1[∃p1 Loves(p1,p2)], i.e., “Every person has the property ‘he loves

For every person there exists someone they love permits different choices for different people. There exists someone loved by everyone requires a single shared witness.

- In How to Think about Algorithms, why does the order of different quantifiers matter?

- Why does the order of different quantifiers matter?

- How does Jeff Edmonds explain dependent witnesses in quantified statements?

- What should I understand about dependent witnesses in quantified statements according to Edmonds?

### Chapter 36 / [PDF page 533](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=533)

Source excerpt: for a very large initial object, it does not take very long until you get a piece of size below 1. The number of divisions required is about log2(n). Here the base 2 is because you

After k halvings a quantity n becomes n divided by two to the power k. Reaching one therefore takes about log base two of n steps.

- In How to Think about Algorithms, why do logarithms appear in repeated halving?

- Why do logarithms appear in repeated halving?

- How does Jeff Edmonds explain the number of halvings needed to reach one?

- What should I understand about the number of halvings needed to reach one according to Edmonds?

### Chapter 36 / [PDF page 534](../../book_sources/How%20to%20Think%20About%20Algorithms,%202ed.pdf#page=534)

Source excerpt: 516 36 Logarithms and Exponentials bn × bm = bn+m: This is proved simply by counting the number of bs being multiplied: ( n b × b × b × · · · × b) ×

A product of n copies of the base followed by m more copies contains n plus m factors of that base.

- In How to Think about Algorithms, why does multiplying powers of the same base add the exponents?

- Why does multiplying powers of the same base add the exponents?

- How does Jeff Edmonds explain the product law for exponentials?

- What should I understand about the product law for exponentials according to Edmonds?