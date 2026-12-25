#!/usr/bin/env python3
"""Checks for the paper "Counterexamples to a lower bound for the Thue chromatic number of lexicographic products".

Everything is tested from the definitions. A repetition is a path x_1 ... x_m y_1 ... y_m (different vertices, neighbors
in the path are adjacent) such that x_i and y_i have the same color for all i. A coloring without repetitions is called
nonrepetitive, and pi is the least number of colors in such a coloring.

Python 3.8 or later, no packages. The last line is CONFIRMED, otherwise the program stops with an error.
"""
import itertools
import random
import sys
import time

sys.setrecursionlimit(10000)
START = time.time()


def say(text):
    print('%5.1f s  %s' % (time.time() - START, text), flush=True)


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


# A graph is a list of bit masks: bit w of adj[v] is set if v and w are adjacent.
def graph(n, edges):
    adj = [0] * n
    for a, b in edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def cycle(m):
    return graph(m, [(i, (i + 1) % m) for i in range(m)])


def product(G, H):
    """The lexicographic product. The vertex (g, h) has the number g * |V(H)| + h."""
    n = len(H)
    layer = (1 << n) - 1
    return [sum(layer << (k * n) for k in bits(G[g])) | H[h] << (g * n) for g in range(len(G)) for h in range(n)]


def creates_repetition(adj, colors):
    """Is there a repetition among the vertices 0 ... len(colors)-1 that contains the last one of them?

    A repetition read backwards is a repetition too, so we may assume that the last vertex w is in the first half.
    Both halves are extended at the same time, first towards the beginning and then towards the end."""
    w = len(colors) - 1
    same = {}
    for v, c in enumerate(colors):
        same[c] = same.get(c, 0) | 1 << v
    colored = (1 << (w + 1)) - 1

    def forward(x, y, first_y, used):
        if adj[x] >> first_y & 1:
            return True
        for a in bits(adj[x] & colored & ~used):
            for b in bits(adj[y] & same[colors[a]] & ~used & ~(1 << a)):
                if forward(a, b, first_y, used | 1 << a | 1 << b):
                    return True
        return False

    def backward(x, y, last_x, last_y, used):
        if forward(last_x, last_y, y, used):
            return True
        for a in bits(adj[x] & colored & ~used):
            for b in bits(adj[y] & same[colors[a]] & ~used & ~(1 << a)):
                if backward(a, b, last_x, last_y, used | 1 << a | 1 << b):
                    return True
        return False

    return any(backward(w, y, w, y, 1 << w | 1 << y) for y in bits(same[colors[w]] & ~(1 << w)))


def nonrepetitive(adj, colors):
    assert len(colors) == len(adj)
    return not any(creates_repetition(adj, colors[:v + 1]) for v in range(len(colors)))


def search(adj, k):
    """A nonrepetitive coloring with at most k colors, or None. All colorings are tried, up to the names of the colors."""
    colors = []

    def go(used):
        if len(colors) == len(adj):
            return True
        for c in range(min(k, used + 1)):
            colors.append(c)
            if not creates_repetition(adj, colors) and go(max(used, c + 1)):
                return True
            colors.pop()
        return False
    return colors if go(0) else None


def thue(adj):
    k = 1
    while True:
        colors = search(adj, k)
        if colors is not None:
            return k, colors
        k += 1


def canonical(adj):
    """The least edge code over all orders of the vertices that respect a simple invariant."""
    n = len(adj)
    deg = [bin(a).count('1') for a in adj]
    inv = [(deg[v], sorted(deg[u] for u in bits(adj[v])), sum(bin(adj[v] & adj[u]).count('1') for u in bits(adj[v])))
           for v in range(n)]
    cells = [[v for v in range(n) if inv[v] == key] for key in sorted({repr(i): i for i in inv}.values())]
    best = None
    for parts in itertools.product(*(itertools.permutations(c) for c in cells)):
        order = [v for p in parts for v in p]
        place = {v: i for i, v in enumerate(order)}
        code = tuple(sorted(tuple(sorted((place[u], place[v]))) for v in range(n) for u in bits(adj[v]) if u < v))
        if best is None or code < best:
            best = code
    return best


