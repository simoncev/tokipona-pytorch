"""Source-reviewed additions: natural keyword questions, not generated answer templates."""
CARDS = []


def add(book, key, page, anchor, answer, *questions, kind='explanation', issue=None):
    assert len(questions) >= 2
    CARDS.append(dict(book=book, key=key, page=page, anchor=anchor, answer=answer,
                      questions=list(questions), kind=kind, source_issue=issue))


add('second','algol-complexity',31,'unnecessary complexity',
    'The dissenters argued that ALGOL 68 was unnecessarily complex and that a programming language should help solve problems rather than add to the programmer\'s burden.',
    'Why did some members of IFIP WG2.1 oppose ALGOL 68?',
    'What concern about language complexity motivated the ALGOL 68 dissenters?')
add('second','minority-report',31,'minority report',
    'Eight dissenting members, including C. A. R. Hoare and Edsger Dijkstra, wrote a minority report accompanying the ALGOL 68 proposal.',
    'How did the dissenting WG2.1 members formally express their objections to ALGOL 68?',
    'Which report recorded the minority objections to the ALGOL 68 proposal?')
add('second','revised-report',31,'1975',
    'The revised ALGOL 68 report appeared in Acta Informatica in 1975, followed by book publication in 1976.',
    'When and where was the revised ALGOL 68 report published?',
    'Which journal published the revised ALGOL 68 report in 1975?')
add('second','methodology',44,'body of methods',
    'A method is a particular approach; methodology is a body of methods for a discipline, or the study and theory of those methods.',
    'How does methodology differ from an individual method?',
    'What does methodology mean beyond being a grander word for method?', kind='distinction')
add('second','pascal-self-compiler',44,'written in Pascal!',
    'The account describes a Pascal compiler written in Pascal for the CDC 6000, published in 1971.',
    'Which language was used to write the Pascal compiler for the CDC 6000 described in the history?',
    'When was the account\'s Pascal-written compiler for the CDC 6000 published?')
add('second','wirth-refinement',44,'stepwise refinement',
    'Wirth published a paper on stepwise refinement in 1971, using Pascal notation to express repetitive computation without explicitly naming Pascal there.',
    'Who published the 1971 paper on stepwise refinement discussed in the ALGOL history?',
    'How did Wirth use Pascal notation in his 1971 stepwise-refinement paper?')

add('design','discrete-sampling',54,'length w',
    'Partition the unit interval into subintervals whose lengths are the desired probabilities, draw a uniform point, and return the outcome whose interval contains it.',
    'How can a uniform random draw be converted to a specified finite discrete distribution?',
    'Why should sampling intervals have lengths equal to the desired outcome probabilities?', kind='procedure')
add('design','cdf-search',54,'monotonically non-decreasing',
    'Cumulative probabilities form a nondecreasing sequence, so binary search can locate the interval containing a uniform draw in O(log N) time.',
    'Why can binary search locate an outcome in a cumulative-probability table?',
    'How does searching cumulative probabilities improve on a linear scan for discrete sampling?')
add('design','inverse-cdf',55,'F(s) = x',
    'For a continuous distribution with a suitable invertible CDF F, draw x uniformly from the unit interval and output F inverse of x.',
    'How does inverse-CDF sampling use a uniform random number?',
    'Which inverse function transforms a uniform draw into a sample from a continuous distribution?', kind='procedure')
add('design','replacement',55,'This could lead to duplicates',
    'Sampling with replacement permits a previously chosen record to be chosen again; sampling without replacement excludes duplicates.',
    'How does sampling with replacement differ from sampling without replacement?',
    'Which sampling policy allows the same record to appear more than once?', kind='distinction')
add('design','duplicate-rejection',55,'reject duplicates',
    'Rejecting repeated selections produces sampling without replacement, but requires extra draws as more distinct records have already been selected.',
    'Why can rejection of duplicate random selections become inefficient?',
    'How does duplicate rejection enforce sampling without replacement?')
add('design','sequential-sampling',55,'scan the records exactly once',
    'Sequential sampling selects record positions in increasing order and is useful when the file can only be scanned once without retracing.',
    'When is sequential sampling useful for records in a file?',
    'Why should selected record positions increase in a one-pass sampling procedure?')

add('age','recommend-neighbors',25,'whose tastes are close',
    'The recommender can find users with similar tastes and use their choices to predict what the current user may like.',
    'How can similar users help a music recommender make predictions?',
    'Which information does a recommender obtain from users with similar tastes?')
