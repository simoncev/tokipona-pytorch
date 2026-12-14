# Clean C++20

## Train New

**PDF p. 56 · In Clean C++20, why avoid using every advanced language feature?**

Using language features or patterns just because they are available adds avoidable complexity.

**PDF p. 56 · When can a design pattern add unnecessary complexity?**

Using language features or patterns just because they are available adds avoidable complexity.

**PDF p. 57 · In Clean C++20, why does DRY discourage duplication?**

DRY means do not repeat yourself. Duplicated knowledge creates multiple places to update when a rule changes.

**PDF p. 57 · What maintenance problem does copying a business rule create?**

DRY means do not repeat yourself. Duplicated knowledge creates multiple places to update when a rule changes.

**PDF p. 66 · In Clean C++20, what is strong cohesion?**

A strongly cohesive module performs one well-defined job. Its parts work together toward that purpose.

**PDF p. 66 · When is a module highly cohesive?**

A strongly cohesive module performs one well-defined job. Its parts work together toward that purpose.

**PDF p. 69 · In Clean C++20, what is shotgun surgery in software design?**

Shotgun surgery occurs when changing one aspect of a system requires many small edits across several modules.

**PDF p. 69 · When does a code change demonstrate shotgun surgery?**

Shotgun surgery occurs when changing one aspect of a system requires many small edits across several modules.

**PDF p. 73 · In Clean C++20, why aim for loose coupling?**

Loose coupling gives modules more autonomy by reducing their dependence on one another.

**PDF p. 73 · What does loose coupling give individual software modules?**

Loose coupling gives modules more autonomy by reducing their dependence on one another.

**PDF p. 74 · In Clean C++20, when does Roth recommend optimizing code?**

Roth prioritizes clear, maintainable code until a specific performance requirement calls for optimization.

**PDF p. 74 · Why postpone optimizations without a performance target?**

Roth prioritizes clear, maintainable code until a specific performance requirement calls for optimization.

**PDF p. 75 · In Clean C++20, how does the Boy Scout Rule apply to a code smell?**

Fix a simple problem immediately. Record larger improvements in the issue tracker so they can be addressed later.

**PDF p. 75 · When should a developer create a ticket instead of making a cleanup immediately?**

Fix a simple problem immediately. Record larger improvements in the issue tracker so they can be addressed later.

**PDF p. 146 · In Clean C++20, how does RAII manage a resource?**

RAII ties resource ownership to object lifetime. Construction acquires the resource and destruction releases it.

**PDF p. 146 · What is the role of a destructor in RAII?**

RAII ties resource ownership to object lifetime. Construction acquires the resource and destruction releases it.

**PDF p. 147 · In Clean C++20, what happens when ScopedResource leaves scope?**

When the wrapper leaves scope its destructor deletes the managed instance automatically.

**PDF p. 147 · Which function cleans up the resource in the scoped wrapper example?**

When the wrapper leaves scope its destructor deletes the managed instance automatically.

**PDF p. 148 · In Clean C++20, how does std::make_unique manage a new object?**

std::make_unique constructs an object and returns a unique pointer that owns it. The object is released when its owner is destroyed.

**PDF p. 148 · Which standard factory creates a uniquely owned object?**

std::make_unique constructs an object and returns a unique pointer that owns it. The object is released when its owner is destroyed.

**PDF p. 149 · In Clean C++20, how does std::shared_ptr support shared ownership?**

Several shared pointers can own the same resource. The resource is released when the last shared owner gives it up.

**PDF p. 149 · When should a resource shared by several shared pointers be released?**

Several shared pointers can own the same resource. The resource is released when the last shared owner gives it up.

**PDF p. 154 · In Clean C++20, why use std::weak_ptr in a cycle of shared pointers?**

A weak pointer observes an object without keeping it alive. Replacing a strong link in an ownership cycle with a weak one can break the cycle.

**PDF p. 154 · How can two objects avoid retaining each other indefinitely?**

