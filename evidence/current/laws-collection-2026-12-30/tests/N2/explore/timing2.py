# exploration only (timing); not part of the registered test
import time
from math import gcd
M = 30030
S6 = (2, 3, 5, 7, 11, 13)
# E_p by scanning multiples of M/p
E = {}
for p in S6:
    q = M // p
    E[p] = next(k * q for k in range(p) if (k * q) % p == 1)
print(E)
A = 242
d = gcd(M, A)
t0 = time.time()
det = {p: 0 for p in S6}
for X in range(M):
    s = X % A
    for p in S6:
        e = E[p]
        for delta in range(1, p):
            rp = (X + delta * e) % M
            if (s - rp) % d:
                det[p] += 1
print(det, "%.2fs for one sister over [0,30030)" % (time.time() - t0))
