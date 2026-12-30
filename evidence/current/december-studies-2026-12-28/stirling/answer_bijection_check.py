#!/usr/bin/env python3
"""Reading note: status words here are not verdicts. Every result stays active.
Checks the bijective proof in ANSWER.md on every set partition of {1..n}, n <= 10:
for each partition, the 'open-block count' sequence (i_1..i_{n-k}) seen by the
non-leader elements is weakly increasing in {1..k}, every such sequence occurs,
and exactly prod(i_j) partitions give each sequence."""
import itertools
from collections import Counter
def partitions(n):
    def rec(i, blocks):
        if i > n:
            yield [list(b) for b in blocks]; return
        for b in blocks:
            b.append(i); yield from rec(i + 1, blocks); b.pop()
        blocks.append([i]); yield from rec(i + 1, blocks); blocks.pop()
    yield from rec(1, [])
total = 0
for n in range(1, 11):
    fib = Counter()
    for P in partitions(n):
        leaders = {min(b) for b in P}
        k, opened, seq = len(P), 0, []
        for x in range(1, n + 1):
            if x in leaders: opened += 1
            else: seq.append(opened)
        fib[(k, tuple(seq))] += 1
    for k in range(1, n + 1):
        for sel in itertools.combinations_with_replacement(range(1, k + 1), n - k):
            prod = 1
            for t in sel: prod *= t
            assert fib.get((k, sel), 0) == prod, (n, k, sel)
            total += 1
    assert all(len(s) == 0 or (list(s) == sorted(s) and 1 <= s[0] and s[-1] <= k) for (k, s) in fib)
print(f"all (n, k, selection) fibres checked for n <= 10: {total} fibres, each of size prod(i_j)")
