# exploration only (design time, not part of the registered run): Bernoulli, von Staudt-Clausen, D_n, dims
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import nt
from fractions import Fraction
from math import comb, gcd, lcm

t0 = time.time()
N = 120
B = [Fraction(0)] * (N + 1)
B[0] = Fraction(1)
for m in range(1, N + 1):
    s = sum(comb(m + 1, j) * B[j] for j in range(m))
    B[m] = -s / (m + 1)
print("B1", B[1], "B12", B[12], "B60 denom", B[60].denominator, "time", time.time() - t0)
P = nt.primes_upto(N + 2)
bad = 0
for n in range(2, N + 1, 2):
    D = [p for p in P if n % (p - 1) == 0]
    prod = 1
    for p in D:
        prod *= p
    if B[n].denominator != prod:
        bad += 1
    # VSC integrality
    tot = B[n] + sum(Fraction(1, p) for p in D)
    if tot.denominator != 1:
        bad += 1000
print("bad", bad)
print("D12", [p for p in P if 12 % (p - 1) == 0])
print("D60", [p for p in P if 60 % (p - 1) == 0])
S6 = (2, 3, 5, 7, 11, 13)
print("lcm", lcm(*[p - 1 for p in S6]))
print("2730 mod 11", 2730 % 11, "inv", pow(2730, -1, 11))
for n in range(2, 61, 2):
    D = [p for p in P if n % (p - 1) == 0]
    print(n, [p for p in S6 if p in D], D)