def connected_graphs(n):
    """All connected graphs with n vertices up to isomorphism: add a vertex to those with n-1 vertices."""
    if n == 1:
        return [[0]]
    found = {}
    for old in connected_graphs(n - 1):
        for nb in range(1, 1 << (n - 1)):
            edges = [(u, v) for v in range(n - 1) for u in bits(old[v]) if u < v] + [(u, n - 1) for u in bits(nb)]
            G = graph(n, edges)
            found.setdefault(canonical(G), G)
    return list(found.values())


def all_graphs(n):
    pairs = list(itertools.combinations(range(n), 2))
    found = {}
    for m in range(len(pairs) + 1):
        for edges in itertools.combinations(pairs, m):
            G = graph(n, edges)
            found.setdefault(canonical(G), G)
    return list(found.values())


def color_by_word(word, H, p, inner):
    """Letters A, B: n colors, each used once. Letters P, Q: a copy of the coloring 'inner' of H with p colors."""
    return [(letter, h if letter in 'AB' else inner[h]) for letter in word for h in range(len(H))]


WORDS = {7: 'QABPAPB', 9: 'QABAPBPAB', 10: 'QAPBABPAPB', 14: 'QABAPBABPABAPB', 17: 'QABPABAPBPAQBPAPB'}

# 1. the cycles
values = {m: thue(cycle(m))[0] for m in range(3, 18)}
assert values == {m: 4 if m in (5, 7, 9, 10, 14, 17) else 3 for m in range(3, 18)}
say('pi(C_m) = 4 for m = 5, 7, 9, 10, 14, 17 and pi(C_m) = 3 for all other m from 3 to 17')

