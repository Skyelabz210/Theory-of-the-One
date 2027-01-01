import time
from math import isqrt
from fractions import Fraction
from collections import Counter
t0 = time.time()
N = 10**8
sv = bytearray(b"\x01") * (N + 1); sv[0] = sv[1] = 0
for i in range(2, isqrt(N) + 1):
    if sv[i]: sv[i*i::i] = bytes(len(range(i*i, N + 1, i)))
print("sieve done", round(time.time() - t0, 1), "pi(1e8) =", sum(sv))
kmax = (N - 1)//6
a = sv[5::6]   # 6k-1 for k = 1..
b = sv[7::6]   # 6k+1 for k = 1..
n = min(len(a), len(b), kmax)
kc = Counter(); tot = 0
for k in range(1, n + 1):
    if a[k-1] and b[k-1]:
        kc[k % 37] += 1; tot += 1
print("twin pairs (6k-1, 6k+1) up to 1e8:", tot, " time", round(time.time() - t0, 1))
classes = [c for c in range(37) if c not in (6, 31)]
exp = Fraction(tot, 35)
chi = sum((Fraction(kc[c]) - exp)**2 / exp for c in classes)
print("forbidden", kc[6], kc[31], " chi2", float(chi), chi <= Fraction(261, 4), " min/max", min(kc[c] for c in classes), max(kc[c] for c in classes))
ph = Counter()
for c in range(37): ph[(c*c - 1) % 37] += kc[c]
print("phases", len(ph), "phase36", ph[36], "two-root min/max", min(v for q, v in ph.items() if q != 36), max(v for q, v in ph.items() if q != 36))
print("last pair index check: b len", len(b), "kmax", kmax)