add('age','recommend-no-expertise',25,'without any expertise',
    'The example recommender learns statistical relationships from observed choices without needing expert knowledge of music history.',
    'Why does the music recommendation example not require expertise in music history?',
    'How can a recommender learn relationships between composers from listening choices?')
add('age','prediction-explanation',25,'without being able to explain',
    'Predicting a preference from statistical patterns does not by itself provide a human-understandable explanation of why someone likes the recommendation.',
    'Why does a useful recommendation not necessarily explain a listener\'s preference?',
    'How does predicting what someone likes differ from explaining why they like it?', kind='distinction')
add('age','pixel-counts',25,'number of black pixels',
    'Simple pixel-color counts discard the shapes and spatial structure needed to distinguish objects such as a dog and a table.',
    'Why are raw counts of colored pixels insufficient for general object recognition?',
    'What information is missing when an image is represented only by color counts?')
add('age','hierarchical-vision',25,'increasingly abstract',
    'The described learning approach builds increasingly abstract image representations, from simple shapes and parts toward more complex recognized objects.',
    'How does the image-recognition example build representations in stages?',
    'Which progression connects simple visual features to complex object recognition?', kind='mechanism')
add('age','learn-features',26,'learn this on its own',
    'The learning algorithm can learn which intermediate visual features are useful rather than requiring every feature to be specified manually.',
    'What can the learning algorithm discover about intermediate image features?',
    'Why need not every useful visual feature be hand-specified in the described approach?')

add('compute','decision-partial',46,'whenever the output is',
    'In this book\'s definition, a decision program returns yes or no whenever its output is defined; the definition alone does not require termination on every input.',
    'What outputs are allowed for a decision program in What Can Be Computed?',
    'Why does the book\'s decision-program definition not by itself guarantee termination on all inputs?', kind='distinction')
add('compute','accept-reject',46,'accepts I',
    'A decision program accepts an input when it returns yes and rejects it when it returns no; an undefined output is neither of these outcomes.',
    'When does a decision program accept or reject an input?',
    'How do yes, no and undefined output differ for a decision program?', kind='distinction')
add('compute','equivalent-undefined',47,'includes unde',
    'Equivalent programs have the same output on every input, including matching undefined behavior: one has undefined output exactly when the other does.',
    'How must undefined outputs match for two programs to be equivalent in this model?',
    'Why is matching only the terminating cases insufficient for the stated program equivalence?')
add('compute','ascii-generality',47,'converted to and',
    'ASCII and binary strings can encode one another, allowing the book to represent more varied input and output within a string-based computational model.',
    'Why can a string-based model represent input and output from diverse devices?',
    'How does converting between ASCII and binary strings support the book\'s SISO abstraction?')
add('compute','abstract-model',46,'fixed, known',
    'A fully specified abstract model such as a Turing machine avoids dependence on accidental details of real hardware and Python implementations in mathematical proofs.',
    'Why use a fully specified abstract computer model for rigorous proofs?',
    'How can a Turing-machine model remove ambiguity from reasoning about real programs?')
add('compute','unbounded-memory',46,'add as much memory as needed',
    'The theoretical reference system is allowed as much memory as a computation needs; finite hardware memory is not used as the reason a general problem is uncomputable.',
    'What memory assumption does the book make for its reference computer system?',
    'Why is exhausting one physical computer\'s memory different from proving uncomputability?', kind='distinction')

add('math','euclid-recurrence',54,'return gcd(b,a%b',
    'For b not equal to zero, the Euclidean algorithm replaces the pair (a, b) by (b, a mod b), preserving their greatest common divisor.',
    'How does one recursive step of the Euclidean algorithm change its arguments?',
    'Which smaller pair preserves gcd(a, b) when b is nonzero?', kind='procedure')
add('math','euclid-base',54,'if (b == 0)',
    'The recursive Euclidean algorithm stops when its second argument is zero and returns the first argument.',
    'When does the recursive Euclidean algorithm stop?',
    'What value does gcd(a, 0) return for nonnegative a?', kind='condition')
add('math','rational-exactness',57,'without the occurrence of rounding errors',
    'Exact integer numerator-and-denominator arithmetic avoids rounding errors in rational operations, but the integers may grow large and make operations expensive.',
    'What tradeoff arises when rationals are represented by exact integer fractions?',
    'Why can exact fraction arithmetic be slower even after reducing fractions?', kind='distinction')
