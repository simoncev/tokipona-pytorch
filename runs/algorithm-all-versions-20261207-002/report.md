# All-version comparison: What is algorithm?

Exact user prompt: **What is algorithm?** No book title, retrieved excerpt or conversation history was supplied. All 11 local experiment models were tested: the original base export, book-v1, knowledge-v2, keyword-v3 and incremental v4 through v10. All requests succeeded and registered model digests remained unchanged. No training, export or model modification was performed.

## Method

The primary comparison uses identical LF ChatML text through Ollama's raw generation endpoint, explicitly including the same system instruction for every model. Temperature 0, seed 42, context 4096, output limit 256 tokens, CPU requested with num_gpu 0 and four threads, and identical ChatML stop strings. All models are Q8_0. Each request has a fresh context and unloads the model after completion. The explicit system is the v2–v10 training instruction: "Answer questions about programming, computer science and its history accurately. Attribute historical claims to the named source. Do not invent facts, dates, quotations or unsupported attributions."

An initial comparison using each model's existing chat template is preserved in `../algorithm-all-versions-20261207-001/`. Inspection found CRLF chat formatting for base and book-v1, versus LF for v2–v10. The controlled repeat here bypasses those native templates without changing them. The native-format base answer claimed the term algorithm originated in Knuth's book; the native-format book-v1 answer invented an Arabic derivation. Neither claim appeared in the 256-token normalized responses. This is evidence that formatting affected these outputs, not proof that the normalized models cannot hallucinate.

Completion and checksums: `completed.json`. Exact serialized prompts, options, registered-model configurations and digests: `protocol.json`. Complete original API responses: `results.json`. Both base and book-v1 reached the 256-token output limit in the controlled repeat; the remaining nine models ended normally. A token-limit ending is reported as truncation, not a runtime failure.

## Assistant qualitative assessment

For this elementary question, a useful definition identifies an algorithm as a well-defined procedure or sequence of steps for solving a problem or performing a task. It need not already be a computer program. Reviews below are assistant judgments about these individual outputs, not benchmark scores. None of the short definitions explicitly discusses termination; this probe does not test formal definitions, algorithm construction or correctness proofs.

| Version | Response summary or short answer | Assessment |
|---|---|---|
| Base | A set of instructions; step-by-step procedure with input and output, followed by examples and discussion. | Correct basic idea, verbose; cut off at 256 tokens. |
| Book-v1 | Instructions and input/output procedure, followed by a programming-language definition and efficiency claims. | Core idea correct, but overstates programming-language and efficiency requirements; reached 256-token limit. |
| Knowledge-v2 | A procedure for solving a problem or performing a task; instructions executed in a specific order. | Acceptable basic definition; grammatical error "A algorithm". |
| Keyword-v3 | A set of instructions that a computer can follow to solve a problem or perform a task. | Useful computer-focused definition; narrower than the general concept. |
| Second Age-v4 | A set of well-defined instructions for solving a problem or performing a task. | Clear basic definition. |
| Algorithms-v5 | A systematic procedure for solving a problem. | Correct but minimal detail. |
| Age of Algorithms-v6 | A set of well-defined instructions for solving a problem or performing a task. | Clear basic definition; identical to v4 on this prompt. |
| Computability-v7 | A computer program that solves a specific problem by following a set of instructions. | Too narrow: conflates an algorithm with its implementation as a program. |
| Algorithmic Mathematics-v8 | An algorithm is a well-defined procedure for solving a problem or performing a task. | Clear basic definition. |
| Mathematical Thinking-v9 | A computer program's algorithm is a step-by-step procedure for solving a problem or achieving a goal. | Useful basic answer, framed specifically around a program. |
| Operating Systems-v10 | An algorithm is a well-defined procedure for solving a problem or transforming data. | Clear basic definition. |

## Findings and limits

Omitting the book title worked for this general question: all versions addressed algorithms. The base already possessed the basic definition. Later stages mainly produced more concise responses in this probe; the results do not show that incremental training created knowledge absent from the base. V4, v6, v8 and v10 gave clear short definitions; v7's program-only definition was weaker. Quality did not improve monotonically across versions.

