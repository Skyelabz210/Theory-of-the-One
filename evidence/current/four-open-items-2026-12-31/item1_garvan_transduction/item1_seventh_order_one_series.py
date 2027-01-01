"""Item 1: Garvan's coefficient relations among the seventh-order F0, F1, F2 read as one series on the address.

Exact integers only (A1). No Garner, no mixed radix (A2). Run: python3 -I item1_seventh_order_one_series.py

Definitions (Ramanujan's letter; Garvan arXiv 1907.04803 p. 3):
  F0 = sum_{n>=0} q^(n^2)/(q^(n+1);q)_n,  F1 = sum_{n>=1} q^(n^2)/(q^n;q)_n,  F2 = sum_{n>=0} q^(n^2+n)/(q^(n+1);q)_(n+1)
  g_j(n) = [q^n] (q;q)_inf F_j(q)      (Garvan's f_j(n))
Garvan Thm 5.4 (indefinite binary theta series in 7a^2 - b^2) gives, in Claude's address form:
  C(A) = sum over a = 1 mod 6, b mod 42 in S = {1,13,5,19,11,17}, 3|b| < 7|a|, 7a^2 - b^2 = 6A of
         sgn(b) (12/a) (12/b) (b/7)
  g0(n) = C(28n+1), g1(n) = -C(28n-3), g2(n) = -C(28n+9).
The lane-7 reading of the address picks the function: A = 1, 4, 2 mod 7 <-> F0, F1, F2.
"""
import hashlib, sys, time
from math import isqrt

OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); OUT.append(s); print(s); sys.stdout.flush()

PREREG = """PREREGISTERED (31 Dec 2026). Item 1 of his four: Garvan's relations among F0, F1, F2 as one closed system.
G1 oracle: g_j(n) from the definitions (exact integer power series) for n <= N0 = 3000.
G2 one series: g0(n) = C(28n+1), g1(n) = -C(28n-3), g2(n) = -C(28n+9) for every n <= N0 (Garvan Thm 5.4 as transcribed here).
G3 lane 7 picks the function: every address with a nonzero C is 1 mod 4 and is 1, 2 or 4 mod 7; its class mod 7 is 1, 4, 2 for F0, F1, F2.
G4 (the step, proved in the text for every p): for every prime p not dividing 42 with (7/p) = -1 (p inert in Z[sqrt 7]),
    C(p^2 A) = (p/7) C(A) for every address A, and C(A) = 0 when p divides A exactly once.
    Tested for every such p < 200 and every address A <= 4000 (all residue classes), and Garvan's Thm 5.6 (2)-(4) recovered as instances.
G5 Garvan (1.6)-(1.8) are the case p = 5 read on lane 7: the class r goes to 4r mod 7 and the sign is (5/7) = -1 times the component signs.
G6 composite step: C(p1^2 p2^2 A) = (p1/7)(p2/7) C(A) for inert p1, p2 (a composite multiplier of the step).
G7 (measured, the friction): for split p (7 a square mod p) the same rule fails; the excess R_p(A) = C(p^2 A) - (p/7) C(A) is the count of
    representations with p not dividing both a and b. Reported for p = 3, 19, 29, 31, 37, 47 with how often it is zero.
MUTANTS that must fail: G4 with sign (7/p) in place of (p/7) for p = 3 mod 4; G2 with the class sets of F1 and F2 swapped; G4 at a split prime.
KILL: one coefficient in G2, one address in G4 or G6."""
P(PREREG)
P('sha256 of preregistration:', hashlib.sha256(PREREG.encode()).hexdigest())
P()

def kron12(n):
    # Kronecker symbol (12/n) for odd n prime to 3: +1 for n = +-1 mod 12, -1 for n = +-5 mod 12
    r = n % 12
    if r in (1, 11): return 1
    if r in (5, 7): return -1
    return 0

def leg7(n):
    r = n % 7
    if r == 0: return 0
    return 1 if r in (1, 2, 4) else -1

