#!/usr/bin/env python3
"""Reading note: status words here are not verdicts. Every result stays active.
Exact-integer checks of every computable claim in the Stirling submission (stirling_submission.tex).
Big integers only; no floats."""
import itertools
from math import comb, factorial

N = 40
S = [[0] * (N + 2) for _ in range(N + 2)]
S[0][0] = 1
for n in range(N):
    for k in range(n + 2):
        S[n + 1][k + 1] = (k + 1) * S[n][k + 1] + S[n][k]

def h(r, k):
    t = 0
    for sel in itertools.combinations_with_replacement(range(1, k + 1), r):
        p = 1
        for x in sel: p *= x
        t += p
    return t

def D(n, k):
    return sum((-1) ** (k - j) * comb(k, j) * j ** n for j in range(k + 1))   # Python: 0**0 == 1

def partitions(n):
    def rec(i, blocks):
        if i > n:
            yield [list(b) for b in blocks]; return
        for b in blocks:
            b.append(i); yield from rec(i + 1, blocks); b.pop()
        blocks.append([i]); yield from rec(i + 1, blocks); blocks.pop()
    yield from rec(1, [])

def legendre(k, p):
    v, q = 0, p
    while q <= k:
        v += k // q; q *= p
    return v

out = []; P = out.append
P("Reading note: status words here are not verdicts. Every result stays active.")

# Thm 1 (all n >= k >= 0) against literal partition count and literal selection sum
bad = cnt = 0
for n in range(0, 11):
    by_k = [0] * (n + 1)
    for part in partitions(n):
        by_k[len(part)] += 1
    for k in range(0, n + 1):
        cnt += 1
        bad += not (by_k[k] == S[n][k] == h(n - k, k))
P(f"Thm 1: #partitions == S(n,k) == h_(n-k)(1..k), 0<=k<=n<=10: {cnt} cases, mismatches {bad}")

# Lemmas 1-2: per leader set count = prod i_j; leader sets <-> sequences
bad = cnt = 0
for n in range(1, 11):
    fib = {}
    for part in partitions(n):
        L = tuple(sorted(min(b) for b in part))
        fib[L] = fib.get(L, 0) + 1
    for k in range(1, n + 1):
        seqs = set()
        for rest in itertools.combinations(range(2, n + 1), k - 1):
            L = (1,) + rest
            Ls = set(L); opened = 0; seq = []
            for x in range(1, n + 1):
                if x in Ls: opened += 1
                else: seq.append(opened)
            prod = 1
            for t in seq: prod *= t
            cnt += 1
            bad += fib.get(L, 0) != prod
            seqs.add(tuple(seq))
        allseq = set(itertools.combinations_with_replacement(range(1, k + 1), n - k))
        bad += seqs != allseq or len(seqs) != comb(n - 1, k - 1)
P(f"Lemma 1 + Lemma 2: leader sets checked {cnt}, mismatches {bad}")

# worked example n=4,k=2
P(f"Example n=4,k=2: S={S[4][2]}, sum 1*1+1*2+2*2={1*1+1*2+2*2}")

# recurrence lemma for h, gf coefficients
bad = 0
for k in range(1, 8):
    for r in range(1, 8):
        bad += h(r, k) != k * h(r - 1, k) + h(r, k - 1)
P(f"Lemma 3 (h recurrence), 1<=r,k<=7: mismatches {bad}")
bad = 0
for k in range(0, 9):
    poly = [1] + [0] * 12
    for j in range(1, k + 1):
        poly = [sum(j ** i * poly[r - i] for i in range(r + 1)) for r in range(13)]
    for r in range(13):
        bad += poly[r] != S[r + k][k]
P(f"Thm 2 (generating function), k<=8, r<=12: mismatches {bad}")

# Thm 3 finite differences, including n=0 rows (needs 0^0 = 1 for every k when n = 0)
bad = 0
for n in range(0, N + 1):
    for k in range(0, N + 1):
        bad += D(n, k) != factorial(k) * S[n][k]
P(f"Thm 3: k!S(n,k) == D(n,k) for 0<=n,k<={N} (k>n included): mismatches {bad}")
P(f"  n=0 row needs 0^0=1 for every k: D(0,k) for k=0..4 = {[D(0,k) for k in range(5)]}")

# Thm 4 modular recurrence
bad = 0
for m in (1, 2, 3, 5, 7, 11, 13, 30030, 30031, 30029, 27, 32):
    H = [[0] * (N + 1) for _ in range(N + 1)]
    for k in range(N + 1): H[0][k] = 1 % m
    for r in range(1, N + 1):
        for k in range(1, N + 1):
            H[r][k] = (k * H[r - 1][k] + H[r][k - 1]) % m
    for r in range(N + 1):
        for k in range(N + 1 - r):
            bad += H[r][k] != S[r + k][k] % m