# 2. the theorem on C_7, for all graphs H with 2 to 4 vertices
SETS = [(1, 2), (3, 4), (1, 7), (5, 6), (3, 4), (2, 6), (5, 7)]
count = 0
for n in (2, 3, 4):
    for H in all_graphs(n):
        p, inner = thue(H)
        complete = all(H[h] | 1 << h == (1 << n) - 1 for h in range(n))
        assert (p == n) == complete
        G = product(cycle(7), H)
        colors = color_by_word(WORDS[7], H, p, inner)
        assert len(set(colors)) == 2 * n + 2 * p and nonrepetitive(G, colors)
        size = {i: n - n // 2 if i in (1, 3, 5, 6) else n // 2 for i in range(1, 8)}
        pools = [[(i, j) for i in s for j in range(size[i])] for s in SETS]
        assert all(len(pool) >= n for pool in pools) and sum(size.values()) == (7 * n + 1) // 2
        colors2 = [c for pool in pools for c in pool[:n]]
        assert len(set(colors2)) <= (7 * n + 1) // 2 and nonrepetitive(G, colors2)
        best = (7 * n + 1) // 2 if complete else 2 * n + 2 * p
        assert best < 3 * n + p
        count += 1
say('C_7 o H for the %d graphs H with 2 to 4 vertices: both colorings are nonrepetitive, fewer than 3n+pi(H) colors' % count)

# 3. exact values
E2, K2 = graph(2, []), graph(2, [(0, 1)])
for m, H, value in ((7, E2, 6), (7, K2, 7), (5, E2, 7), (5, K2, 8), (9, E2, 5)):
    G = product(cycle(m), H)
    assert search(G, value - 1) is None and search(G, value) is not None
say('exact values: pi(C_7 o E_2) = 6, pi(C_7 o K_2) = 7, pi(C_5 o E_2) = 7, pi(C_5 o K_2) = 8, pi(C_9 o E_2) = 5')

# 4. the words for the other cycles, H not complete
for m, word in WORDS.items():
    for n in (2, 3) if m < 14 else (2,):
        for H in all_graphs(n):
            p, inner = thue(H)
            if p < n:
                colors = color_by_word(word, H, p, inner)
                assert len(word) == m and len(set(colors)) == 2 * n + 2 * p < 3 * n + p
                assert nonrepetitive(product(cycle(m), H), colors)
say('the words for the cycles of length 7, 9, 10, 14, 17 give nonrepetitive colorings (H with 2 or 3 vertices, not complete)')

# 5. nine layers without edges inside, 2n+1 colors
for n in (2, 3, 4):
    colors = []
    for j in range(3):                                   # M_j, A_j, R_(j+1); the colors 0, 1, 2 of Z are z_0, z_1, z_2
        colors += [('Z', j)] * n + [('A', h) for h in range(n)] + [('Z', c) for c in range(n + 1) if c != (j + 1) % 3]
    assert len(set(colors)) == 2 * n + 1 and nonrepetitive(product(cycle(9), graph(n, [])), colors)
say('pi(C_9 o E_n) <= 2n+1 for n = 2, 3, 4')

# 6. small graphs G, |V(H)| = 2: all colorings with one color less than the conjecture asks for are tried.
# With the argument --seven the program also goes through all graphs G with 7 vertices, which takes about seven minutes.
SIX = ['03 04 14 15 25 26 36', '03 04 14 15 25 06 26 36', '03 14 05 25 35 16 26 46', '03 14 24 15 25 06 16 36',
       '03 14 05 25 06 16 36 46', '03 14 05 25 06 16 46']
six = [graph(7, [(int(e[0]), int(e[1])) for e in g.split()]) for g in SIX]
assert canonical(six[0]) == canonical(cycle(7)) and len({canonical(G) for G in six}) == 6
for G in six:
    assert thue(G)[0] == 4 and search(product(G, E2), 6) is not None
fails = {}
for n in range(2, 8 if '--seven' in sys.argv else 7):
    graphs = connected_graphs(n)
    assert len(graphs) == {2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853}[n]
    for G in graphs:
        p = thue(G)[0]
        for name, H, q in (('E_2', E2, 1), ('K_2', K2, 2)):
            if search(product(G, H), q + 2 * (p - 1) - 1) is not None:
                fails.setdefault((n, name), set()).add(canonical(G))
if '--seven' in sys.argv:
    assert fails == {(7, 'E_2'): {canonical(G) for G in six}, (7, 'K_2'): {canonical(cycle(7))}}
    say('G with 7 vertices, |V(H)| = 2: the inequality fails for exactly these six graphs if H = E_2, only for C_7 if H = K_2')
else:
    assert not fails
say('connected G with at most 6 vertices, |V(H)| = 2: the inequality is true; it fails for six graphs with 7 vertices, H = E_2')

# 7. the random construction: tN colors are enough for G o H
rng = random.Random(2026)
for t, k, N, runs in ((5, 2, 3, 6), (6, 2, 3, 3), (6, 3, 3, 2)):
    sets = [frozenset(c) for c in itertools.combinations(range(t), k)]
    kneser = [(a, b) for a, b in itertools.combinations(sets, 2) if not a & b]
    vertex = {(i, a): i * len(sets) + j for i in range(N) for j, a in enumerate(sets)}
    for run in range(runs):
        E = {(h, i): rng.choice(kneser) for i in range(N) for h in range(i)}
        G = graph(len(vertex), [(vertex[i, a], vertex[h, b]) for (h, i), pair in E.items() for a in pair for b in sets])
        for H in (graph(k, []), graph(k, list(itertools.combinations(range(k), 2)))):
            colors = [(i, s) for (i, a) in vertex for s in sorted(a)]
            assert len(set(colors)) == t * N and nonrepetitive(product(G, H), colors)
say('random construction: G o H is colored with tN colors without a repetition, for 11 graphs G, H empty or complete')
print('CONFIRMED')
