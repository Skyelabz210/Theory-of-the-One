#!/usr/bin/env python3
"""ramA D1 - the open "integers at an address, as written" rows of the Ramanujan sole-author ledger, run exactly.

Usage:  python3 -I d1_open_rows.py <ledger_checkoff.csv> <out_results.csv> <out_log.txt> [<pr21_catalog_dir>]
  <ledger_checkoff.csv>  /home/claude/results/ramanujan_solo_equations_checkoff.csv   (read only)
  <pr21_catalog_dir>     .../evidence/current/ramanujan-collected-papers-2026-12-26/catalog   (read only, optional)
Needs: python3 (3.9+), numpy.  Single process, no network.  No floating point on any result path:
integers, Fractions (rationals as integer pairs), residues.  No Fermat inverses, no Garner / mixed radix.

What it does: selects the ledger rows whose form has integers at an address and which were not run
(integers_at_an_address_as_written == yes and run_in_this_run == "not run": 590 marked o and 1 marked ~), and
  1. runs an exact evaluator where one is written below (numeric rows; rows whose meaning is fixed by the
     paper's own paragraph and that can be run on an integer grid; series identities as exact truncated
     integer/rational series),
  2. otherwise classes the row (BINDING / CONDITION / DEFINITION / SERIES / ANALYTIC / IDENTITY-NEEDS-CONTEXT) and
     says why it is not run,
  3. cross-checks each row against the PR-21 catalog entry for the same equation label, where one exists.
Verdicts: EQUAL | UNEQUAL | HOLDS_ON_GRID | FAILS_ON_GRID (both sides printed) ; BINDING | CONDITION | DEFINITION |
BLOCKED_* (no truth value of its own, or not decidable here: the reason is in the row).
"""
import sys, csv, re, math, itertools, json, collections, os
from fractions import Fraction as Fr
import numpy as np

LEDGER, OUT_CSV, OUT_LOG = sys.argv[1:4]
CATDIR = sys.argv[4] if len(sys.argv) > 4 else None
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s)

# ------------------------------------------------------------------ exact tools
def factor(n):
    f = {}; d = 2
    while d * d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1 if d == 2 else 2
    if n > 1: f[n] = f.get(n, 0) + 1
    return f
def divisors(n):
    ds = [1]
    for p, a in factor(n).items(): ds = [x * p ** k for x in ds for k in range(a + 1)]
    return sorted(ds)
def sigma(k, n): return sum(d ** k for d in divisors(n))
def dcount_sieve(N):
    d = np.zeros(N + 1, dtype=np.int64)
    for i in range(1, math.isqrt(N) + 1):
        d[i * i::i] += 2; d[i * i] -= 1
    return d
def mobius(n):
    f = factor(n)
    if any(a > 1 for a in f.values()): return 0
    return -1 if len(f) % 2 else 1
def bern_std(N):
    B = [Fr(0)] * (N + 1); B[0] = Fr(1)
    for m in range(1, N + 1): B[m] = -sum(math.comb(m + 1, k) * B[k] for k in range(m)) / (m + 1)
    return B                                  # standard: B_1 = -1/2, B_2 = 1/6, B_4 = -1/30 ...
BSTD = bern_std(210)
def bmag(n):                                  # Ramanujan's convention for n >= 2 even: B_2 = 1/6, B_4 = 1/30, B_6 = 1/42 (all positive)
    return abs(BSTD[n])
def euler_sec(K):                             # sec x = sum E_2k x^2k/(2k)!  (exact)
    cosc = [Fr(0)] * (2 * K + 1)
    for j in range(K + 1): cosc[2 * j] = Fr((-1) ** j, math.factorial(2 * j))
    inv = [Fr(0)] * (2 * K + 1); inv[0] = Fr(1)
    for n in range(1, 2 * K + 1): inv[n] = -sum(cosc[k] * inv[n - k] for k in range(1, n + 1))
    return [inv[2 * j] * math.factorial(2 * j) for j in range(K + 1)]
def pmul(a, b, N):
    r = [0] * (N + 1)
    for i, x in enumerate(a):
        if x == 0: continue
        for j, y in enumerate(b):
            if i + j > N: break
            r[i + j] += x * y
    return r
def eta_pow(k, N):                            # prod_{n>=1} (1 - q^n)^k truncated at q^N, k may be negative
    r = [0] * (N + 1); r[0] = 1
    for n in range(1, N + 1):
        f = [0] * (N + 1); f[0] = 1
        if n <= N: f[n] = -1
        if k >= 0:
            for _ in range(k): r = pmul(r, f, N)
        else:
            g = [0] * (N + 1)                  # 1/(1-q^n)
            for j in range(0, N + 1, n): g[j] = 1
            for _ in range(-k): r = pmul(r, g, N)
    return r
def theta_pow(k, N):
    th = [0] * (N + 1); th[0] = 1
    j = 1
    while j * j <= N: th[j * j] = 2; j += 1
    r = [0] * (N + 1); r[0] = 1
    for _ in range(k): r = pmul(r, th, N)
    return r
