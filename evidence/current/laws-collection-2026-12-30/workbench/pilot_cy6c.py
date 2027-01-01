import time
from math import isqrt, gcd
from fractions import Fraction
from collections import Counter
t0 = time.time()
def sieve(n):
    sv = bytearray(b"\x01") * (n + 1); sv[0] = sv[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sv[i]: sv[i*i::i] = bytes(len(range(i*i, n + 1, i)))
    return sv
# --- twin at 1e8, exact figures
N = 10**8
sv = sieve(N)
a = sv[5::6]; b = sv[7::6]
kmax = (N - 1)//6
kc = Counter(); tot = 0
for k in range(1, kmax + 1):
    if a[k-1] and b[k-1]:
        kc[k % 37] += 1; tot += 1
ph = Counter()
for c in range(37):
    if kc[c]: ph[(c*c - 1) % 37] += kc[c]
print("1e8: total", tot, "phases", len(ph), "phase36", ph[36], "kc[0]", kc[0], "two-root min/max", min(v for q, v in ph.items() if q != 36), max(v for q, v in ph.items() if q != 36))
classes = [c for c in range(37) if c not in (6, 31)]
exp = Fraction(tot, 35)
chi = sum((Fraction(kc[c]) - exp)**2 / exp for c in classes)
print("1e8 chi2 exact", chi, "<= 261/4:", chi <= Fraction(261, 4))
# N_allowed at 1e7 and 1e8 windows
for top in (10**7, 10**8):
    km = (top - 1)//6
    forb = sum(1 for c in (6, 31) for _ in [0])  # placeholder
    nallowed = sum(1 for k in range(1, km + 1) if k % 37 not in (6, 31))
    print("top", top, "k count", km, "allowed-class k:", nallowed)
# --- 1e7 items
N7 = 10**7
sv7 = sieve(N7)
cell = Counter()
for p in range(41, N7 + 1):
    if sv7[p]: cell[(p % 36, (p // 36) % 37)] += 1
tot7 = sum(cell.values())
exp7 = Fraction(tot7, 432)
chi7 = sum((Fraction(v) - exp7)**2 / exp7 for v in cell.values())
print("ordinary chi2 over 432 cells exact:", chi7, "~", float(chi7), " <= 540:", chi7 <= 540)
# the cell definition: (r, K mod 37) with r = p mod 36, K = p // 36; s = (r - K) mod 37 nonzero
bad = sum(1 for (r, K) in cell if gcd(r, 36) != 1 or (r - K) % 37 == 0)
print("cells with r not unit or s=0:", bad)
# prime counts by r in 12 units
rc = Counter()
for (r, K), v in cell.items(): rc[r] += v
print("by r:", dict(sorted(rc.items())))
