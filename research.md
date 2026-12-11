# Symmetry and local isolation of large no-three-collinear sets in the seven-cube

Let $G=\{0,\ldots,6\}^3$. A set is admissible if no straight line in ordinary Euclidean space contains three of its points. Let $a(7)$ denote the greatest cardinality of an admissible subset of $G$. Nishida gives a 74-point construction in [Proposition 5 and Appendix A](https://arxiv.org/html/2612.00585v1#S5). Kudriashov reports a computer-assisted upper bound of 90 in the [proof repository](https://github.com/iwasborninbali/oeis-A399138#upper-bound-for-a7). The comparison with the published upper bound uses the author's report. We compute exact optima for specified symmetry classes and give an exclusion radius around a published 74-point construction. As of 11 December 2026, our source check gives $74\le a(7)\le90$.

## Exact optima under cube symmetries

The symmetry group of the cube consists of the six permutations of the coordinates followed by any of eight coordinate reflections $t\mapsto6-t$. The stabilizer of a set is the subgroup of these 48 motions that fixes it as a set. The largest admissible set with a stabilizer of order at least four has exactly 73 points. With at least eight symmetries the exact optimum is 72. The table gives separate optima for each conjugacy class of subgroups. An entry is the largest size of a set invariant under that subgroup, so a maximizer may have additional symmetries. The precise group representatives and search sizes appear in `symmetry-results.csv`.

| Subgroup order | Number of conjugacy classes | Optimal cardinalities in class order |
|---:|---:|:---|
| 48 | 1 | 56 |
| 24 | 3 | 56, 65, 56 |
| 16 | 1 | 64 |
| 12 | 2 | 65, 72 |
| 8 | 7 | 64, 68, 68, 68, 64, 68, 68 |
| 6 | 3 | 72, 73, 72 |
| 4 | 9 | 70, 72, 71, 72, 70, 72, 72, 72, 72 |

The 73-point maximum for order six is attained by the ordinary group of all coordinate permutations. The order-twelve group of coordinate permutations and simultaneous central inversion $(x,y,z)\mapsto(6-x,6-y,6-z)$ attains 72. For comparison, the largest set invariant under all 24 proper rotations has size 56. The subgroup program computes these exact values. The named-group program also prints coordinates with the option `--witness`. The 74-point construction has two symmetries. This computation restricts any prospective 75-point search to stabilizers of order one, two or three.

An explicit 73-point example is the union of all coordinate permutations of the following triples. Each word lists the three coordinates in order.

```text
001 004 012 024 035 055 115 116 135 136 236 244 255 256 456 466 666
```

**Exhaustive proof.** For any subgroup $H$ a fixed set must be a union of its orbits of grid points. Give each orbit its cardinality as a weight. Generate every maximal grid line with at least three points by starting on the boundary in a primitive integral direction, choosing the sign so that coordinates increase lexicographically. Here starting on the boundary means that the previous grid point on the line lies outside the cube. From every triple on a line, form the set of its distinct orbit labels. These sets are precisely the forbidden choices of one, two or three orbits. If all orbits in any such set are selected, a collinear triple occurs. Conversely, every collinear triple lies on one of the generated lines. Exclude forbidden singletons immediately.

The remaining search is a binary tree whose branches include or exclude one orbit. Forbidden pairs give conflicts. Including an orbit changes its incident forbidden triples into forbidden pairs. At each node, partition the undecided orbits greedily into cliques of the current conflict graph. Each clique contributes at most its heaviest weight. If their summed weights plus the incumbent branch weight cannot improve the best known feasible set, prune the node. This bound is valid for every clique partition. The program verifies the attaining coordinates against all grid triples. Thus each recorded maximum is supported both by an example and by an exhaustive upper bound on the other choices.

To enumerate subgroups, start with the identity subgroup and repeatedly adjoin each cube motion outside the current subgroup, closing the result under multiplication. Every subgroup is obtained by adjoining its generators in sequence. Compute all conjugates of each subgroup and keep the lexicographically smallest sorted list of motion indices as representative. The motion index orders coordinate permutations lexicographically, then orders their three reflection bits lexicographically. Conjugation permutes grid points and preserves lines, hence it preserves optimal cardinalities. These operations give 26 conjugacy classes of subgroups of orders at least four. The program prints the full motion lists, orbit counts, maxima and numbers of search nodes. Nishida describes time-limited searches over subgroup classes in Section 5 of the cited paper. The table here is obtained by solving the indicated orbit optimizations to completion.


## A single orbit of constructions

Let $S$ be [Zhuang's 74-point list](https://github.com/Solidarity31/AI4M/blob/33910dfb78d8477a06984118cacd5b6105e6799e/grid7-74/witness74.txt). Its image under the isometry $(x,y,z)\mapsto(6-z,x,y)$ is precisely Nishida's Appendix A list. Direct comparison of the coordinates and all $\binom{74}{3}=64{,}824$ integer cross products verifies these two assertions. The stabilizer of $S$ among the 48 cube symmetries has two elements, the identity and the transposition of the first two coordinates. Its orbit therefore has 24 members. The files `zhuang74.txt` and `nishida74.txt` retain the respective coordinate conventions.

**Local isolation theorem.** Every admissible set $T$ with $|T|\ge 74$ and $T\ne S$ satisfies $|S\setminus T|\ge12$, hence $|S\cap T|\le62$. This also holds around each of the other oriented copies of $S$. In particular, at least twelve previously occupied sites must be vacated to reach a different 74-point configuration or a 75-point configuration.

To specify how the exhaustive certificate works, fix a deletion budget $r$. Write a proposed replacement as $(S\setminus D)\cup A$, where $D\subseteq S$ and $A\subseteq G\setminus S$. A different set of at least the original size requires $A\ne\varnothing$ and $|A|\ge |D|$. A strict improvement requires $|A|>|D|$. For each outside site $q$ form the list $E_q$ of pairs $\{p,p'\}\subseteq S$ collinear with $q$. These pairs are disjoint for fixed $q$. Indeed two pairs sharing a vertex would put three points of $S$ on the same line. An insertion of $q$ requires at least one endpoint of every pair in $E_q$ to be deleted.

There are also triples containing two or three newly inserted sites. Whenever two chosen sites $u,v$ and an old point $p$ lie on a line, $p$ is a compulsory deletion. Whenever three chosen outside sites are collinear, the choice is discarded. These tests cover every possible collinear triple since $S$ was admissible to begin with.

## Completeness of the computation

The program orders all possible new sites by the number of old pairs they block, with lexicographic coordinate order for ties. A site incident with more than $r$ disjoint blocker pairs cannot be chosen. The recursion visits increasing subsequences of this fixed ordering. It keeps a set of deletions already made and a list of future sites. Each future site carries the mask of old points on lines through that site and some chosen site.

At a node, temporarily adding a future site $q$ makes the union of its compulsory old sites and the existing deletion set compulsory. Each pair in $E_q$ still intact then costs at least one further deletion. Disjointness makes this an exact cost for inserting $q$ alone. A cost above $r$ excludes that site at this node and all descendants. When committing to $q$, branch over the two endpoint choices for each intact pair. More old points can be deleted as later sites require. Every solution has a surviving branch at each stage, since an endpoint in the target deletion set can always be chosen. The program also rejects any third added site that would lie on a line through two already chosen ones.

If the number of chosen sites plus all remaining possible insertions cannot exceed the current required deletions, no branch can increase the size. A second such test uses the precise deletion cost of the next selected site. All bounds in the search are deterministic integer comparisons. For the equal-size test, ties also count as success after the first insertion. The pruning inequalities are adjusted accordingly. On the Zhuang coordinates this test visited 40,642,818 recursive states at radius ten and 253,072,627 at radius eleven. It exhausted every branch. The strict improvement test visited 38,908,917 states at radius ten and 241,754,175 at radius eleven, exhausting both. The strict test returned the same negative result on Nishida's independently ordered coordinates. Equivariance under cube symmetries yields the theorem for the whole orbit.

## Small-radius check by independent enumeration

For each outside site, `verify.py` enumerates every old deletion set of size $r\le4$ that meets its disjoint blocker pairs. For each pair there are three disjoint choices, delete only the first endpoint, only the second, or both. Remaining deletions are chosen outside all pairs. A combinatorial ranking stores a counter for each deletion set. Its count is the number of outside sites individually addable, which bounds the number addable simultaneously.

| Old points deleted | Deletion sets tested | Maximum individually addable outside sites |
|---:|---:|---:|
| 0 | 1 | 0 |
| 1 | 74 | 0 |
| 2 | 2,701 | 1 |
| 3 | 64,824 | 2 |
| 4 | 1,150,626 | 3 |

Across the 269 empty sites each has at least two blocker pairs. Exactly three have two, fourteen have three, and forty-three have four. The maximum is thirteen, attained once.

## Direct searches for a larger set

Two runs of the local search used 75 points and six million updates each. The objective was the sum, over maximal grid lines of length at least three, of the positive excess over two selected points. The best excess was 2 in each run. A separate feasibility search imposed the diagonal reflection of the published witness, sampled compulsory orbits and gave 40 mixed-integer models up to two seconds apiece. No 75-point configuration was produced. The local isolation theorem uses the exhaustive enumeration above. The optimum at 75 points or beyond remains open.

## Reproduction

The small case checker requires Python 3. The exhaustive program and the optional local search require a C++17 compiler with unsigned 128-bit integer support. The full radius can take several minutes depending on hardware.

```sh
python3 -I -B verify.py
python3 -I -B subgroups.py --min-order 6
c++ -O3 -std=c++17 neighborhood.cpp -o neighborhood
./neighborhood zhuang74.txt 11 --allow-equal
./neighborhood zhuang74.txt 11
c++ -O3 -std=c++17 search.cpp -o search
./search nishida74.txt 1743 6000000
./search zhuang74.txt 8123 6000000
```

The compiled orbit solver replays all classes down to order four with `c++ -O3 -std=c++17 orbit_search.cpp -o orbit_search` followed by `python3 -I -B subgroups.py --min-order 4 --executable ./orbit_search`. The two implementations produce identical search trees on their shared test cases.

The exhaustive exchange checker returns code 0 on exhaustion and 10 on finding a witness, which it prints on standard output. The local search returns code 1 when its step budget is exhausted. The mixed-integer search requires NumPy and SciPy and runs with `python3 reflection_search.py`. Its time-limited output depends on the machine and solver version.

Yusuke Saito · 11 December 2026 · OpenAI Codex assisted with the algorithms, calculations and manuscript. Unrefereed.