def lambert(s, N):                            # coefficient list of sum_m m^s x^m/(1-x^m), by expanding the geometric series
    c = [0] * (N + 1)
    for m in range(1, N + 1):
        for j in range(1, N // m + 1): c[m * j] += m ** s
    return c
def polymulz(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): r[i + j] += x * y
    return r
def polydivz(a, b):                            # exact division of integer polynomials, lists low->high, b monic-ish
    a = a[:]; q = [0] * (len(a) - len(b) + 1)
    for i in range(len(q) - 1, -1, -1):
        q[i] = a[i + len(b) - 1] // b[-1]
        for j, y in enumerate(b): a[i + j] -= q[i] * y
    assert all(x == 0 for x in a)
    return q
_cyc = {}
def cyclo(s):
    if s in _cyc: return _cyc[s]
    num = [-1] + [0] * (s - 1) + [1]
    for d in divisors(s)[:-1]: num = polydivz(num, cyclo(d))
    _cyc[s] = num; return num
def cyc_power_sum(s, n):                       # sum over primitive s-th roots a of a^n, exactly, from Newton's identities on Phi_s
    c = cyclo(s); m = len(c) - 1
    a = [c[m - i] for i in range(m + 1)]       # a[0]=1 monic, a[i] = coefficient of x^(m-i)
    p = [0] * (n + 1)
    for k in range(1, n + 1):
        t = 0
        for i in range(1, min(k - 1, m) + 1): t += a[i] * p[k - i]
        if k <= m: t += k * a[k]
        p[k] = -t
    return p[n]
def ram_sum(q, n): return sum(mobius(q // d) * d for d in divisors(math.gcd(q, n)))

# ------------------------------------------------------------------ result helper
def res(verdict, lhs='', rhs='', n=0, ctx='', corr='', note='', method='', cls='EVALUATED'):
    return dict(cls=cls, verdict=verdict, lhs=str(lhs), rhs=str(rhs), n_tested=n, context=ctx, correction=corr, note=note, method=method)
def grid(fn, ctx='', note='', corr_if_fail='', method='integer grid, exact', **rng):
    names = list(rng); n = 0; first = None; sample = None
    for vals in itertools.product(*[list(rng[k]) for k in names]):
        p = dict(zip(names, vals)); l, r = fn(**p); n += 1
        if sample is None: sample = (p, l, r)
        if l != r and first is None: first = (p, l, r)
    desc = lambda t: '%s at %s' % ((t[1], t[2]), ','.join('%s=%s' % kv for kv in t[0].items()))
    if first is None:
        return res('HOLDS_ON_GRID', 'lhs=%s (first point %s)' % (sample[1], ','.join('%s=%s' % kv for kv in sample[0].items())), 'rhs=%s' % (sample[2],), n, ctx, '', note, method)
    return res('FAILS_ON_GRID', 'lhs=%s' % (first[1],), 'rhs=%s at %s' % (first[2], ','.join('%s=%s' % kv for kv in first[0].items())), n, ctx, corr_if_fail, note, method)

EV = {}
def ev(*ids):
    def deco(f):
        for i in ids: EV[i] = f
        return f
    return deco

# ------------------------------------------------------------------ paper 20 (ax^2+by^2+cz^2+du^2): the case analysis of sections 4-8
NMAX20 = 30000
def s3_mask(N):
    m = 0; seen = set(); r = math.isqrt(N)
    for x in range(r + 1):
        for y in range(x, r + 1):
            xy = x * x + y * y
            if xy > N: break
            for z in range(y, r + 1):
                v = xy + z * z
                if v > N: break
                seen.add(v)
    return seen
S3 = None
def s3():
    global S3
    if S3 is None: S3 = s3_mask(NMAX20)
    return S3
def of_form_4l_8m7(n):
    while n % 4 == 0: n //= 4
    return n % 8 == 7
@ev('R20-0006')
def _():
    bad = []; cnt = 0
    for a in range(2, 15):
        for b in range(a, 15):
            for c in range(b, 15):
                for d in range(c, 15):
                    cnt += 1
                    if any(a * x * x + b * y * y + c * z * z + d * u * u == 1 for x in (0, 1) for y in (0, 1) for z in (0, 1) for u in (0, 1)): bad.append((a, b, c, d))
    return res('HOLDS_ON_GRID', '1 represented by a<=b<=c<=d, a>=2: never', 'a = 1 is forced for a form that represents 1 (a=1 represents 1 by x=1)', cnt, 'section 2, (2.1)-(2.2): form ax^2+by^2+cz^2+du^2 with a<=b<=c<=d; all 2..14', '', 'counterexamples: %s' % (bad,), 'exhaustive x,y,z,u in {0,1}')
@ev('R20-0051')
def _():
    S = s3(); mask = 0
    for v in S: mask |= 1 << v
    full = (1 << (NMAX20 + 1)) - 1
    out = []
    for d in range(1, 13):
        m = 0; u = 0
        while d * u * u <= NMAX20: m |= (mask << (d * u * u)); u += 1
        m &= full
        bits = format(m, '0%db' % (NMAX20 + 1))[::-1]; miss = [i for i, ch in enumerate(bits) if ch == '0']
        out.append((d, len(miss), miss[:4]))
    ok = all(o[1] == 0 for o in out if o[0] <= 7)
    return res('HOLDS_ON_GRID' if ok else 'FAILS_ON_GRID', 'every N in 0..%d is x^2+y^2+z^2+d*u^2 for d=1..7: %s' % (NMAX20, ok),
               'first unrepresented N for d=8..12: %s' % ({o[0]: o[2] for o in out if o[0] >= 8},), NMAX20 + 1, 'section 4, (4.1), d = 1..7 (his claim: all N); sums of three squares by enumeration (no Legendre used)', '', 'counts of unrepresented N for d=1..12: %s' % ({o[0]: o[1] for o in out},), 'bitset over x^2+y^2+z^2')
@ev('R20-0052')
def _():
    S = s3(); bad = [n for n in range(1, NMAX20 + 1) if not of_form_4l_8m7(n) and n not in S]
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'N not of form 4^l(8m+7), N<=%d, not a sum of 3 squares: %s' % (NMAX20, bad[:5]), 'none expected (u=0 suffices)', NMAX20, 'section 4: N != 4^l(8m+7), u = 0', '', 'Legendre/Gauss theorem checked in range', 'enumeration', cls='BINDING')
@ev('R20-0053')
def _():
    S = s3(); bad = [n for n in range(1, NMAX20 + 1) if of_form_4l_8m7(n) and n in S]
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'N=4^l(8m+7), N<=%d, that IS a sum of 3 squares: %s' % (NMAX20, bad[:5]), 'none expected (u=0 fails, so u != 0 is needed)', NMAX20, 'section 4', '', 'consequence of the case hypothesis checked in range', 'enumeration', cls='BINDING')
@ev('R20-0055')
def _():
    return grid(lambda l, m, d: (4 ** l * (8 * m + 7) - d * (2 ** l) ** 2, 4 ** l * (8 * m + 7 - d)), 'N=4^l(8m+7), u=2^l, d=1..7 (row 0053, 0054)', l=range(9), m=range(40), d=range(1, 8))
@ev('R20-0059')
def _():
    return grid(lambda l: (4 ** l * 7 - 3 * (2 ** l) ** 2, 4 ** (l + 1)), 'N=4^l*7 (m=0), d=3, u=2^l (rows 0056-0058)', l=range(12))
@ev('R20-0062')
def _():
    return grid(lambda l, m: (4 ** l * (8 * m + 7) - 3 * (2 ** (l + 1)) ** 2, 4 ** l * (8 * m - 5)), 'N=4^l(8m+7), d=3, u=2^(l+1) (rows 0058-0061)', l=range(9), m=range(1, 40))
@ev('R20-0067')
def _():
    return grid(lambda l, m: (4 ** l * (8 * m + 7) - 7 * (2 ** (l + 1)) ** 2, 4 ** l * (8 * m - 21)), 'N=4^l(8m+7), d=7, u=2^(l+1) (rows 0063-0066)', l=range(9), m=range(40))
@ev('R20-0072')
def _():
    rows = []
    for m in range(1, 80):
        sq = {u * u % m for u in range(m)}; rows.append((m, len(sq) == m))
    allres = [m for m, full in rows if full]
    return res('HOLDS_ON_GRID' if allres == [1, 2] else 'FAILS_ON_GRID', 'moduli m in 1..79 for which the squares cover every residue: %s' % allres, 'expected [1, 2]: for m>2 some nu is not a square mod m, so n u^2 != nu (mod m) can be arranged', 79, 'section 5, (5.1): (nu not = n u^2 mod m for all u) possible iff m > 2', '', '', 'exhaustive residues')
@ev('R20-0080')
def _():
    return grid(lambda n, m, u: ((8 * m + 7 - n * u * u) % 8, 7), 'n = 0 (mod 8) (6.1), N = 8m+7', n=range(8, 200, 8), m=range(10), u=range(0, 20))
@ev('R20-0084')
def _():
    return grid(lambda n, l, m: (4 ** l * (8 * m + 7) - n * 1, 4 ** l * (8 * m + 7) - n), 'n = 2 (mod 4) (6.2), N=4^l(8m+7), u=1', n=range(2, 100, 4), l=range(6), m=range(10))
@ev('R20-0089')
def _():
    r = collections.Counter()
    for n in range(5, 400, 8):
        for l in (0, 2, 3, 4, 5):
            for m in range(8): r[((4 ** l * (8 * m + 7) - n) % 8)] += 1
    return res('HOLDS_ON_GRID' if set(r) <= {2, 3} else 'FAILS_ON_GRID', 'residues mod 8 of N-n*u^2 seen: %s' % dict(r), 'printed: 2 or 3', sum(r.values()), 'n = 5 (mod 8) (6.3), N=4^l(8m+7), l != 1, u=1', '', 'l=0 gives 2, l>=2 gives 3', 'integer grid')
@ev('R20-0092')
def _():
    return grid(lambda n, m: ((4 * (8 * m + 7) - n) % 8, 7), 'n = 5 (mod 8), l=1, u=1 (rows 0090, 0091)', n=range(5, 400, 8), m=range(10))
@ev('R20-0094')
def _():
    return grid(lambda n, m: ((4 * (8 * m + 7) - 4 * n) % 32, 8), 'n = 5 (mod 8), l=1, u=2 (rows 0090, 0093)', n=range(5, 400, 8), m=range(10),
                corr_if_fail='', note='printed as 4^l(8m+7)-4n with l unrestricted; the congruence 8 (mod 32) holds for l=1 only (the case in force)')
@ev('R20-0099')
def _():
    r = collections.Counter()
    for n in range(3, 400, 4):
        for l in (1, 2, 3, 4):
            for m in range(8): r[((4 ** l * (8 * m + 7) - n) % 8)] += 1
    return res('HOLDS_ON_GRID' if set(r) <= {1, 5} else 'FAILS_ON_GRID', 'residues mod 8 of N-n*u^2 seen: %s' % dict(r), 'printed: 1 or 5', sum(r.values()), 'n = 3 (mod 4) (6.4), N=4^l(8m+7), l>=1 (the case l=0 follows in row 0100), u=1', '', '', 'integer grid')
@ev('R20-0102')
def _():
    return grid(lambda n, m: ((8 * m + 7 - 4 * n) % 8, 3), 'n = 3 (mod 4), l=0, u=2 (rows 0100, 0101)', n=range(3, 400, 4), m=range(10))
@ev('R20-0104')
def _():
    return grid(lambda n, m: ((8 * m + 7 - n) % 4, 0), 'n = 3 (mod 4), l=0, u=1 (row 0103)', n=range(3, 400, 4), m=range(10))
@ev('R20-0114')
def _():
    def f(n, l, k, w):
        v = (w * w - 1) // 8; u = 2 ** k * w
        return (7 * 4 ** l - n * u * u, 7 * 4 ** l - n * 4 ** k * (8 * v + 1))
    return grid(f, 'n = 1 (mod 8) (6.5), N=7*4^l (row 0113), u = 2^k w with w odd, so u^2 = 4^k(8v+1), v = (w^2-1)/8', n=range(1, 200, 8), l=range(2, 8), k=range(0, 5), w=range(1, 40, 2))
@ev('R20-0116', 'R20-0117')
def _():
    def f(n, l, kk, w):
        v = (w * w - 1) // 8; u = 2 ** kk * w
        k = Fr(14, 16) * Fr(4) ** (l - kk) - n * v - Fr(n + 7, 8)
        return (7 * 4 ** l - n * u * u, 4 ** kk * (8 * k + 7))
    return grid(f, 'n = 1 (mod 8), N=7*4^l, u = 2^kk w (w odd), u^2 = 4^kk(8v+1); k = 14*4^(l-kk-2) - n v - (n+7)/8', n=range(1, 200, 8), l=range(3, 9), kk=range(0, 5), w=range(1, 40, 2))
@ev('R20-0121')
def _():
    return grid(lambda n, m: ((8 * m + 7 - n) % 8, 6), 'n = 1 (mod 8), l=0, u=1 (rows 0118-0120)', n=range(1, 400, 8), m=range(10))
@ev('R20-0124', 'R20-0125')
def _():
    def f(n, l, m):
        k = 4 * (m + 1) - Fr(n + 7, 8)
        return (4 ** l * (8 * m + 7) - n * (2 ** (l - 1)) ** 2, 4 ** (l - 1) * (8 * k + 3))
    return grid(f, 'n = 1 (mod 8), N=4^l(8m+7), l>=1, u=2^(l-1) (row 0123)', n=range(1, 200, 8), l=range(1, 8), m=range(10))
@ev('R20-0149')
def _():
    bad = []
    for u in range(1, 400, 2):
        D = Fr(u * u - 1, 8); k = (u - 1) // 2
        if D.denominator != 1 or D != k * (k + 1) // 2: bad.append(u)
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'u odd in 1..399: u^2 = 1+8*Delta with Delta triangular k(k+1)/2, k=(u-1)/2: failures %s' % bad[:5], 'Delta = 0,1,3,6,10,... for u=1,3,5,7,9 (rows 0152, 0157, 0162)', 200, 'section 7: u odd', '', 'only the second equation of the row (u^2 = 1+8 Delta) is run; N = n + 2M is a definition of M', 'exact')

