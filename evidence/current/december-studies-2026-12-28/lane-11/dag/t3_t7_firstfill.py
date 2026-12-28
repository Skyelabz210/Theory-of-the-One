# Reading note: status words here are check states, not verdicts. Every result stays active.
"""T3 -> T7. Exact first-fill primes for every combination of odd primes drawn from S8,
sieve ceiling N = 30,000,000. Integers only (numpy int64 residues, exact)."""
import numpy as np
from itertools import combinations
from math import prod, isqrt
N = 30_000_000
s = np.ones(N + 1, dtype=bool); s[:2] = False
for i in range(2, isqrt(N) + 1):
    if s[i]: s[i*i::i] = False
P = np.nonzero(s)[0].astype(np.int64)
print("pi(N) =", len(P), " N =", N)
for h in (500_000, 5_000_000, 30_000_000):
    print(f"  pi({h}) = {int(np.searchsorted(P, h, side='right'))}")
ODD = (3, 5, 7, 11, 13, 17, 19)
rows = []
for k in range(2, 8):
    for c in combinations(ODD, k):
        M = prod(c); phi = prod(p - 1 for p in c)
        Q = P[M % P != 0]                      # primes not dividing M
        r = Q % M
        u, first = np.unique(r, return_index=True)
        occ = len(u)
        fill = int(Q[first.max()]) if occ == phi else None
        occ500 = len(np.unique(r[Q <= 500_000])); occ5m = len(np.unique(r[Q <= 5_000_000]))
        rows.append((c, M, phi, occ500, occ5m, occ, fill))
def tag(c): return "x".join(map(str, c))
print("\ncombo | M | phi | occupied<=500k | occupied<=5M | occupied<=30M | first-fill prime")
for c, M, phi, a, b, o, f in rows:
    print(f"{tag(c)} | {M} | {phi} | {a} | {b} | {o} | {f if f else 'not yet at 30M'}")
print("\nS6-only combos (no 17, no 19): all filled =",
      all(f for c,_,_,_,_,_,f in rows if 17 not in c and 19 not in c))
for target in [(3,5,7,11,13,17),(3,5,7,11,13,17,19),(5,7,11,13,17)]:
    r = [x for x in rows if x[0] == target][0]
    print("target", tag(target), "phi", r[2], "occupied at 30M", r[5], "empty", r[2]-r[5], "first fill", r[6])
