# pilot for CY8 (four-prime shells on the 36 | 37 cylinder). Exact integers only; the primality oracle is exact trial division by block gcds (no Fermat tests).
import time
from itertools import compress
from math import gcd, isqrt, prod
from fractions import Fraction
from collections import Counter
t0 = time.time()
LIM = 8_600_000
sv = bytearray(b"\x01") * (LIM + 1); sv[0] = sv[1] = 0
for i in range(2, isqrt(LIM) + 1):
    if sv[i]: sv[i*i::i] = bytes(len(range(i*i, LIM + 1, i)))
plist = list(compress(range(LIM + 1), sv))
B = 500
blocks = [(plist[i], prod(plist[i:i+B])) for i in range(0, len(plist), B)]
print("primes to", LIM, len(plist), "blocks", len(blocks), round(time.time() - t0, 1))
def is_prime(n):
    if n <= LIM: return n >= 2 and bool(sv[n])
    r = isqrt(n)
    assert r <= LIM
    for first, b in blocks:
        if first > r: break
        if gcd(n, b) != 1: return False
    return True
W = (5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
PRIMORIAL = prod(W)
def four(k):
    h = 36 * k * k
    return (h + 1, 2 * h + 1, h + 5, h + 7)
def survives(k):
    return gcd(PRIMORIAL, prod(four(k))) == 1
# table rows
for k in (1, 6, 629, 4489, 5854):
    v = four(k); print("k", k, "H", 36*k*k, "K mod 37", k*k % 37, v, [is_prime(x) for x in v])
# window to 1e5: no wheel
t1 = time.time()
hits5 = []
for k in range(1, 100001):
    v = four(k)
    if is_prime(v[0]) and is_prime(v[1]) and is_prime(v[2]) and is_prime(v[3]): hits5.append(k)
print("no-wheel hits k<=1e5:", len(hits5), hits5, round(time.time() - t1, 1))
surv5 = [k for k in range(1, 100001) if k == 1 or survives(k)]
print("my prefilter survivors (k=1 kept):", len(surv5), "all hits inside:", all(k in set(surv5) for k in hits5))
# the verifier's mask wheel
masks = {p: {k for k in range(p) if all(v % p for v in four(k))} for p in W}
surv_mask = [k for k in range(1, 100001) if k == 1 or all(k % p in masks[p] for p in W)]
print("mask wheel survivors:", len(surv_mask), "same set as prefilter:", surv_mask == surv5)
print("mask sizes:", {p: len(masks[p]) for p in W})
dens = Fraction(1)
for p in W: dens *= Fraction(len(masks[p]), p)
print("wheel density", dens, "= %.6e" % (dens.numerator / dens.denominator), "expected survivors in 1e5 about", float(dens * 100000))
print("K phases of the hits:", [k*k % 37 for k in hits5])
print("distinct K phases among hits with k>=2:", sorted({k*k % 37 for k in hits5 if k >= 2}), len({k*k % 37 for k in hits5 if k >= 2}))
sq = sorted({x*x % 37 for x in range(37)})
allowed = [q for q in sq if q not in (1, 7)]
print("17 allowed phases:", allowed, len(allowed))
print("k mod 5 of hits:", Counter(k % 5 for k in hits5), "k mod 7:", Counter(k % 7 for k in hits5))
print("chain 4H+1 (hits): all divisible by 5:", all((4 * 36*k*k + 1) % 5 == 0 for k in hits5), "smallest prime factor of 4H+1 is 5 for all:", all((4*36*k*k+1) % 5 == 0 for k in hits5))
# A, B, C at 1e5
A = Bc = C = 0
for k in range(1, 100001):
    v = four(k)
    a = is_prime(v[0]) and is_prime(v[1]); b = is_prime(v[2]) and is_prime(v[3])
    A += a; Bc += b; C += (a and b)
print("A (H+1,2H+1 prime) =", A, "B (H+5,H+7 prime) =", Bc, "C =", C, round(time.time() - t1, 1))
# windows to 1e6 with the prefilter + oracle
t2 = time.time()
hits6 = []
nsurv = 0
for k in range(1, 1000001):
    if k > 1 and not survives(k): continue
    nsurv += 1
    v = four(k)
    if is_prime(v[0]) and is_prime(v[1]) and is_prime(v[2]) and is_prime(v[3]): hits6.append(k)
print("k<=1e6: survivors", nsurv, "hits", len(hits6), round(time.time() - t2, 1))
print("hits list:", hits6)
print("per 1e5 window:", [sum(1 for k in hits6 if 100000*i < k <= 100000*(i+1)) for i in range(10)])
ph = Counter(k*k % 37 for k in hits6 if k >= 2)
print("phase counts (k>=2):", sorted(ph.items()), "distinct", len(ph), "unobserved of 17:", [q for q in allowed if q not in ph])
print("k mod 5 / mod 7 of hits6:", Counter(k % 5 for k in hits6), Counter(k % 7 for k in hits6))
print("all 4H+1 divisible by 5:", all((144*k*k + 1) % 5 == 0 for k in hits6))
print("survivor windows:", [sum(1 for _ in [0]) for _ in []])
print("time", round(time.time() - t0, 1))