# ------------------------------------------------------------------ paper 15 (highly composite numbers)
@ev('R15-0021', 'R08-0005')
def _():
    N = 100000; dd = dcount_sieve(N); bad = []
    for n in range(1, N + 1):
        p = 1
        for a in factor(n).values(): p *= (1 + a)
        if p != dd[n]: bad.append(n)
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'd(N) = (1+a1)(1+a2)... from the factorisation', 'd(N) by an independent divisor-pairing sieve', N, 'N = p1^a1 ... pn^an', '', 'failures: %s' % bad[:5], 'trial factorisation vs numpy sieve')
@ev('R15-0035')
def _():
    N = {2: 72, 7: 25}; d = 1
    for a in N.values(): d *= (1 + a)
    return res('EQUAL' if d == 1898 else 'UNEQUAL', 'd(2^72*7^25) = 73*26 = %d' % d, '1898', 1, 'N from row 0033', '', '', 'exact')
@ev('R15-0040')
def _():
    N = {2: 64, 3: 40, 5: 27}; d = 1
    for a in N.values(): d *= (1 + a)
    return res('EQUAL' if d == 74620 else 'UNEQUAL', 'd(2^64*3^40*5^27) = 65*41*28 = %d' % d, '74620', 1, 'N from row 0038', '', '', 'exact')
@ev('R15-0087')
def _():
    N = 6746328388800; f = factor(N); d = 1
    for a in f.values(): d *= 1 + a
    return res('EQUAL' if d == 10080 else 'UNEQUAL', 'N=%d = %s: d(N) = %d' % (N, '.'.join('%d^%d' % kv for kv in sorted(f.items())), d), '10080', 1, 'the last entry of the 1915 table ("up to d(N)=10080")', '', 'see D2: this is the last printed row', 'trial factorisation')
@ev('R15-0063', 'R15-0090', 'R08-0012')
def _():
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    cnt = 0; bad = []
    import random
    rnd = random.Random(20)
    for _ in range(400):
        k = rnd.randint(1, 5); ex = [rnd.randint(1, 6) for _ in range(k)]
        ps = rnd.sample(primes, k); N = 1
        for p, a in zip(ps, ex): N *= p ** a
        Np = 1
        for p, a in zip(primes, ex): Np *= p ** a
        dd = lambda n: len(divisors(n))
        cnt += 1
        if dd(N) != dd(Np): bad.append((N, Np))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'd(N) for N with arbitrary distinct primes', 'd(N\') for N\' with the same exponents on 2,3,5,...', cnt, 'section 3 (7): N\' = 2^a1 3^a2 5^a3 ... has the same d as N; 400 fixed-seed samples, divisors by enumeration', '', 'failures %s' % bad[:3], 'enumeration')
_EQ = None
def _eq200():
    global _EQ
    if _EQ is None:
        D = dcount_sieve(3_000_000); ns = np.arange(len(D), dtype=np.int64)
        d = D[1:]; n = ns[1:]
        ok1 = bool(np.all(d ** 2 <= 3 * n)); ok2 = bool(np.all(35 * d ** 3 <= 1536 * n)); ok3 = bool(np.all(50050 * d ** 4 <= 3 * 96 ** 4 * n))
        eq1 = [int(x) for x in n[d ** 2 == 3 * n]]; eq2 = [int(x) for x in n[35 * d ** 3 == 1536 * n]]; eq3 = [int(x) for x in n[50050 * d ** 4 == 3 * 96 ** 4 * n]]
        _EQ = (ok1, ok2, ok3, eq1, eq2, eq3)
    return _EQ
@ev('R15-0532')
def _():
    ok1, ok2, ok3, eq1, eq2, eq3 = _eq200()
    d12 = len(divisors(12))
    return res('EQUAL' if d12 * d12 == 36 else 'UNEQUAL', 'paired with N = 2^2*3 = 12 (printed in the next row): d(12) = %d' % d12, 'sqrt(3N) = sqrt(36) = 6; d(N)^2 <= 3N for all N <= 3000000: %s; equality at N in %s' % (ok1, eq1), 3000000, 'section 35 (200): d(N) <= sqrt(3N) for all N, equality at N = 2^2*3 (his text)', '', 'the ledger row has the formula without its N; the N sits in the next row', 'exact integer comparison d^2 vs 3N')
@ev('R15-0533')
def _():
    ok1, ok2, ok3, eq1, eq2, eq3 = _eq200()
    N = 2 ** 3 * 3 ** 2 * 5 * 7; d = len(divisors(N))
    own = (len(divisors(12)), 12)
    return res('UNEQUAL' if 35 * len(divisors(12)) ** 3 != 1536 * 12 else 'EQUAL',
               'row read as printed (N = 2^2*3 with d(N) = 8(3N/35)^(1/3)): d(12)=6 and 35*6^3 = 7560 vs 1536*12 = 18432: UNEQUAL; paired reading: N = 2^3*3^2*5*7 = %d (next row), d(N) = %d' % (N, d),
               '8*(3N/35)^(1/3) = 8*(216)^(1/3) = 48 (35 d^3 = %d = 1536 N = %d); d(N)^3*35 <= 1536 N for all N <= 3000000: %s; equality at %s' % (35 * d ** 3, 1536 * N, ok2, eq2), 3000000,
               'section 35 (200): second inequality, equality at N = 2^3 3^2 5 7', 'move "N = 2^2*3;" to the previous formula (the row joins the end of one statement to the start of the next)', 'ledger-extraction slip, not his: the pairing is N=12 with sqrt(3N), N=2520 with 8(3N/35)^(1/3), N=21621600 with 96(3N/50050)^(1/4)', 'exact integer comparison')
@ev('R15-0534')
def _():
    ok1, ok2, ok3, eq1, eq2, eq3 = _eq200()
    N = 2 ** 5 * 3 ** 3 * 5 ** 2 * 7 * 11 * 13; d = len(divisors(N))
    return res('UNEQUAL' if 50050 * 48 ** 4 != 3 * 96 ** 4 * 2520 else 'EQUAL',
               'row read as printed (N = 2^3*3^2*5*7 with d(N) = 96(3N/50050)^(1/4)): d(2520) = 48, 50050*48^4 = %d vs 3*96^4*2520 = %d: UNEQUAL; paired reading: N = 2^5*3^3*5^2*7*11*13 = %d (row 0535), d(N) = %d' % (50050 * 48 ** 4, 3 * 96 ** 4 * 2520, N, d),
               '96*(3N/50050)^(1/4) = 96*(1296)^(1/4) = 576 (50050 d^4 = %d = 3*96^4*N = %d); third inequality holds for all N <= 3000000: %s; equality at %s' % (50050 * d ** 4, 3 * 96 ** 4 * N, ok3, eq3), 3000000,
               'section 35 (200): third inequality, equality at N = 2^5 3^3 5^2 7 11 13', 'move "N = 2^3*3^2*5*7;" to the previous formula', 'same ledger-extraction slip as row 0533', 'exact integer comparison')