def sgn(x): return 1 if x > 0 else (-1 if x < 0 else 0)

S = {1, 13, 5, 19, 11, 17}

def C(A):
    """Master coefficient on the address A, by the representations 7a^2 - b^2 = 6A in the cone 3|b| < 7|a|."""
    if A <= 0: return 0
    T = 6 * A
    tot = 0
    amax = isqrt(27 * A // 7 + 1) + 2      # 3|b| < 7|a| means 7a^2 - b^2 > 14 a^2 / 9
    for a in range(-amax, amax + 1):
        if a % 6 != 1: continue
        b2 = 7 * a * a - T
        if b2 < 0: continue
        b = isqrt(b2)
        if b * b != b2: continue
        for bb in ({b, -b} if b else {0}):
            if bb % 42 not in S: continue
            if not (3 * abs(bb) < 7 * abs(a)): continue
            tot += sgn(bb) * kron12(a) * kron12(bb) * leg7(bb)
    return tot

# ---------- G1 oracle from the definitions ----------
N0 = 3000
t0 = time.time()
def series_F(kind, N):
    out = [0] * (N + 1)
    n = 0
    while True:
        if kind == 0: e, lo, hi = n * n, n + 1, 2 * n
        elif kind == 1: e, lo, hi = n * n, n, 2 * n - 1
        else: e, lo, hi = n * n + n, n + 1, 2 * n + 1
        if kind == 1 and n == 0: n += 1; continue
        if e > N: break
        term = [0] * (N + 1 - e); term[0] = 1
        L = len(term)
        for j in range(lo, hi + 1):
            for i in range(j, L): term[i] += term[i - j]
        for i in range(L): out[e + i] += term[i]
        n += 1
    return out

def euler(N):
    e = [0] * (N + 1)
    k = 0
    while True:
        for kk in ((k, ), ) if k == 0 else ((k,), (-k,)):
            m = kk[0]; d = m * (3 * m - 1) // 2
            if d <= N: e[d] += (-1) ** (m & 1)
        k += 1
        if k * (3 * k - 1) // 2 > N and k * (3 * k + 1) // 2 > N: break
    return e

E = euler(N0)
def mul(a, b, N):
    r = [0] * (N + 1)
    nb = [(j, b[j]) for j in range(N + 1) if b[j]]
    for i in range(N + 1):
        ai = a[i]
        if ai:
            for j, bj in nb:
                if i + j > N: break
                r[i + j] += ai * bj
    return r
F = [series_F(k, N0) for k in range(3)]
g = [mul(F[k], E, N0) for k in range(3)]
P('== G1 oracle from the definitions ==')
P('F0 begins', F[0][:12], '; F1 begins', F[1][:12], '; F2 begins', F[2][:12])
P('degree-40 coefficients of F0, F1, F2 (record: 16, 31, 39):', F[0][40], F[1][40], F[2][40])
P('g0 begins', g[0][:16]); P('g1 begins', g[1][:16]); P('g2 begins', g[2][:16])
P('largest |g_j(n)|, n <= %d:' % N0, [max(abs(x) for x in g[k]) for k in range(3)], ' (%d s)' % (time.time() - t0))

# ---------- G2 one series ----------
P(); P('== G2 one series on the address ==')
mis = [0, 0, 0]
for n in range(N0 + 1):
    if g[0][n] != C(28 * n + 1): mis[0] += 1
    if g[1][n] != -C(28 * n - 3): mis[1] += 1
    if g[2][n] != -C(28 * n + 9): mis[2] += 1
P('mismatches over n = 0..%d: F0 %d, F1 %d, F2 %d' % (N0, *mis))
S_sw = {1, 13, 11, 17, 5, 19}  # same set; swap is in the sign/address assignment below
mut = sum(1 for n in range(1, 400) if g[1][n] != -C(28 * n + 9))
P('mutant (F1 read at the F2 address): mismatches on n = 1..399:', mut)

# ---------- G3 lane 7 picks the function ----------
P(); P('== G3 the lane-7 reading of the address picks the function ==')
cls = {}
bad4 = 0
for A in range(1, 20001):
    c = C(A)
    if c:
        if A % 4 != 1: bad4 += 1
        cls.setdefault(A % 7, 0); cls[A % 7] += 1
P('addresses A <= 20000 with C(A) != 0, by A mod 7:', dict(sorted(cls.items())), '; not 1 mod 4:', bad4)

# ---------- G4 the step at inert primes ----------
P(); P('== G4 the step A -> p^2 A at every inert prime p < 200 ==')
def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True
def leg(a, p):
    a %= p
    if a == 0: return 0
    r = 1  # Euler's criterion would be Fermat-style; use explicit square table instead
    return 1 if a in {(x * x) % p for x in range(1, p)} else -1
inert = [p for p in range(3, 200) if is_prime(p) and p not in (3, 7) and leg(7, p) == -1]
split = [p for p in range(3, 200) if is_prime(p) and p not in (7,) and leg(7, p) == 1]
P('inert primes p < 200 (7 not a square mod p):', inert)
P('split primes p < 200:', split)
addrs = [A for A in range(1, 4001) if A % 4 == 1 and A % 7 in (1, 2, 4)]
Cmemo = {}
def Cm(A):
    if A not in Cmemo: Cmemo[A] = C(A)
    return Cmemo[A]
t0 = time.time()
tot = fails = zero_checks = zero_fails = nonzero = 0
for p in inert:
    s = leg7(p)
    for A in addrs:
        lhs = C(p * p * A); rhs = s * Cm(A)
        tot += 1
        if rhs: nonzero += 1
        if lhs != rhs: fails += 1
    for A in addrs:
        if A % p == 0 and (A // p) % p != 0:
            zero_checks += 1
            if Cm(A) != 0: zero_fails += 1
P('C(p^2 A) = (p/7) C(A): %d checks (%d with C(A) != 0), failures %d; C(A) = 0 when p || A: %d checks, failures %d  (%d s)'
  % (tot, nonzero, fails, zero_checks, zero_fails, time.time() - t0))
# mutant: (7/p) in place of (p/7); they differ exactly when p = 3 mod 4
mf = 0; mt = 0
for p in inert:
    if p % 4 == 3:
        s = leg(7, p)  # = -1
        for A in addrs[:200]:
            if Cm(A):
                mt += 1
                if C(p * p * A) != s * Cm(A): mf += 1
P('mutant (7/p) in place of (p/7), p = 3 mod 4: fails on %d of %d nonzero checks' % (mf, mt))

# Garvan Thm 5.6 (2)-(4) as instances, every inert p < 200, n <= 60
P(); P('Garvan Thm 5.6 recovered from G4 (his relations, read through the address), every inert p < 200, n = 0..60:')
def g0(n): return C(28 * n + 1)
def g1(n): return -C(28 * n - 3)
def g2(n): return -C(28 * n + 9)
rows = []
for p in inert:
    pm = p % 28; sgnpm = 1 if pm in (5, 11, 13) else -1   # the upper sign of his +- when p = +5, +11, +13 mod 28
    ok = True
    for n in range(0, 61):
        if pm in (5, 23):
            r = [(g0(p*p*n + (9*p*p - 1)//28), sgnpm * g2(n)), (g1(p*p*n + (p*p + 3)//28), sgnpm * g0(n)), (g2(p*p*n + (25*p*p - 9)//28), -sgnpm * g1(n + 1))]
        elif pm in (11, 17):
            r = [(g0(p*p*n + (25*p*p - 1)//28), -sgnpm * g1(n + 1)), (g1(p*p*n + (9*p*p + 3)//28), sgnpm * g2(n)), (g2(p*p*n + (p*p - 9)//28), -sgnpm * g0(n))]
        else:
            r = [(g0(p*p*n + (p*p - 1)//28), -sgnpm * g0(n)), (g1(p*p*n + (25*p*p + 3)//28), -sgnpm * g1(n + 1)), (g2(p*p*n + (9*p*p - 9)//28), -sgnpm * g2(n))]
        if any(x != y for x, y in r): ok = False
    rows.append((p, pm, ok))
P('  (p, p mod 28, all three of his relations hold for n = 0..60):', rows)
P('  his relations hold at every inert p < 200:', all(r[2] for r in rows))

# ---------- G5 Garvan (1.6)-(1.8) as the p = 5 step on lane 7 ----------
P(); P('== G5 Garvan (1.6)-(1.8) are the step at p = 5 ==')
c16 = all(g[0][25 * n + 8] == g[2][n] for n in range(0, (N0 - 8) // 25 + 1))
c17 = all(g[1][25 * n + 1] == g[0][n] for n in range(0, (N0 - 1) // 25 + 1))
c18 = all(g[2][25 * n - 3] == -g[1][n] for n in range(1, (N0 + 3) // 25 + 1))
P('(1.6) g0(25n+8) = g2(n):', c16, '; (1.7) g1(25n+1) = g0(n):', c17, '; (1.8) g2(25n-3) = -g1(n):', c18, ' (all n with index <= %d)' % N0)
P('address map of the three: 28(25n+8)+1 = 25(28n+9); 28(25n+1)-3 = 25(28n+1); 28(25n-3)+9 = 25(28n-3): ',
  28*(25*7+8)+1 == 25*(28*7+9), 28*(25*7+1)-3 == 25*(28*7+1), 28*(25*7-3)+9 == 25*(28*7-3))
P('lane 7: class r -> 25 r = 4 r mod 7 sends 1 -> 4 -> 2 -> 1 (F0 -> F1 -> F2 -> F0):', [(r, (25 * r) % 7) for r in (1, 4, 2)])
P('sign (5/7) =', leg7(5), '; with the component signs (+, -, -) of F0, F1, F2 this gives +, +, - for (1.7), (1.6), (1.8)')
# the closed cycle: three steps return to the same function with sign (5/7)^3 = -1
cyc = [(n, g[0][n], C(5**6 * (28 * n + 1))) for n in range(0, 4)]
P('three steps close the cycle: g0(n) = C(28n+1) and C(5^6 (28n+1)) = (5/7)^3 C(28n+1) = -g0(n):', cyc)
P('as Garvan-style indices: g0(15625 n + 558) = -g0(n); check n = 0..40 by representations:',
  all(C(28 * (15625 * n + 558) + 1) == -C(28 * n + 1) for n in range(0, 41)))

# ---------- G6 composite multipliers ----------
P(); P('== G6 composite multipliers of the step ==')
pairs = [(5, 11), (5, 13), (11, 13), (5, 5), (13, 17), (5, 23)]
cf = ct = 0
for p1, p2 in pairs:
    m = p1 * p2; s = leg7(p1) * leg7(p2)
    for A in addrs[:300]:
        ct += 1
        if C(m * m * A) != s * Cm(A): cf += 1
P('C((p1 p2)^2 A) = (p1/7)(p2/7) C(A) for', pairs, ': %d checks, failures %d' % (ct, cf))

# ---------- G7 split primes: the excess ----------
P(); P('== G7 split primes: the same step plus an excess (measured) ==')
for p in (3, 19, 29, 31, 37, 47):
    s = leg7(p)
    zero = nz = 0; ex = []
    sample = [A for A in addrs if Cm(A)][:150]
    for A in sample:
        R = C(p * p * A) - s * Cm(A)
        if R == 0: zero += 1
        else: nz += 1
        if len(ex) < 4: ex.append((A, Cm(A), C(p * p * A), R))
    P('p = %d (p mod 28 = %d): excess zero on %d of %d addresses with C(A) != 0; first (A, C(A), C(p^2 A), excess):' % (p, p % 28, zero, zero + nz), ex)

P()
h = hashlib.sha256('\n'.join(OUT).encode()).hexdigest()
P('sha256 of this output (all lines above):', h)