A weak pointer observes an object without keeping it alive. Replacing a strong link in an ownership cycle with a weak one can break the cycle.

**PDF p. 305 · In Clean C++20, what distinguishes a pure function from a stateful one?**

A pure function has no side effects and does not depend on mutable external state.

**PDF p. 305 · Which kind of function avoids side effects?**

A pure function has no side effects and does not depend on mutable external state.

**PDF p. 306 · In Clean C++20, why are pure functions easy to test?**

A test can focus on inputs and outputs without preparing mutable global state or inspecting side effects.

**PDF p. 306 · What setup can tests of pure functions avoid?**

A test can focus on inputs and outputs without preparing mutable global state or inspecting side effects.

**PDF p. 332 · In Clean C++20, what is a higher-order function?**

A higher-order function accepts a function as an argument, returns a function, or does both.

**PDF p. 332 · When does a function qualify as higher-order?**

A higher-order function accepts a function as an argument, returns a function, or does both.

**PDF p. 340 · In Clean C++20, how can C++20 range adaptors be chained?**

The pipe operator passes a range through successive adaptors, forming a pipeline of transformations.

**PDF p. 340 · Which operator connects range adaptors in C++20?**

The pipe operator passes a range through successive adaptors, forming a pipeline of transformations.

**PDF p. 349 · In Clean C++20, what should a developer consider first in a TDD cycle?**

Start by choosing the requirement the next development cycle should satisfy.

**PDF p. 349 · Which decision comes before writing the next test in TDD?**

Start by choosing the requirement the next development cycle should satisfy.

**PDF p. 350 · In Clean C++20, how does test-first development influence API design?**

Writing a small test first requires deciding how a caller will use the public interface before the implementation is written.

**PDF p. 350 · When does the public interface start taking shape in TDD?**

Writing a small test first requires deciding how a caller will use the public interface before the implementation is written.

**PDF p. 351 · In Clean C++20, why run tests frequently while refactoring?**

Regularly running the tests gives quick feedback if a refactoring breaks existing behavior.

**PDF p. 351 · How do automated tests help when removing duplicate code?**

Regularly running the tests gives quick feedback if a refactoring breaks existing behavior.

## Validation Paraphrases

**PDF p. 56 · How can developers complicate a simple solution without improving it?**

Using language features or patterns just because they are available adds avoidable complexity.

**PDF p. 57 · How does the DRY principle reduce inconsistent changes?**

DRY means do not repeat yourself. Duplicated knowledge creates multiple places to update when a rule changes.

**PDF p. 66 · How can you recognize a cohesive software module?**

A strongly cohesive module performs one well-defined job. Its parts work together toward that purpose.

**PDF p. 69 · Which design smell forces one change to spread across many modules?**

Shotgun surgery occurs when changing one aspect of a system requires many small edits across several modules.

**PDF p. 73 · How does reducing dependencies affect module autonomy?**

Loose coupling gives modules more autonomy by reducing their dependence on one another.

**PDF p. 74 · What should take priority when there is no explicit speed requirement?**

Roth prioritizes clear, maintainable code until a specific performance requirement calls for optimization.

**PDF p. 75 · What should you do when you encounter a poorly named variable during maintenance?**

Fix a simple problem immediately. Record larger improvements in the issue tracker so they can be addressed later.

**PDF p. 146 · When does a resource managed by an RAII object get released?**

RAII ties resource ownership to object lifetime. Construction acquires the resource and destruction releases it.

**PDF p. 147 · Why does the ScopedResource caller avoid manual deletion?**

When the wrapper leaves scope its destructor deletes the managed instance automatically.

**PDF p. 148 · What happens to a resource when its owning unique pointer goes out of scope?**

std::make_unique constructs an object and returns a unique pointer that owns it. The object is released when its owner is destroyed.

**PDF p. 149 · What allows multiple smart pointers to share responsibility for one resource?**

Several shared pointers can own the same resource. The resource is released when the last shared owner gives it up.

