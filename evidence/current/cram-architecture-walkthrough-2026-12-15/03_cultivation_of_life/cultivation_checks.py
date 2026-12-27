#!/usr/bin/env python3
"""Exact checks on the checkable mathematics of "On the Cultivation of Life" (March 2026).

Exact integers and exact rationals only (fractions.Fraction). No floats, no modular
powers, no reconstruction of anything. Nothing here measures a living system: these
checks are on the algebra the paper states.

Run:  python3 -I cultivation_checks.py
"""
from fractions import Fraction
from itertools import combinations_with_replacement, combinations
from math import isqrt, gcd
from functools import reduce

checks = 0
mismatches = 0


def check(label, ok):
    global checks, mismatches
    checks += 1
    if not ok:
        mismatches += 1
    print(f"  [{'agrees' if ok else 'DIFFERS'}] {label}")


print("A. The nine-curvature relation (sum k)^2 = 7 * (sum k^2)")
k0 = (1, 1, 1, 1, 1, 1, 2, 3, 3)
print(f"  simplest tuple in the paper: {k0}: sum = {sum(k0)}, sum of squares = {sum(x*x for x in k0)}, "
      f"{sum(k0)}^2 = {sum(k0)**2}, 7 * {sum(x*x for x in k0)} = {7*sum(x*x for x in k0)}")
check("paper's simplest tuple satisfies the relation", sum(k0) ** 2 == 7 * sum(x * x for x in k0))


def solutions(N):
    """All nondecreasing 9-tuples of positive integers, largest entry <= N, satisfying the relation.
    The ninth (largest) entry is read from the quadratic 6k^2 - 2Sk + (7Q - S^2) = 0."""
    out = []
    for t in combinations_with_replacement(range(1, N + 1), 8):
        S = sum(t)
        Q = sum(x * x for x in t)
        D = 7 * (S * S - 6 * Q)
        if D < 0:
            continue
        r = isqrt(D)
        if r * r != D:
            continue
        for num in {S + r, S - r}:
            if num % 6 == 0:
                k = num // 6
                if t[-1] <= k <= N:
                    out.append(t + (k,))
    return sorted(set(out))


print("  count of solutions by largest entry N (all, and those with gcd 1):")
by_N = {}
for N in range(1, 23):
    sol = solutions(N)
    prim = [s for s in sol if reduce(gcd, s) == 1]
    by_N[N] = (len(sol), len(prim))
    print(f"    N = {N:2d}: all = {len(sol):5d}   gcd 1 = {len(prim):5d}")
hit = [(N, c) for N, c in by_N.items() if 682 in c]
print(f"  bounds at which the paper's count 682 appears: {hit if hit else 'none for N <= 22 under these two counts'}")
print("  (also tried: bound on the sum, bound on the sum of squares, zero curvature allowed: 682 does not appear; the paper does not state its search bound)")

print("\nB. Reading one curvature back from the other eight")
sol12 = solutions(12)
first5 = sorted(sol12, key=lambda s: (sum(s), s))[:5]
recovered = 0
total = 0
other_int = other_same = other_frac = 0
for s in first5:
    for j in range(9):
        total += 1
        S = sum(s) - s[j]
        Q = sum(x * x for x in s) - s[j] * s[j]
        D = 7 * (S * S - 6 * Q)
        r = isqrt(D)
        assert r * r == D
        roots = {Fraction(S + r, 6), Fraction(S - r, 6)}
        if Fraction(s[j]) in roots:
            recovered += 1
        other = Fraction(S, 3) - s[j]          # the second root: k' = S/3 - k
        assert other in roots
        if other == s[j]:
            other_same += 1
        elif other.denominator == 1:
            other_int += 1
        else:
            other_frac += 1
print(f"  first five solutions by sum: {first5}")
print(f"  original curvature is a root of the quadratic in {recovered} of {total} cases")
check("45 of 45 read-backs recover the original curvature (the paper's count)", recovered == 45 and total == 45)
print(f"  the quadratic's second root k' = S/3 - k, over the same 45 cases: equal to k in {other_same}, "
      f"another integer in {other_int}, a fraction with denominator 3 in {other_frac}")
for j, lab in ((0, "a 1"), (6, "the 2"), (8, "a 3")):
    S = sum(k0) - k0[j]
    print(f"    on {k0}: take out {lab}: other eight sum to {S}, second root = {S}/3 - {k0[j]} = {Fraction(S,3) - k0[j]}")
print("  when do the two roots coincide? exactly when the other eight satisfy the same relation one dimension down:")
same = 0
down = 0
for s in first5:
    for j in range(9):
        S = sum(s) - s[j]
        Q = sum(x * x for x in s) - s[j] * s[j]
        coincide = (Fraction(S, 3) - s[j] == s[j])
        one_down = (S * S == 6 * Q)
        same += coincide
        down += one_down
        assert coincide == one_down
check(f"roots coincide in {same} cases and the eight others satisfy (sum)^2 = 6 * (sum of squares) in the same {down} cases", same == down == 7)
S = sum(k0) - 2; Q = sum(x * x for x in k0) - 4
print(f"    example: {k0} without the 2: sum = {S}, sum of squares = {Q}, {S}^2 = {S*S} = 6 * {Q}")