add('math','double-rounding',57,'rounding errors',
    'Standard floating-point types such as double are faster for many computations, but introduce rounding errors that must be controlled.',
    'Why must rounding be considered when replacing exact fractions with double?',
    'Which accuracy tradeoff accompanies faster floating-point arithmetic?')
add('math','topological-order',97,'i< j holds',
    'A topological order lists the vertices of a directed graph so that every directed edge goes from an earlier vertex to a later one.',
    'What condition must every edge satisfy in a topological ordering?',
    'How does a topological order constrain the positions of edge endpoints?')
add('math','acyclic-topological',97,'if and only if it is acyclic',
    'A finite directed graph has a topological ordering if and only if it has no directed cycle.',
    'When does a finite directed graph admit a topological order?',
    'Why does a directed cycle prevent a topological ordering?', kind='condition')

add('thinking','birthday-threshold',123,'N = 23',
    'With independent birthdays uniformly distributed over 365 days and no leap day, 23 people are enough for the probability of a shared birthday to exceed one half.',
    'How many people give a greater-than-half chance of a shared birthday under the independent uniform 365-day model?',
    'Which group size first crosses one half in the standard 365-day birthday calculation?', kind='worked_example')
add('thinking','birthday-complement',122,'subtract that result',
    'Compute the probability that all birthdays are distinct and subtract it from one to obtain the probability of at least one shared birthday.',
    'How can the birthday-match probability be calculated using a complementary event?',
    'Why is counting all-distinct birthdays useful for finding the chance of a match?', kind='procedure')
add('thinking','birthday-product',123,'364',
    'For n at most 365 independent uniform birthdays, the all-distinct probability is the product of (365-k)/365 for k from 0 through n-1.',
    'What product gives the all-distinct birthday probability for n people in the uniform 365-day model?',
    'Why do the available new birthday choices decrease by one for each additional person?')
add('thinking','benford-screening',122,'people faking data',
    'For data expected to follow Benford\'s law, an implausibly uniform first-digit pattern can flag records for investigation; it does not by itself prove fraud.',
    'How can a first-digit distribution help screen numerical records for possible fabrication?',
    'Why should a Benford-law mismatch be treated as a warning rather than proof of fraud?',
    issue='The source uses broad claims about typical records. The target explicitly requires a suitable dataset and limits the inference to screening.')
add('thinking','pascal-fermat',59,'exchange of letters',
    'The account connects gambling problems raised by de Mere with an exchange of letters between Pascal and Fermat about probability.',
    'Which two mathematicians exchanged letters about the gambling problems described in the probability history?',
    'How did de Mere\'s gambling questions connect Pascal and Fermat in the historical account?')
add('thinking','huygens-book',59,'1657',
    'The historical account dates Huygens\'s gambling-probability book De Ratiociniis in Ludo Aleae to 1657.',
    'When did Huygens publish De Ratiociniis in Ludo Aleae according to the account?',
    'Which 1657 work by Huygens treated gambling-probability problems?')

add('os','elf-magic',125,'7f 45 4c 46',
    'An ELF file begins with magic bytes 0x7F, 0x45, 0x4C and 0x46; the final three encode the letters ELF.',
    'Which four magic bytes identify an ELF file?',
    'What do the bytes 45 4C 46 mean after the initial 7F in an ELF header?')
add('os','elf-class',125,'64-bit objects',
    'In the ELF class field, value 1 identifies 32-bit objects and value 2 identifies 64-bit objects.',
    'How does the ELF class field distinguish 32-bit from 64-bit objects?',
    'Which ELF class values represent 32-bit and 64-bit object formats?')
add('os','elf-data-encoding',125,'Big endian',
    'The ELF data-encoding field uses value 1 for little-endian encoding and value 2 for big-endian encoding.',
    'What do data-encoding values 1 and 2 mean in an ELF header?',
    'Which ELF header field indicates little-endian versus big-endian encoding?')
add('os','little-endian-example',90,'0x1234',
    'Little-endian order places the least significant byte at the lowest address; the two bytes of 0x1234 appear in increasing-address order as 34 12.',
    'How is the 16-bit value 0x1234 stored in little-endian byte order?',
    'Which byte of a little-endian multi-byte integer is stored at the lowest address?', kind='worked_example',
    issue='The source incorrectly describes byte numerical values as increasing with addresses. The target uses byte significance, supported by its concrete 0x1234 example.')
