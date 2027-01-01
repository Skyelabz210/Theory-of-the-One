import time
from itertools import compress
from math import isqrt, gcd
from fractions import Fraction
from collections import Counter
t0 = time.time()
def sieve(n):
    sv = bytearray(b"\x01") * (n + 1); sv[0] = sv[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sv[i]: sv[i*i::i] = bytes(len(range(i*i, n + 1, i)))
    return sv
SQ0 = sorted({x*x % 37 for x in range(37)})
print("SQ0", SQ0)
def predicted(g, spokes, with_exc, pairs37):
    cells = set()
    for r in spokes:
        for q in SQ0:
            K = ((r + g*g) - q) % 37
            if K == r % 37:
                continue
            cells.add((r, K))
    exc = set()
    for (p, pp) in pairs37:
        X = p*pp
        exc.add((X % 36, (X // 36) % 37))
    return cells, exc
for N in (10**7, 10**8):
    sv = sieve(N)
    primes = list(compress(range(N + 1), sv))
    print("N", N, "pi", len(primes), round(time.time() - t0, 1))
    for g in (1, 2, 3):
        pairs = [p for p in primes if p >= 5 and p + 2*g <= N and sv[p + 2*g]]
        obs = Counter()
        for p in pairs:
            X = p*(p + 2*g)
            obs[(X % 36, (X // 36) % 37)] += 1
        spokes = sorted({r for (r, K) in obs})
        p37 = [(p, p + 2*g) for p in pairs if p == 37 or p + 2*g == 37]
        cells, exc = predicted(g, spokes, True, p37)
        full = cells | exc
        print(" g", g, "pairs", len(pairs), "spokes", spokes, "cells obs", len(obs), "pred (no exc)", len(cells), "with exc", len(full), "equal:", set(obs) == full, "pairs with 37:", p37)
        if N == 10**7:
            for r in spokes:
                print("   spoke", r, "obs K:", sorted(K for (rr, K) in obs if rr == r), "exceptions:", sorted(K for (rr, K) in exc if rr == r))
            # check the K formula per pair
            bad = 0
            for p in pairs:
                X = p*(p + 2*g); m = p + g
                r = X % 36; K = X // 36
                if (K - ((r + g*g) - m*m)) % 37: bad += 1
            print("   K formula failures:", bad)
    # ordinary prime ratios etc only at 1e7
    if N == 10**7:
        # detector on twin: spoke 35 candidate cells (K != 35): 36; occupied 18
        tw = [p for p in primes if p >= 5 and p + 2 <= N and sv[p + 2] and p % 6 == 5]
        occ = {((p*(p+2)) // 36) % 37 for p in tw}
        print("twin detector: candidate cells at spoke 35 (K != 35):", 36, "occupied", len(occ), "empty", 36 - len(occ))
        cell = Counter((p % 36, (p // 36) % 37) for p in primes if p > 37)
        print("ordinary: candidate cells 432, occupied", len(cell), "empty", 432 - len(cell))
        n = sum(cell.values())
        print("n", n, "(a-b)^2 <= 9n:", (332526 - 332041)**2, 9*n)
    del sv, primes
print("time", round(time.time() - t0, 1))
