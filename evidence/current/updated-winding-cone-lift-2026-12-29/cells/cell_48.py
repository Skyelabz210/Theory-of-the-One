# Cell 48 of the session notebook (notebook.ipynb in this folder).
# Rerun the two original definitions recovered from his earlier sessions (the 682 packings and the 0.3123 distance) by new exact code, and check the 3617 coincidence
# Run run_xk28vd4wz6exw9hex219rt9vcc, admitted 2026-12-30 01:07:02 UTC, 0.7 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time
from math import gcd, isqrt, comb, factorial
from itertools import combinations_with_replacement
from functools import reduce
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_original_definitions.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)
def dec(fr, places=12):
    fr = Fr(fr); s = '-' if fr < 0 else ''; fr = abs(fr); q = fr.numerator*10**places // fr.denominator
    return s + str(q // 10**places) + '.' + str(q % 10**places).zfill(places)

PRE = """PREREGISTERED (29 Dec 2026, evening). TWO ORIGINAL DEFINITIONS, found in his own earlier sessions by search (the pasted synthesis had put other objects in their place), rerun by new code with exact arithmetic.
R1 (the 682). Source: session 'ID 01', 1 April 2026, validation V1. Definition there: every sorted choice of eight curvatures from 1..9 with repeats (12,870 choices); the ninth is each positive integer root k of 6 k^2 - 2 S k + (7 Q - S^2) = 0 (S, Q the sum and sum of squares of the eight), taken once for each sign of the square root; count the cases with (S + k)^2 = 7 (Q + k^2). Predicted: 682.
R2 (the 0.3123). Source: session 'NS NTT Biot-Savart Cyclometic', 7 April 2026. Definition there: primes p in [100, 50000); k_fwd = ((p mod 11) - (p mod 7)) 7^-1 mod 11, k_bwd = ((p mod 7) - (p mod 11)) 11^-1 mod 7, arrow = (k_fwd - k_bwd) mod 77; delta = (arrow at this prime - arrow at the previous prime) mod 77; twins are consecutive primes 2 apart, cousins 4 apart; the number is half the sum over delta of |share among twins - share among cousins|. Predicted: an exact fraction whose decimal expansion begins 0.3123. The inverses are 8 and 2 (7 x 8 = 56 = 5 x 11 + 1; 11 x 2 = 22 = 3 x 7 + 1), read off, not taken by Fermat's theorem as in the April script.
R3 (a coincidence checked). The numerator of c_6 in the entropy run is 3617, the prime in the Bernoulli number B_16. Measured: numerators of c_4..c_10 against the numerators of B_2..B_40. No prediction.
A claim that fails is listed; the run continues."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

P('== R1 the 682 by its original definition ==')
choices = 0; with_sign = 0; distinct_pairs = 0; nine = set(); double = 0; two_roots = 0; maxk = 0; ex = []
for combo in combinations_with_replacement(range(1, 10), 8):
    choices += 1; S = sum(combo); Q = sum(x*x for x in combo); disc = 4*S*S - 24*(7*Q - S*S)
    if disc < 0: continue
    sq = isqrt(disc); roots = []
    for sign in (1, -1):
        num = 2*S + sign*sq
        if num % 12 == 0:
            k = num // 12
            if k > 0 and (S + k)**2 == 7*(Q + k*k): roots.append(k)
    with_sign += len(roots); ds = set(roots); distinct_pairs += len(ds); double += (len(roots) == 2 and len(ds) == 1); two_roots += (len(ds) == 2)
    for k in ds:
        nine.add(tuple(sorted(combo + (k,)))); maxk = max(maxk, k)
        if len(ex) < 3: ex.append((combo, k))
prim = sum(1 for t in nine if reduce(gcd, t) == 1); inside = sum(1 for t in nine if max(t) <= 9)
P(f'choices of eight: {choices}; cases counted as the April script counts them (once per sign of the root): {with_sign}; (choice, distinct root) pairs: {distinct_pairs}; choices with a double root: {double}; choices with two different positive roots: {two_roots}')
P(f'different sets of nine curvatures behind them: {len(nine)}, of which primitive {prim}, with all nine at most 9: {inside}; largest ninth curvature {maxk}; first three: {ex}')
want('R1 682', with_sign == 682)
P(f'682 reproduced: {with_sign == 682}'); P()

P('== R2 the 0.3123 by its original definition ==')
LIM = 50010; sieve = bytearray([1])*LIM; sieve[0] = sieve[1] = 0
for i in range(2, isqrt(LIM) + 1):
    if sieve[i]: sieve[i*i::i] = bytearray(len(sieve[i*i::i]))
primes = [p for p in range(100, 50000) if sieve[p]]
I7, I11 = 8, 2
assert (7*I7) % 11 == 1 and (11*I11) % 7 == 1
def arrow(p):
    kf = (((p % 11) - (p % 7)) * I7) % 11; kb = (((p % 7) - (p % 11)) * I11) % 7
    return (kf - kb) % 77
tw = {}; co = {}; al = {}
prev = arrow(primes[0])
for a, b in zip(primes, primes[1:]):
    cur = arrow(b); d = (cur - prev) % 77; prev = cur; al[d] = al.get(d, 0) + 1
    if b - a == 2: tw[d] = tw.get(d, 0) + 1
    if b - a == 4: co[d] = co.get(d, 0) + 1
T = sum(tw.values()); C = sum(co.values())
tvd = sum(abs(Fr(tw.get(d, 0), T) - Fr(co.get(d, 0), C)) for d in set(tw) | set(co))/2
P(f'primes from 100 to 50,000: {len(primes)}; twin steps {T}, cousin steps {C}; values of delta that occur: {len(al)}')
P(f'distance = {tvd} = {dec(tvd, 10)}; begins 0.3123: {want("R2 0.3123", dec(tvd, 10).startswith("0.3123"))}')
P(f'delta = 76: {al.get(76, 0)} steps, twins {tw.get(76, 0)}, cousins {co.get(76, 0)}; delta = 4: {al.get(4, 0)} steps; delta = 0: twins {tw.get(0, 0)} of {T}, cousins {co.get(0, 0)} of {C}')
P(f'the pasted note\'s 1081/3461 = {dec(Fr(1081, 3461), 10)}; equal to the exact value: {tvd == Fr(1081, 3461)}')
for hi in (10000, 20000, 50000, 200000, 1000000):
    L2 = hi + 10; sv = bytearray([1])*L2; sv[0] = sv[1] = 0
    for i in range(2, isqrt(L2) + 1):
        if sv[i]: sv[i*i::i] = bytearray(len(sv[i*i::i]))
    pr = [p for p in range(100, hi) if sv[p]]; t2 = {}; c2 = {}; pv = arrow(pr[0])
    for a, b in zip(pr, pr[1:]):
        cu = arrow(b); d = (cu - pv) % 77; pv = cu
        if b - a == 2: t2[d] = t2.get(d, 0) + 1
        if b - a == 4: c2[d] = c2.get(d, 0) + 1
    T2 = sum(t2.values()); C2 = sum(c2.values()); v = sum(abs(Fr(t2.get(d, 0), T2) - Fr(c2.get(d, 0), C2)) for d in set(t2) | set(c2))/2
    P(f'  window 100..{hi}: twins {T2}, cousins {C2}, distance {dec(v, 6)}')
P()

P('== R3 the 3617 in c_6 ==')
def eulerian(n):
    A = [1]
    for m in range(2, n + 1): A = [(k + 1)*(A[k] if k < len(A) else 0) + (m - k)*(A[k-1] if k >= 1 else 0) for k in range(m)]
    return A
def Nformula(n, Mm, i, j):
    def F(a): return sum((-1)**k*comb(n, k)*comb((a - k)*Mm + n - 1 - i, n) for k in range(0, min(a, n) + 1))
    return F(j + 1) - F(j)
def polymul(a, b):
    r = [Fr(0)]*(len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i + j] += x*y
    return r
def interp(xs, ys):
    n = len(xs); res = [Fr(0)]*n
    for k in range(n):
        num = [Fr(1)]; den = Fr(1)
        for m in range(n):
            if m != k: num = polymul(num, [Fr(-xs[m]), Fr(1)]); den *= (xs[k] - xs[m])
        for t in range(n): res[t] += ys[k]*num[t]/den
    return res
B = [Fr(1)]
for m in range(1, 41): B.append(-sum(comb(m + 1, k)*B[k] for k in range(m))/(m + 1))
bern = {k: abs(B[k].numerator) for k in range(2, 41, 2)}
def factor(x, bound=2000000):
    f = []; p = 2
    while p*p <= x and p <= bound:
        while x % p == 0: f.append(p); x //= p
        p += 1 if p == 2 else 2
    if x > 1: f.append(x)
    return f
for n in range(4, 11):
    A = eulerian(n); xs = list(range(1, n + 2))
    poly = [[interp(xs, [Fr(Nformula(n, x, i, j)) for x in xs]) for j in range(n)] for i in range(n)]
    c = Fr(0)
    for i in range(n):
        for j in range(i + 1, n):
            d = A[i]*poly[i][j][n - 1] - A[j]*poly[j][i][n - 1]; c += d*d/(A[i]*A[j])
    shared = [(k, gcd(c.numerator, b)) for k, b in bern.items() if b > 1 and gcd(c.numerator, b) > 1]
    P(f'  n = {n}: c_n = {c}; numerator factors {factor(c.numerator)}; Bernoulli numerators sharing a factor (index, factor): {shared}')
P(f'B_16 = {B[16]}')
P(); P(f'claims failed: {failed if failed else "none"}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