add('os','data-disassembly',95,'objdump is just being confused',
    'A disassembler may interpret data bytes as opcodes and consume subsequent bytes as operands; the displayed instructions do not prove the data was intended as code.',
    'Why can disassembling a data region produce misleading instructions?',
    'What can go wrong when objdump treats ordinary stored data as machine instructions?')
add('os','section-flags',130,'W (write), A (alloc), X (execute)',
    'In the displayed ELF section flags, W means writable, A means allocated in memory, and X means executable.',
    'What do W, A and X mean in the displayed ELF section flags?',
    'Which section flags mark writability, memory allocation and executability?')

add('living','britt-vision-execution', 'lbtc-section-00-000-0795386448', 'vision into a plan',
    'Britt Barak distinguishes envisioning a direction from turning it into a workable plan; effective leadership connects vision with execution.',
    'How does Britt Barak connect a leader\'s vision with execution in her interview?',
    'Why does Britt Barak describe leadership as more than having a vision?', kind='distinction')
add('living','britt-guidance-control', 'lbtc-section-00-000-0795386448', 'without dictating',
    'Britt Barak says the plan should leave room for others to contribute, so leadership guides work toward a shared goal without dictating every detail.',
    'How does Britt Barak distinguish guiding a team from dictating its work?',
    'Why does Britt Barak leave gaps for others to fill in a leadership plan?', kind='distinction')
add('living','britt-level-switching', 'lbtc-section-00-000-0795386448', 'bigger picture and the details',
    'Britt Barak emphasizes moving between the bigger picture and implementation details; becoming a leader changes their relative emphasis rather than eliminating either.',
    'What balance does Britt Barak retain between strategic and detailed understanding as a leader?',
    'How does Britt Barak say the emphasis on details changes as her leadership role grows?')
add('living','hadi-venue-distinction', 'lbtc-section-14-000-9281e6fea2', 'User groups and meetups',
    'Hadi Hariri recommends user groups and meetups as starting venues; he explicitly says the first talk need not be at a conference.',
    'Which starting venues does Hadi Hariri recommend instead of requiring a conference debut?',
    'Why would insisting on a conference first talk conflict with Hadi Hariri\'s interview advice?', kind='distinction')
add('living','hadi-nervous-repeat', 'lbtc-section-14-000-9281e6fea2', 'wanted to repeat it again',
    'Hadi Hariri wanted to speak again despite feeling nervous and judging his early talk harshly; enjoyment and later positive impact encouraged him.',
    'How did Hadi Hariri respond to feeling nervous after his early public-speaking experience?',
    'What in Hadi Hariri\'s account shows that nervousness need not end a speaking attempt?')
add('living','hadi-fulfillment', 'lbtc-section-14-000-9281e6fea2', 'impacted people',
    'Hadi Hariri describes fulfillment from seeing his shared thoughts and experiences positively affect other people, beyond his initial wish to attend a conference.',
    'How did Hadi Hariri\'s reason for enjoying public speaking extend beyond attending a conference?',
    'What contrast does Hadi Hariri draw between his initial speaking motivation and its later fulfillment?', kind='distinction')

# Explicit basic distinctions and small examples target observed weaknesses.
add('math','algorithm-not-program',12,'Algorithms can be performed by people',
    'An algorithm is a procedure for solving a task; a program is one way to implement it. The same algorithm can be carried out by a person or implemented in hardware or software.',
    'How does an algorithm differ from a computer program?',
    'Why need an algorithm not already be a computer program?', kind='distinction')
add('math','algorithm-definition',12,'finite prescription',
    'An algorithm is a well-defined procedure specifying admissible inputs, computational steps, and termination and output conditions for solving a task.',
    'What is an algorithm?',
    'Which specifications make an algorithm more than the name of a problem?', kind='definition')
add('math','injective-small-example',13,'injective',
    'No. If two different inputs both map to the same output, the function is not injective; injectivity requires distinct outputs for distinct inputs.',
    'When f(1)=4 and f(2)=4, is f injective on the domain {1,2}, and why?',
    'Why does sending both 1 and 2 to 4 violate injectivity?', kind='worked_example')
add('math','function-versus-injective',13,'uniquely',
    'A function gives one output for each input. Injectivity additionally requires different inputs to have different outputs; ordinary functions can map several inputs to one output.',
    'How does being a function differ from being an injective function?',
    'Why does one output per input not establish injectivity?', kind='distinction')
