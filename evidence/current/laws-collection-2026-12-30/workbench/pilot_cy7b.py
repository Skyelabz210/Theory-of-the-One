import time
from itertools import compress
from math import isqrt, gcd
from collections import Counter
t0 = time.time()
def sieve(n):
    sv = bytearray(b"\x01") * (n + 1); sv[0] = sv[1] = 0
    for i in range(2, isqrt(n) + 1):
        if sv[i]: sv[i*i::i] = bytes(len(range(i*i, n + 1, i)))
    return sv
FAM = {
    "twin":   (lambda p: p, lambda p: p + 2),
    "cousin": (lambda p: p, lambda p: p + 4),
    "sexy":   (lambda p: p, lambda p: p + 6),
    "SG":     (lambda p: p, lambda p: 2*p + 1),
}
def image_sets(second):
    # admissible classes: both members coprime to 6 (mod 36 classes) ; mod 37 both members nonzero
    A36 = [a for a in range(36) if gcd(a, 6) == 1 and gcd(second(a), 6) == 1]
    B37 = [b for b in range(37) if b % 37 != 0 and second(b) % 37 != 0]
    R = sorted({(a * second(a)) % 36 for a in A36})
    S = sorted({(b * second(b)) % 37 for b in B37})
    return A36, B37, R, S
for N in (10**7, 10**8):
    sv = sieve(N)
    primes = list(compress(range(N + 1), sv))
    print("N", N, "pi", len(primes), round(time.time() - t0, 1))
    for name, (m1, m2) in FAM.items():
        A36, B37, R, S = image_sets(m2)
        pairs = [p for p in primes if p >= 5 and m2(p) <= N and sv[m2(p)]]
        obs = set(); cnt = Counter()
        for p in pairs:
            X = p * m2(p)
            c = (X % 36, X % 37)
            obs.add(c); cnt[c] += 1
        contains37 = [(p, m2(p)) for p in pairs if p == 37 or m2(p) == 37]
        exc = {((p*q) % 36, (p*q) % 37) for p, q in contains37}
        pred = {(r, s) for r in R for s in S}
        print(" ", name, "admissible classes mod 36:", len(A36), "mod 37:", len(B37), "|R|", len(R), "|S|", len(S), "pairs", len(pairs), "obs cells", len(obs), "pred", len(pred), "pred+exc", len(pred | exc),
              "obs == pred|exc:", obs == (pred | exc), "obs-pred:", sorted(obs - pred), "pred-obs:", len(pred - obs), "min cell count", min(cnt.values()))
        if N == 10**7:
            print("     R", R, "S", S)
    del sv, primes
print("time", round(time.time() - t0, 1))
