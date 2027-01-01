"""MEASURED BASELINE (floating point, outside the CRAM path; every number printed is a measured baseline).
Judges for items 2 and 3, written after the exact item-3 run returned 0 at every order.

J1 (item 3): the cone sums g_j(t z) = (q;q)_inf F_j at q = t z go to 0 at z = 1, -1, e(1/3): measured |g_j| at several t.
J2 (item 3, a control that is not zero): the same cone and cells with the weight w_c = sgn(b)(12/b)(b/7) [a = 1 mod 6], the factor
    (12/a) dropped. The exact cylinder prediction  S(eps) = A/eps + B/sqrt(eps) + Z + o(1)  (A, B, Z from the cells, computed exactly in
    item3_control_exact.py) against direct summation of sum w_c exp(-eps Q/168) over the cone.
J3 (item 2, the continuum read through the lanes): as q -> 1, F_j(q) sqrt(eps/(2 pi)) exp(-pi^2/(42 eps)) -> (2/sqrt7) sin(pi k_j/7), k_j = 1, 2, 3,
    from rho(S) applied to the principal part q^(-1/168) v0 of H^(7) (Claude's reading of Andersen's Lemma 2.5 with W2's S-matrix).
"""
import math, cmath, sys
from math import isqrt
sys.setrecursionlimit(10000)

def kron12(n):
    r = n % 12
    return 1 if r in (1, 11) else (-1 if r in (5, 7) else 0)
def leg7(n):
    r = n % 7
    return 0 if r == 0 else (1 if r in (1, 2, 4) else -1)
def sgn(x): return 1 if x > 0 else (-1 if x < 0 else 0)
S = {1, 13, 5, 19, 11, 17}
def C(A):
    if A <= 0: return 0
    T = 6 * A; tot = 0
    amax = isqrt(27 * A // 7 + 1) + 2
    for a in range(-amax, amax + 1):
        if a % 6 != 1: continue
        b2 = 7 * a * a - T
        if b2 < 0: continue
        b = isqrt(b2)
        if b * b != b2: continue
        for bb in ({b, -b} if b else {0}):
            if bb % 42 not in S or not (3 * abs(bb) < 7 * abs(a)): continue
            tot += sgn(bb) * kron12(a) * kron12(bb) * leg7(bb)
    return tot

N = 9000
g = [[C(28 * n + 1) for n in range(N + 1)], [-C(28 * n - 3) for n in range(N + 1)], [-C(28 * n + 9) for n in range(N + 1)]]
# partition numbers
p = [0] * (N + 1); p[0] = 1
for n in range(1, N + 1):
    s = 0; k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        if g1 > n: break
        sg = 1 if k % 2 else -1
        s += sg * p[n - g1]
        g2 = k * (3 * k + 1) // 2
        if g2 <= n: s += sg * p[n - g2]
        k += 1
    p[n] = s
F = []
for j in range(3):
    nz = [(k, g[j][k]) for k in range(N + 1) if g[j][k]]
    Fj = [0] * (N + 1)
    for n in range(N + 1):
        Fj[n] = sum(c * p[n - k] for k, c in nz if k <= n)
    F.append(Fj)
print('oracle: F0, F1, F2 begin', F[0][:10], F[1][:10], F[2][:10], '(Garvan p. 3: F0 = 1 + q + q^3 + q^4 + q^5 + 2q^7 ...)')

print('\nJ1 cone sums at roots of unity (|g_j(t z)|, measured baseline):')
for d, z in ((1, 1), (2, -1), (3, cmath.exp(2j * math.pi / 3))):
    for t in (0.9, 0.95, 0.98, 0.99):
        vals = []
        for j in range(3):
            s = 0; tz = 1
            for n in range(N + 1):
                if g[j][n]: s += g[j][n] * (t ** n) * (z ** n)
            vals.append(abs(s))
        print('  order %d, t = %.2f: |g_0|, |g_1|, |g_2| = %s' % (d, t, ['%.3e' % v for v in vals]))

print('\nJ3 the growth of F_j at q -> 1 against (2/sqrt7) sin(pi k/7):')
pred = [2 / math.sqrt(7) * math.sin(math.pi * k / 7) for k in (1, 2, 3)]
print('  prediction k = 1, 2, 3:', ['%.10f' % x for x in pred], '; ratios F1/F0 -> %.10f, F2/F0 -> %.10f' % (pred[1] / pred[0], pred[2] / pred[0]))
for eps in (0.08, 0.05, 0.035, 0.025, 0.02):
    out = []
    for j in range(3):
        # sum F_j(n) e^{-eps n}, scaled; use logs to avoid overflow
        m = max(range(N + 1), key=lambda n: math.log(F[j][n]) - eps * n if F[j][n] > 0 else -1e300)
        L0 = math.log(F[j][m]) - eps * m
        s = sum(math.exp(math.log(F[j][n]) - eps * n - L0) for n in range(N + 1) if F[j][n] > 0)
        val = L0 + math.log(s)   # log F_j(e^-eps)
        norm = val + 0.5 * math.log(eps / (2 * math.pi)) - math.pi ** 2 / (42 * eps)
        out.append(math.exp(norm))
    print('  eps = %.3f: F_j sqrt(eps/2pi) e^(-pi^2/(42 eps)) = %s ; F1/F0 = %.10f ; F2/F0 = %.10f' % (eps, ['%.10f' % x for x in out], out[1] / out[0], out[2] / out[0]))
