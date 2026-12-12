"""Assistant-reviewed prose facts; every card links to an inspected PDF page.

Each chapter has three taught cards and one withheld page/card. Questions are
natural wordings, not independent facts. Independent human review has not occurred.
"""
TITLE='Learn to Code by Solving Problems: A Python Programming Primer'
AUTHOR='Daniel Zingaro'
# key, PDF page, literal evidence anchor, concise target, six question forms
CARDS=[
('strings',36,'store and manipulate text',
 'A Python string stores and manipulates text; its characters can be enclosed in matching single or double quotes.',[
 'What is a Python string used for?', 'How does Python represent text values?',
 'Which Python type stores text?', 'Why would you use a string for a line of text?',
 'What kind of value can be written between matching single or double quotes?', 'How can text be represented as a Python value?']),
('variables',41,'A variable is a name that refers to a value',
 'A variable is a name referring to a value. An assignment statement uses = to make the name refer to the value of an expression.',[
 'What is a variable in Python?', 'How does assignment connect a name to a value?',
 'Which statement makes a variable refer to an expression\'s value?', 'Why are variables useful for keeping intermediate results?',
 'What does the equal sign do in a Python assignment?', 'How can a program name a value for later use?']),
('input',45,'input function then returns the string you typed',
 'input() waits for a line of standard input and returns the entered text as a string, which can be assigned to a variable.',[
 'What does Python input() return?', 'How can a Python program read a line from standard input?',
 'Which function reads text typed by the user?', 'When does input() return the entered string?',
 'Why assign the result of input() to a variable?', 'How does input() obtain a text value for a program?']),
('power',50,'exponentiation operator is **',
 'Python uses ** for exponentiation; for example, r ** 2 squares r.',[
 'Which operator performs exponentiation in Python?', 'How can Python square a value r?',
 'What does r ** 2 calculate?', 'Why use ** instead of repeated multiplication for powers?',
 'When expressing a power in Python, which operator is used?', 'What is Python\'s exponentiation operator?']),
('conditions',57,'a condition is an expression',
 'A condition is an expression that is true or false; an if statement uses conditions to choose which code executes.',[
 'What is a condition in a Python if statement?', 'How does an if statement choose what to do?',
 'Which kind of expression controls conditional execution?', 'Why does conditional execution depend on conditions?',
 'When can a program choose different actions with an if statement?', 'How do conditions influence the code that executes?']),
('bool',58,'only two Boolean values',
 'The bool type has two values, True and False, used to represent the result of a condition.',[
 'Which values belong to Python\'s bool type?', 'What are the two Boolean values in Python?',
 'How can Python represent the result of a condition?', 'Why is bool suitable for true-or-false conditions?',
 'What type contains True and False?', 'Which Python type represents a truth value?']),
('string-in',60,'first string occurs at least once',
 'For strings, in returns True when the first string occurs within the second string, and False otherwise.',[
 'What does the in operator test for two strings?', 'How can Python test whether a substring occurs in a string?',
 'Which operator checks string containment?', 'When does the string in operator return True?',
 'What does a False result from a substring containment test mean?', 'How does in compare a string with a containing string?']),
('and',69,'if both of its operands are True',
 'For Boolean operands, and is True only when both operands are True; otherwise it is False.',[
 'When is a Boolean and expression True?', 'What condition must both Boolean operands satisfy for and to be True?',
 'How does and combine two Boolean values?', 'Which Boolean operator requires both operands to be True?',
 'What is the result of True and False?', 'When does and return False for Boolean operands?']),
('for',79,'process each element of a sequence',
 'A for loop processes the elements of a sequence, with its loop variable referring to each successive element.',[
 'What does a for loop do with a sequence?', 'How does the loop variable change during a for loop?',
 'Which loop processes successive elements of a sequence?', 'Why use a for loop instead of copying processing code for every element?',
 'What does a for loop variable refer to?', 'How can the same processing be applied to each sequence element?']),
('nesting',81,'if statements and loops',
 'A loop body can contain other statements, including if statements and additional loops; this is nesting.',[
 'What does nesting inside a loop mean?', 'How can a loop contain a conditional or another loop?',
 'Which kinds of statements can occur in a for loop body?', 'Why can conditional processing be placed inside a loop?',
 'What is an example of nesting statements?', 'How does Python organize statements nested within a loop?']),
('indexing',87,'first character is at index 0',
 'String indexing selects a character by its position using square brackets. The first character has index 0.',[
 'What is the index of the first character in a Python string?', 'How do square brackets select a character from a string?',
 'Which position does string index 0 select?', 'Why is the first character accessed with index 0 rather than 1?',
 'What does a character\'s string index indicate?', 'How does Python access one character by position?']),
('range',89,'up to but not including the second argument',
 'range(stop) produces integers from 0 up to but excluding stop; range(start, stop) begins at start and still excludes stop.',[
 'What values does range(5) produce?', 'How does range(start, stop) treat its ending bound?',
 'Which bound is excluded from a range?', 'Why is 5 absent from range(5)?',
 'Where does range(stop) begin?', 'What is the difference between the starting and stopping bounds of range?']),
('while',103,'controlled by a Boolean expression',
 'A while loop checks its condition before each iteration and repeats while it is True. If initially False, the body does not run.',[
 'How does a while loop decide whether to execute its body?', 'When does a while loop stop repeating?',
 'What happens if a while condition is False before the first iteration?', 'Which kind of expression controls a while loop?',
 'Why can a while loop run an initially unknown number of iterations?', 'What controls repetition in a Python while loop?']),
('modulo',112,'remainder of an integer division',
 'For positive integer divisors, % gives the division remainder, allowing a counter to cycle through values from 0 to one less than the divisor.',[
 'What does Python\'s % operator calculate for positive integers?', 'How can modulo cycle through a fixed number of choices?',
 'Which operator returns an integer-division remainder?', 'Why can count % 3 select among three numbered choices?',
 'What values can n % 3 have for a nonnegative integer n?', 'How does a remainder help a counter wrap back to zero?']),
('slicing',118,'index one to the right',
 's[start:end] selects characters from start through the position before end. The ending index is excluded and slicing alone does not modify s.',[
 'How does a string slice treat its start and end indices?', 'What characters does s[4:8] select?',
 'Which bound is excluded in Python string slicing?', 'Why does s[4:8] not include the character at index 8?',
 'What happens to the original string after evaluating a slice without assignment?', 'How does slicing select part of a string?']),
('break',126,'immediately terminates a loop',
 'break immediately terminates the loop in which it executes.',[
 'What does break do inside a Python loop?', 'How can a loop be terminated immediately from its body?',
 'Which keyword exits the current loop immediately?', 'When break executes, what happens to the loop?',
 'What is the immediate effect of reaching break?', 'How does break affect further iterations of its enclosing loop?']),
('lists',133,'stores a sequence of values',
 'A Python list stores a sequence of values and is written with square brackets. Unlike strings, lists can contain values other than characters.',[
 'What does a Python list store?', 'How do lists differ from strings in the kinds of values they store?',
 'Which brackets delimit a Python list?', 'Why use a list to keep several integer positions for later processing?',
 'What makes a list useful for storing a sequence of values?', 'How can a program group several values in one sequence?']),
('help',139,'call help',
 'dir lists available methods, and help on a particular method explains how to call it and what its arguments mean.',[
 'How can you discover and learn about Python methods?', 'Which functions list methods and explain a selected method?',
 'What is the difference between dir and help for exploring methods?', 'Why inspect help even for a method you have used before?',
 'Where can you find the calling signature of a Python method?', 'How do dir and help support exploring a Python object?']),
('split',150,'returns a list of strings',
 'str.split() divides a string into a list of strings; an optional separator such as a comma controls where the splits occur.',[
 'What does a string\'s split method return?', 'How can a comma-separated string be split into pieces?',
 'Which string method produces a list of substrings?', 'Why split a line containing several numeric fields before converting them?',
 'What controls the separator used by split?', 'How does split turn a text line into separately accessible pieces?']),
('nested-lists',160,'Each value of such a list is itself a list',
 'A nested list contains other lists. For a row-based table, grid[row][column] first selects a row and then a value within it.',[
 'What is a nested list?', 'How does grid[row][column] access a table value?',
 'Which index chooses the row in a row-based nested list?', 'Why are nested lists useful for representing tables?',
 'What does indexing a row-based grid once return?', 'How can a Python list contain rows of a table?']),
('functions',170,'named block of code',
 'A function is a named block of code for a small task. Defining shared logic once and calling it repeatedly avoids duplicated code.',[
 'What is a function used for when organizing a program?', 'How do functions reduce repeated code?',
 'Which programming feature packages a small task under a name?', 'Why put repeated checking logic into a function?',
 'What advantage does defining shared logic once provide?', 'How can a program reuse one named block for several calls?']),
('def',171,'def keyword',
 'def defines a function with a name, parentheses, a colon, and an indented body. Defining it stores the function; calling it executes its body.',[
 'What is the difference between defining and calling a function?', 'How is a no-argument Python function defined?',
 'Which keyword introduces a Python function definition?', 'When does the body of a defined function execute?',
 'Why does defining the example intro function not print its lines immediately?', 'How does a function call differ from its definition?']),
('locals',174,'outside of its function',
 'Function parameters are local names: they are available inside their function and do not become names outside that function.',[
 'What does it mean for a function parameter to be local?', 'Where is a function parameter name available?',
 'Which scope contains a function\'s parameter names?', 'Why does using the example message parameter outside its function raise NameError?',
 'What happens to name lookup when a parameter is used outside its function?', 'How does a parameter\'s local scope limit where its name can be used?']),
('return',177,'execution of the function terminates',
 'return ends the current function call immediately and sends its specified value back to the caller.',[
 'What does return do in a Python function?', 'How does a function send a result back to its caller?',
 'Which keyword both supplies a result and ends the function call?', 'When execution reaches return, what happens next?',
 'What receives the value specified by return?', 'How does return affect the remaining statements in a function call?']),
('open',203,'first is the filename',
 'open takes a filename and a mode. Mode r opens for reading; mode w opens for writing.',[
 'What information is supplied to open when opening a file?', 'How do file modes r and w differ?',
 'Which open mode is used to read a file?', 'When opening a file for writing, which mode is used?',
 'What does the mode argument determine in open?', 'How does open specify both a file and its intended use?']),
('readline',204,'contents of the next line',
 'A file\'s readline() method returns the next line as a string. It reads from the open file rather than standard input.',[
 'What does a file\'s readline method return?', 'How can a program read the next line from an open file?',
 'Which file method reads one line at a time?', 'Where does readline obtain its input?',
 'What distinguishes readline from input in the source of its text?', 'How does readline retrieve text from a file?']),
('write',207,'number of characters written',
 'A file\'s write method writes the supplied string and returns the number of characters written.',[
 'What does a text file\'s write method return?', 'How can a program write a string to an open output file?',
 'Which method writes text to a file?', 'Why can write return 5 after writing hello?',
 'What does the integer returned by write measure?', 'How can the return value of write confirm the amount of text written?']),
('top-down',217,'framework of TODO comments',
 'The example starts top-down design with a framework of TODO comments for the main tasks, then replaces each TODO as that task is solved.',[
 'How does the Farm Seeding example begin its top-down design?', 'What role do TODO comments play in the top-down framework?',
 'Which placeholders identify unfinished main tasks in the example?', 'Why begin with a framework of main tasks before filling in their code?',
 'When a task is solved, what happens to its TODO placeholder?', 'How are the main tasks progressively implemented in the top-down example?']),
('sets',240,'repeated values are not allowed',
 'A Python set stores distinct values: duplicates are not retained, and code must not rely on a particular iteration order.',[
 'What happens to duplicate values in a Python set?', 'How does a set differ from a list regarding duplicates and order?',
 'Which collection removes repeated values without guaranteeing a particular order?', 'Why is a set unsuitable when a particular order is required?',
 'What ordering assumption should code avoid for a set?', 'How does a set represent a collection of distinct values?']),
('set-methods',242,'The add method',
 'set.add(value) adds a value, while set.remove(value) removes it. Removing a missing value with remove raises KeyError.',[
 'How do add and remove change a Python set?', 'Which set methods add and remove one value?',
 'What happens when set.remove is called for an absent value?', 'When can set.remove raise KeyError?',
 'How can a value be added to a set?', 'Which exception signals a missing value passed to set.remove?']),
('dictionaries',248,'called keys',
 'A dictionary maps unique keys to values and is written as key:value pairs inside curly brackets.',[
 'What relationship does a Python dictionary store?', 'How are dictionary entries written?',
 'Which part of a dictionary entry is used to look up its associated value?', 'Why must dictionary keys be unique?',
 'What distinguishes dictionary contents from set contents inside curly brackets?', 'How does a dictionary associate keys with values?']),
('word-counts',255,'increase its value by 1',
 'Keep a dictionary from words to counts: assign 1 when a word is first seen and increment its count on later occurrences.',[
 'How can a dictionary count word occurrences?', 'What count is assigned to a previously unseen word?',
 'When an already known word is encountered, how is its count updated?', 'Why map each word to a numeric count?',
 'Which dictionary value changes when the same word appears again?', 'How does the word-frequency example distinguish new words from repeated words?']),
('complete-search',267,'trying all candidate solutions',
 'Complete search tries all candidate solutions and chooses the best one, such as the largest for a maximum or smallest for a minimum.',[
 'What is a complete-search algorithm?', 'How does complete search find a minimum or maximum?',
 'Which algorithmic approach considers every candidate solution?', 'Why does complete search examine all candidates?',
 'What happens after complete search evaluates its candidate solutions?', 'How is the best solution chosen in complete search?']),
('candidate-function',270,'particular candidate solution',
 'Write a function that evaluates one candidate solution, then call it for each candidate in the complete search.',[
 'How does the book organize the code for complete search?', 'Why write a function that evaluates one candidate?',
 'Which task does the inner evaluation function solve?', 'When is the candidate-evaluation function called?',
 'What is repeated for each candidate solution?', 'How can one reusable function support searching all candidates?']),
('ski-ranges',276,'exactly 101 ranges',
 'For the Ski Hills constraints, the search checks the 101 height ranges from 0-17 through 100-117 and retains the lowest cost.',[
 'Which height ranges are checked in the Ski Hills complete search?', 'How many candidate ranges does the Ski Hills example test?',
 'What is the first and last candidate range in Ski Hills?', 'Why can the Ski Hills example ignore ranges starting above 100?',
 'What quantity is retained while testing the Ski Hills ranges?', 'How does the Ski Hills solution search for the least expensive range?']),
('module-import',288,'wait for its functions to be called',
 'A reusable module should wait for its functions to be called rather than immediately reading input when it is imported.',[
 'Why are the book\'s input-reading programs not designed to be imported as modules?', 'When should a reusable module perform its main work?',
 'What input behavior should a reusable module avoid at import time?', 'How does the random module illustrate waiting for function calls?',
 'Which design makes a module safer to reuse without unexpected input requests?', 'Why should reusable modules avoid reading input immediately on import?']),
('timing',296,'depends on the computer',
 'Measured running time depends on the computer, so timings from one machine alone do not provide a machine-independent description of an algorithm.',[
 'Why is timing on one computer a limited way to describe algorithm efficiency?', 'What affects the measured running time besides the algorithm?',
 'How can different computers influence a timing measurement?', 'Which limitation arises when judging an algorithm only by seconds measured locally?',
 'Why might a judge machine and a local computer show different running times?', 'What makes raw execution time dependent on the machine?']),
('constant-time',298,'same number of steps',
 'A constant-time algorithm performs a bounded amount of work independent of input size and is described as O(1).',[
 'What does constant-time algorithm mean?', 'How does input size affect the work of a constant-time algorithm?',
 'Which efficiency class keeps the amount of work bounded as input grows?', 'Why can a fixed number of operations be considered constant time?',
 'What does O(1) mean about work as input size increases?', 'How does a constant-time algorithm scale with its input size?']),
('linear-time',300,'linear relationship',
 'A linear-time algorithm does work proportional to input size, denoted O(n); doubling the input roughly doubles the work.',[
 'What characterizes a linear-time algorithm?', 'How does doubling input size affect a linear-time algorithm\'s work?',
 'Which big O class describes work proportional to n?', 'Why is one constant-work iteration per input element linear time?',
 'What relationship between input size and work does O(n) describe?', 'How does the work of a linear-time algorithm grow with input size?']),
('binary-search',309,'only on a sorted list',
 'Binary search requires a sorted list and repeatedly compares with the middle value to discard half of the remaining search region.',[
 'What does binary search require of its input list?', 'How does binary search reduce the remaining search region?',
 'Which search method repeatedly discards half of a sorted search region?', 'Why does binary search require sorted input?',
 'What determines which half remains after the middle-value comparison?', 'How does binary search use the middle element of a sorted list?']),
]