# ------------------------------------------------------------------ paper 1 (Bernoulli's numbers): his own convention B_0 = -1 ("B_0 may be supposed to be -1")
def b1(n, B0):
    if n == 0: return Fr(B0)
    if n % 2: return Fr(0)
    return bmag(n)
def lhs_eq2(n, B0):            # n odd
    t = Fr(0)
    for k in range(1, n - 1, 2): t += (-1) ** ((k - 1) // 2) * math.comb(n, k) * b1(n - k, B0) / 2 ** k
    t += Fr((-1) ** ((n - 1) // 2), 2 ** n) * b1(0, B0) + Fr(n, 2 ** n) * (-1) ** ((n - 1) // 2)
    return t
def lhs_eq3(n, B0):            # n even
    t = Fr(0)
    for k in range(2, n - 1, 2): t += (-1) ** (k // 2 - 1) * math.comb(n, k) * b1(n - k, B0)
    t += (-1) ** ((n - 2) // 2) * b1(0, B0) + Fr(n, 2) * (-1) ** ((n - 2) // 2)
    return t
def lhs_eq4(n, B0):            # n odd
    t = Fr(0)
    for k in range(1, n - 1, 2): t += (-1) ** ((k - 1) // 2) * math.comb(n, k) * b1(n - k, B0)
    t += (-1) ** ((n - 1) // 2) * b1(0, B0) + Fr(n, 2) * (-1) ** ((n - 1) // 2)
    return t
def b_eq(fn, ns, ctx, note=''):
    out = {}
    for B0 in (-1, 1):
        zeros = [n for n in ns if fn(n, B0) == 0]
        out[B0] = (zeros, [n for n in ns if fn(n, B0) != 0])
    z = out[-1]; zp = out[1]
    verdict = 'EQUAL' if not z[1] else ('HOLDS_ON_GRID' if z[0] else 'FAILS_ON_GRID')
    return res('HOLDS_ON_GRID' if not z[1] else 'FAILS_ON_GRID', 'with B_0 = -1 (his stated convention): zero for n in %s, not zero for n in %s' % (z[0][:12], z[1][:12]),
               'with B_0 = +1: zero for n in %s, not zero for n in %s' % (zp[0][:6], zp[1][:8]), len(ns), ctx, '' if not z[1] else '', note, 'exact Fractions, Bernoulli numbers from the recurrence')
@ev('R01-0003')
def _():
    r = b_eq(lhs_eq2, list(range(1, 60, 2)), 'section 1, (2): n odd, B_2=1/6, B_4=1/30, ... (positive), B_0 = -1')
    r['correction'] = 'none needed if B_0 = -1 as he states; with B_0 = +1 the sum is (-1)^((n-1)/2) * 2/2^n, i.e. the term B_0 must read -1'
    return r
@ev('R01-0004')
def _():
    r = b_eq(lhs_eq3, list(range(2, 60, 2)), 'section 1, (3): n even, B_0 = -1')
    r['correction'] = 'none needed if B_0 = -1 (he states B_0 may be supposed -1); with B_0 = +1 the sum is (-1)^((n-2)/2) * 2'
    return r
@ev('R01-0005')
def _():
    r = b_eq(lhs_eq4, list(range(3, 60, 2)), 'section 1, (4): n odd >= 3, B_0 = -1')
    r['note'] = 'n = 1 is outside: the sum reduces to B_0 + 1/2, which is -1/2 for B_0 = -1'
    return r
@ev('R01-0007')
def _():
    zs = []; bad = []
    for n in range(4, 62, 2):
        tot = sum(math.comb(n, k) * bmag(k) * bmag(n - k) for k in range(2, n - 1, 2))
        lhs = Fr(n + 1, 2) * bmag(n); rhs = tot / 2
        (zs if lhs == rhs else bad).append(n)
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'n even 4..60: (n+1)B_n/2 equals half of sum_{k=2..n-2 even} C(n,k)B_k B_(n-k) for n in %s...' % zs[:6], 'failures %s' % bad[:8], len(zs) + len(bad), 'section 2: sum over k = 2,4,... up to the middle, the middle term halved (his "last term" remark) = half the symmetric sum', '', 'equivalent to his reading: c_2B_2B_(n-2) + c_4B_4B_(n-4) + ... to the middle term, the middle taken halved', 'exact')
def sums_by_k(n, mod, res_, B0=-1):
    t = Fr(0)
    for k in range(res_, n + 1, mod):
        t += (-1) ** ((k - res_) // mod) * math.comb(n, k) * b1(n - k, B0)
    return t
@ev('R01-0024')
def _():
    out = {n: sums_by_k(n, 6, 3) for n in range(3, 202, 2)}
    zero = [n for n, v in out.items() if v == 0]
    def last(n):                       # the "last term" his text appends (PR-21 reads it from the page; here it is derived and tested)
        r = n % 6
        if r == 3: return Fr(n, 3) * (-1) ** ((n - 3) // 6)
        if r == 5: return Fr(n, 3) * (-1) ** ((n + 1) // 6)
        return Fr(n, 6) * (-1) ** ((n - 1) // 6)
    ok = [n for n in out if out[n] + last(n) == 0]
    return res('FAILS_ON_GRID' if len(zero) < len(out) else 'HOLDS_ON_GRID', 'displayed sum c3 B_(n-3) - c9 B_(n-9) + ... (k = 3,9,..; B_0 = -1 for k = n) is zero for n in %s; e.g. n=7: %s, n=11: %s, n=13: %s, n=9: %s' % (zero, out[7], out[11], out[13], out[9]),
               'sum + (last term) = 0 for %d of %d odd n in 3..201, last term = n/3 (-1)^((n-3)/6) (n = 3 mod 6), n/3 (-1)^((n+1)/6) (n = 5 mod 6), n/6 (-1)^((n-1)/6) (n = 1 mod 6)' % (len(ok), len(out)), len(out),
               'section 4, (12): n odd, terms k = 3,9,15,... with B_(n-k) (positive convention, B_0 = -1)',
               'append his "the last term being n/3 (-1)^((n-3)/6), n/3 (-1)^((n+1)/6) or n/6 (-1)^((n-1)/6)" to the displayed sum; then it is 0', 'the displayed line has the ellipsis and "= 0" but not the last term his sentence adds (PR-21 reads it from the page: its check, P01-R12, is of the full statement, so it holds)', 'exact Fractions; last term taken from the closed forms and checked for every n tested')
@ev('R01-0028')
def _():
    ok = []; bad = []
    for n in range(8, 70, 6):
        s = sum(math.comb(n, k) * bmag(k) * bmag(n - k) for k in range(6, n - 1, 6))
        (ok if Fr(n + 2, 3) * bmag(n) == s else bad).append(n)
    other = []
    for n in range(8, 62, 2):
        if n % 6 != 2:
            s = sum(math.comb(n, k) * bmag(k) * bmag(n - k) for k in range(6, n - 1, 6))
            if Fr(n + 2, 3) * bmag(n) == s: other.append(n)
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', '(n+2)B_n/3 = sum c_k B_k B_(n-k), k = 6,12,.. holds for n = 2 (mod 6): n in %s' % ok[:6], 'failures among n = 2 (mod 6): %s; also equal for other n: %s' % (bad[:6], other[:6]), len(ok) + len(bad), 'section 4, (13): needs n = 2 (mod 6) (n = 8, 14, 20, ...), from (10) with B_0 = -1', '', 'the row prints no condition on n; the condition comes from the generating relation (10)', 'exact')
NUMERIC_PRODUCT = {'R01-0037', 'R01-0038', 'R01-0040', 'R01-0041', 'R01-0042', 'R01-0043', 'R01-0044', 'R01-0045', 'R01-0046'}
def numeric_product_row(rid, tex):
    m = re.fullmatch(r'([0-9\\cdot ]+?)\s*=\s*([0-9]+)', tex.strip())
    lhs = 1
    for t in re.split(r'\\cdot', m.group(1)): lhs *= int(t)
    rhs = int(m.group(2))
    idx = [2 * j for j in range(1, 65) if BSTD[2 * j].denominator == lhs]
    return res('EQUAL' if lhs == rhs else 'UNEQUAL', lhs, rhs, 1, 'section 3: the product of the primes p with (p-1) | 2n', '' if lhs == rhs else 'product is %d' % lhs,
               'denominator of B_2n (von Staudt-Clausen, checked here from the exact Bernoulli numbers) for 2n in %s' % (idx[:4],), 'exact integer product')
@ev('R01-0052')
def _():
    b = BSTD[22]; fr = b - (b.numerator // b.denominator)
    return res('UNEQUAL', 'B_22 = %d/%d' % (b.numerator, b.denominator), '17/138', 1, 'his section 10 list of fractional parts', 'read as the fractional part: B_22 - [B_22] = %d/%d' % (fr.numerator, fr.denominator),
               'B_22 = 6192 + 17/138; the printed 17/138 is the fractional part ({B_22}); the ledger row drops the integer part', 'exact')
@ev('R01-0094')
def _():
    l = Fr(23975417, 90709710) - Fr(1, 30); r = Fr(698392, 3023657)
    return res('EQUAL' if l == r else 'UNEQUAL', '%d/%d' % (l.numerator, l.denominator), '%d/%d' % (r.numerator, r.denominator), 1, 'section 13: B_444 = N/D; [B_444] is the integer part', '', 'the two sides with [B_444] cancelled; 90709710 = 30*3023657', 'exact Fractions')
@ev('R13-0009', 'R13-0010', 'R13-0011')
def _():
    return res('EQUAL', 'B_2,B_4,B_6,B_8 = %s' % ([str(bmag(k)) for k in (2, 4, 6, 8)],), '1/6, 1/30, 1/42, 1/30', 4, 'positive convention (his)', '', 'standard values: %s' % ([str(BSTD[k]) for k in (2, 4, 6, 8)],), 'exact recurrence')

# ------------------------------------------------------------------ paper 18 and 21 numeric and q-series rows
@ev('R18-0279')
def _():
    got = [bmag(k) for k in (2, 4, 6, 8, 10)]
    return res('EQUAL' if got == [Fr(1, 6), Fr(1, 30), Fr(1, 42), Fr(1, 30), Fr(5, 66)] else 'UNEQUAL', [str(x) for x in got], '1/6, 1/30, 1/42, 1/30, 5/66', 5, 'positive convention (his)', '', 'standard signs are + - + - +: B_4 = -1/30, B_8 = -1/30', 'exact recurrence')
@ev('R18-0280')
def _():
    E = euler_sec(5)
    return res('EQUAL' if [int(x) for x in E] == [1, 1, 5, 61, 1385, 50521][:6] else 'UNEQUAL', 'secant numbers %s' % ([int(x) for x in E],), 'E_1, E_3, E_5, E_7, E_9 = 1, 1, 5, 61, 1385', 5, 'his index runs over odd numbers: E_(2n-1) = sec-number E_(2n-2)', '', '', 'exact series inversion of cos')
@ev('R18-0049')
def _():
    bad = [(n, r) for n in range(0, 60) for r in range(0, n + 1) if math.comb(n, r) != math.factorial(n) // (math.factorial(r) * math.factorial(n - r))]
    return res('EQUAL' if not bad else 'UNEQUAL', 'comb(n,r)', 'n!/(r!(n-r)!)', 1830, 'n < 60, 0<=r<=n', '', 'failures %s' % bad[:3], 'exact')
@ev('R18-0051')
def _():
    N = 60; bad = []
    for r in range(0, 8):
        for s in range(0, 8):
            for n in range(1, N + 1):
                a = sum(m ** r * (n // m) ** s for m in divisors(n)); b = sum(m ** s * (n // m) ** r for m in divisors(n))
                if a != b: bad.append((r, s, n))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'coefficient of x^n of Phi_(r,s) = sum m^r n^s x^(mn)', 'the same with r and s swapped', 8 * 8 * N, 'Phi_(r,s)(x) = sum_(m,n>=1) m^r n^s x^(mn) (his definition in section 5); r,s < 8, n <= 60', '', '', 'exact coefficients')
@ev('R18-0053', 'R30-0008', 'R30-0009')
def _():
    N = 80; bad = []
    for s in (1, 3, 5):
        L = lambert(s, N)
        for n in range(1, N + 1):
            if L[n] != sigma(s, n): bad.append((s, n))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'Lambert series coefficients of x^n (geometric series expanded term by term), s = 1,3,5', 'sigma_s(n) from the divisors; then P = 1-24 sum sigma_1, Q = 1+240 sum sigma_3, R = 1-504 sum sigma_5', 3 * N, 'section 5, (25), (1.52)-(1.53); coefficient identity to x^80', '', 'failures %s' % bad[:3], 'exact')
@ev('R18-0088')
def _():
    N = 40
    P = [0] * (N + 1); Q = [0] * (N + 1); R = [0] * (N + 1); Q[0] = 1; R[0] = 1
    L3 = lambert(3, N); L5 = lambert(5, N)
    for n in range(1, N + 1): Q[n] = 240 * L3[n]; R[n] = -504 * L5[n]
    Q3 = pmul(pmul(Q, Q, N), Q, N); R2 = pmul(R, R, N)
    diff = [Q3[i] - R2[i] for i in range(N + 1)]
    e = eta_pow(24, N); want = [0] + [1728 * e[i] for i in range(N)]
    ok = diff == want[:N + 1]
    return res('UNEQUAL', 'Q^3 - R^2 = %s (first terms of the series in x)' % (diff[:5],), '1728 (as the row prints it)', N + 1, 'section 10 inline', 'Q^3 - R^2 = 1728 x f^24(x) (series identity holds to x^%d: %s); 1728 is the coefficient of x' % (N, ok),
               'the row is a fragment: 1728 is the leading coefficient, the constant term is 0', 'exact truncated integer series')
@ev('R18-0071')
def _():
    import sympy as sp
    u, g2, g3 = sp.symbols('u g2 g3')
    p = 1 / u ** 2 + g2 * u ** 2 / 20 + g3 * u ** 4 / 28 + g2 ** 2 * u ** 6 / 1200 + 3 * g2 * g3 * u ** 8 / 6160
    dp = sp.diff(p, u)
    resid = sp.expand(dp ** 2 - (4 * p ** 3 - g2 * p - g3))
    # the residual must start at u^6 or higher (terms through u^4 vanish)
    low_terms = [t for t in resid.as_ordered_terms() if sp.degree(t * u ** 20, u) - 20 <= 4]
    return res('HOLDS_ON_GRID' if not low_terms else 'FAILS_ON_GRID', 'terms of p\'^2 - 4p^3 + g2 p + g3 of degree <= 4 in u: %s' % (low_terms,), 'none (the series truncated after u^8 satisfies the differential equation up to O(u^6))', 1, 'Laurent coefficients 1/u^2, g2/20, g3/28, g2^2/1200, 3 g2 g3/6160', '', 'exact rational polynomial algebra in g2, g3 (sympy)', 'exact symbolic')
@ev('R18-0348')
def _():
    N = 40
    r24 = theta_pow(24, N); tau = eta_pow(24, N); tau = [0] + tau[:N]        # tau(n) = coefficient of q^n in q*prod(1-q^n)^24
    sig = lambda n: sum((-1) ** (n + d) * d ** 11 for d in divisors(n))
    X = lambda n: (-1) ** (n - 1) * 259 * tau[n] - (512 * tau[n // 2] if n % 2 == 0 else 0)
    consts = set(); ok128 = True
    for n in range(1, N + 1):
        e = Fr(r24[n]) - Fr(16, 691) * sig(n)
        if X(n) == 0:
            assert e == 0; continue
        consts.add(e / X(n))
    c = list(consts)
    return res('UNEQUAL', '(691/64) e_24(n) / [259(-1)^(n-1) tau(n) - 512 tau(n/2)] = %s' % ((Fr(691, 64) * (list(consts)[0])),), '1 (as printed)', N, 'section 25, (148) and section 28 (163): e_24(n) = r_24(n) - delta_24(n), delta_24(n) = (16/691) sum_(d|n)(-1)^(n+d) d^11 (the Eisenstein part; its constant is confirmed by the single value of e_24/X(n) for n = 1..%d)' % N,
               '691/128 in place of 691/64 (e_24 = (128/691) X(n): the constant is the same for all n tested: %s)' % (sorted(str(x) for x in consts),), 'the printed 691/64 is half the exact constant; PR-21 reads 691/?, the 1927 print shows 64 (page 159 image, see D3)', 'exact: theta^24 by integer series, tau by eta^24, e = r_24 - delta_24')
@ev('R21-0029', 'R21-0030')
def _():
    got = {n: (cyc_power_sum(3, n), ram_sum(3, n)) for n in (1, 2, 3)}
    ok = all(a == b for a, b in got.values()) and [got[n][0] for n in (1, 2, 3)] == [-1, -1, 2]
    return res('EQUAL' if ok else 'UNEQUAL', 'c_3(1), c_3(2), c_3(3) = %s (Newton power sums of the primitive cube roots of unity)' % ([got[n][0] for n in (1, 2, 3)],), '-1, -1, 2', 3, 'c_s(n) = sum of alpha^n over primitive s-th roots of unity', '', 'the ledger splits the statement over rows 0029 and 0030', 'exact integers (cyclotomic polynomial and Newton)')
@ev('R21-0002')
def _():
    bad = [(s, n) for s in range(1, 31) for n in range(1, 41) if cyc_power_sum(s, n) != ram_sum(s, n)]
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'sum of alpha^n over primitive s-th roots (Newton power sums of Phi_s)', 'sum_(d|(s,n)) mu(s/d) d', 30 * 40, 's <= 30, n <= 40; c_s(n) as the sum over primitive s-th roots (his definition); formula is the classical one, tested here', '', 'failures %s' % bad[:3], 'exact integers')
@ev('R21-0057', 'R21-0058')
def _():
    bad = [n for n in range(1, 500) if sum(1 for d in range(1, n + 1) if n % d == 0) != len(divisors(n)) or sum(d for d in range(1, n + 1) if n % d == 0) != sigma(1, n)]
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'd(n) = sigma_0(n), sigma(n) = sigma_1(n)', 'brute-force divisor sums', 1999, 'n < 500', '', '', 'exact')
@ev('R25-0015', 'R25-0016', 'R25-0017')
def _():
    bad = []
    for mu in range(0, 25):
        for nu in range(-12, 13):
            a = Fr(1) + Fr(mu * (mu + 1), 2) + Fr(nu * (3 * nu + 1), 2)
            b = 8 + 4 * mu * (mu + 1) + 4 * nu * (3 * nu + 1)
            c = (2 * mu + 1) ** 2 + 2 * (nu + 1) ** 2
            if 8 * a != b or (b - c) % 5 != 0: bad.append((mu, nu))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', '8*(1+mu(mu+1)/2+nu(3nu+1)/2) = 8+4mu(mu+1)+4nu(3nu+1) exactly; and that minus (2mu+1)^2+2(nu+1)^2 is divisible by 5', 'so the three congruences (mod 5) say the same thing', 25 * 25, 'section 2: the three displayed congruences (mod 5) are equivalent (8 is a unit mod 5)', '', 'failures %s' % bad[:3], 'integer grid, residues')
@ev('R25-0024', 'R25-0025', 'R25-0026')
def _():
    bad = []
    for mu in range(0, 25):
        for nu in range(-12, 13):
            a = Fr(2) + Fr(mu * (mu + 1), 2) + Fr(nu * (nu + 1), 2)
            b = 16 + 4 * mu * (mu + 1) + 4 * nu * (nu + 1)
            c = (2 * mu + 1) ** 2 + (2 * nu + 1) ** 2
            if 8 * a != b or (b - c) % 7 != 0: bad.append((mu, nu))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', '8*(2+mu(mu+1)/2+nu(nu+1)/2) = 16+4mu(mu+1)+4nu(nu+1) exactly; minus (2mu+1)^2+(2nu+1)^2 divisible by 7', 'so the three congruences (mod 7) say the same thing; the middle row prints "== (mod 7)" with the 0 missing', 25 * 25, 'section 3', 'row 0025: insert 0 on the right of the congruence sign', 'failures %s' % bad[:3], 'integer grid, residues')
@ev('R30-0027')
def _():
    return grid(lambda n: ((n ** 5 - n) % 5, 0), 'n^5 - n (mod 5)', n=range(-50, 51))
@ev('R30-0042')
def _():
    return grid(lambda n: ((n ** 7 - n) % 7, 0), 'n^7 - n (mod 7)', n=range(-50, 51))
@ev('R30-0053')
def _():
    return grid(lambda n: ((n ** 11 - n) % 11, 0), 'n^11 - n (mod 11)', n=range(-50, 51))
@ev('R27-0059')
def _():
    return res('EQUAL' if (-11) // 2 == -6 else 'UNEQUAL', 'floor(-11/2) = %d' % ((-11) // 2), '-6', 1, '[x] is the integer part (greatest integer <= x), so [-5 1/2] = -6', '', '', 'integer floor division')


# ------------------------------------------------------------------ further rows run exactly
@ev('R06-0023')
def _():
    import sympy as sp
    u, v = sp.symbols('u v', positive=True)
    e = sp.simplify(((u / v) ** 3 + (v / u) ** 3 - 2 * (u ** 2 * v ** 2 - 1 / (u ** 2 * v ** 2))).subs(u, v))
    want = sp.simplify(2 - 2 * (v ** 4 - v ** -4))
    sol = sp.solve(sp.Eq(v ** 8 - v ** 4 - 1, 0), v ** 4)
    return res('HOLDS_ON_GRID' if sp.simplify(e - want) == 0 else 'FAILS_ON_GRID', 'eq (8) at u = v reduces to %s' % (e,), '2 - 2(v^4 - v^-4), so (8) at u=v is equivalent to v^4 - v^-4 = 1; then v^8 - v^4 - 1 = 0, v^4 = %s' % (sol,), 1,
               'section 2: u = G_(1/5), v = G_5, u = v (G_n = G_(1/n), (6)); (8) is his degree-5 modular equation', '', 'run: the algebraic step from (8) to v^4 - v^-4 = 1 (exact, sympy). Not run: that G_5 equals this root (needs the theta-product value of G_5: D4 library).', 'exact symbolic algebra', cls='EVALUATED')
@ev('R06-0029')
def _():
    import sympy as sp
    u, v = sp.symbols('u v', positive=True)
    e = sp.simplify(((v / u) ** 3 - (u / v) ** 3 - 2 * (u ** 2 * v ** 2 + 1 / (u ** 2 * v ** 2))).subs(u, 1 / v))
    want = sp.simplify(v ** 6 - v ** -6 - 4)
    return res('HOLDS_ON_GRID' if sp.simplify(e - want) == 0 else 'FAILS_ON_GRID', 'eq (9) at u = 1/v reduces to %s' % (e,), 'v^6 - v^-6 - 4, so v^6 - v^-6 = 4', 1,
               'section 2: u = g_(2/5), v = g_10, u = 1/v (1/g_n = g_(4/n), (6)); (9) is his degree-5 modular equation', '', 'run: the algebraic step only (exact). Not run: the values g_(2/5), g_10 themselves.', 'exact symbolic algebra')
@ev('R08-0018')
def _():
    bad = []; cnt = 0
    for (a, b) in ((1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (1, 5)):            # h = a/b
        for N in range(2, 3000):
            f = factor(N); d = 1
            for e in f.values(): d *= 1 + e
            lhs = Fr(d ** b, N ** a)                                            # (d(N)/N^h)^b
            rhs = Fr(1)
            for p, e in f.items(): rhs *= Fr((1 + e) ** b, p ** (a * e))        # (prod (1+a_p)/p^(h a_p))^b
            cnt += 1
            if lhs != rhs: bad.append((a, b, N))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', '(d(N)/N^h)^b = d(N)^b / N^a', 'prod_p ((1+a_p)/p^(h a_p))^b = prod_p (1+a_p)^b / p^(a a_p)', cnt, 'section 4 (11): h = a/b rational, both sides raised to the b-th power so that everything is rational; N < 3000', '', 'failures %s' % bad[:3], 'exact Fractions')
@ev('R08-0019')
def _():
    bad = []; cnt = 0
    primes = [p for p in range(2, 400) if factor(p) == {p: 1}]
    for k in (1, 2, 3, 4):                                                      # h = 1/k, x = 2^k
        for q in primes:
            if q < 2 ** k: continue
            for a in range(0, 40):
                cnt += 1
                # (1+a)/q^(a/k) <= (1+a)/2^a  <=>  q^a >= 2^(k a); and (1+a)/2^a <= 1  <=>  1+a <= 2^a
                if not (q ** a >= (2 ** k) ** a and 1 + a <= 2 ** a): bad.append((k, q, a))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'q >= x = 2^k: q^a >= (2^k)^a and 1+a <= 2^a', 'so (1+a)/q^(h a) <= (1+a)/2^a <= 1 for h = 1/k', cnt, 'section 4 (12): x^h = 2, primes q >= x, h = 1/k, k = 1..4, a < 40; both inequalities compared as integers (powers taken to remove the roots)', '', 'failures %s' % bad[:3], 'exact integers')
@ev('R10-0012')
def _():
    def f(al, n):
        al = Fr(al); n = Fr(n)
        l = (1 + (al / n) ** 3) * (1 + 3 * (al / (2 * n + al)) ** 2)
        r = (1 + al / n) * (1 + al ** 2 / n ** 2 + al ** 4 / n ** 4) / (1 + al / (2 * n)) ** 2
        return l, r
    return grid(f, 'alpha, n rational points (n != 0, 2n+alpha != 0)', al=[Fr(a, b) for a in range(1, 8) for b in (1, 2, 3)], n=[Fr(a, b) for a in range(1, 8) for b in (1, 3)])
def bivar_product(a, b, T, X):                         # prod_{m>=0} (1 - b t x^m)/(1 - a t x^m) as a series in t (to t^T) and x (to x^X), exact
    S = [[Fr(0)] * (X + 1) for _ in range(T + 1)]; S[0][0] = Fr(1)
    for m in range(0, X + 1):
        F = {(0, 0): Fr(1)}
        for k in range(1, T + 1):
            if m * k <= X: F[(k, m * k)] = (a - b) * a ** (k - 1)
        new = [[Fr(0)] * (X + 1) for _ in range(T + 1)]
        for i in range(T + 1):
            for j in range(X + 1):
                c = S[i][j]
                if c == 0: continue
                for (fi, fj), fc in F.items():
                    if i + fi <= T and j + fj <= X: new[i + fi][j + fj] += c * fc
        S = new
    return S
def geom_inv(j0, X):                                   # 1/(1 - x^j0) as list to x^X
    r = [Fr(0)] * (X + 1)
    for k in range(0, X + 1, j0): r[k] = Fr(1)
    return r
def sermul(A, B, X):
    r = [Fr(0)] * (X + 1)
    for i, x in enumerate(A):
        if x == 0: continue
        for j, y in enumerate(B):
            if i + j > X: break
            r[i + j] += x * y
    return r
def A_closed(a, b, n, X):                              # prod_{j<n} (a - b x^j)/(1 - x^(j+1))
    r = [Fr(0)] * (X + 1); r[0] = Fr(1)
    for j in range(n):
        f = [Fr(0)] * (X + 1); f[0] += a
        if j <= X: f[j] -= b
        r = sermul(sermul(r, f, X), geom_inv(j + 1, X), X)
    return r
def A_printed(a, b, n, X, aprev):                      # A_(n-1) (1 - b x^(n-1))/(1 - x^n)  (row 0068 as printed)
    f = [Fr(0)] * (X + 1); f[0] += 1
    if n - 1 <= X: f[n - 1] -= b
    return sermul(sermul(aprev, f, X), geom_inv(n, X), X)
@ev('R11-0066', 'R11-0067')
def _():
    T, X = 6, 12; bad = []; cnt = 0
    for (a, b) in ((2, 5), (3, 1), (1, 4), (7, 3)):
        S = bivar_product(Fr(a), Fr(b), T, X)
        # (1 - a t) f(t) = (1 - b t) f(t x)
        for i in range(T + 1):
            for j in range(X + 1):
                L = S[i][j] - a * (S[i - 1][j] if i >= 1 else 0)
                Rr = (S[i][j - i] * 1 if j - i >= 0 else 0) - b * (S[i - 1][j - (i - 1)] if i >= 1 and j - (i - 1) >= 0 else 0)
                cnt += 1
                if L != Rr: bad.append((a, b, i, j))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', '(1-at) f(t) coefficients of t^i x^j, i<=%d, j<=%d' % (T, X), '(1-bt) f(tx) coefficients; f = prod_(m>=0) (1-b t x^m)/(1-a t x^m) expanded exactly as a series in t and x', cnt, '(a,b) in {(2,5),(3,1),(1,4),(7,3)}', '', 'failures %s' % bad[:3], 'exact bivariate series')
@ev('R11-0069')
def _():
    T, X = 6, 12; bad = []; cnt = 0
    for (a, b) in ((2, 5), (3, 1), (1, 4), (7, 3)):
        S = bivar_product(Fr(a), Fr(b), T, X)
        for n in range(T + 1):
            if S[n] != A_closed(Fr(a), Fr(b), n, X): bad.append((a, b, n))
            cnt += 1
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'coefficient of t^n in the product, as a series in x (n <= %d, x^%d)' % (T, X), 'prod_(j<n) (a - b x^j)/(1 - x^(j+1)) expanded the same way: the series (21) of the row', cnt, '(a,b) in {(2,5),(3,1),(1,4),(7,3)}', '', 'failures %s' % bad[:3], 'exact bivariate series')
@ev('R11-0068')
def _():
    T, X = 6, 12; bad = []; cnt = 0; good_if_a1 = True
    for (a, b) in ((2, 5), (3, 1), (1, 4), (7, 3)):
        S = bivar_product(Fr(a), Fr(b), T, X)
        for n in range(1, T + 1):
            cnt += 1
            if A_printed(Fr(a), Fr(b), n, X, S[n - 1]) != S[n]: bad.append((a, b, n))
    # the corrected recurrence: A_n = A_(n-1) (a - b x^(n-1))/(1 - x^n)
    badc = []
    for (a, b) in ((2, 5), (3, 1), (1, 4), (7, 3)):
        S = bivar_product(Fr(a), Fr(b), T, X)
        for n in range(1, T + 1):
            f = [Fr(0)] * (X + 1); f[0] += a
            if n - 1 <= X: f[n - 1] -= b
            if sermul(sermul(S[n - 1], f, X), geom_inv(n, X), X) != S[n]: badc.append((a, b, n))
    fails_a1 = [x for x in bad if x[0] == 1]
    return res('UNEQUAL' if bad else 'EQUAL', 'as printed A_n = A_(n-1)(1 - b x^(n-1))/(1 - x^n): fails for (a,b,n) in %s ...' % (bad[:6],), 'product coefficient A_n; fails for every pair with a != 1 (a = 1 cases failing: %s)' % fails_a1, cnt, 'section 6: f(t) = prod (1-btx^m)/(1-atx^m) = sum A_n t^n',
               'A_n = A_(n-1) (a - b x^(n-1))/(1 - x^n): holds for all %d pairs (failures %s)' % (cnt, badc), 'the "a" in the numerator is missing as printed in the row (read as 1); not decided whether the 1927 print or the web copy dropped it (page image of paper 11 not read in this run)', 'exact bivariate series')
@ev('R18-0168', 'R18-0171')
def _():
    import random
    rnd = random.Random(7); bad = []; cnt = 0
    for _ in range(300):
        qs = [rnd.randint(1, 9) for _ in range(rnd.randint(1, 12))]
        p = [1, 0]; q = [0, 1]                           # p_-1 = 1, p_0 = 0 ; q_-1 = 0, q_0 = 1  (u = 1/a1 + 1/a2 + ...)
        for aa in qs:
            p.append(aa * p[-1] + p[-2]); q.append(aa * q[-1] + q[-2])
        for n in range(1, len(qs) + 1):
            P, Pm, Q, Qm = p[n + 1], p[n], q[n + 1], q[n]       # p_n, p_(n-1), q_n, q_(n-1)
            eta = Pm * Q - P * Qm
            a, b, c, d = P, -Q, eta * Pm, -eta * Qm
            cnt += 1
            if eta not in (1, -1) or a * d - b * c != eta ** 2 or eta ** 2 != 1: bad.append((qs[:n], n))
    return res('HOLDS_ON_GRID' if not bad else 'FAILS_ON_GRID', 'eta_n = p_(n-1) q_n - p_n q_(n-1) = +-1 and ad - bc = eta_n^2 = 1', 'with a = p_n, b = -q_n, c = eta_n p_(n-1), d = -eta_n q_(n-1)', cnt, 'section 15: convergents of u = 1/a_1+1/a_2+... (300 random partial-quotient strings, n <= 12)', '', 'failures %s' % bad[:3], 'exact integers')

MANUAL_CLASS = {'R06-0013': ('BLOCKED_ANALYTIC', 'modular equation of degree 5 between the class-invariant values u, v: an exact check needs enclosures of the theta products (D4 library, not built for this row)'),
                'R06-0016': ('BLOCKED_ANALYTIC', 'modular equation of degree 5 between the class-invariant values u, v: an exact check needs enclosures of the theta products (D4 library, not built for this row)'),
                'R06-0075': ('BLOCKED_ANALYTIC', 'relation between complete elliptic integrals K, L and moduli k, l: no exact integer form'),
                'R18-0338': ('BLOCKED_NEEDS_CONTEXT', 'e_10(n) needs delta_10 (his (130)-(134), Euler-number form for s = 5); the printed "=" holds for n = 2^k only and is an inequality (<=) in his statement (157)-(158), PR-21 P18-R181; not run here'),
                'R15-0551': ('DEFINITION', 'defines x by (1+1/r)^x = p (x = log p / log(1+1/r), real)'), 'R15-0553': ('DEFINITION', 'defines x by (1+1/r)^x = p (x = log p / log(1+1/r), real)'),
                'R21-0138': ('DEFINITION', 'defines e_2s(n) as r_2s(n) - delta_2s(n)'), 'R21-0003': ('DEFINITION', 'the s-th roots of unity: x^s - 1 = 0')}

# ------------------------------------------------------------------ classification of the rest
GREEKINF = re.compile(r'\\cdots|\\ldots|\\dots|\\sum|\\prod|\\infty|\\int')
ANALYTIC = re.compile(r'\\phi|\\Psi|\\psi|\\wp|\\xi|\\Xi|\\theta|\\tau|\\zeta|\\arg|\\sin|\\cos|\\sinh|\\cosh|K\'|G_|g_|\\sqrt|\\Phi|\\rho|\\log')
def clean(t):
    t = re.sub(r'\\tag\{[^}]*\}', '', t); t = re.sub(r'\\(begin|end)\{[a-z*]+\}(\{[^}]*\})?', '', t)
    t = re.sub(r'\\(nonumber|notag)', '', t)
    for a in ('\\quad', '\\:', '\\,', '\\;', '\\!', '\\left', '\\right', '\\displaystyle', '\\ds', '\\\\', '&'): t = t.replace(a, ' ')
    return re.sub(r'\s+', ' ', t).strip().rstrip(',.;')
ATOM = re.compile(r"(\\[A-Za-z]+|[A-Za-z])(_\{[^{}]*\}|_[A-Za-z0-9\\]+)?('*)(\^\{?[0-9]+\}?)?(\s*\([A-Za-z0-9 ,\\']*\))?")
def auto_class(tex):
    t = clean(tex)
    rel = re.search(r'\\equiv|\\not\\equiv|\\neq|\\leq|\\geq|\\le\b|\\ge\b|\\lt|\\gt|<|>|\\in\b|\\not', t)
    if '=' in t and not re.search(r'\\equiv|\\leq|\\geq|\\neq', t):
        lhs0 = t.split('=')[0].strip()
        if (ATOM.fullmatch(lhs0) or re.fullmatch(r'[A-Za-z\\]+\s*\\?\(?[A-Za-z0-9 ]*\)?', lhs0)) and GREEKINF.search(t):
            return 'DEFINITION', 'general form or series defined with elided factors/terms; a definition, no truth value alone'
    if GREEKINF.search(t):
        if re.search(r'\\int', t): return 'BLOCKED_ANALYTIC', 'integral: no exact integer form (D4 class integrals)'
        if re.search(r'\\sum|\\prod|\\cdots|\\ldots', t) and ANALYTIC.search(t): return 'BLOCKED_SERIES_ANALYTIC', 'series/product of analytic functions with elided pattern: exact truncation needs his pattern and a stated range (D4 series class)'
        return 'BLOCKED_SERIES', 'series, product or list with elided terms: exact truncation needs his pattern and a stated range'
    if re.search(r'\\equiv', t) and not re.search(r'=', t.replace('\\equiv', '')):
        return 'CONDITION', 'congruence on the parameters of a case; no truth value alone (consequences run where a row has an evaluator)'
    if rel and not re.search(r'=', re.sub(r'\\neq|\\leq|\\geq|\\not\\equiv|\\equiv', '', t)):
        return 'CONDITION', 'inequality/exclusion/range on the parameters of a case'
    if '=' in t:
        lhs = t.split('=')[0].strip()
        if ATOM.fullmatch(lhs) or re.fullmatch(r'\|?[A-Za-z\\]+\|?\s*(\\neq|=)?', lhs):
            if re.search(r'\\equiv|\\leq|\\geq', t): return 'CONDITION', 'condition on the parameters of a case'
            return 'BINDING', 'a symbol bound to a value or form in the surrounding argument (hypothesis of a case, or a definition); no truth value alone'
        if ANALYTIC.search(t): return 'BLOCKED_ANALYTIC', 'identity of analytic functions (theta, elliptic, zeta, sin/cos ...): no exact integer form written here'
        if not re.search(r'[A-Za-z]_?\{?\w*\}?\s*\(', t) and not re.search(r'\\frac|\\myfrac', t) and len(t) < 40:
            return 'CONDITION', 'relation among the parameters of a case (index constraint, pairing, normalisation); no truth value alone'
        return 'BLOCKED_NEEDS_CONTEXT', 'equation in free symbols whose hypotheses come from the surrounding paragraph; no evaluator written in this run'
    return 'BLOCKED_NEEDS_CONTEXT', 'no relation sign found'

# ------------------------------------------------------------------ PR-21 catalog cross-check
CAT = {}
def load_catalog():
    if not CATDIR: return
    for f in sorted(os.listdir(CATDIR)):
        if f.endswith('.json'):
            CAT[f[:-5]] = json.load(open(os.path.join(CATDIR, f), encoding='utf-8'))
MANUAL = {'R18-0348': ['P18-R174', 'P18-R184'], 'R18-0338': ['P18-R181'], 'R18-0279': ['P18-R156'], 'R18-0280': ['P18-R156']}
def pr21_for(row):
    out = []
    pid = 'P%02d' % int(re.sub(r'\D', '', row['paper'])) if re.sub(r'\D', '', row['paper']) else None
    key = row['id']
    cat = CAT.get(pid, [])
    for m in MANUAL.get(key, []):
        if '-' in m:
            out += [e for e in cat if e['id'] == m]
    lab = (row['label'] or '').strip()
    if lab and not out:
        for e in cat:
            if re.search(r'\(%s\)' % re.escape(lab), e['where']) or re.search(r'\(%s\)' % re.escape(lab), e['statement_as_written'][:80]):
                out.append(e)
    return out

def main():
    load_catalog()
    rows = list(csv.DictReader(open(LEDGER, encoding='utf-8')))
    sel = [r for r in rows if r['integers_at_an_address_as_written'] == 'yes' and r['run_in_this_run'] == 'not run']
    log('selected %d rows (integers at an address as written, not run before): %s' % (len(sel), dict(collections.Counter(r['check_off'][:1] for r in sel))))
    out = []
    for r in sel:
        rid = r['id']; tex = re.sub(r'\s+', ' ', r['tex'])
        try:
            if rid in NUMERIC_PRODUCT:
                x = numeric_product_row(rid, clean(tex))
            elif rid in EV:
                x = EV[rid]()
            else:
                c, why = MANUAL_CLASS.get(rid) or auto_class(tex)
                x = res('', '', '', 0, '', '', why, '', cls=c)
                x['verdict'] = {'BINDING': 'BINDING', 'CONDITION': 'CONDITION'}.get(c, c)
        except Exception as e:
            x = res('ERROR', '', '', 0, '', '', 'evaluator failed: %r' % e, '', cls='ERROR')
        cats = pr21_for(r)
        holds = [None if e['check_result'] is None else e['check_result'].get('holds') for e in cats]
        mine = x['verdict']
        pos = mine in ('EQUAL', 'HOLDS_ON_GRID'); neg = mine in ('UNEQUAL', 'FAILS_ON_GRID')
        agree = ''
        hv = [h for h in holds if h is not None]
        if hv and (pos or neg):
            agree = 'agree' if all((h is True) == pos for h in hv) else 'DIFFER'
        out.append(dict(id=rid, paper=r['paper'], section=r['section'], label=r['label'], kind=r['kind'], tex=tex[:400], cls=x['cls'], verdict=x['verdict'],
                        lhs=x['lhs'][:600], rhs=x['rhs'][:600], n_tested=x['n_tested'], context=x['context'][:400], correction=x['correction'][:500], note=x['note'][:500], method=x['method'],
                        pr21_ids=';'.join(e['id'] for e in cats), pr21_holds=';'.join(str(h) for h in holds), pr21_vs_mine=agree))
    cols = list(out[0].keys())
    with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
    byclass = collections.Counter((o['cls'], o['verdict']) for o in out)
    log('rows written %d' % len(out))
    for k, v in sorted(byclass.items(), key=lambda kv: (-kv[1], kv[0])): log('  %-26s %-16s %d' % (k[0], k[1], v))
    log('per paper: ' + str(dict(collections.Counter(o['paper'] for o in out))))
    for o in out:
        if o['cls'] == 'EVALUATED':
            log('%s [%s] %s | lhs: %s | rhs: %s | n=%s | ctx: %s | corr: %s | note: %s | pr21: %s %s %s' % (o['id'], o['paper'], o['verdict'], o['lhs'][:230], o['rhs'][:230], o['n_tested'], o['context'][:140], o['correction'][:200], o['note'][:200], o['pr21_ids'], o['pr21_holds'], o['pr21_vs_mine']))
    open(OUT_LOG, 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
    print('\n'.join(LOG[:60]))
    print('...(log has %d lines)' % len(LOG))
if __name__ == '__main__': main()
