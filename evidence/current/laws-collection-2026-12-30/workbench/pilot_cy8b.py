# pilot for CY8b: formula-only quantities (no scan of the hold-out ranges)
import time
from fractions import Fraction
from itertools import compress
from math import gcd, isqrt, prod
t0 = time.time()
LIM = 1000
sv = bytearray(b"\x01") * (LIM + 1)
sv[0] = sv[1] = 0
for i in range(2, isqrt(LIM) + 1):
    if sv[i]:
        sv[i*i::i] = bytes(len(range(i*i, LIM+1, i)))
primes = list(compress(range(LIM + 1), sv))
print("primes <= 1000:", len(primes), "primes in 5..997:", len([p for p in primes if p >= 5]))
def vals(k):
    h = 36*k*k
    return (h+1, 2*h+1, h+5, h+7)
def local(p):
    nA = nB = nAB = 0
    for k in range(p):
        v = vals(k)
        a = any(x % p == 0 for x in v[:2]); b = any(x % p == 0 for x in v[2:])
        nA += a; nB += b; nAB += (a or b)
    return nA, nB, nAB
S = Fraction(1)
S97 = Fraction(1)
rows = []
for p in primes:
    if p < 5: continue
    nA, nB, nAB = local(p)
    a = Fraction(p - nA, p); b = Fraction(p - nB, p); c = Fraction(p - nAB, p)
    f = c / (a*b)
    S *= f
    if p <= 97: S97 *= f
    rows.append((p, nA, nB, nAB, nA + nB == nAB))
print("S (p <= 97) =", S97, "=", float(S97))
print("S (5 <= p <= 997) =", float(S), "numerator digits", len(str(S.numerator)), "denominator digits", len(str(S.denominator)))
print("primes where the root sets of A and B overlap (nAB != nA + nB):", [r[0] for r in rows if not r[4]])
print("local data p=5,7,11,13,37:", [r for r in rows if r[0] in (5, 7, 11, 13, 37)])
# tail bound: for p > 997, f_p = c/(a b) with nAB <= nA + nB, nA, nB <= 4
# ratio >= (1 - 8/p)/((1-4/p)^2)?? check extremes: worst-case lower bound for f_p
worst = lambda p: Fraction(p - 8, p) / (Fraction(p - 0, p) * Fraction(p - 0, p))  # nA=nB=0 not relevant; lower: nAB=8, nA=nB=0 impossible
# tail of sum_{p>997} 16/p^2 bounded by 16 * sum_{n>997} 1/n^2 <= 16/997
print("tail bound on log-factor: 16/997 =", float(Fraction(16, 997)))
# hexagram phases
def hexvals(n):
    h = 6*n*(n-1)
    return (h+1, 2*h+1, h+5, h+7)
allowed37 = [n for n in range(37) if all(v % 37 for v in hexvals(n))]
print("hexagram n mod 37 allowed:", len(allowed37), "excluded:", [n for n in range(37) if n not in allowed37])
phases = {}
cnt = {}
for n3 in range(3):
    r = 0 if n3 in (0, 1) else 12
    for n37 in allowed37:
        s = (6*n37*(n37-1)) % 37
        K = (r - s) % 37
        phases.setdefault((r), set()).add(K)
        cnt[K] = cnt.get(K, 0) + 1
print("reachable phases r=0:", len(phases[0]), sorted(phases[0]))
print("reachable phases r=12:", len(phases[12]), sorted(phases[12]))
allph = sorted(set().union(*phases.values()))
print("reachable union:", len(allph), "excluded:", [K for K in range(37) if K not in allph])
print("class counts per phase (of", 3*len(allowed37), "classes):", dict(sorted(cnt.items())))
# check: r depends on n mod 3 only through residue 2 -> r = 12
print("n mod 3 = 2 gives r = 12? check H mod 36 for n=2,5,8:", [6*n*(n-1) % 36 for n in (2, 5, 8)], "and n=3,4,6,7:", [6*n*(n-1) % 36 for n in (3, 4, 6, 7)])
# observed 22 phases of CY8.7 (from the out file) -> read it
print("time", round(time.time() - t0, 1))