One prompt with one deterministic response per model cannot establish general factual accuracy, forgetting rates, a best overall version, or a causal benefit of keyword questions. No title-prefixed counterpart was tested here, so these runs do not measure the effect of including a book title. These are evaluations of deployed quantized models. The common system overrides native system prompts; results are not necessarily identical to every Ollama Desktop chat configuration. V2 and v3 were separately trained from the base in this experiment; v4–v10 continue v3, rather than forming a chain through knowledge-v2.

## Complete controlled responses

### tokipona-base-v1

Generated tokens: 256. Stop reason: length.

An algorithm is a set of instructions that is used to solve a specific problem or perform a particular task. It is a step-by-step procedure that takes some input, processes it, and produces a corresponding output. Algorithms are used in computer science to automate tasks, process data, and solve complex problems. They are often used in computer programs, software, and other digital systems.

Algorithms can be simple or complex, and they can be implemented using various programming languages, such as Python, Java, or C++. They are used in a wide range of applications, including data analysis, machine learning, artificial intelligence, and web development.

Some common characteristics of algorithms include:

- A clear and well-defined problem or task
- A set of steps or instructions that are used to solve the problem
- A specific output or result
- A clear and concise description of the algorithm

Examples of algorithms include sorting algorithms, such as bubble sort, merge sort, and quicksort, which are used to sort lists of data. Other examples include algorithms for searching for a specific value in a database, such as linear search and binary search.

Overall, algorithms are a fundamental concept in computer science and are used to solve a wide

### tokipona-book-v1

Generated tokens: 256. Stop reason: length.

An algorithm is a set of instructions that is used to solve a problem or perform a specific task. It is a step-by-step procedure that takes some input, processes it, and produces a corresponding output. Algorithms are used in computer science to automate tasks, process data, and solve complex problems.

In computer science, an algorithm is typically defined as a set of instructions that are written in a programming language, such as Python, Java, or C++. These instructions are used to perform calculations, manipulate data, and solve problems.

Algorithms can be simple or complex, and they can be implemented using various programming languages and tools. They are used in a wide range of applications, including web development, data analysis, artificial intelligence, and machine learning.

Some common characteristics of algorithms include:

* Input and output: Algorithms require input data and produce output.
* Defined steps: Algorithms are written in a step-by-step manner, with each step following the next.
* Purpose: Algorithms are designed to solve a specific problem or perform a particular task.
* Efficiency: Algorithms are designed to be efficient, meaning they use the least amount of resources, such as time and memory, to solve the problem.



### tokipona-knowledge-v2

Generated tokens: 34. Stop reason: stop.

A algorithm is a procedure for solving a problem or performing a task. It is a set of instructions that is executed in a specific order to achieve a particular goal.

### tokipona-keyword-v3

Generated tokens: 19. Stop reason: stop.

A set of instructions that a computer can follow to solve a problem or perform a task.

### tokipona-second-age-v4

Generated tokens: 17. Stop reason: stop.

A set of well-defined instructions for solving a problem or performing a task.

### tokipona-algorithms-v5

Generated tokens: 9. Stop reason: stop.

A systematic procedure for solving a problem.

### tokipona-age-algorithms-v6

Generated tokens: 17. Stop reason: stop.

A set of well-defined instructions for solving a problem or performing a task.

### tokipona-computability-v7

Generated tokens: 16. Stop reason: stop.

A computer program that solves a specific problem by following a set of instructions.

### tokipona-algorithmic-math-v8

Generated tokens: 18. Stop reason: stop.

An algorithm is a well-defined procedure for solving a problem or performing a task.

### tokipona-math-thinking-v9

Generated tokens: 23. Stop reason: stop.

A computer program's algorithm is a step-by-step procedure for solving a problem or achieving a goal.

### tokipona-operating-system-v10

Generated tokens: 17. Stop reason: stop.

An algorithm is a well-defined procedure for solving a problem or transforming data.

