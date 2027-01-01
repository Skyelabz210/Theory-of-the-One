# pilot 2 for CY10b: star-anchor powers, residues taken mod H_t, brute-force lock counts, k windows
import time
from math import gcd
from fractions import Fraction
t0 = time.time()
def rep_e(A, e, n):  # sum_{i<n} (e*A)^i
    return sum((e*A)**i for i in range(n))
# A. star anchor A = c*M + e: M^{-1} mod A^n = -e*c*sum (e*A)^i
cases = []
for M in (36, 30030):
    for c, e in ((1, 1), (1, -1), (2, 1), (2, -1), (3, 1), (7, -1), (30, 1)):
        cases.append((M, c, e, c*M + e))
print("star anchors:", cases)
bad = cnt = 0
for M, c, e, A in cases:
    for n in range(1, 7):
        mod = A**n
        got = (-e*c*rep_e(A, e, n)) % mod
        cnt += 1
        if (M*got) % mod != 1 or got != pow(M, -1, mod): bad += 1
print("star-anchor inverse by inspection: cases", cnt, "failures", bad)
# n=1 reduces to -e*c
print("n = 1 gives -e*c:", all((-e*c*rep_e(A, e, 1)) % A == (-e*c) % A for M, c, e, A in cases))
# mutants: sign of e dropped (use -c*sum A^i for e=-1), no c factor
def m_noc(M, c, e, A, n): return (-e*rep_e(A, e, n)) % A**n
def m_nosign(M, c, e, A, n): return (-c*sum(A**i for i in range(n))) % A**n
mc = sum(1 for M, c, e, A in cases for n in range(1, 7) if (M*m_noc(M, c, e, A, n)) % A**n != 1)
ms = sum(1 for M, c, e, A in cases for n in range(1, 7) if (M*m_nosign(M, c, e, A, n)) % A**n != 1)
tot = len(cases)*6
print("mutant without c wrong at", mc, "of", tot, " mutant e-sign dropped wrong at", ms, "of", tot)
print(" mutant without c equal true at:", [(M, c, e, n) for M, c, e, A in cases for n in range(1, 7) if (M*m_noc(M, c, e, A, n)) % A**n == 1])
print(" mutant e-sign dropped equal true at:", [(M, c, e, n) for M, c, e, A in cases for n in range(1, 7) if (M*m_nosign(M, c, e, A, n)) % A**n == 1][:10])
# B. tower: residues reduced mod H_t, 12 pairs, t=0..6, k=-80..59
pairs = [(1, 2), (2, 3), (5, 6), (6, 7), (14, 15), (35, 36), (36, 37), (72, 73), (1331, 1332), (1332, 1333), (30030, 30031), (30029, 30030)]
def isprime(n):
    if n < 2: return False
    d = 2
    while d*d <= n:
        if n % d == 0: return False
        d += 1
    return True
print("anchors composite:", [(A, not isprime(A)) for H, A in pairs])
c = f = 0
for H, A in pairs:
    for t in range(7):
        q = A**t; Ht = H*q
        rs = (0 % Ht, 1 % Ht, Ht-1, Ht//2, (982451653*(t+1)) % Ht)
        for k in range(-80, 60):
            for r in rs:
                X = Ht*k + r; At = A*q
                d = (X % Ht) - (X % At)
                c += 1
                if not (d % q == 0 and (d//q) % A == k % A): f += 1
print("tower identity, 12 pairs x 7 levels x 140 k x 5 residues:", c, "failures", f)
# C. non-adjacent e=2 : read e*K ; pass counts of unmodified identity
mp2 = [(3, 5), (6, 8), (36, 38), (30030, 30032), (1331, 1333), (35, 37)]
res = []; allread = True; n = 0
for H, A in mp2:
    e = A - H
    ok = tot = 0
    for t in range(1, 5):
        q = A**t; Ht = H*q; At = A*q
        for k in range(-20, 40):
            for r in (0, 1, Ht-1, Ht//2):
                X = Ht*k + r
                d = (X % Ht) - (X % At)
                tot += 1; n += 1
                if d % q == 0 and (d//q) % A == (e*k) % A:
                    pass
                else:
                    allread = False
                if d % q == 0 and (d//q) % A == k % A: ok += 1
    res.append((H, A, ok, tot))
print("non-adjacent e=2: read equals e*K at all:", allread, n, "unmodified identity passes:", res)
# D. Safe Basis star: contract formula at t=0..4, k=-80..59, five residues (mod H_t)
def k_overlap(Ht, At, r, s):
    d = gcd(Ht, At); m = Ht // d; a = At // d
    if (s - r) % d: return None
    return (((s - r)//d) * pow(m, -1, a)) % a if a > 1 else 0
dis = cc = 0
for t in range(5):
    H, A = 30030, 30031
    q = A**t; Ht = H*q; At = A*q
    for k in range(-80, 60):
        for r in (0 % Ht, 1 % Ht, Ht-1, Ht//2, (982451653*(t+1)) % Ht):
            X = Ht*k + r; cc += 1
            if k_overlap(Ht, At, X % Ht, X % At) != k % A: dis += 1
print("Safe Basis star tower, contract read:", cc, "disagreements", dis)
okc = n2 = 0
for t in (1, 2):
    H, A = 30030, 30031
    q = A**t; Ht = H*q; At = A*q
    for k in range(-80, 60):
        for r in (0, 1, Ht//2):
            X = Ht*k + r; n2 += 1
            d = ((X % Ht) - (X % At)) // q
            if (d % 59) == k % 59 and (d % 509) == k % 509: okc += 1
print("CRT split mod 59 and mod 509:", okc, "of", n2, "; 59*509 =", 59*509, "; 59 and 509 prime:", isprime(59), isprime(509))
# E. brute-force lock counts at small stars
def brute(H, A, t):
    q = A**t; Ht = H*q; At = A*q
    N = H*A**(t+1)
    d = gcd(Ht, At)
    cnt = 0
    for X in range(N):
        r = X % Ht
        for Y in range(N):
            if (r - (Y % At)) % d == 0: cnt += 1
    return cnt, N*N, d
for (H, A, t) in ((5, 6, 1), (6, 7, 1), (5, 6, 2), (6, 7, 2), (14, 15, 1)):
    cnt, tot, d = brute(H, A, t)
    print("brute", (H, A, t), "d", d, "admitted", cnt, "of", tot, "ratio", Fraction(cnt, tot), "= 1/%d:" % d, Fraction(cnt, tot) == Fraction(1, d))
print("time", round(time.time()-t0, 1))
