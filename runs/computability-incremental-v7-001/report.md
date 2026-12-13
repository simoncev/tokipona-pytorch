# Computability incremental SFT v7 experiment

Trained 380 candidate examples for 1140 CPU updates continuing the saved age-algorithms-v6 adapter.

240 forms from 40 concepts: 180 train forms for 36 concepts, 36 withheld wordings, 24 forms for four entirely withheld concepts on two pages. Replay: 50 examples per earlier book, 200 total. Continues v6 adapter weights with a fresh optimizer for three epochs. No independent human semantic review.

## Validation loss

| Scope | Before | After |
|---|---:|---:|
| new_seen_questions | 2.477916 | 2.076818 |
| new_paraphrases | 2.697355 | 2.276056 |
| new_held_out | 3.480476 | 3.368385 |
| v3_retention | 2.437764 | 2.474828 |
| v4_seen_retention | 1.435556 | 1.397341 |
| v5_seen_retention | 1.994893 | 1.946696 |
| v6_seen_retention | 2.469721 | 2.421331 |

New seen-question loss measures exact training targets. New paraphrases withhold one wording per taught concept; held-out concepts share no fact IDs but can have related ideas elsewhere. Prior-book memory scopes can overlap replay and do not measure unseen interviews. Neither loss establishes reliable factual recall. Final test remains sealed.

## Recorded generation diagnostics

Post-completion assistant review: reduced loss does not establish successful concept learning. The exact trained tractability and decision-program prompts still fail their core requirements (efficiency and yes/no output respectively). The held-out configuration answer confuses a runtime snapshot with machine components, and the nondeterministic-machine answer incorrectly calls it deterministic. The universal-program paraphrase improves by explicitly mentioning execution of other programs. The mechanic/traffic-officer regression remains wrong; the dynamic-programming response omits reuse and dependency order. First-book retention loss worsened. These qualitative development observations are not an accuracy benchmark and do not establish v7 as an upgrade in generated-answer quality.

### computability-tractable-q0

In What Can Be Computed?: What does tractable mean?

**Before:**

It means that a problem can be solved by a finite number of steps.

**After:**

A tractable problem is one that can be solved by a computer program, not necessarily by human computation.

### computability-computability-boundary-q0

In What Can Be Computed?: What boundary does computability theory study?

**Before:**

The limits of computation.

**After:**

Computability theory studies the limits of what can be computed by a given formal system.

### computability-decision-program-q0

In What Can Be Computed?: What outputs are allowed for a decision program?

**Before:**

A decision program can output a decision or a set of decisions.

**After:**

A decision program accepts a set of inputs and returns a set of outputs.

### computability-configuration-q0

In What Can Be Computed?: What information makes up a Turing-machine configuration?

**Before:**

The tape, the current state of the tape, the current symbol on the tape, and the current symbol on the head.

**After:**

A Turing-machine configuration consists of a tape, a read/write head, and a set of states.

### computability-transition-inputs-q0

In What Can Be Computed?: What information determines a Turing-machine transition?

**Before:**

The current state of the tape and the current state of the machine.

**After:**

The machine's current state and the current input symbol.

### computability-nondeterministic-clones-q0

In What Can Be Computed?: How does the chapter model a nondeterministic Turing machine?

**Before:**

It can compute a program.

**After:**

It is a deterministic model of computation, where the machine halts if it reaches a halting state.

### computability-clone-initial-state-q0

In What Can Be Computed?: What information does a new nondeterministic clone initially copy?

**Before:**

The information it can use to make decisions about the clone.

**After:**

The new nondeterministic clone copies the current state of the system.

### computability-tractable-q5

In What Can Be Computed?: What is meant by saying that a computational problem is practically manageable?

**Before:**

It is possible to solve it by breaking it down into smaller, more manageable parts.

**After:**

A computational problem is manageable if its size or complexity can be bounded by a finite amount of time or memory.

### computability-imperfect-bug-finding-q5

In What Can Be Computed?: What is the distinction between finding bugs effectively and detecting every bug universally?

**Before:**

The former is about identifying and fixing problems, while the latter is about detecting every bug universally.

**After:**

A bug is a flaw in a program that causes it to fail or behave unexpectedly. A bug-free program is one that does not contain any bugs.

### computability-universal-program-q5

In What Can Be Computed?: What distinguishes a general program executor from a single-purpose application?

**Before:**

A general program executor can perform a wide range of tasks, while a single-purpose application is designed to perform a specific task.

**After:**

A program executor is a general-purpose program that can be used to execute other programs, not just a single application.

### kwv2-prior-dev-00

In Living by the Code: Which personal traits does Britt Barak associate with good leadership?

**Before:**

Britt Barak says leaders must be able to inspire and motivate people.

**After:**

Britt Barak says a good leader must possess a positive character and be able to inspire others.

### kwv2-prior-dev-01

In Living by the Code: Where could a new speaker begin, following Hadi Hariri’s advice?

**Before:**

Hadi Hariri recommends starting with a topic that interests him.

**After:**

Hadi Hariri recommends starting with a small project or a small team to build confidence and experience.

### second-age-p030-f00-forward

In The Second Age of Computer Science: When was the original ALGOL 68 report published?

**Before:**

1968.

**After:**

1968.

### second-age-p030-f01-forward

In The Second Age of Computer Science: Where was the original ALGOL 68 report published?

**Before:**

In the journal Computer Science.

**After:**

In the same volume.

### algorithms-p033-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does uniform-cost analysis assume about arithmetic operations?

**Before:**

The cost of arithmetic operations is assumed to be constant.

**After:**

The algorithm runs in time proportional to the number of arithmetic operations, not the number of operations.

### algorithms-p048-f00-forward

In Design and Analysis of Algorithms: A Contemporary Perspective: What does linearity of expectation say about a sum of random variables?

**Before:**

The linearity of expectation holds for the sum of independent random variables.

**After:**

The linearity of expectation states that the expectation of a sum of independent random variables is the sum of their expectations.

### age-algorithms-p009-f00-forward

In The Age of Algorithms: Where do the authors see algorithms affecting everyday life?

**Before:**

They see them in the way we communicate, work, and interact with the world.

**After:**

In their view, algorithms are ubiquitous and influence many aspects of modern life.

### age-algorithms-p013-f00-forward

In The Age of Algorithms: Why does a practiced baker not reinvent bread making each day?

**Before:**

The baker must know the recipe and the process.

**After:**

A baker does not reinvent bread making each day; he does it once and then repeats it.

### general-junior

How can a junior programmer improve code quality and communication without burning out?

**Before:**

Take breaks, learn from others, and focus on one task at a time.

**After:**

Jobs and projects can be stressful, and a junior programmer may feel pressure to deliver.

### name-substitution

According to Bill Gates, what qualities make a good leader?

**Before:**

A good leader must be able to inspire and motivate people.

**After:**

Bill Gates says a good leader must possess strong communication skills, be able to make tough decisions, and be willing to take risks.

### abstraction-regression

In The Age of Algorithms, why do the mechanic and the traffic officer describe the same car differently?

**Before:**

The mechanic describes its mechanical condition, while the traffic officer describes its traffic-related behavior.

**After:**

The mechanic describes the car as a car, while the traffic officer describes it as a car with a specific number of wheels.

### dynamic-programming-regression

In Design and Analysis of Algorithms: A Contemporary Perspective, how does dynamic programming avoid repeated work, and when should a table entry be computed?

**Before:**

When the table entry is not needed again.

**After:**

A table entry is computed only when its value is needed for the first time.

