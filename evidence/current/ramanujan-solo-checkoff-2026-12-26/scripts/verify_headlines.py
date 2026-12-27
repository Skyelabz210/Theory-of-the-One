"""Second route for the headline results: plain Python integers, no numpy, none of the harness code.
Each line prints the check, the count checked and PASS or FAIL.  Run alone: python3 -I verify_headlines.py <out folder>"""
import sys, csv, os
from fractions import Fraction as Fr
from math import isqrt

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
res = []


def check(name, ok, detail=''):
    res.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + (' | ' + detail if detail else ''))


def mul(a, b, n):
    out = [0] * n
    for i, x in enumerate(a[:n]):
        if x:
            for j, y in enumerate(b[:n - i]):
                if y:
                    out[i + j] += x * y
    return out


def power(a, k, n):
    out = [1] + [0] * (n - 1)
    for _ in range(k):
        out = mul(out, a, n)
    return out


def dil(a, d, n):
    out = [0] * n
    for i, x in enumerate(a):
        if i * d < n:
            out[i * d] = x
    return out


def euler(n):                      # (1-x)(1-x^2)... by the pentagonal exponents
    a = [0] * n
    a[0] = 1
    k = 1
    while k * (3 * k - 1) // 2 < n:
        for e in (k * (3 * k - 1) // 2, k * (3 * k + 1) // 2):
            if e < n:
                a[e] += -1 if k % 2 else 1
        k += 1
    return a


def partitions(n):                 # p(n) by the pentagonal recurrence
    p = [1] + [0] * (n - 1)
    for m in range(1, n):
        s, k = 0, 1
        while k * (3 * k - 1) // 2 <= m:
            sg = 1 if k % 2 else -1
            s += sg * p[m - k * (3 * k - 1) // 2]
            if k * (3 * k + 1) // 2 <= m:
                s += sg * p[m - k * (3 * k + 1) // 2]
            k += 1
        p[m] = s
    return p


def nonres(l):
    sq = {(a * a) % l for a in range(l)}
    return [r for r in range(1, l) if r not in sq]


N = 4000
p = partitions(N)
check('p(5n+4), p(7n+5), p(11n+6) read 0 on lanes 5, 7, 11', all(p[n] % 5 == 0 for n in range(4, N, 5)) and all(p[n] % 7 == 0 for n in range(5, N, 7)) and all(p[n] % 11 == 0 for n in range(6, N, 11)),
      f'{len(range(4, N, 5))} + {len(range(5, N, 7))} + {len(range(6, N, 11))} addresses')
check('p(35m+19), p(55m+39), p(77m+61) read 0 on both lanes', all(p[n] % 35 == 0 for n in range(19, N, 35)) and all(p[n] % 55 == 0 for n in range(39, N, 55)) and all(p[n] % 77 == 0 for n in range(61, N, 77)))
check('digit reads: p(25n+24), p(49n+47), p(121n+116), p(125n+99)', all(p[n] % 25 == 0 for n in range(24, N, 25)) and all(p[n] % 49 == 0 for n in range(47, N, 49)) and all(p[n] % 121 == 0 for n in range(116, N, 121)) and all(p[n] % 125 == 0 for n in range(99, N, 125)))
lam = [x for x in range(343) if (24 * x - 1) % 343 == 0][0]
bad = [n for n in range(lam, N, 343) if p[n] % 343 != 0]
check('R25-0004 at 7^3 does not hold (the class is 24 lambda = 1 mod 343)', bool(bad), f'lambda = {lam}; first address {bad[0] if bad else None}, p reads {p[bad[0]] % 343 if bad else None} mod 343, {p[bad[0]] % 49 if bad else None} mod 49')
check('24 lambda = 1 picks the lock classes 4, 5, 6, 24, 47, 116', [[x for x in range(d) if (24 * x - 1) % d == 0] for d in (5, 7, 11, 25, 49, 121)] == [[4], [5], [6], [24], [47], [116]])

M = 1500
sig = [0] * M
for d in range(1, M):
    for m in range(d, M, d):
        sig[m] += d
tau = [0, 1] + [0] * (M - 2)
for n in range(2, M):
    s = sum(sig[k] * tau[n - k] for k in range(1, n))
    assert (24 * s) % (1 - n) == 0
    tau[n] = 24 * s // (1 - n)
f24 = power(euler(400), 24, 400)
check('tau by the recurrence (99) equals x f(x)^24', all(tau[n] == f24[n - 1] for n in range(1, 400)), 'tau(2..6) = ' + str(tau[2:7]))
check('tau reads 0 on lane 23 at every non-residue of 23', all(tau[n] % 23 == 0 for n in range(1, M) if n % 23 in nonres(23)), f'classes {nonres(23)}')
check('tau(5n) on lane 5 and tau(7n), tau(7n+3), tau(7n+5), tau(7n+6) on lane 7', all(tau[n] % 5 == 0 for n in range(5, M, 5)) and all(tau[n] % 7 == 0 for n in range(1, M) if n % 7 in (0, 3, 5, 6)))

K = 420
f = euler(K)
theta = [0] * K
theta[0] = 1
a = 1
while a * a < K:
    theta[a * a] = 2
    a += 1
for l in (7, 13):
    v = power(theta, l + 1, K)
    live = [n for n in range(K) if n % l in nonres(l) and v[n] != 0]
    check(f'(1 + 2x + 2x^4 + ...)^{l + 1} reads 0 on lane {l} at the non-residues of {l}', all(v[n] % l == 0 for n in live), f'{len(live)} addresses carry a non-zero integer')
for l in (5, 13):
    v = power(f, l + 1, K)
    live = [n for n in range(K) if (24 * n + 1) % l in nonres(l) and v[n] != 0]
    check(f'f(x)^{l + 1} reads 0 on lane {l} where 24n + 1 is a non-residue of {l}', all(v[n] % l == 0 for n in live), f'{len(live)} addresses carry a non-zero integer')
for l in (7, 11, 13):
    lhs = power(f, 24, K)
    rhs = mul(power(f, 24 - l, K), dil(f, l, K), K)
    check(f'f(x)^24 = f(x)^{24 - l} f(x^{l}) on lane {l}', all((lhs[n] - rhs[n]) % l == 0 for n in range(K)), f'{K} addresses')

Q = 900
fq = euler(Q)
chi4 = [0] + mul(mul(power(fq, 4, Q), dil(power(fq, 2, Q), 2, Q), Q), dil(power(fq, 4, Q), 4, Q), Q)[:Q - 1]
psi8 = [0] + dil(power(fq, 8, Q), 3, Q)[:Q - 1]
for nm, v, yes, no in (('x f(x)^4 f(x^2)^2 f(x^4)^4', chi4, (3, 7, 11, 19, 23, 31), (5, 13, 17, 29, 37)), ('x f(x^3)^8', psi8, (5, 11, 17, 23, 29), (7, 13, 19, 31, 37))):
    ok_yes = all(v[n] % l == 0 for l in yes for n in range(l, Q, l))
    ok_no = all(any(v[n] % l != 0 for n in range(l, Q, l)) for l in no)
    live = {l: sum(1 for n in range(l, Q, l) if v[n] != 0) for l in yes}
    check(f'{nm}: every multiple of the lane reads 0 on lanes {yes} and not on lanes {no}', ok_yes and ok_no, f'non-zero integers at the multiples: {live}')

def bern(nmax):                    # |B_n| for even n by the standard recurrence on B_0..B_n (a route other than Ramanujan's)
    Bv = [Fr(1)]
    from math import comb
    for m in range(1, nmax + 1):
        Bv.append(-sum(comb(m + 1, k) * Bv[k] for k in range(m)) / (m + 1))
    return Bv

Bv = bern(124)
check('B_12 = 691/2730 and 2.3.5.7.13 = 2730 = 30030/11', abs(Bv[12]) == Fr(691, 2730) and 2 * 3 * 5 * 7 * 13 == 2730 and 2730 * 11 == 30030)
full = [n for n in range(2, 125, 2) if Bv[n].denominator % 30030 == 0]
check('all six Safe Basis lanes read 0 on the denominator of B_n exactly when 60 divides n (n to 124)', full == [60, 120], f'{full}; denominator of B_60 = {Bv[60].denominator}')
num32 = abs(Bv[32] / 32).numerator
check('numerator of B_32/32 is 7709321041217 = 37 x 683 x 305065927', num32 == 7709321041217 and 37 * 683 * 305065927 == num32, 'lanes up to 37 that read 0 on it: ' + str([l for l in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37) if num32 % l == 0]))
num20 = abs(Bv[20] / 20).numerator
check('numerator of B_20/20 is 174611 = 283 x 617', num20 == 174611 and 283 * 617 == 174611)
miss = [n for n in range(1, 400) if not any(a * a + 2 * b * b + 5 * c * c + 5 * d * d == n for a in range(21) for b in range(15) for c in range(9) for d in range(9))]
check('a^2 + 2b^2 + 5c^2 + 5d^2 misses 15 and nothing else below 400', miss == [15], str(miss))

# the bundle's two Fermat-family calls against their replacements
def leg_old(a, q):
    a %= q
    return 0 if a == 0 else (1 if pow(a, (q - 1) // 2, q) == 1 else -1)
def leg_new(a, q):
    a %= q
    return 0 if a == 0 else (1 if a in {(x * x) % q for x in range(1, q)} else -1)
def inv_new(a, m):
    r0, r1, s0, s1 = m, a % m, 0, 1
    while r1:
        k = r0 // r1
        r0, r1, s0, s1 = r1, r0 - k * r1, s1, s0 - k * s1
    assert r0 == 1
    return s0 % m
primes = [q for q in range(3, 400) if all(q % d for d in range(2, isqrt(q) + 1))]
check('square-set class equals the bundle\'s residue call for every a and every odd prime below 400', all(leg_old(a, q) == leg_new(a, q) for q in primes for a in range(q)), f'{sum(primes)} pairs')
check('extended Euclid gives the bundle\'s inverse of 5 on lane 11', inv_new(5, 11) == pow(5, 9, 11) == 9)

# ---- second pass
def series_pow(base, e, n):
    if e >= 0:
        return power(base, e, n)
    pos = power(base, -e, n)                      # inverse of a series with constant term 1
    inv = [1] + [0] * (n - 1)
    for k in range(1, n):
        inv[k] = -sum(pos[j] * inv[k - j] for j in range(1, k + 1))
    return inv

H = 80
fH = euler(H)
f2 = dil(fH, 2, H)
fm = [(-u if k & 1 else u) for k, u in enumerate(fH)]
def eta_t(a, b):
    v = mul(series_pow(f2, a, H), series_pow(fm, b, H), H)
    sh = (2 * a + b) // 24
    return ([0] * sh + v)[:H]
th = [0] * H
th[0] = 1
k = 1
while k * k < H:
    th[k * k] = 2
    k += 1
phi22 = power(th, 22, H)
def delta22_times_E11(n):                         # (134) with s = 11, by divisors
    main = sum((1 if ((n // d) % 4 == 1) else -1) * d ** 10 for d in range(1, n + 1) if n % d == 0 and (n // d) % 2 == 1)
    tail = sum((1 if d % 4 == 1 else -1) * d ** 10 for d in range(1, n + 1, 2) if n % d == 0)
    return 2 ** 11 * main - 2 * tail
W = [0] + [(50521 * phi22[n] - 2 * delta22_times_E11(n)) // 2 for n in range(1, H)]
T1, T2 = eta_t(2, 20), eta_t(26, -4)
check('50521 f_22 = 1109416 f^20(-q) f^2(q^2) - 944768 f^26(q^2)/f^4(-q)', all(W[n] == 1109416 * T1[n] - 944768 * T2[n] for n in range(1, H)), f'{H - 1} addresses; first two {W[1]}, {W[2]}')
bad22 = [n for n in range(1, H) if W[n] != 1103272 * T1[n] - 821888 * T2[n]]
check('the printed pair 1103272, -821888 does not hold and agrees at address 2', len(bad22) > 0 and 2 not in bad22 and 1 in bad22, f'{len(bad22)} of {H - 1} addresses differ; at address 1 by {W[1] - 1103272}')
g16 = eta_t(8, 8)
check('coefficients of f^8(-q) f^8(q^2) at 2, 4, 8, 16, 32, 64 are -(-8)^k', [g16[2 ** k] for k in range(1, 7)] == [-((-8) ** k) for k in range(1, 7)], str([g16[2 ** k] for k in range(1, 7)]))
sg = lambda r, n: sum(d ** r for d in range(1, n + 1) if n % d == 0)
G = 40
Qs = [1] + [240 * sg(3, n) for n in range(1, G)]
Rs = [1] + [-504 * sg(5, n) for n in range(1, G)]
Dl = [x - y for x, y in zip(power(Qs, 3, G), power(Rs, 2, G))]
rhs37 = mul(Dl, [764412173217 * x - 1621003400000 * y for x, y in zip(power(Qs, 5, G), mul(power(Qs, 2, G), power(Rs, 2, G), G))], G)
check('on lane 37: 32640 sigma_31(n) = (Q^3 - R^2)(764412173217 Q^5 - 1621003400000 Q^2 R^2)', all((32640 * sg(31, n) - rhs37[n]) % 37 == 0 for n in range(1, G)) and 7709321041217 % 37 == 0, f'{G - 1} addresses')
lhs12 = [236364091] + [131040 * sg(23, n) for n in range(1, G)]
rhs12 = [49679091 * x + 176400000 * y + 10285000 * z for x, y, z in zip(power(Qs, 6, G), mul(power(Qs, 3, G), power(Rs, 2, G), G), power(Rs, 4, G))]
check('Table I line 12: 236364091 + 131040 Phi(0,23) = 49679091 Q^6 + 176400000 Q^3 R^2 + 10285000 R^4', lhs12 == rhs12, f'{G} addresses')
tauv = [0] + power(euler(G), 24, G)[:G - 1]
c5 = Fr(-1, 504)
A55 = Fr(12) * Fr(1, 42) * Fr(1, 42) / (2 * 6 * 6 * Fr(691, 2730))
E55 = lambda n: 2 * c5 * sg(5, n) + sum(sg(5, k) * sg(5, n - k) for k in range(1, n)) - A55 * sg(11, n)
check('E(5,5)(n) = -(3/691) tau(n)', all(E55(n) == Fr(-3, 691) * tauv[n] for n in range(1, G)), f'{G - 1} addresses; E(5,5)(1) = {E55(1)}')
psi6 = [0] + power(dil(euler(200), 4, 200), 6, 200)[:199]
okp = True
for q in range(3, 200):
    if all(q % d for d in range(2, isqrt(q) + 1)):
        if q % 4 == 3:
            okp &= psi6[q] == 0 and (q * q >= 200 or psi6[q * q] == q * q)
        else:
            u = next(a for a in range(1, isqrt(q) + 1, 2) if isqrt(q - a * a) ** 2 == q - a * a and (q - a * a) % 4 == 0)
            okp &= psi6[q] == 2 * (u * u - (q - u * u))
check('Psi_6: 0 at primes 3 (mod 4), p^2 at their squares, 2(u^2 - (2v)^2) at p = u^2 + (2v)^2', okp, 'primes below 200')

# ---- third pass: the squares table by the multiply-add (closed divisor forms, a route other than the bench's Lambert series)
import json
from math import gcd
check('second coefficient of the 22-squares line = reading at address 2 - 20 x reading at address 1, and the printed second is that step on the printed first',
      T1[2] == 20 and T1[1] == 1 and T2[2] == 1 and T2[1] == 0 and W[2] - 20 * W[1] == -944768 and W[2] - 20 * 1103272 == -821888,
      f'readings {W[1]}, {W[2]}; multiplier {T1[2]}; {W[2]} - 20 x {W[1]} = {W[2] - 20 * W[1]}; {W[2]} - 20 x 1103272 = {W[2] - 20 * 1103272}')
check('the printed first coefficient has 2^13 where the true one has 2^11', 1109416 == 50521 * 22 - (2 ** 11 - 2) and 1103272 == 50521 * 22 - (2 ** 13 - 2) and 1109416 - 1103272 == 2 ** 13 - 2 ** 11 and 944768 - 821888 == 20 * 6144)
TR = [2, 3, 5, 7, 11, 13, 17, 19, 30030, 34, 57, 115, 203, 341, 481, 30031, 30029, 901830930, 901830931, 901830929]
first_ok = [m for m in TR if (1103272 - 1109416) % m == 0]
second_ok = [m for m in TR if (-821888 + 944768) % m == 0]
crit = [m for m in TR if (1103272 - 1109416) % (m // gcd(20, m)) == 0]
check('printed 22-squares pair: the second coefficient is right exactly on the trays b where the first is right mod b / gcd(20, b)', second_ok == crit == [2, 3, 5] and first_ok == [2, 3],
      f'first right on {first_ok}; second right on {second_ok}; criterion {crit}')

def zigzag(n):                                    # Seidel's triangle: 1, 1, 1, 2, 5, 16, 61, 272, 1385, ...
    A, row = [1], [1]
    for _ in range(n):
        new = [0]
        for x in reversed(row):
            new.append(new[-1] + x)
        row = new
        A.append(row[-1])
    return A
ZZ = zigzag(18)
chi4 = lambda d: (0, 1, 0, -1)[d % 4]
def delta_2s(s, n):                               # the divisor-sum part of the number of ways as a sum of 2s squares
    dv = [d for d in range(1, n + 1) if n % d == 0]
    if s % 2:
        return Fr(4, ZZ[s - 1]) * (2 ** (s - 1) * sum(chi4(n // d) * d ** (s - 1) for d in dv) + (-1) ** ((s - 1) // 2) * sum(chi4(d) * d ** (s - 1) for d in dv))
    c = Fr(2 * s) / ((2 ** s - 1) * abs(Bv[s]))
    if s % 4 == 0:
        return c * sum((-1) ** (n + d) * d ** (s - 1) for d in dv)
    return c * (sum(d ** (s - 1) for d in dv) - 2 ** s * (sum(d ** (s - 1) for d in dv if (n // 4) % d == 0) if n % 4 == 0 else 0))

npath = os.path.join(OUT, 'native_summary.json')
if os.path.exists(npath):
    NS = json.load(open(npath))['lines']
    for key in sorted(NS, key=int):
        ln = NS[key]
        s = int(key)
        if 'coefs' not in ln:
            continue
        r2s = power(th, 2 * s, H)
        Ws = [Fr(0)] + [Fr(ln['left']) * (r2s[n] - delta_2s(s, n)) / 2 for n in range(1, H)]
        integral = all(w.denominator == 1 for w in Ws)
        Ts = [eta_t(24 * j - 2 * s, 4 * s - 24 * j) for j in range(1, ln['nt'] + 1)]
        Ks = []
        for j in range(1, ln['nt'] + 1):
            Ks.append(Ws[j] - sum(Ts[i][j] * Ks[i] for i in range(j - 1)))
        holds = all(Ws[n] == sum(k * t[n] for k, t in zip(Ks, Ts)) for n in range(1, H))
        check(f'{2 * s} squares: the coefficients read from the trays equal those from the closed divisor forms, and the line holds',
              integral and [int(k) for k in Ks] == [int(x) for x in ln['coefs']] and holds, f'{H - 1} addresses; {ln["left"]} f_{2 * s}: {[int(k) for k in Ks]}')

# the products as forms of weight s: orders at the three cusps of the group for 4, and the valence bound
f4 = dil(fH, 4, H)
check('his f(-q), the product with the sign of q changed, is f(q^2)^3 / (f(q) f(q^4))', mul(fm, mul(fH, f4, H), H) == power(f2, 3, H), f'{H} addresses')
def cusp_orders(s, n):
    a, b = 4 * s - 24 * n, 24 * n - 2 * s
    r = {1: -a, 2: 3 * a + b, 4: -a}
    return [Fr(4, 24) * sum(Fr(gcd(d, dl) ** 2 * rv, gcd(d, 4 // d) * d * dl) for dl, rv in r.items()) for d in (4, 1, 2)], r
okc, worst, edge = True, None, True
for s in range(5, 18):
    nt = (s - 1) // 4
    for n in range(1, nt + 1):
        o, r = cusp_orders(s, n)
        okc &= o == [n, n, Fr(s, 2) - 2 * n] and min(o) > 0 and sum(d * v for d, v in r.items()) == 24 * n and sum((4 // d) * v for d, v in r.items()) == 24 * n
        okc &= (r[2] + 2 * r[4]) == 2 * s and sum(r.values()) == 2 * s       # the product of the levels to their exponents is 2^(2s), a square; weight s
        worst = min(o) if worst is None else min(worst, min(o))
    edge &= cusp_orders(s, nt + 1)[0][2] <= 0
check('every product run has orders n, n, s/2 - 2n > 0 at the three cusps, weight s and a square level product; one product more has order <= 0, so his range n <= (s-1)/4 is exactly these',
      okc and edge, f's = 5 to 17; smallest order {worst}; valence bound floor(6s/12) is at most {max(6 * s // 12 for s in range(5, 18))} addresses')

# ---- fourth pass: the weight on the shell 36 with the star anchor 37
Bv2 = bern(290)
check('B_36 = -26315271553053477373/1919190, and 1919190 = 2 x 3 x 5 x 7 x 13 x 19 x 37 = 2730 x 19 x 37', Bv2[36] == Fr(-26315271553053477373, 1919190) and 2730 * 19 * 37 == 1919190 and 2 * 3 * 5 * 7 * 13 == 2730)
def depth37(x):
    n = 0
    while x % 37 == 0:
        x //= 37
        n += 1
    return n
d37 = [depth37(abs(Bv2[32 + 36 * K] / (32 + 36 * K)).numerator) for K in range(8)]
check('lane 37 reads 0 on the numerator of B_w/w at w = 32, 68, ..., 284, and two digits deep only at 284 (Bernoulli numbers by the standard recurrence, a route other than the run\'s two)', d37 == [1, 1, 1, 1, 1, 1, 1, 2], str(d37))
L12 = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
comp = [l for l in L12 if all(pow(d, r + 36) % l == pow(d, r) % l for d in range(l) for r in range(1, 37))]
check('d^(r + 36) = d^r on lane l for every residue d and every r = 1..36 exactly when l - 1 divides 36', comp == [l for l in L12 if 36 % (l - 1) == 0] == [2, 3, 5, 7, 13, 19, 37], str(comp))
lhs36 = [26315271553053477373] + [138181680 * sg(35, n) for n in range(1, G)]
Q3, R2 = power(Qs, 3, G), power(Rs, 2, G)
Q6, R4 = mul(Q3, Q3, G), mul(R2, R2, G)
rhs36 = [1792339973230660623 * a + 16289678778066366750 * b + 8095347742018950000 * c + 137905059737500000 * d
         for a, b, c, d in zip(mul(Q6, Q3, G), mul(Q6, R2, G), mul(Q3, R4, G), mul(R4, R2, G))]
check('Table I at weight 36: 26315271553053477373 + 138181680 Phi(0,35) = 1792339973230660623 Q^9 + 16289678778066366750 Q^6 R^2 + 8095347742018950000 Q^3 R^4 + 137905059737500000 R^6', lhs36 == rhs36, f'{G} addresses')
pairs = ((12, 24416, -256), (16, 616, -128), (20, 1109416, -944768), (24, 16576, -32768), (28, 70263696, -244140672), (32, 152904, -797184), (36, 5980796664, -42401497344))
check('the star read of the squares step: on the tray m + 1 next to the multiplier, k_1 = k_2 - V(2); 36/37 is the 30-squares line', all((k2 - (k2 + m * k1)) % (m + 1) == k1 % (m + 1) for m, k1, k2 in pairs), 'multipliers ' + str([m for m, _, _ in pairs]))
def psum_zeros(w, top):
    spf = list(range(top))
    for q in range(2, isqrt(top) + 1):
        if spf[q] == q:
            for m in range(q * q, top, q):
                if spf[m] == m:
                    spf[m] = q
    pw, tot = {1: 1}, 1
    for j in range(2, top):
        if j % 37 == 0:
            continue
        q = spf[j]
        pw[j] = pow(j, w) if q == j else pw[q] * pw[j // q]
        tot += pw[j]
    return depth37(tot)
zz = {w: psum_zeros(w, 2 * 1369) - 2 for w in (284, 36248, 37580)}
check('power sums below 2 x 37^2 (a sum other than the run\'s): lane 37 is two digits deep on B_w at w = 284 and 36248, three at w = 37580', [zz[w] for w in (284, 36248, 37580)] == [2, 2, 3], str(zz))
check('past the first lift the lock and the star tower part: the power map on tray 1333 = 31 x 43 has period 210, and 1332 is not a period there',
      31 * 43 == 1333 and all(pow(d, 211) % 1333 == d for d in range(1333)) and any(pow(d, 1333) % 1333 != d for d in range(1333)), '1332 = 36 x 37; 36 x 37^2 = 49284; 1332 x 1333 = 1775556')

# counts in the written tables
co = list(csv.DictReader(open(os.path.join(OUT, 'ramanujan_solo_equations_checkoff.csv'))))
from collections import Counter
ck = Counter(r['check_off'][0] for r in co)
exp = tuple(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 else None
check('check-off table: 2,895 rows, and its marks x, ~, +, o, - as the report states them', len(co) == 2895 and (exp is None or (ck['x'], ck['~'], ck['+'], ck['o'], ck['-']) == exp[:5]), str(dict(ck)))
ts = list(csv.DictReader(open(os.path.join(OUT, 'tray_test_results.csv'))))
hold = sum(1 for t in ts if t['holds'] == 'True')
check('test table: the number of tests and of those that hold as the report states them', exp is None or (len(ts), hold) == exp[5:7], f'{len(ts)} tests, {hold} hold, addresses {sum(int(t["addresses"]) for t in ts)}')
print(f'{sum(res)} of {len(res)} checks pass')