P(f"Thm 4 (H_m), 12 moduli, r+k<={N}: mismatches {bad}")

# Thm 5 Legendre extraction, primes up to 13, all n,k <= N
bad = cnt = 0
for p in (2, 3, 5, 7, 11, 13):
    for k in range(0, N + 1):
        v = legendre(k, p); f = factorial(k)
        assert f % p ** v == 0 and (f // p ** v) % p != 0
        u = f // p ** v; uinv = pow(u, -1, p)
        for n in range(0, N + 1):
            d = D(n, k) % p ** (v + 1)
            cnt += 1
            bad += not (d % p ** v == 0 and (d // p ** v) * uinv % p == S[n][k] % p)
P(f"Thm 5 (Legendre depth), p<=13, 0<=n,k<={N}: {cnt} cases, mismatches {bad}")

# Cor: witness pair n=k-1, n=k (k>=1) or n=1,0 (k=0); D mod p^v == 0 for all n
bad = 0
for p in (2, 3, 5, 7, 11, 13):
    for k in range(0, N + 1):
        v = legendre(k, p)
        bad += any(D(n, k) % p ** v for n in range(0, N + 1))
        a, b = ((k - 1, k) if k >= 1 else (1, 0))
        bad += not (S[a][k] % p == 0 and S[b][k] % p == 1)
P(f"Cor 1 (p^v reads 0; witness pair gives S mod p = 0 and 1): mismatches {bad}")

# Remark: constancy of S(n,k) mod p over n >= k  <=>  k = 1 or (k,p) = (2,2)
# (long n-range via the recurrence mod p; first variation can occur as late as n-k = 22 for k < 40)
NM = 600; bad = 0; latest = 0
for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
    Sp = [[0] * 42 for _ in range(NM + 2)]; Sp[0][0] = 1
    for n in range(NM):
        for k in range(min(n, 40) + 1):
            Sp[n + 1][k + 1] = ((k + 1) * Sp[n][k + 1] + Sp[n][k]) % p
    for k in range(0, 40):
        vals = [Sp[n][k] for n in range(k, NM + 1)]
        const = len(set(vals)) == 1
        bad += const != (k == 1 or (k, p) == (2, 2))
        if not const:
            latest = max(latest, next(n for n in range(k, NM + 1) if vals[n - k] != vals[0]) - k)
P(f"Remark (S(.,k) mod p constant on n>=k iff k=1 or (k,p)=(2,2)), p<=23, k<40, n<={NM}: mismatches {bad}")
P(f"  latest first variation n-k = {latest} (so short n-ranges can look constant)")

# numerical example
d = D(20, 7)
P(f"Example: S(20,7)={S[20][7]}, 7!={factorial(7)}=9*{factorial(7)//9}, 560 mod 3={560%3}, "
  f"D(20,7) mod 27={d%27}, 18/9=2, 2*2 mod 3={4%3}, S(20,7) mod 3={S[20][7]%3}")

# Thm 6 adjacent moduli and factorial anchors
M = 30030
bad = 0
for X in list(range(-70000, 70000, 37)) + [S[n][k] for n in range(N + 1) for k in range(n + 1)]:
    r = X % M; K = (X - r) // M
    bad += (K - (r - X % (M + 1))) % (M + 1) != 0
    bad += (K - (X % (M - 1) - r)) % (M - 1) != 0
P(f"Thm 6 (adjacent moduli, signed and Stirling sources): mismatches {bad}")
bad = cnt = win = winok = 0
for k in range(0, 13):
    F = factorial(k)
    for c in (1, 2, 3):
        for eps in (1, -1):
            A = c * F + eps
            if A < 2: continue
            bad += (-eps * c * F - 1) % A != 0
            for n in range(0, N + 1):
                Sv = S[n][k]
                cnt += 1
                bad += (-eps * c * D(n, k) - Sv) % A != 0       # r = 0, K = S(n,k)
                if 0 <= Sv < A:
                    win += 1; winok += (-eps * c * D(n, k)) % A == Sv
P(f"Factorial anchors A=c*k!+eps (c<=3, A>=2): inverse identity + S(n,k) == -eps*c*D(n,k) mod A on {cnt} cases, mismatches {bad}")
P(f"  window 0<=S(n,k)<A: exact S recovered {winok}/{win}")
P(f"  degenerate anchor excluded: k in (0,1), c=1, eps=-1 gives A=0")
print("\n".join(out))