print("\nC. Repeating the reflection k' = 2S/(n-1) - k in dimension n: does the family of spheres stay non-overlapping?")
print("   Spheres are exact rational vectors on a starting set of n+2 mutually tangent spheres.")
print("   Product p(u,w): p = 1 same sphere, p = -1 tangent, p < -1 apart, -1 < p < 1 the two spheres cross.")


def gram(u, w):
    # Gram matrix of a mutually tangent set: 1 on the diagonal, -1 off it  =>  p = 2 u.w - (sum u)(sum w)
    return 2 * sum(a * b for a, b in zip(u, w)) - sum(u) * sum(w)


def alternate(n, steps):
    m = n + 2
    c = Fraction(2, n - 1)
    cfg = [tuple(Fraction(int(i == j)) for i in range(m)) for j in range(m)]
    seen = [cfg[0], cfg[1]]
    first_cross = None
    worst = None
    for step in range(1, steps + 1):
        j = (step - 1) % 2            # reflect slot 0, then slot 1, then slot 0, ...
        T = [sum(cfg[i][x] for i in range(m) if i != j) for x in range(m)]
        new = tuple(-cfg[j][x] + c * T[x] for x in range(m))
        assert gram(new, new) == 1
        assert all(gram(new, cfg[i]) == -1 for i in range(m) if i != j)
        cfg[j] = new
        for old in seen:
            if old == new:
                continue
            p = gram(new, old)
            if worst is None or p > worst[0]:
                worst = (p, step)
            if -1 < p < 1 and first_cross is None:
                first_cross = (step, p)
        if new not in seen:
            seen.append(new)
    return first_cross, worst, len(seen)


results = {}
for n in (2, 3, 4, 5, 6, 7):
    fc, worst, count = alternate(n, 12)
    results[n] = fc
    if fc is None:
        print(f"   n = {n}: 12 alternating reflections, {count} distinct spheres, largest product between distinct spheres = {worst[0]}: no two cross")
    else:
        print(f"   n = {n}: two spheres cross at reflection {fc[0]}: product = {fc[1]} (strictly between -1 and 1)")
check("n = 2 (circles): no crossing", results[2] is None)
check("n = 3 (spheres): no crossing", results[3] is None)
check("n = 7: two spheres of the repeated construction cross", results[7] is not None)

print("\nD. Squares among the Safe Basis lanes 3, 5, 7, 11, 13 (by listing the squares, no powers)")
P = (3, 5, 7, 11, 13)
squares = {p: sorted({(x * x) % p for x in range(1, p)}) for p in P}
for p in P:
    print(f"   nonzero squares mod {p}: {squares[p]}")


def sym(a, p):
    return 1 if (a % p) in squares[p] else -1


both, neither, one_way = [], [], []
for p, q in combinations(P, 2):
    a, b = sym(p, q), sym(q, p)
    (both if (a, b) == (1, 1) else neither if (a, b) == (-1, -1) else one_way).append((p, q, a, b))
print(f"   each a square of the other: {[(p,q) for p,q,_,_ in both]}")
print(f"   neither a square of the other: {[(p,q) for p,q,_,_ in neither]}")
print(f"   one way only: {[(p,q) for p,q,_,_ in one_way]}")
check("census 2 + 5 + 3 = 10 pairs (the paper's V9)", (len(both), len(neither), len(one_way)) == (2, 5, 3))
check("the two mutual pairs are (3,13) and (5,11)", [(p, q) for p, q, _, _ in both] == [(3, 13), (5, 11)])
check("the three one-way pairs are (3,7), (3,11), (7,11)", [(p, q) for p, q, _, _ in one_way] == [(3, 7), (3, 11), (7, 11)])
arrows_sq = [(p, q) if a == 1 else (q, p) for p, q, a, b in one_way]      # p -> q when p is a square mod q
arrows_non = [(q, p) for p, q in arrows_sq]
print(f"   arrow 'p -> q when p is a square mod q':     {arrows_sq}")
print(f"   arrow 'p -> q when p is not a square mod q': {arrows_non}")
def is_cycle(ar):
    outdeg = {}
    for a, b in ar:
        outdeg[a] = outdeg.get(a, 0) + 1
    return sorted(outdeg.values()) == [1, 1, 1]
check("under either reading the three arrows form a closed cycle, each lane with one arrow out and one in", is_cycle(arrows_sq) and is_cycle(arrows_non))
check("the paper's arrows 3 -> 7 and 7 -> 11 are both in the second reading", (3, 7) in arrows_non and (7, 11) in arrows_non)
check("in that same reading the third arrow is 11 -> 3", (11, 3) in arrows_non)

print("\nE. Two readings of one shared source, two settings each (the entanglement point in his message)")
best = 0
for a0 in (1, -1):
    for a1 in (1, -1):
        for b0 in (1, -1):
            for b1 in (1, -1):
                S = a0 * b0 + a0 * b1 + a1 * b0 - a1 * b1
                best = max(best, abs(S))
print(f"   largest value of |a0*b0 + a0*b1 + a1*b0 - a1*b1| over all 16 fixed answer sheets: {best}")
check("fixed answers read from one shared source give at most 2", best == 2)
print("   laboratory measurements on entangled pairs report values above 2; quantum mechanics allows up to 2*sqrt(2)")
print("   (from what I know of the literature: Aspect 1982, and the 2015 experiments by Hensen, Giustina and Shalm; not opened today)")

print(f"\nTOTAL checks = {checks}, mismatches = {mismatches}")
