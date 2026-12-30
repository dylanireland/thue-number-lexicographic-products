# Counterexamples to a lower bound for the Thue chromatic number of lexicographic products

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.11778](https://hexagonmath.org/2612.11778).

The word "couscous" says the same thing twice in a row. So do "hotshots" and the middle part of a b c b c a, which is
b c b c. In 1906 Axel Thue showed that with three letters one can write words of any length in which nothing is ever said
twice in a row.

The same question can be asked for networks. Give every point of a network a color. The coloring is called nonrepetitive if
nobody who walks through the network, without visiting a point twice, ever sees some colors and right after them the same
colors in the same order again. The least number of colors that makes this possible is the Thue chromatic number of the
network.

I. Peterin, J. Schreyer, E. Fecková Škrabuľáková and A. Taranenko [1] looked at what happens if every point of a network G is
replaced by a whole group of points, a copy of a second network H. Two points in different groups are connected if their
groups come from connected points of G. They conjectured that the new network, written G o H, needs at least

    pi(H) + (pi(G) - 1) * (number of points of H)

colors, where pi is the Thue chromatic number. The paper in this repository, [paper.tex](paper.tex), shows that this is not
true.

## The smallest example

Take a ring with seven places. It needs four colors. Now put two points on every place, and connect every point with the four
points on the two neighboring places. The two points on the same place are not connected. The conjecture says that this
network with 14 points needs at least 1 + 3 * 2 = 7 colors. But six are enough:

| place on the ring | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| colors of the two points | 6 6 | 1 2 | 3 4 | 5 5 | 1 2 | 5 5 | 3 4 |

Why does this work? Suppose somebody sees the same colors twice in a row. Then there are two walkers, one for the first half
of the walk and one for the second half, who see the same color at every moment and are at different points. If one of them
sees 1 or 2, the two are at the places 1 and 4. If one of them sees 3 or 4, they are at the places 2 and 6, and so on. From
the places 1 and 4 they cannot go on together to two places with a common color. From 2 and 6 they can only go to 3 and 5 and
back. So they never come close to each other. But the second walker starts where the first one stops, at a neighboring point.
Section 3.1 of the paper has the complete argument.

## What the paper shows

- For the ring with seven places the conjecture is wrong for every H with at least two points.
- If H is not complete, it is wrong for the rings with 7, 9, 10, 14 and 17 places and true for all other rings.
- It is true for every network G that needs at most three colors.
- For networks that need many colors almost nothing is left of it. For every number k and every small number e there is a
  network G such that replacing each of its points by k points, connected in any way, raises the number of colors by a
  factor of at most 1 + e.
- The last construction also answers a question of B. Keszegh, B. Patkós and X. Zhu [2] about a fractional version of the Thue
  chromatic number. The difference between the two numbers can be as large as one likes.

Still open: the rings with 9, 10, 14 and 17 places if H is a large complete network.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about half a minute. The last line has to be CONFIRMED.
The program knows only the rule for the colors. It tests the colorings of the paper, tries all colorings with fewer colors in
the smallest cases, and goes through all connected networks G with at most 6 points when H has two points. With the option
--seven it also goes through the 853 connected networks with 7 points, which takes about seven minutes.

    python3 second_check.py

This takes a few seconds. It shares no code with the first program. It walks through all 363,062 walks in the example above
one by one, and it computes the tables of the proof again. They are in table.json.

The programs only cover small cases. The general statements rest on the proofs in the paper, which do not use them.

## Earlier work

- The conjecture is Conjecture 2.5 in [1]. The authors proved it for all complete multipartite graphs G.
- Keszegh, Patkós and Zhu [2] introduced nonrepetitive colorings of these products and of the fractional version. The coloring
  used here for the ring with seven places and H = two connected points is in their paper, for another purpose.
- J. D. Currie [3] found the numbers for all rings.
- The random construction uses the chromatic number of Kneser graphs, a theorem of L. Lovász [4].

How the work was made is stated in the Acknowledgments of the paper.

1. I. Peterin, J. Schreyer, E. Fecková Škrabuľáková and A. Taranenko, [A note on the Thue chromatic number of lexicographic
   products of graphs](https://doi.org/10.7151/dmgt.2032), *Discussiones Mathematicae Graph Theory* 38 (2018), 635-643.
2. B. Keszegh, B. Patkós and X. Zhu, [Nonrepetitive colorings of lexicographic product of paths and other
   graphs](https://arxiv.org/abs/1210.5607), *Discrete Mathematics and Theoretical Computer Science* 16 (2014), no. 2, 97-110.
3. J. D. Currie, [There are ternary circular square-free words of length n for n >= 18](https://doi.org/10.37236/1671),
   *Electronic Journal of Combinatorics* 9 (2002), N10.
4. L. Lovász, [Kneser's conjecture, chromatic number, and homotopy](https://doi.org/10.1016/0097-3165(78)90022-5), *Journal of
   Combinatorial Theory, Series A* 25 (1978), 319-324.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this
work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
