# pilot for the CY7 numbers that were not yet printed (10^7 sieve, exact integers); the one float use is the Wilson-Hilferty remark, printed as an approximation only
import time
from itertools import compress
from math import isqrt, gcd
from fractions import Fraction
from collections import Counter
def sieve(n):
    sv = bytearray(b"\x01") * (n + 1); sv[0] = sv[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sv[i]: sv[i*i::i] = bytes(len(range(i*i, n + 1, i)))
    return sv
N = 10**7
sv = sieve(N); primes = list(compress(range(N + 1), sv))
ord_p = [p for p in primes if p > 37]
cell = Counter((p % 36, (p // 36) % 37) for p in ord_p)
n = len(ord_p)
print("n", n, "cells", len(cell), "min", min(cell.values()), "max", max(cell.values()))
cells_rs = Counter((p % 36, p % 37) for p in ord_p)
print("(r,s) cells", len(cells_rs), "K identity failures:", sum(1 for p in ord_p if ((p % 36) - (p % 37) - (p // 36)) % 37))
exp = Fraction(n, 432)
chi = sum((Fraction(v) - exp) ** 2 / exp for v in cells_rs.values())
print("chi", chi, "approx", chi.numerator / chi.denominator, "per df", chi.numerator / chi.denominator / 431)
sq = {x * x % 37 for x in range(1, 37)}
res = sum(1 for p in ord_p if p % 37 in sq); non = n - res
print("residues", res, "non-residues", non, "(a-b)^2", (res - non) ** 2, "9n", 9 * n)
print("unit r check", all(gcd(p % 36, 6) == 1 for p in ord_p), "s nonzero", all(p % 37 for p in ord_p))
rc = Counter(p % 36 for p in ord_p); print("per r", sorted(rc.items()))
# twin/cousin K-phase intersection
SQ0 = sorted({x * x % 37 for x in range(37)})
tw = {((35 + 1 - q) % 37) for q in SQ0 if (35 + 1 - q) % 37 != 35}   # K = (r + g^2) - m^2 with g = 1, r = 35
co = {((5 + 4 - q) % 37) for q in SQ0 if (5 + 4 - q) % 37 != 5} | {5}
print("twin phases", sorted(tw), len(tw)); print("cousin phases (with 5)", sorted(co), len(co)); print("intersection", sorted(tw & co), len(tw & co))
# image sizes
for A in (7, 13, 19, 37):
    row = []
    for c in (2, 4, 6):
        full = {b * (b + c) % A for b in range(A)}
        zeros = [b for b in range(A) if b * (b + c) % A == 0]
        nz = {b * (b + c) % A for b in range(A) if b % A and (b + c) % A}
        row.append((c, len(full), zeros, len(nz)))
    full = {b * (2 * b + 1) % A for b in range(A)}
    zeros = [b for b in range(A) if b * (2 * b + 1) % A == 0]
    nz = {b * (2 * b + 1) % A for b in range(A) if b % A and (2 * b + 1) % A}
    print("A", A, row, "SG", (len(full), zeros, len(nz)), "linear 3b over b != 0:", len({3 * b % A for b in range(1, A)}))
# Wilson-Hilferty (approximation only)
df = 431; z = 3.0902323
print("WH 0.1% point for 431 df:", df * (1 - 2 / (9 * df) + z * (2 / (9 * df)) ** 0.5) ** 3)
