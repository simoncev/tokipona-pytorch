"""Assistant-authored paired questions from readable source prose.

Each tuple contains two access directions and an exact source evidence anchor.
The pairs represent 120 fact cards, not 240 independent facts.
"""
CARDS = {
33: [
('What does uniform-cost analysis assume about arithmetic operations?', 'Each arithmetic operation has constant cost regardless of operand length.', 'When can uniform-cost analysis underestimate arithmetic work?', 'When operands grow very large but each operation is still counted as constant cost.', 'uniform cost'),
('How does logarithmic-cost analysis treat operand length?', 'The cost of an operation depends on the lengths of its operands.', 'Which cost model accounts for growing integer representations?', 'The logarithmic-cost model accounts for operand length.', 'logarithmic'),
('Why can asymptotic analysis avoid precise machine timings?', 'Instructions on comparable abstract machines can be simulated with constant-factor overhead.', 'What kind of overhead is abstracted away when counting elementary instructions?', 'Constant-factor differences between machine instruction implementations.', 'constant'),
('Which operand sizes can the practical word-RAM model process in constant time?', 'Operands fitting a word of O(log n) bits.', 'When is constant-time arithmetic consistent with the stated word-RAM assumption?', 'When the operands fit the model\'s O(log n)-bit words.', 'log n'),
],
36: [
('What is guaranteed about the output of the repeated green-element probing procedure?', 'If it terminates, the element returned is green; the number of probes is random.', 'Which part of the green-element probing procedure varies with its random choices?', 'Its running time, rather than the correctness of the returned element.', 'always correct'),
('Why does randomized quicksort not need the exact median as pivot?', 'A pivot in the central half already gives sufficiently balanced recursive subproblems.', 'Which pivot ranks are good enough for the balanced-split argument?', 'Ranks in the central half, between about n/4 and 3n/4.', 'median'),
('How can a proposed matrix product C = AB be checked using a random vector?', 'Compare A(BX) with CX for a randomly chosen Boolean vector X.', 'Which two vector expressions are compared in the randomized matrix-product check?', 'A(BX) and CX.', 'Boolean'),
('Why is the random-vector matrix-product check cheaper than naive matrix multiplication?', 'It uses three matrix-vector products taking O(n squared) time rather than O(n cubed).', 'What running-time improvement motivates checking a product through matrix-vector operations?', 'Quadratic checking work instead of naive cubic matrix multiplication.', 'matrix'),
],
38: [
('What distinguishes Monte Carlo algorithms from Las Vegas algorithms?', 'Monte Carlo algorithms may return an incorrect answer; Las Vegas algorithms always return a correct answer.', 'Which randomized algorithm category allows error in the returned answer?', 'Monte Carlo algorithms.', 'Monte Carlo'),
('Why does a uniform-memory RAM model miss an important hardware cost?', 'Real machines have memory levels with different access costs and capacities.', 'What hardware feature motivates moving beyond a uniform-memory model?', 'A hierarchy of registers, caches, main memory and slower storage.', 'memory'),
('What does the external-memory model count as its main cost?', 'Transfers of blocks between fast and slow memory.', 'Which event is charged when CPU computation is treated as free in external-memory analysis?', 'A block transfer between memory levels.', 'block'),
('How do B and M describe the external-memory model?', 'B is the block size and M is the fast-memory capacity.', 'Which parameter specifies the number of items moved in one external-memory transfer?', 'B, the block size; M specifies the available fast memory.', 'M'),
],
48: [
('What does linearity of expectation say about a sum of random variables?', 'The expectation of the sum equals the sum of their expectations.', 'How can an expected total be computed without deriving its full distribution?', 'Express it as a sum and add the expectations of the individual terms.', 'linearity'),
('What is the expectation of a zero-one indicator variable?', 'The probability of the event that makes the indicator equal to one.', 'Which probability is encoded by the mean of an event indicator?', 'The probability that the indicated event occurs.', 'indicator'),
('How many letters are expected to reach their correct recipients under a uniform random permutation?', 'One letter in expectation.', 'Why is the expected number of correctly delivered letters one?', 'Each of n letters is correct with probability 1/n, and the indicator expectations sum to one.', 'letters'),
('When can E[XY] be replaced by E[X]E[Y] using the stated sufficient condition?', 'When X and Y are independent.', 'Which relationship between two variables justifies factoring the expectation of their product?', 'Independence of the two variables.', 'independent'),
],
50: [
('Which sign restriction is required for Markov\'s inequality?', 'The random variable must be nonnegative.', 'When is a mean alone insufficient for applying Markov\'s upper-tail bound?', 'When the variable can be negative and the nonnegativity assumption is absent.', 'Markov'),
('What upper bound does Markov give for Pr(X >= k E[X])?', 'At most 1/k, for a nonnegative variable and a positive mean and k.', 'How does increasing the threshold multiplier k affect Markov\'s bound?', 'The upper bound decreases as 1/k.', 'Markov'),
('Why can Markov\'s bound be weak for repeated independent trials?', 'It uses only nonnegativity and the expectation, without exploiting independence or the number of trials.', 'Which information about repeated trials does the basic Markov argument leave unused?', 'Their independence and the number of trials.', 'independent'),
('What is the expected number of green outcomes in n trials when each is green with probability one half?', 'n/2.', 'How is the expected green count obtained from n fair red-or-green trials?', 'Add n indicator expectations, each equal to one half.', 'green'),
],
66: [
('What counts as a good random splitter in the selection analysis?', 'A splitter whose rank lies in the central half of the elements.', 'Which split avoids retaining more than roughly three quarters of the elements?', 'A split around a pivot in the central half of the rank order.', 'splitter'),
('How many independent trials are expected to find a central-half splitter?', 'At most two, since each trial succeeds with probability at least one half.', 'Why is repeated random selection of a good splitter inexpensive in expectation?', 'A constant success probability gives a constant expected number of trials.', 'expected'),
('What is the largest retained subproblem after a central-half split?', 'At most about 3n/4 elements.', 'How does a good splitter guarantee geometric shrinkage?', 'It removes at least roughly one quarter of the current candidates.', '3'),
('Why is the rejection-based randomized selection analysis linear in expectation?', 'Each level does expected linear work and retained subproblem sizes shrink geometrically.', 'How do constant expected retries and geometric shrinkage combine in randomized selection?', 'They yield an expected linear total amount of work.', 'linear'),
],
74: [
('How does the semidynamic dictionary organize its sorted arrays?', 'Their sizes are powers of two corresponding to the one bits in the binary representation of the number of elements.', 'Which representation explains the occupied array sizes in the semidynamic dictionary?', 'The binary representation of the current element count.', 'binary'),
('What is the search cost when searching every sorted array in the semidynamic dictionary?', 'O(log squared n).', 'Why can searching several individually sorted arrays cost more than one binary search?', 'A binary search is performed in each of O(log n) arrays, giving O(log squared n) total time.', 'search'),
('What is the amortized insertion cost in the array-merging dictionary?', 'O(log n), although an individual insertion can trigger expensive merges.', 'Why do occasional large merges not imply a large average insertion cost?', 'Their costs are spread across many insertions, giving O(log n) amortized cost.', 'amortized'),
('How does a binary counter illustrate amortized analysis?', 'One increment can flip many bits, but n increments perform only O(n) total flips.', 'What is the amortized number of bit flips per binary-counter increment?', 'O(1), despite an O(log n) worst-case increment.', 'counter'),
],
88: [
('What closure property defines the feasible subsets of a subset system?', 'Every subset of a feasible set is also feasible.', 'Which property would fail if removing an element made a feasible set infeasible?', 'The downward-closure property of a subset system.', 'subset'),
('Which set must belong to any nonempty downward-closed feasible family?', 'The empty set.', 'Why is the empty set feasible in a subset system?', 'It is a subset of every feasible set and feasibility is downward closed.', 'empty'),
('What does an independent set mean in the subset-system terminology here?', 'A member of the family of feasible subsets.', 'Which term is used for a feasible subset in this framework?', 'An independent set.', 'independent'),
('Why do forests provide an example of a downward-closed edge family?', 'Removing edges from an acyclic graph cannot create a cycle.', 'Which graph property remains true when edges are removed from a forest?', 'Acyclicity, so the remaining edges still form a forest.', 'forest'),
],
96: [
('What does the Union-Find data structure maintain?', 'A partition of elements into disjoint sets.', 'Which data structure tracks components that are repeatedly merged?', 'Union-Find.', 'Union'),
('What does a Find operation return in Union-Find?', 'The set or representative of the set containing the queried element.', 'How can an algorithm check which current component contains an element?', 'Use Find to identify its set.', 'Find'),
('How are the sets initialized in the described Union-Find construction?', 'Each element starts in its own singleton set.', 'When no unions have occurred, where does each element belong?', 'In a separate singleton set.', 'singleton'),
('Why relabel the smaller set in the array-based Union operation?', 'It reduces the number of elements whose stored set labels must change.', 'Which side should be relabeled when two differently sized labeled sets are merged?', 'The smaller set.', 'smaller'),
],
120: [
('What repeated work does dynamic programming remove from naive Fibonacci recursion?', 'It avoids recomputing the same overlapping subproblems.', 'Why can naive Fibonacci recursion be expensive despite a short recurrence?', 'The same smaller Fibonacci values are computed repeatedly.', 'Fibonacci'),
('Where are solved subproblem results kept in the dynamic-programming approach?', 'In a table so later computations can reuse them.', 'How does dynamic programming reuse a previously solved subproblem?', 'It retrieves the stored table result instead of solving it again.', 'table'),
('What dependency rule must a bottom-up dynamic program respect?', 'An entry is computed only after the entries it depends on are available.', 'When is a table entry ready to be filled in bottom-up dynamic programming?', 'When all required smaller subproblem results have been computed.', 'sub-problem'),
('How does the final bottom-up Fibonacci computation differ from naive recursion?', 'It fills results iteratively and avoids recursive calls.', 'Which execution style replaces repeated recursive calls in the bottom-up version?', 'An iterative table-filling computation.', 'recursive'),
],
122: [
('What is the objective of the described zero-one knapsack problem?', 'Maximize total profit while keeping total weight within the capacity.', 'Which constraint limits the subset selected by knapsack optimization?', 'The total selected weight must not exceed the capacity.', 'knapsack'),
('How does the knapsack recurrence handle a candidate item?', 'Compare excluding it with including it and solving the remaining-capacity subproblem.', 'Which two choices form the include-or-exclude knapsack recurrence?', 'Leave the item out, or take it and reduce the remaining capacity by its weight.', 'weight'),
('Why is O(nB) knapsack time called pseudopolynomial?', 'It depends on the numeric capacity B, which can be exponentially larger than its binary encoding length.', 'When does O(nB) fail to be polynomial in the input bit length?', 'When B is large relative to the number of bits used to encode it.', 'B'),
('How can the knapsack table use O(B) rather than O(nB) space?', 'Keep only the current and previous rows because each row depends on the preceding row.', 'Which dependency makes rolling-row storage possible for knapsack?', 'The row for the first i items depends only on the preceding item row.', 'row'),
],
138: [
('What is a skip-list?', 'A hierarchy of sorted linked lists with shortcut links for dictionary operations.', 'Which dictionary structure adds randomized shortcuts to a sorted linked list?', 'A skip-list.', 'Skip-list'),
('What is the expected search time in a skip-list of n elements?', 'O(log n), given the randomized construction described in the book.', 'How does randomized skip-list search compare asymptotically with balanced-tree search?', 'Both provide logarithmic search time, with the skip-list guarantee being expected.', 'expected'),
('Where are all keys stored in a skip-list hierarchy?', 'In the bottom-most sorted linked list.', 'Which level contains the complete set rather than a sampled subset?', 'The bottom level.', 'bottom'),
('How does a skip-list search narrow the candidate interval?', 'Start at the top, follow shortcut links, and descend through progressively finer lists.', 'Where does a skip-list search begin before moving to finer levels?', 'At the top-most level.', 'topmost'),
],
157: [
('What does a one-dimensional reporting range query return?', 'All stored points lying inside the query interval.', 'Which output distinguishes reporting from merely deciding whether a range is empty?', 'The actual points in the interval are returned.', 'report'),
('How does a counting range query differ from a reporting query?', 'It returns the number of matching points instead of listing them.', 'Which range-query version returns a count rather than the points themselves?', 'The counting version.', 'counting'),
('Where are points and splitters stored in the described balanced range-search tree?', 'Points are stored in leaves and splitters in internal nodes.', 'Which nodes guide a range-tree search without storing its leaf point set?', 'The internal nodes containing splitters.', 'splitters'),
('What is the forking node for the two endpoint searches?', 'The node where the paths to the lower and upper interval endpoints diverge.', 'Where do the shared endpoint-search paths separate during a range query?', 'At the forking node.', 'forking'),
],
165: [
('What space does a priority search tree use?', 'O(n) space for n stored points.', 'Which asymptotic storage bound is stated for the priority search tree?', 'Linear space.', 'priority search tree'),
('What query time does a priority search tree provide for a three-sided query?', 'O(log n + k), where k is the number of reported points.', 'How does the output size enter the priority search tree\'s query cost?', 'An additive k term accounts for the k reported points.', 'three sided'),
('Why is the priority search tree height logarithmic?', 'The number of points is halved in successive subtrees.', 'Which shrinking property gives the priority search tree O(log n) height?', 'Each subtree contains about half as many points.', 'half'),
('What makes a set convex?', 'For any two points in the set, the whole line segment joining them also lies in the set.', 'When does a missing point on a segment demonstrate nonconvexity?', 'When both endpoints belong to the set but part of their connecting segment does not.', 'convex'),
],
185: [
('What is the exact string-matching problem?', 'Find some or all occurrences of a pattern string within a text.', 'Which problem asks where an explicit pattern occurs in a longer string?', 'Exact string matching.', 'occurrences'),
('How do the pattern and text usually differ in length?', 'The text is usually much longer than the pattern.', 'Which input is typically the longer one in string matching?', 'The text rather than the pattern.', 'longer'),
('What does the notation Y(j,k) denote in the string-matching chapter?', 'The substring of length k starting at position j in Y.', 'Where does Y(j,k) begin and how long is it?', 'It begins at j and contains k characters.', 'substring of length'),
('How can keyword identification contribute to document classification?', 'It supplies a basic routine whose results feed higher-level classification heuristics.', 'Where are keyword-identification results used in the document-classification example?', 'As input to higher-level heuristics.', 'document classification'),
],
189: [
('Why does Rabin-Karp verify a candidate fingerprint match?', 'Different strings can have the same fingerprint, so verification prevents false matches.', 'What risk appears if the fingerprint verification step is removed?', 'Hash collisions can be reported as real matches.', 'erroneous'),
('How can a rolling fingerprint avoid recomputing each window from scratch?', 'Update the previous fingerprint using the outgoing and incoming characters.', 'Which two changing characters matter when the fingerprint window moves one position?', 'The character leaving the window and the character entering it.', 'updated'),
('Why can verifying many genuine pattern matches be expensive?', 'Each full verification can cost time proportional to the pattern length.', 'When can verification cause fingerprint matching to approach brute-force cost?', 'When many windows match and each requires a full pattern-length verification.', 'multiple matches'),
('What information does KMP try to reuse after a partial match?', 'The information already learned about matched symbols, avoiding repeated comparisons.', 'Why should a matcher remember a partial match after a mismatch?', 'To avoid comparing the same text region repeatedly.', 'partial match'),
],
199: [
('Which algorithmic paradigm underlies FFT?', 'Divide and conquer.', 'How does the book characterize the basic design idea behind FFT?', 'As a divide-and-conquer algorithm.', 'divide'),
('How does FFT improve polynomial multiplication time over the straightforward method?', 'It reduces O(n squared) arithmetic work to O(n log n) for degree-n polynomials.', 'Which polynomial-multiplication time bound motivates FFT?', 'O(n log n) rather than the straightforward quadratic bound.', 'polynomials'),
('Why can storing every polynomial coefficient waste space?', 'Most coefficients may be zero in a sparse polynomial.', 'When is a list of nonzero coefficients more suitable than a full coefficient array?', 'When the polynomial is sparse.', 'non-zero'),
('Where is FFT used beyond a purely theoretical algorithm?', 'In engineering and scientific applications, including dedicated hardware implementations.', 'Which implementation form illustrates FFT\'s practical importance in the chapter introduction?', 'Dedicated hardware chips that perform FFT.', 'hardware'),
],
201: [
('How are two polynomials multiplied in point-value representation?', 'Multiply their values at each common evaluation point.', 'Which operation replaces coefficient convolution when both polynomials share evaluation points?', 'Pointwise multiplication of their values.', 'point-value'),
('How many distinct values determine the product of two degree-(n-1) polynomials?', '2n-1 values, since the product has degree at most 2n-2.', 'Why do n common evaluation points not generally determine that polynomial product?', 'Its degree can reach 2n-2, requiring 2n-1 distinct evaluation values.', 'distinct points'),
('Why does the stated Cooley-Tukey presentation assume n is a power of two?', 'It recursively splits the coefficient sequence into even and odd parts of equal size.', 'How can a polynomial be adapted when its coefficient count is not a power of two?', 'Pad with zero coefficients to the next power of two.', 'zero coefficients'),
('What two smaller polynomials are used in the Cooley-Tukey decomposition?', 'Polynomials built from the even-indexed and odd-indexed coefficients.', 'Which coefficient groups generate the two recursive FFT subproblems?', 'The even-indexed coefficients and the odd-indexed coefficients.', 'even and odd'),
],
212: [
('What do V and E represent in a graph G = (V,E)?', 'V is the set of vertices and E is the set of edges.', 'Which parts of a graph represent objects and their relationships?', 'Vertices represent objects and edges represent relationships.', 'vertices'),
('Which graph representation is assumed unless otherwise specified?', 'An adjacency-list representation.', 'Where are each vertex\'s neighbors stored under the default graph representation?', 'In that vertex\'s adjacency list.', 'adjacency'),
('How does the default representation handle directed neighbors?', 'It stores separate lists of incoming and outgoing neighbors.', 'Which neighbor lists distinguish edge direction at a vertex?', 'The in-neighbor and out-neighbor lists.', 'in-neighbors'),
('What must a feasible task ordering satisfy?', 'Every task must come after all tasks required to precede it.', 'When should the sequencing problem report failure rather than an ordering?', 'When no ordering satisfies all the precedence constraints.', 'precedence'),
],
223: [
('What edge-weight assumption is required by the stated Dijkstra algorithm?', 'All edge weights must be nonnegative.', 'When is the book\'s Dijkstra correctness argument inapplicable?', 'When the graph has negative-weight edges.', 'non-negative'),
('Which unsettled vertex can Dijkstra safely finalize?', 'The vertex with the smallest tentative distance.', 'How does Dijkstra choose the next distance label to make permanent?', 'Choose the minimum tentative label outside the settled set.', 'minimum'),
('What is the stated Bellman-Ford running time?', 'O(|V| times |E|).', 'How do O(|V|) passes over all edges affect Bellman-Ford\'s complexity?', 'They give O(|V| times |E|) time.', 'Bellman'),
('How can actual shortest paths be reconstructed after distance relaxation?', 'Keep predecessor links and follow them backward along the path.', 'Which extra information beyond distance labels permits path reconstruction?', 'The predecessor of each vertex.', 'predecessor'),
],
236: [
('What limits flow on an edge in a flow network?', 'The edge capacity is an upper bound on its nonnegative flow.', 'Which constraint prevents a pipe or road from carrying too much flow?', 'The capacity constraint.', 'Capacity'),
('What does flow conservation require at an internal vertex?', 'Total incoming flow equals total outgoing flow.', 'When would an internal vertex violate flow conservation?', 'When its incoming and outgoing flow totals differ.', 'incoming'),
('Where does flow originate and where does it end?', 'It originates at the source and ends at the sink.', 'Which vertices are exempt from the internal conservation requirement?', 'The designated source and sink.', 'source'),
('How are transportation-network edges interpreted in the flow example?', 'They are roads whose capacities specify maximum traffic rates.', 'What does a road edge\'s capacity measure in the transportation analogy?', 'The maximum traffic flow per unit time.', 'traffic'),
],
241: [
('What does the max-flow min-cut theorem equate?', 'The maximum source-to-sink flow value and the minimum source-to-sink cut capacity.', 'Which cut quantity certifies that a feasible flow is maximum when their values agree?', 'The capacity of an s-t cut.', 'max-flow'),
('When can augmenting-path search certify that a flow is maximum?', 'When no source-to-sink augmenting path remains in the residual graph.', 'What does the absence of a residual s-t path imply about the current flow?', 'The current flow is maximum.', 'residual graph'),
('How can an augmenting path be found in a residual network?', 'Run a graph traversal such as DFS or BFS.', 'Where does Ford-Fulkerson search for its next augmenting path?', 'In the residual graph.', 'DFS'),
('Why does Ford-Fulkerson terminate for integer capacities?', 'Each augmentation increases the integral flow value by at least one, and that value is bounded.', 'Which property makes every augmentation a positive integer increase?', 'Integer capacities preserve integral residual capacities and augmentations.', 'integers'),
],
261: [
('What does a many-one reduction between decision problems preserve?', 'An instance has answer YES exactly when its mapped instance has answer YES.', 'Which answer relationship must the mapping in a many-one reduction maintain?', 'YES if and only if YES between the original and mapped instances.', 'many'),
('Why is a dependence on log U compatible with polynomial input-bit complexity?', 'The integer U itself requires O(log U) bits to encode.', 'Which quantity reflects the encoding length of a largest integer value U?', 'Its logarithm, log U.', 'logU'),
('What separates the stated strongly polynomial operation count from a weakly polynomial one?', 'The strongly polynomial count depends polynomially on the number of input integers, rather than their magnitudes.', 'Which numeric parameter is excluded from the stated strongly polynomial operation-count bound?', 'The magnitudes of the input integer values.', 'Strong'),
('How can a reduction transfer an efficient algorithm between problems?', 'Map an instance of the first problem to the second, solve it, and use the preserved answer.', 'Which direction of a reduction lets a solver for P2 solve P1?', 'A suitable resource-bounded reduction from P1 to P2.', 'reducibility'),
],
278: [
('What does a polynomial-time approximation scheme allow the user to choose?', 'A fixed accuracy parameter epsilon, trading running time for an approximation ratio close to one.', 'How does requesting smaller epsilon affect a PTAS in general?', 'The running time can grow as the accuracy requirement becomes tighter.', 'PTAS'),
('What extra running-time requirement defines an FPTAS?', 'The running time is polynomial in both the input size and 1/epsilon.', 'When does a PTAS qualify as fully polynomial?', 'When its dependence on 1/epsilon is also polynomial.', 'FPTAS'),
('What makes an approximation ratio a constant factor?', 'The factor is a constant independent of the instance size.', 'Which kind of ratio stays fixed as the input grows?', 'A constant-factor approximation ratio.', 'Constant factor'),
('Which problem is given as an example with a logarithmic approximation factor?', 'Minimum set cover.', 'What scale of approximation factor does the chapter associate with minimum set cover?', 'A logarithmic factor in the number of universe elements.', 'set cover'),
],
287: [
('What does Johnson-Lindenstrauss dimensionality reduction aim to preserve?', 'Pairwise Euclidean distances approximately while reducing the dimension of a finite point set.', 'Why is preserving distances important in the described random embedding?', 'The reduced representation should retain the point set\'s geometric relationships approximately.', 'Johnson'),
('How does the target dimension depend on point count n and error epsilon in the stated lemma?', 'It is O(log n divided by epsilon squared).', 'What happens to the required dimension as a smaller distortion tolerance is requested?', 'It grows proportionally to 1/epsilon squared in the stated bound.', 'distortion'),
('Why can projection onto one poorly chosen line lose distance information?', 'A segment nearly perpendicular to the line can project to almost zero length.', 'When can two distant points have nearly identical one-dimensional projections?', 'When their separation is nearly perpendicular to the projection line.', 'perpendicular'),
('How can multiple random directions form a lower-dimensional point representation?', 'Use each directional projection as one coordinate of the new vector.', 'Where does each coordinate of the random-projection vector come from?', 'From the point\'s projection along one selected random direction.', 'coordinate'),
],
293: [
('Why seek a low-rank approximation of noisy data?', 'It can suppress perturbations while retaining a lower-dimensional underlying structure.', 'Which kind of approximation is motivated by suspected low-dimensional structure in noisy measurements?', 'A low-rank matrix approximation.', 'low rank'),
('Which matrix tool is highlighted for finding a low-rank approximation?', 'Singular value decomposition, or SVD.', 'What role does SVD play in the denoising discussion?', 'It helps construct a low-rank matrix close to the observed data.', 'SVD'),
('What can cause coordinates in real data to be perturbed?', 'Measurement errors or limitations of the model used to represent the data.', 'Why might observed coordinates differ from the underlying structure?', 'They may contain measurement noise or modeling error.', 'measurement'),
('How can an n-by-d matrix be interpreted as a linear transformation?', 'It maps d-dimensional input vectors into n-dimensional output vectors.', 'Which input and output dimensions correspond to an n-by-d matrix map?', 'Input dimension d and output dimension n.', 'linear transformation'),
],
305: [
('What is the ideal speedup from using p processors?', 'A p-fold reduction in execution time compared with one processor.', 'How fast would a perfectly scalable p-processor program run relative to its sequential version?', 'Ideally p times as fast.', 'processors'),
('Why can adding processors fail to keep speeding up a program?', 'Precedence and data dependencies limit which operations can run simultaneously.', 'Which code property can impose a speedup limit even without hardware limits?', 'Dependencies between parts of the computation.', 'dependencies'),
('Why might a sequential algorithm need redesign for parallel execution?', 'Its original structure may expose too little independent work.', 'When is merely assigning more processors insufficient to exploit parallelism?', 'When the algorithm must be reorganized to expose independent computations.', 're-design'),
('What architectural question matters when designing parallel algorithms?', 'How processors communicate and access data.', 'Which machine features can change the suitability of a parallel algorithm?', 'Processor communication and memory-access organization.', 'communicate'),
],
315: [
('What does a prefix computation return for a sequence and binary operator?', 'The accumulated result from the first element through each position.', 'Which outputs distinguish prefix computation from computing only the final total?', 'All intermediate prefix results, one for every position.', 'prefix'),
('Which algebraic property is required of the prefix operator?', 'Associativity.', 'Why can the prefix operation be regrouped into a parallel computation tree?', 'Its binary operator is associative.', 'associative'),
('What are two example operators for prefix computation?', 'Addition and multiplication.', 'Which familiar arithmetic operations illustrate associative prefix operators?', 'Addition and multiplication.', 'addition'),
('How many parallel steps suffice for the final reduction using a binary tree?', 'O(log n) parallel steps.', 'Which computation shape reduces n inputs in logarithmic parallel depth?', 'A balanced binary computation tree.', 'binary tree'),
],
336: [
('Why does a computer use multiple cache levels?', 'To bridge the speed gap between processing and slower memory access.', 'Which hardware mismatch motivates the memory hierarchy?', 'Computation is faster than fetching operands from slower memory.', 'disparity'),
('How do L1 and L2 caches typically differ in the described hierarchy?', 'L1 is smaller and faster; L2 is larger and slower.', 'Which cache level prioritizes speed at the cost of small capacity?', 'L1.', 'L1'),
('Which access patterns help cache replacement policies?', 'Temporal locality and spatial locality.', 'What two forms of locality guide efforts to keep useful operands cached?', 'Temporal and spatial locality.', 'locality'),
('Where is data moved when an application needs an operand held only on slow storage?', 'From the slower storage toward a faster memory level.', 'Why must large applications transfer data between memory levels?', 'Much of their data cannot fit in the fastest memory.', 'transferred'),
],
344: [
('What memory-transfer search bound is stated for a B-tree?', 'O(log base B of n) transfers.', 'How does a B-tree reduce transfers compared with branching only two ways?', 'A fetched node supports roughly B-way search.', 'B-tree'),
('Why does building a B-tree require knowledge of B?', 'The node layout and branching are chosen to match the block size.', 'Which memory-system parameter determines the block-sized organization of the stated B-tree?', 'The block size B.', 'knowledge'),
('What restriction motivates the cache-oblivious alternative?', 'The programmer is not allowed to use the block-size parameter B.', 'Which parameter does the cache-oblivious search design avoid using explicitly?', 'B, the memory-transfer block size.', 'parameter'),
('Why does recursive data layout matter in cache-oblivious search?', 'The memory-transfer analysis depends on placing recursively used elements contiguously.', 'Where should related recursive search elements be arranged for efficient block transfers?', 'In carefully organized contiguous memory regions.', 'contiguous'),
],
}
