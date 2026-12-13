# Operating Systems: From 0 to 1 incremental SFT v10 experiment

Trained 530 candidate examples for 1590 CPU updates continuing the saved math-thinking-v9 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 350 total. Continues v9 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.424193 | 2.167089 |
| new_paraphrases | 2.856299 | 2.556059 |
| new_held_out | 2.407362 | 2.359695 |
| v3_retention | 2.551134 | 2.565016 |
| v4_seen_retention | 1.264619 | 1.233145 |
| v5_seen_retention | 1.881967 | 1.826950 |
| v6_seen_retention | 2.335558 | 2.273052 |
| v7_seen_retention | 2.019439 | 1.999992 |
| v8_seen_retention | 1.757060 | 1.721083 |
| v9_seen_retention | 2.139957 | 2.113839 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

### operating-system-problem-domain-q0

In Operating Systems: From 0 to 1: What is a problem domain?

**Before:**

A problem domain is a set of well-defined problems to be solved, rather than a general category of problems.

**After:**

A problem domain is a set of well-defined problems to which a solution is sought.

### operating-system-logic-gate-q0

In Operating Systems: From 0 to 1: What mathematical functions do logic gates implement?

**Before:**

Logic gates implement Boolean functions, which are functions from input to output.

**After:**

Logic gates implement Boolean functions, which are functions from Boolean inputs to Boolean outputs.

### operating-system-opcode-q0

In Operating Systems: From 0 to 1: What is an opcode?

**Before:**

An opcode is a binary number representing an instruction in a computer's instruction set.

**After:**

An opcode is a binary number representing an instruction in an assembly language.

### operating-system-section-hex-dump-q0

In Operating Systems: From 0 to 1: How can readelf show a section as a hex dump?

**Before:**

Readelf displays the section's contents as a hex dump, allowing the reader to inspect its contents.

**After:**

Readelf displays a section as a hex dump by reading its contents into memory.

### operating-system-null-section-q0

In Operating Systems: From 0 to 1: What is the NULL entry in the section header table?

**Before:**

The section header table contains the address of the first entry in the table, which is the entry that contains the NULL entry.

**After:**

The section header table contains the address of the first entry in the table, which is the entry that contains the NULL entry.

### operating-system-qemu-debug-socket-q0

In Operating Systems: From 0 to 1: How does GDB connect to the QEMU debug server in the example?

**Before:**

GDB connects to QEMU's debug server at the specified address and port.

**After:**

GDB connects to QEMU's debug server using a socket.

### operating-system-address-breakpoint-q0

In Operating Systems: From 0 to 1: How does GDB set a breakpoint at boot address 0x7C00?

**Before:**

GDB sets a breakpoint at the specified address.

**After:**

GDB sets a breakpoint at the specified address.

### operating-system-problem-domain-q5

In Operating Systems: From 0 to 1: What does the author mean by the world in which software produces effects?

**Before:**

The author means that software effects the world around it, not just the computer.

**After:**

The author means that software effects the world, not just the computer.

### operating-system-objdump-intel-q5

In Operating Systems: From 0 to 1: How can the displayed disassembly be changed from AT&T to Intel syntax?

**Before:**

In AT&T assembly, the disassembly is written in assembly language, while in Intel assembly, the assembly language is written in Intel assembly mnemonics.

**After:**

In AT&T assembly, the disassembly is written in assembly language, while in Intel assembly, the assembly language is written in Intel assembly mnemonics.

### operating-system-function-breakpoint-q5

In Operating Systems: From 0 to 1: How does a symbolic breakpoint remain useful after source lines move?

**Before:**

A symbolic breakpoint remains useful when source code is changed, and the same change can be tested with the same breakpoint.

**After:**

A symbolic breakpoint remains useful when source lines are moved, allowing the debugger to step over the original source code.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says good leadership involves a combination of skills and qualities, including the ability to inspire and motivate people.

**After:**

Britt Barak says good leadership involves a combination of skills and qualities, including the ability to inspire and motivate people.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri suggested starting with a small, practical project and then gradually expanding to more complex topics.

**After:**

Hadi Hariri recommends starting with a topic he is familiar with and feels comfortable with.

### second-age-p030-f00-forward

In The Second Age of Computer Science: When was the original ALGOL 68 report published?

**Before:**

1968.

**After:**

1969.

### second-age-p030-f01-forward

In The Second Age of Computer Science: Where was the original ALGOL 68 report published?

**Before:**

In the Journal of the ACM.

**After:**

In the Journal of the ACM.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The algorithm runs at the same cost for each arithmetic operation, not necessarily at the same cost for each arithmetic operation.

**After:**

The cost of arithmetic operations is assumed to be independent of the arithmetic operation itself.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation says the sum of independent random variables is also independent and has the same expectation.

**After:**

The expectation of the sum is the sum of the expectations.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

In their book, they say algorithms are ubiquitous in modern life, from smartphones to smart homes.

**After:**

In the modern world, algorithms are ubiquitous and influence many aspects of our daily lives.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

A baker does not reinvent bread making each day; he or she knows the recipe and knows the ingredients.

**After:**

A baker does not reinvent bread each day; he or she knows the basic ingredients and processes.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

A tractable problem is one that can be solved by a finite number of steps, rather than requiring an infinite amount of time or memory.

**After:**

A tractable problem is one that can be solved by a finite number of steps, rather than requiring an infinite amount of time or memory.

### computability-computability-boundary-q0

In What Can Be Computed?: What boundary does computability theory study?

**Before:**

Computability theory studies the limits of what can be computed by a given formal system.

**After:**

Computability theory studies the limits of what can be computed, including the computational complexity of problems.

### algorithmic-math-algorithm-prescription-q0

In Algorithmic Mathematics: What must an algorithm specify?

**Before:**

An algorithm specifies a finite finite-state finite-state transition table.

**After:**

An algorithm specifies a finite finite set of finite instructions.

### algorithmic-math-injective-q0

In Algorithmic Mathematics: What does injective mean?

**Before:**

An injective function maps each input to a unique output, never mapping the same input to the same output.

**After:**

An injective function maps distinct inputs to distinct outputs, never returning the same output for the same input.

### math-thinking-logical-thinking-q0

In Essentials of Mathematical Thinking: What is the chief feature of mathematical thinking according to the author?

**Before:**

The author says mathematical thinking is systematic and systematic.

**After:**

The author says it is a systematic and logical approach.

### math-thinking-cut-and-choose-q0

In Essentials of Mathematical Thinking: What classical procedure does the author suggest for two people dividing cake?

**Before:**

Two people divide a cake equally between them.

**After:**

The author suggests dividing the cake equally between them.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

A junior programmer can improve code quality and communication by learning to write readable, maintainable, and testable code.

**After:**

Joining a team and contributing to shared code can help improve quality and communication without overwork.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

Bill Gates says a good leader must possess strong communication skills, vision, and the ability to make tough decisions.

**After:**

Bill Gates says a good leader must inspire and motivate people, make decisions, and manage resources effectively.

### abstraction-regression

In The Age of Algorithms, why do the mechanic and the traffic officer describe the same car differently?

**Before:**

The traffic officer describes it as a red car with a red light, while the mechanic describes it as a red car with a red light and a red interior.

**After:**

The traffic officer describes it as a red sports car, while the mechanic says it is a black sports car.

### dynamic-programming-regression

In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?

**Before:**

The table stores the results of subproblems and can avoid redundant computation.

**After:**

Use it to store intermediate results and avoid redundant calculations.

