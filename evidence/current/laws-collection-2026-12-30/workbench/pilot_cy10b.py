# pilot for CY10b: tower for every adjacent pair (H, A=H+1); inverse of H mod A^n by inspection; Safe Basis star instance; non-adjacent mutant
import time
from math import gcd
t0 = time.time()
def rep(A, n):  # 1 + A + ... + A^(n-1)
    return sum(A**i for i in range(n))
# 1. inverse by inspection: H^{-1} mod A^n = -(1+A+...+A^(n-1)), H = A-1
print("inverse by inspection, pairs and n:")
pairs = [(1, 2), (2, 3), (5, 6), (6, 7), (14, 15), (35, 36), (36, 37), (72, 73), (1331, 1332), (1332, 1333), (30030, 30031), (30029, 30030)]
bad = 0; cnt = 0
for H, A in pairs:
    for n in range(1, 13):
        mod = A**n
        got = (-rep(A, n)) % mod
        cnt += 1
        if (H * got) % mod != 1 or got != pow(H, -1, mod): bad += 1
print(" pairs", len(pairs), "n=1..12", "checks", cnt, "failures", bad)
# mutants
def mut_plus(H, A, n): return rep(A, n) % A**n
def mut_short(H, A, n): return (-rep(A, n-1)) % A**n if n > 1 else 0
mp = sum(1 for H, A in pairs for n in range(1, 13) if (H * mut_plus(H, A, n)) % A**n != 1)
ms = sum(1 for H, A in pairs for n in range(2, 13) if (H * mut_short(H, A, n)) % A**n != 1)
print(" mutant +rep wrong at", mp, "of", len(pairs)*12, "; mutant short rep wrong at", ms, "of", len(pairs)*11)
# +rep: H*rep = A^n - 1 -> -1 mod A^n; equals 1 only when A^n = 2 (A=2,n=1)
print(" which +rep cases equal 1:", [(H, A, n) for H, A in pairs for n in range(1, 13) if (H * mut_plus(H, A, n)) % A**n == 1])
print(" which short cases equal 1:", [(H, A, n) for H, A in pairs for n in range(2, 13) if (H * mut_short(H, A, n)) % A**n == 1])
# 2. tower identity for every adjacent pair
def tower_ok(H, A, t, k, r):
    q = A**t; Ht = H*q; At = A*q
    X = Ht*k + r
    rt, st = X % Ht, X % At
    d = rt - st
    return d % q == 0 and (d // q) % A == k % A
cases = 0; fails = 0
for H, A in pairs:
    for t in range(0, 7):
        q = A**t; Ht = H*q
        rs = (0, 1, Ht-1, Ht//2, (982451653*(t+1)) % Ht)
        for k in range(-3*A//2 if A < 100 else -80, 60):
            for r in rs:
                cases += 1
                if not tower_ok(H, A, t, k, r): fails += 1
print("tower identity for all adjacent pairs: cases", cases, "failures", fails)
# the k range per pair
print("k range lower bound for pair (30030,30031):", -80, "upper 59")
# mutant: non-adjacent (A = H+2), the digit read is 2K mod A when A odd...
def tower_mut(H, A, t, k, r):
    q = A**t; Ht = H*q; At = A*q
    X = Ht*k + r
    rt, st = X % Ht, X % At
    d = rt - st
    return d % q == 0 and (d // q) % A == k % A
mp2 = [(3, 5), (6, 8), (36, 38), (30030, 30032), (1331, 1333), (35, 37)]
res = []
for H, A in mp2:
    ok = tot = 0
    for t in range(1, 5):
        q = A**t; Ht = H*q
        for k in range(-20, 40):
            for r in (0, 1, Ht-1, Ht//2):
                tot += 1; ok += tower_mut(H, A, t, k, r)
    res.append((H, A, ok, tot))
print("non-adjacent pairs (A = H + 2): passes of the tower identity:", res)
# for A=H+2 what does it read? d/q = e*K mod A with e = A-H = 2
def read_e(H, A, t, k, r):
    q = A**t; Ht = H*q; At = A*q
    X = Ht*k + r
    rt, st = X % Ht, X % At
    d = rt - st
    return (d % q == 0), ((d // q) % A)
e_ok = True; n = 0
for H, A in mp2:
    e = A - H
    for t in range(1, 4):
        q = A**t; Ht = H*q
        for k in range(-20, 40):
            for r in (0, 1, Ht-1, Ht//2):
                dv, val = read_e(H, A, t, k, r); n += 1
                if not dv or val != ((-(-e) * k) % A): e_ok = False   # expect e*k mod A? check sign
print("non-adjacent read equals e*K mod A with e = A - H:", e_ok, n)
# 3. Safe Basis star instance via the contract formula: sisters H_t = 30030*30031^t (d with M = gcd(30030, 30030*30031^t) = 30030 -> that is the shell itself)
# gcd(H_t, A_t) = 30031^t ; contract read with d = 30031^t, m = 30030, a = 30031
def k_overlap(Ht, At, r, s):
    d = gcd(Ht, At); m = Ht // d; a = At // d
    if (s - r) % d: return None
    return (((s - r)//d) * pow(m, -1, a)) % a if a > 1 else 0
dis = 0; cc = 0
for t in range(0, 5):
    H, A = 30030, 30031
    q = A**t; Ht = H*q; At = A*q
    assert gcd(Ht, At) == q
    for k in range(-80, 60):
        for r in (0, 1, Ht-1, Ht//2, (982451653*(t+1)) % Ht):
            X = Ht*k + r; cc += 1
            if k_overlap(Ht, At, X % Ht, X % At) != k % A: dis += 1
print("contract overlapping-sister read at the Safe Basis star tower:", cc, "disagreements", dis)
# 30031 = 59*509 composite -> the tower read mod 30031 at level 1 reads K mod 59 and K mod 509 separately; CRT check
okc = True
for t in (1, 2):
    H, A = 30030, 30031
    q = A**t; Ht = H*q; At = A*q
    for k in range(-80, 60):
        for r in (0, 1, Ht//2):
            X = Ht*k + r
            d = ((X % Ht) - (X % At)) // q
            if (d % 59) != k % 59 or (d % 509) != k % 509: okc = False
print("digit mod 59 and mod 509 equal K mod 59, K mod 509:", okc)
# 4. cross-frame numbers: K for the cylinder star H=36 at X in S6 residue space? (instance count) skip
# 5. the inverse sign convention: general H = A - e, e coprime to A: H^{-1} mod A^n? only e=1 by inspection
# 6. contract's star-anchor read for (36,37): K = e*c*(r-s) mod A with A = c*M + e: M=36,c=1,e=1 -> K = (r - s) mod 37 ; Safe Basis A=30031: c=1,e=1 -> K = (r-s) mod 30031
print("time", round(time.time() - t0, 1))
