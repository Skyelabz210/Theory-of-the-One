"""Oracle-fidelity checks of nt.py against independent definitions (this is a test of my own helpers, not of the repo)."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
from fractions import Fraction
from nt import *

P = primes_upto(2000)
assert len(P) == 303 and P[:6] == [2, 3, 5, 7, 11, 13] and P[-1] == 1999
# Jacobi/Legendre against Euler's criterion (independent oracle)
bad = 0
for p in P[1:120]:
    for a in range(0, p):
        e = pow(a, (p - 1) // 2, p)
        e = -1 if e == p - 1 else e
        if jacobi(a, p) != e:
            bad += 1
assert bad == 0, bad
# Kronecker (a/2) on the standard values and multiplicativity in the bottom entry
assert [kronecker(a, 2) for a in (1, 3, 5, 7, 9, 11, 13, 15)] == [1, -1, -1, 1, 1, -1, -1, 1]
for a in range(-30, 31):
    for n in (3, 5, 7, 8, 12, 15, 20, 21, 40):
        m = 1
        # factor n = 2^v * odd and compare with product over prime factors
        x, f = n, []
        d = 2
        while x > 1:
            while x % d == 0:
                f.append(d); x //= d
            d += 1
        prod = 1
        for q in f:
            prod *= kronecker(a, q)
        assert kronecker(a, n) == prod, (a, n)
# quadratic reciprocity for odd primes
for p in P[1:60]:
    for q in P[1:60]:
        if p != q:
            assert jacobi(p, q) * jacobi(q, p) == (-1) ** (((p - 1) // 2) * ((q - 1) // 2))
# Fisher exact: known table
assert fisher_two_sided(3, 1, 1, 3) == Fraction(34, 70)
assert fisher_two_sided(0, 5, 5, 0) == Fraction(2, 252)
# star numbers and the bright/dark split of S6
assert [star(n) for n in range(1, 6)] == [1, 13, 37, 73, 121]
bright = [p for p in P if divides_some_star(p)]
dark = [p for p in P if not divides_some_star(p)]
assert [p for p in (2, 3, 5, 7, 11, 13) if p in dark] == [2, 3, 5, 7] and [p for p in (2, 3, 5, 7, 11, 13) if p in bright] == [11, 13]
assert all(p % 12 in (1, 11) for p in bright), "bright primes must be +-1 mod 12"
assert all((p % 12 in (1, 11)) == (p in bright) for p in P if p > 3)
print("nt.py oracle-fidelity checks: PASS (primes to 2000: %d, dark %d, bright %d)" % (len(P), len(dark), len(bright)))
