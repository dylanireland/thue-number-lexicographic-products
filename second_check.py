#!/usr/bin/env python3
"""Second program for the paper "Counterexamples to a lower bound for the Thue chromatic number of lexicographic products".

It shares no code with verify.py and uses other methods: it walks through all paths one by one, it computes the classes of
states that are printed in the paper (file table.json) and tests the conditions of Lemma 6, and it proves the lower bounds
with a list of forbidden patterns for short paths.

Python 3.8 or later, no packages. The last line is CONFIRMED, otherwise the program stops with an error.
"""
import itertools
import json
import os
import random


def blow_up(m, n, complete):
    """Neighbors in C_m o K_n (complete) or C_m o E_n. The vertices of layer i are n*i, ..., n*i+n-1."""
    N = m * n
    return [[w for w in range(N) if w != v and ((v // n - w // n) % m in (1, m - 1) or complete and v // n == w // n)]
            for v in range(N)]


def walk_all_paths(nbrs, color):
    """Walk through all paths. Return their number (read in both directions) and the number of repetitions."""
    found = [0, 0]
    used = [False] * len(nbrs)
    path = []

    def step(v):
        used[v] = True
        path.append(color[v])
        found[0] += 1
        k = len(path)
        if not k & 1 and path[:k // 2] == path[k // 2:]:
            found[1] += 1
        for w in nbrs[v]:
            if not used[w]:
                step(w)
        path.pop()
        used[v] = False
    for v in range(len(nbrs)):
        step(v)
    return tuple(found)


# 1. all paths of the two smallest products
letters = {'A': '12', 'B': '34', 'P': '55', 'Q': '66'}
figure = ''.join(letters[x] for x in 'QABPAPB')
paths, reps = walk_all_paths(blow_up(7, 2, False), figure)
assert reps == 0 and len(set(figure)) == 6
print('C_7 with doubled vertices, colors %s: %d paths in both directions, no repetition' % (figure, paths))
pairs = '12341756342657'
paths2, reps = walk_all_paths(blow_up(7, 2, True), pairs)
assert reps == 0 and len(set(pairs)) == 7
print('C_7 o K_2, colors %s: %d paths in both directions, no repetition' % (pairs, paths2))
broken = figure[:12] + '12'
assert walk_all_paths(blow_up(7, 2, False), broken)[1] > 0      # the test does find repetitions
nine = '331235441234551245'
assert len(set(nine)) == 5


def halves(nbrs, color):
    """Is there a repetition? All paths up to half the size are collected by their colors, then two disjoint ones are joined."""
    N = len(nbrs)
    level = [((v,), color[v]) for v in range(N)]
    size = 1
    while level:
        groups = {}
        for p, word in level:
            groups.setdefault(word, []).append(p)
        for group in groups.values():
            starts = {}
            for p in group:
                starts.setdefault(p[0], []).append(set(p))
            for p in group:
                s = set(p)
                for w in nbrs[p[-1]]:
                    if w in starts and any(not s & q for q in starts[w]):
                        return True
        size += 1
        if 2 * size > N:
            return False
        count = {}
        for v in range(N):
            count[color[v]] = count.get(color[v], 0) + 1
        nxt = []
        for p, word in level:                 # a color that occurs c times in a half needs 2c vertices
            for w in nbrs[p[-1]]:
                if w not in p and 2 * (word.count(color[w]) + 1) <= count[color[w]]:
                    nxt.append((p + (w,), word + color[w]))
        level = nxt
    return False


assert not halves(blow_up(7, 2, False), figure) and halves(blow_up(7, 2, False), broken)
assert not halves(blow_up(7, 2, True), pairs)
assert not halves(blow_up(9, 2, False), nine)
print('the same with halves of paths; C_9 with doubled vertices, 5 colors %s: no repetition' % nine)


# 2. the classes of states in the paper
def classes(states, near):
    left, result = set(states), []
    while left:
        todo = [left.pop()]
        cls = set(todo)
        while todo:
            u, v = todo.pop()
            for s in [s for s in left if near(u, s[0]) and near(v, s[1])]:
                left.remove(s)
                cls.add(s)
                todo.append(s)
        result.append(frozenset(cls))
    return result


def lemma6(cls_list, near):
    for cls in cls_list:
        if len(cls) == 1 and min(cls)[0] == min(cls)[1]:
            continue
        if any(near(u, y) for u, _ in cls for _, y in cls):
            return False
    return True


def on_cycle(m):
    return lambda a, b: (a - b) % m in (0, 1, m - 1)


table = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'table.json'), encoding='utf-8'))
for m, row in table['words'].items():
    m, word = int(m), row['word']
    assert len(word) == m and all(word[i] != word[i - 1] for i in range(m))
    assert all({word[i - 1], word[(i + 1) % m]} == {'A', 'B'} for i in range(m) if word[i] in 'PQ')
    states = [(u, v) for u in range(m) for v in range(m) if word[u] == word[v] and (u != v or word[u] in 'PQ')]
    result = classes(states, on_cycle(m))
    assert lemma6(result, on_cycle(m))
    printed = [frozenset(map(tuple, c)) for c in row['classes']]
    printed += [frozenset((v, u) for u, v in c) for c in printed]
    printed += [frozenset([(u, u)]) for u in range(m) if word[u] in 'PQ']
    assert len(printed) == len(set(printed)) and set(printed) == set(result)
print('the words and the classes of states for the cycles of length 7, 9, 10, 14, 17 are as printed, Lemma 6 applies')
layers = [set(s) for s in table['sets']['layers']]
states = [(u, v) for u in range(7) for v in range(7) if u != v and layers[u] & layers[v]]
result = classes(states, on_cycle(7))
printed = [frozenset(map(tuple, c)) for c in table['sets']['classes']]
printed += [frozenset((v, u) for u, v in c) for c in printed]
assert set(printed) == set(result) and lemma6(result, on_cycle(7))
assert [set(int(c) for c in pairs[2 * i:2 * i + 2]) for i in range(7)] == layers
print('the seven sets X_1, ..., X_7: the four classes are as printed, Lemma 6 applies')
for n in range(2, 60):
    h = n // 2
    size = [0] + ([h] * 7 if n % 2 == 0 else [h + 1, h, h + 1, h, h + 1, h + 1, h])
    assert all(sum(size[i] for i in s) >= n for s in layers) and sum(size) == -(-7 * n // 2) < 4 * n
no_word = 0
for word in itertools.product('ABPQ', repeat=5):
    states = [(u, v) for u in range(5) for v in range(5) if word[u] == word[v] and (u != v or word[u] in 'PQ')]
    if all(word[i] != word[i - 1] for i in range(5)):
        no_word += lemma6(classes(states, on_cycle(5)), on_cycle(5))
assert no_word == 0
print('the sizes of the seven sets are right for n < 60; for C_5 no word over A, B, P, Q passes the test')


# 3. lower bounds: short paths alone exclude smaller numbers of colors
def impossible(nbrs, k, longest):
    """True if no coloring with k colors avoids the repetitions with at most 'longest' vertices."""
    N = len(nbrs)
    patterns = [set() for _ in range(N)]      # patterns[v]: sets of pairs {x_i, y_i} whose largest vertex is v

    def grow(path):
        size = len(path)
        if size % 2 == 0:
            m = size // 2
            pat = frozenset((min(path[i], path[i + m]), max(path[i], path[i + m])) for i in range(m))
            patterns[max(path)].add(pat)
        if size < longest:
            for w in nbrs[path[-1]]:
                if w not in path:
                    grow(path + (w,))
    for v in range(N):
        grow((v,))
    minimal = [sorted((p for p in pats if not any(q < p for q in pats)), key=len) for pats in patterns]
    color = [0] * N

    def fill(v, used):
        if v == N:
            return False
        for c in range(min(k, used + 1)):
            color[v] = c
            if any(all(color[a] == color[b] for a, b in pat) for pat in minimal[v]):
                continue
            if not fill(v + 1, max(used, c + 1)):
                return False
        return True
    return fill(0, 0)


assert impossible(blow_up(7, 1, False), 3, 6)
assert impossible(blow_up(7, 2, False), 5, 6) and impossible(blow_up(7, 2, True), 6, 6)
assert impossible(blow_up(5, 2, False), 6, 4) and impossible(blow_up(5, 2, True), 7, 4)
assert not impossible(blow_up(7, 2, False), 6, 6)
print('paths with at most 6 vertices show pi(C_7) >= 4, pi(C_7 o E_2) >= 6, pi(C_7 o K_2) >= 7; for C_5 instead: 7 and 8')

# 4. the random construction with Lemma 6: every state is alone in its class
rng = random.Random(7)
for t, k, N in ((5, 2, 4), (6, 2, 4), (7, 2, 3), (6, 3, 3), (7, 3, 3)):
    sets = list(itertools.combinations(range(t), k))
    for _ in range(3):
        join = {}
        for i in range(N):
            for h in range(i):
                a = rng.choice(sets)
                join[h, i] = (a, rng.choice([b for b in sets if not set(a) & set(b)]))

        def near(x, y):
            if x[0] == y[0]:
                return x[1] == y[1]
            lo, hi = sorted((x, y))
            return hi[1] in join[lo[0], hi[0]]
        for i in range(N):                    # a state linked with another one would be a pair of steps to another group
            for a, b in itertools.permutations(sets, 2):
                if set(a) & set(b):
                    assert not near((i, a), (i, b))
                    for j in range(N):
                        if j != i:
                            to = [c for c in sets if near((i, a), (j, c))]
                            to2 = [c for c in sets if near((i, b), (j, c))]
                            assert not any(c != d and set(c) & set(d) for c in to for d in to2)
print('random construction: for 15 graphs G every state is alone in its class, so tN colors are enough')
print('CONFIRMED')