**PDF p. 154 · Which non-owning smart pointer helps prevent circular ownership?**

A weak pointer observes an object without keeping it alive. Replacing a strong link in an ownership cycle with a weak one can break the cycle.

**PDF p. 305 · How does pure functional programming treat mutable state?**

A pure function has no side effects and does not depend on mutable external state.

**PDF p. 306 · How does the absence of side effects simplify unit tests?**

A test can focus on inputs and outputs without preparing mutable global state or inspecting side effects.

**PDF p. 332 · Which relationship between functions makes one a higher-order function?**

A higher-order function accepts a function as an argument, returns a function, or does both.

**PDF p. 340 · What role does the pipe operator play in a ranges pipeline?**

The pipe operator passes a range through successive adaptors, forming a pipeline of transformations.

**PDF p. 349 · How does a developer choose the focus of the next test-driven iteration?**

Start by choosing the requirement the next development cycle should satisfy.

**PDF p. 350 · Why can writing the first test help design an interface?**

Writing a small test first requires deciding how a caller will use the public interface before the implementation is written.

**PDF p. 351 · What warns the developer that a refactoring changed behavior?**

Regularly running the tests gives quick feedback if a refactoring breaks existing behavior.

## Validation Held Cards

**PDF p. 33 · In Clean C++20, what does a unit test check?**

A unit test runs a small part of production code in a specific situation and checks whether it behaves as expected.

**PDF p. 33 · How does a unit test verify production code?**

A unit test runs a small part of production code in a specific situation and checks whether it behaves as expected.

**PDF p. 33 · Which part of an application should a unit test exercise?**

A unit test runs a small part of production code in a specific situation and checks whether it behaves as expected.

**PDF p. 36 · In Clean C++20, how should developers respond to a defect found by QA?**

Fix the bug and add an automated test that detects it if it returns.

**PDF p. 36 · What should accompany a fix for a bug reported by testers?**

Fix the bug and add an automated test that detects it if it returns.

**PDF p. 36 · Why add a unit test after QA finds a defect?**

Fix the bug and add an automated test that detects it if it returns.

**PDF p. 184 · In Clean C++20, why did the navigation teams misinterpret the data in the Mars mission example?**

One team used SI units while the other used imperial units. The mismatch made the transferred values mean different things to each side.

**PDF p. 184 · Which measurement systems conflicted in the navigation software example?**

One team used SI units while the other used imperial units. The mismatch made the transferred values mean different things to each side.

**PDF p. 184 · What caused the unit mismatch between NASA and Lockheed Martin?**

One team used SI units while the other used imperial units. The mismatch made the transferred values mean different things to each side.

**PDF p. 294 · In Clean C++20, what does the One Definition Rule forbid within a translation unit?**

Within one translation unit, an entity such as a class or function cannot be defined twice.

**PDF p. 294 · When do two definitions of the same class violate the ODR?**

Within one translation unit, an entity such as a class or function cannot be defined twice.

**PDF p. 294 · How many definitions of a particular function may appear in one translation unit?**

Within one translation unit, an entity such as a class or function cannot be defined twice.

**PDF p. 385 · In Clean C++20, how are design patterns discovered?**

Design patterns are discovered by examining effective solutions that recur in existing software systems.

**PDF p. 385 · Where do documented design patterns come from?**

Design patterns are discovered by examining effective solutions that recur in existing software systems.

**PDF p. 385 · Why does Roth describe patterns as discoveries?**

Design patterns are discovered by examining effective solutions that recur in existing software systems.

**PDF p. 445 · In Clean C++20, what is the purpose of a header guard?**

An include guard prevents the contents of the same header from being included twice in one translation unit.

**PDF p. 445 · How can a C++ header prevent double inclusion?**

An include guard prevents the contents of the same header from being included twice in one translation unit.

**PDF p. 445 · Which idiom protects a header from repeated inclusion?**

An include guard prevents the contents of the same header from being included twice in one translation unit.