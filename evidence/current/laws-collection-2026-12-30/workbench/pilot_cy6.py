# CY6/CY7 pilot (formula-only; not the registered run): numbers for the preregistration text
import sys, time
from math import gcd, isqrt
from fractions import Fraction
from collections import Counter
t0 = time.time()
def sieve(n):
    sv = bytearray(b"\x01") * (n + 1); sv[0] = sv[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sv[i]: sv[i*i::i] = bytes(len(range(i*i, n + 1, i)))
    return sv
N = 10**7
sv = sieve(N)
print("sieve 1e7 done", round(time.time() - t0, 1), "s; pi =", sum(sv))
A = 37
Sq0 = sorted({(x*x) % 37 for x in range(37)})
print("Sq0 size", len(Sq0))
allowed = sorted({(q - 1) % 37 for q in Sq0} - {35})
print("allowed phases", allowed, len(allowed))
kmax = (N - 1)//6
twins = [k for k in range(1, kmax + 1) if sv[6*k-1] and sv[6*k+1]]
print("twin pairs", len(twins))
kc = Counter(k % 37 for k in twins)
ph = Counter((k*k - 1) % 37 for k in twins)
print("phases observed", sorted(ph), " == allowed:", sorted(ph) == allowed)
print("forbidden k classes (6, 31) counts:", kc[6], kc[31])
print("phase 36 count:", ph[36], " two-root classes min/max:", min(v for q, v in ph.items() if q != 36), max(v for q, v in ph.items() if q != 36))
classes = [c for c in range(37) if c not in (6, 31)]
tot = len(twins)
exp = Fraction(tot, 35)
chi = sum((Fraction(kc[c]) - exp)**2 / exp for c in classes)
print("chi2 over 35 k-classes (exact):", chi, "~", float(chi), " threshold 261/4:", chi <= Fraction(261, 4))
print("k-class counts min/max:", min(kc[c] for c in classes), max(kc[c] for c in classes), " sum", sum(kc[c] for c in classes))
# mutant: 18 phases equal expectation
exp18 = Fraction(tot, 18)
chi18 = sum((Fraction(ph[q]) - exp18)**2 / exp18 for q in allowed)
print("mutant chi2 over 18 phases equal expectation:", float(chi18))
# twin per-phase composition: two-root classes sum of two k classes
print("phase counts:", dict(sorted(ph.items())))
# first twin in each phase
firstk = {}
for k in twins:
    firstk.setdefault((k*k - 1) % 37, k)
print("least k per phase:", dict(sorted(firstk.items())))
# identity check sample
bad = 0
for k in range(1, 20001):
    X = 36*k*k - 1
    if X % 36 != 35 or X // 36 != k*k - 1 or (35 - X % 37) % 37 != (k*k - 1) % 37: bad += 1
print("identity failures k<=20000:", bad)
# generalisation H | 36
for H in (6, 12, 18, 36):
    Aa = H + 1
    mult = 36 // H
    sq = sorted({(x*x) % Aa for x in range(Aa)})
    allowedH = sorted({((mult*q) - 1) % Aa for q in sq} - {(H-1) % Aa})
    obs = Counter()
    for k in twins:
        X = 36*k*k - 1
        r, K = X % H, X // H
        assert r == H - 1
        obs[K % Aa] += 1
    print("H", H, "A", Aa, "allowed", allowedH, "observed", sorted(obs), "equal:", sorted(obs) == allowedH, " (A prime:", all(Aa % d for d in range(2, Aa)), ")")
# CY7: ordinary primes
P = 1332
cell = Counter(); signs = Counter()
qset = {x*x % 37 for x in range(1, 37)}
tp = 0
for p in range(41, N + 1):
    if sv[p]:
        tp += 1
        cell[(p % 36, (p // 36) % 37)] += 1
        signs['pos' if p % 37 in qset else 'neg'] += 1
print("ordinary primes", tp, "cells", len(cell), "min/max", min(cell.values()), max(cell.values()), "signs", dict(signs))
# cousin, sexy products
def pairs(g):
    out = []
    for p in range(5, N - 2*g + 1):
        if sv[p] and sv[p + 2*g]:
            out.append(p)
    return out
for g in (2, 3):
    ps = pairs(g)
    cellsg = Counter()
    for p in ps:
        X = p*(p + 2*g)
        cellsg[(X % 36, (X // 36) % 37)] += 1
    # predicted: spokes r with r+g^2 ; K = (r+g^2) - m^2 ; exclude K=r
    spokes = sorted({(p*(p+2*g)) % 36 for p in ps})
    pred = set()
    for r in spokes:
        for q in sorted({x*x % 37 for x in range(37)}):
            K = ((r + g*g) - q) % 37
            if K != r % 37: pred.add((r, K))
    print("g", g, "pairs", len(ps), "spokes", spokes, "cells observed", len(cellsg), "pred (excl s=0)", len(pred), "observed subset of pred:", set(cellsg) <= pred, "pred minus observed:", len(pred - set(cellsg)), "observed minus pred:", sorted(set(cellsg) - pred))
    # pairs with 37 as a member
    print("  pairs containing 37 (p=37 or p+2g=37):", [(p, p + 2*g) for p in ps if p == 37 or p + 2*g == 37])
print("total time", round(time.time() - t0, 1), "s")
