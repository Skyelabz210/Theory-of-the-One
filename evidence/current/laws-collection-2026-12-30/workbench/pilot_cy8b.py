# second pilot for CY8: mutants, exact chi-square of the phase counts, hit-list hash, A/B/C ratio; and the FORMULA-ONLY side of the hexagram census (no hexagram alignment is searched here)
import hashlib, time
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
def is_prime(n, cap=None):
    if n <= LIM: return n >= 2 and bool(sv[n])
    r = isqrt(n)
    for first, b in blocks:
        if first > r: break
        if cap is not None and first > cap: break
        if gcd(n, b) != 1: return False
    return True
W = (5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
def four(k):
    h = 36*k*k
    return (h+1, 2*h+1, h+5, h+7)
masks = {p: {k for k in range(p) if all(v % p for v in four(k))} for p in W}
# mutant wheel without 37: survivors at 1e5
W2 = tuple(p for p in W if p != 37)
s_no37 = sum(1 for k in range(1, 100001) if k == 1 or all(k % p in masks[p] for p in W2))
s_no5 = sum(1 for k in range(1, 100001) if k == 1 or all(k % p in masks[p] for p in W if p != 5))
print("survivors without 37:", s_no37, "without 5:", s_no5, "(true 2005)")
# mutant oracle: trial division only by primes <= 1000 (blocks whose first prime <= 1000: the first block holds primes up to 3571)
def weak(n):
    if n <= LIM: return n >= 2 and bool(sv[n])
    for p in plist[:168]:    # the 168 primes below 1000
        if n % p == 0: return False
    return True
w_hits = [k for k in range(1, 100001) if all(weak(v) for v in four(k))]
print("weak-oracle hits at 1e5:", len(w_hits), "true 32; extra:", len(w_hits) - 32)
# hits to 1e6 (recompute quickly through the survivors)
PR = prod(W)
hits6 = [k for k in range(1, 1000001) if (k == 1 or gcd(PR, prod(four(k))) == 1) and all(is_prime(v) for v in four(k))]
print("hits to 1e6:", len(hits6), "sha256 of the comma-joined list:", hashlib.sha256(",".join(map(str, hits6)).encode()).hexdigest())
hits5 = [k for k in hits6 if k <= 100000]
print("hits to 1e5:", len(hits5), "sha256:", hashlib.sha256(",".join(map(str, hits5)).encode()).hexdigest())
ph = Counter(k*k % 37 for k in hits6 if k >= 2)
N = sum(ph.values())
allowed = sorted(q for q in {x*x % 37 for x in range(37)} if q not in (1, 7))
exp = {q: (Fraction(N, 33) if q == 0 else Fraction(2 * N, 33)) for q in allowed}
chi = sum((Fraction(ph[q]) - exp[q]) ** 2 / exp[q] for q in allowed)
print("N", N, "chi2 exact", chi, "approx", chi.numerator / chi.denominator, "df 16")
ph5 = Counter(k*k % 37 for k in hits5 if k >= 2)
print("phases at 1e5:", sorted(ph5.items()), "missing:", [q for q in allowed if q not in ph5])
# k mod 37 classes of the hits and allowed classes
print("allowed k classes mod 37:", len(masks[37]), "excluded:", sorted(set(range(37)) - masks[37]))
# survivors to 1e6 vs density
dens = Fraction(1)
for p in W: dens *= Fraction(len(masks[p]), p)
surv6 = sum(1 for k in range(2, 1000001) if gcd(PR, prod(four(k))) == 1)
print("survivors k=2..1e6:", surv6, "density x 1e6 =", float(dens * 10**6), "rel diff per mille:", float((Fraction(surv6) / (dens * 10**6) - 1) * 1000))
# A,B,C ratio
A, Bc, C = 1963, 1959, 32
print("independence ratio C*N/(A*B) =", Fraction(C * 100000, A * Bc), float(Fraction(C * 100000, A * Bc)), "expected C under independence", float(Fraction(A * Bc, 100000)))
# negative control 576
print("576:", [(v, is_prime(v)) for v in (577, 1153, 581, 583)], "581 =", 7*83, "583 =", 11*53)
# hexagram: paper claim (first positive shell with both anchors prime); small trial division only
def small_prime(n):
    if n < 2: return False
    d = 2
    while d*d <= n:
        if n % d == 0: return False
        d += 1
    return True
hexs = [(n, 6*n*(n-1)) for n in range(2, 201)]
both = [n for n, H in hexs if small_prime(H+1) and small_prime(2*H+1)]
print("hexagram shells n=2..200 with H+1 and 2H+1 prime:", both[:20], "count", len(both))
print("n=2:", 6*2*1, "->", 13, small_prime(13), 25, small_prime(25), "; n=3: H=36 ->", 37, 73)
print("hexagram numbers 6n(n-1)+1 for n=1..6:", [6*n*(n-1)+1 for n in range(1, 7)])
# FORMULA-ONLY hexagram predictions: residues n mod p for which none of H+1, 2H+1, H+5, H+7 (H = 6n(n-1)) is divisible by p
def fourh(n):
    H = 6*n*(n-1)
    return (H+1, 2*H+1, H+5, H+7)
hm = {p: sorted(n for n in range(p) if all(v % p for v in fourh(n))) for p in W}
print("hexagram masks (allowed n classes):", {p: len(hm[p]) for p in W})
print("p=5:", hm[5], "p=7:", hm[7], "p=11:", hm[11], "p=13:", hm[13])
hd = Fraction(1)
for p in W: hd *= Fraction(len(hm[p]), p)
print("hexagram wheel density", hd, "= %.6e" % float(hd), "expected survivors n<=1e6:", float(hd * 10**6))
# H mod 5 allowed for all four prime: general H
gen5 = [h for h in range(5) if all(v % 5 for v in (h+1, 2*h+1, h+5, h+7))]
print("general H mod 5 allowed:", gen5, "; excluded by H+1, H+5, H+7, 2H+1:", [h for h in range(5) if (h+1) % 5 == 0], [h for h in range(5) if (h+5) % 5 == 0], [h for h in range(5) if (h+7) % 5 == 0], [h for h in range(5) if (2*h+1) % 5 == 0])
gen7 = [h for h in range(7) if all(v % 7 for v in (h+1, 2*h+1, h+5, h+7))]
print("general H mod 7 allowed:", gen7, "square shells k mod 7 allowed:", sorted(masks[7]), "H=36k^2 mod 7 values:", sorted({36*k*k % 7 for k in masks[7]}))
print("p=37 k classes dividing each value:", [sorted(k for k in range(37) if v(k) % 37 == 0) for v in (lambda k: 36*k*k+1, lambda k: 72*k*k+1, lambda k: 36*k*k+5, lambda k: 36*k*k+7)])
print("19 is a non-residue:", 19 not in {x*x % 37 for x in range(37)}, "(1/2 = 19, 2*19 =", 2*19 % 37, ") 5 non-residue:", 5 not in {x*x % 37 for x in range(37)})
print("time", round(time.time() - t0, 1))
