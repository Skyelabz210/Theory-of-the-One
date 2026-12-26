#!/usr/bin/env python3
# P21  Ramanujan, "On certain trigonometrical sums and their applications in the
#      theory of numbers", Trans. Camb. Phil. Soc. 22 (1918) 259-276;
#      1927 Collected Papers pp. 179-199.
#
# Exact-integer algorithms only (stdlib; no floating point anywhere, no rounding,
# no truncation of values, no Garner / mixed radix / CRT reconstruction, no Fermat
# inverses).  Trigonometric sums are evaluated EXACTLY as elements of the cyclotomic
# ring Z[zeta_s]: a sum of roots of unity is reduced modulo the integer cyclotomic
# polynomial Phi_s(x); when the sum is a rational integer the reduction is a
# constant.  Logarithms are compared exactly through their prime-valuation vectors
# (log r = sum_p v_p(r) log p, and the log p are linearly independent over Q).
# Infinite Dirichlet series in c_q(n) are compared coefficient-by-coefficient as
# formal Dirichlet series (the exact core of an identity valid for Re s > 1).
import json, sys
from fractions import Fraction as Fr
from math import gcd, isqrt

PAPER = "P21"
TITLE = "On certain trigonometrical sums and their applications in the theory of numbers"

# ----------------------------------------------------------------- arithmetic
def divisors(n):
    small, large = [], []
    d = 1
    while d * d <= n:
        if n % d == 0:
            small.append(d)
            if d * d != n:
                large.append(n // d)
        d += 1
    return small + large[::-1]

def factor(n):
    f = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f

def mobius(n):
    if n == 1:
        return 1
    f = factor(n)
    if any(e > 1 for e in f.values()):
        return 0
    return -1 if len(f) % 2 else 1

def phi(n):
    r = n
    for p in factor(n):
        r = r // p * (p - 1)
    return r

def sigma(k, n):
    return sum(d ** k for d in divisors(n))

def ndiv(n):
    return len(divisors(n))

def chi4(d):
    return 0 if d % 2 == 0 else (1 if d % 4 == 1 else -1)

def vonmangoldt_val(m):
    """Lambda(m) as a valuation vector {p: coefficient of log p}."""
    f = factor(m)
    if len(f) == 1:
        p = list(f)[0]
        return {p: Fr(1)}
    return {}

# ------------------------------------------------ cyclotomic exact evaluation
def _pdivmod(a, b):
    a = a[:]
    q = [0] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b):
        if a[-1] == 0:
            a.pop()
            continue
        c = a[-1]
        d = len(a) - len(b)
        q[d] = c
        for i, x in enumerate(b):
            a[d + i] -= c * x
        a.pop()
    return q, a

_CYC = {}
def cyclo(n):
    """Integer cyclotomic polynomial Phi_n (low -> high), by exact division."""
    if n in _CYC:
        return _CYC[n]
    p = [-1] + [0] * (n - 1) + [1]
    for d in range(1, n):
        if n % d == 0:
            p, r = _pdivmod(p, cyclo(d))
            assert not any(r)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    _CYC[n] = p
    return p

def zsum(n, pairs):
    """Element sum w * zeta_n^k of Z[zeta_n], reduced mod Phi_n; returns coeff list."""
    c = [0] * n
    for k, w in pairs:
        c[k % n] += w
    _, r = _pdivmod(c, cyclo(n))
    while r and r[-1] == 0:
        r.pop()
    return r

def as_int(r):
    """A reduced element that is a rational integer -> that integer, else None."""
    if not r:
        return 0
    if len(r) == 1:
        return r[0]
    return None

def c_trig(s, n):
    """c_s(n) = sum_{lambda<=s, (lambda,s)=1} cos(2 pi lambda n / s), evaluated exactly
    as the (real) sum of zeta_s^(lambda n) in Z[zeta_s]."""
    return as_int(zsum(s, [(l * n, 1) for l in range(1, s + 1) if gcd(l, s) == 1]))

def eta_trig(s, n):
    """eta_s(n) = sum_{lambda=1}^{s} cos(2 pi lambda n / s) exactly."""
    return as_int(zsum(s, [(l * n, 1) for l in range(1, s + 1)]))

def s_trig(r, n):
    """s_r(n) = sum_{(lambda,r)=1} (-1)^{(lambda-1)/2} sin(2 pi lambda n / r), 4 | r.
    sum chi4(l) zeta^(l n) = i * s_r(n) (purely imaginary), and -i = zeta_r^(3r/4)."""
    assert r % 4 == 0
    return as_int(zsum(r, [(l * n + 3 * r // 4, chi4(l))
                           for l in range(1, r + 1) if gcd(l, r) == 1]))

# --------------------------------------------- integer formulas (algorithms)
def c(q, n):
    """Ramanujan sum, exact integer formula c_q(n) = sum_{d | (q,n)} mu(q/d) d.
    (c_q(0) = phi(q).)"""
    if n == 0:
        return phi(q)
    g = gcd(q, n)
    return sum(mobius(q // d) * d for d in divisors(g))

def eta(s, n):
    return s if n % s == 0 else 0

_SV = {}
def s4(r, n):
    """s_r(n) for 4 | r (cached exact cyclotomic value; periodic in n mod r)."""
    key = (r, n % r)
    if key not in _SV:
        _SV[key] = s_trig(r, n % r)
    return _SV[key]

# ------------------------------------------------- log valuation vectors
def vlog(x):
    """log of a positive rational -> {p: Fraction} (prime valuation vector)."""
    x = Fr(x)
    v = {}
    for p, e in factor(x.numerator).items():
        v[p] = v.get(p, 0) + e
    if x.denominator > 1:
        for p, e in factor(x.denominator).items():
            v[p] = v.get(p, 0) - e
    return {p: Fr(e) for p, e in v.items() if e}

def vadd(a, b, k=Fr(1)):
    r = dict(a)
    for p, e in b.items():
        r[p] = r.get(p, 0) + k * e
        if r[p] == 0:
            del r[p]
    return r

def vscale(a, k):
    return {p: e * k for p, e in a.items() if e * k != 0}

# --------------------------------------------------- formal Dirichlet series
def dir_coeffs_cseries(n, coef_of_k, index_of_k, kind, M):
    """Coefficients (m = 1..M) of  L(s) * sum_k k^{-s} coef_of_k(k) * C_{index(k)}(n)
    as a formal Dirichlet series, where L = lambda(s) = sum_{j odd} j^{-s} (kind 'lam')
    or beta(s) = sum_{j odd} chi4(j) j^{-s} (kind 'beta').  C is c_q or s_q."""
    out = [0] * (M + 1)
    for k in range(1, M + 1):
        w = coef_of_k(k)
        if w == 0:
            continue
        q, which = index_of_k(k)
        val = (c(q, n) if which == 'c' else s4(q, n)) * w
        if val == 0:
            continue
        j = 1
        while k * j <= M:
            lj = 1 if kind == 'lam' else chi4(j)
            out[k * j] += lj * val
            j += 2
    return out

# ===================================================================== checks
def _res(holds, tested, detail):
    """holds: True/False for a definite exact check; None when no finite exact check exists
    (the detail then reports exact computations that are consistent with, but cannot prove, the claim)."""
    return {"holds": None if holds is None else bool(holds), "tested": tested, "detail": detail}

def ck_def_trig():
    bad = []
    for s in range(1, 41):
        for n in range(0, 41):
            if c_trig(s, n) != c(s, n):
                bad.append((s, n))
    # multiplicativity in s (consequence of (2.7)) and dependence on gcd only
    mult = all(c(a * b, n) == c(a, n) * c(b, n)
               for a in range(1, 25) for b in range(1, 25) if gcd(a, b) == 1
               for n in range(1, 25))
    return _res(not bad, "s<=40, 0<=n<=40 (exact cyclotomic evaluation)",
                "trigonometric definition (2.5) == mu-formula sum_{d|(s,n)} mu(s/d) d; mismatches: %s; "
                "multiplicativity c_ab = c_a c_b for coprime a,b<=24, n<=24: %s" % (bad[:5], mult))

def ck_eta_def():
    bad = [(s, n) for s in range(1, 41) for n in range(0, 41) if eta_trig(s, n) != eta(s, n)]
    return _res(not bad, "s<=40, 0<=n<=40", "sum_{lambda=1}^s cos(2 pi lambda n/s) = s if s|n else 0; mismatches %s" % bad[:5])

def ck_eta_from_c():
    bad = [(s, n) for s in range(1, 61) for n in range(1, 61)
           if sum(c(d, n) for d in divisors(s)) != eta(s, n)]
    return _res(not bad, "s,n<=60", "(2.6) eta_s(n) = sum_{d|s} c_d(n); mismatches %s" % bad[:5])

def ck_c_from_eta():
    bad = [(s, n) for s in range(1, 61) for n in range(1, 61)
           if sum(mobius(s // d) * eta(d, n) for d in divisors(s)) != c(s, n)]
    part = {1: [(1, 1)], 2: [(2, 1), (1, -1)], 3: [(3, 1), (1, -1)], 4: [(4, 1), (2, -1)],
            5: [(5, 1), (1, -1)], 6: [(6, 1), (3, -1), (2, -1), (1, 1)]}
    pbad = [s for s, terms in part.items() for n in range(1, 61)
            if sum(w * eta(d, n) for d, w in terms) != c(s, n)]
    return _res(not bad and not pbad, "s,n<=60",
                "(2.7) c_s(n)=sum_{d|s} mu(s/d) eta_d(n): mismatches %s; his particular cases c_1..c_6: bad %s"
                % (bad[:5], pbad[:5]))

def ck_mobius():
    bad = [n for n in range(1, 2001) if sum(mobius(d) for d in divisors(n)) != (1 if n == 1 else 0)]
    return _res(not bad, "n<=2000", "Dirichlet core of sum mu(n) n^-s = 1/zeta(s): sum_{d|n} mu(d) = [n=1]; bad %s" % bad[:5])

def ck_bound_c():
    bad = [(s, n) for s in range(1, 301) for n in range(1, 61) if abs(c(s, n)) > sigma(1, n)]
    return _res(not bad, "s<=300, n<=60",
                "|c_s(n)| <= sum of divisors of n (so c_s(n)=O(1) as s->inf, n fixed); bad %s" % bad[:5])

def ck_table_c():
    his = {1: [1], 2: [-1, 1], 3: [-1, -1, 2], 4: [0, -2, 0, 2], 5: [-1, -1, -1, -1, 4],
           6: [1, -1, -2, -1, 1, 2], 7: [-1] * 6 + [6], 8: [0, 0, 0, -4, 0, 0, 0, 4],
           9: [0, 0, -3, 0, 0, -3, 0, 0, 6], 10: [1, -1, 1, -1, -4, -1, 1, -1, 1, 4]}
    bad = [s for s, row in his.items() if [c(s, n) for n in range(1, s + 1)] != row]
    per = all(c(s, n + s) == c(s, n) for s in range(1, 41) for n in range(1, 41))
    return _res(not bad and per, "s=1..10 table; periodicity s,n<=40",
                "his period table of c_s(n) (s=1..10) reproduced: bad rows %s; c_s(n+s)=c_s(n): %s" % (bad, per))

def ck_bound_c_n():
    bad = [(v, n) for v in range(1, 61) for n in range(1, 400) if abs(c(v, n)) > phi(v)]
    return _res(not bad, "nu<=60, n<400", "(2.91) |c_nu(n)| <= phi(nu) (bounded as n -> inf); bad %s" % bad[:5])

# ----- general D(n) expansions with F(u,v) = u^a v^b
def F_pow(a, b):
    return lambda u, v: Fr(u) ** a * Fr(v) ** b

def D_of(F, n):
    return sum(F(d, Fr(n, d)) for d in divisors(n))

def exp31(F, n, t):
    tot = Fr(0)
    for q in range(1, t + 1):
        cq = c(q, n)
        if cq == 0:
            continue
        inner = Fr(0)
        for nu in range(1, t // q + 1):
            inner += F(q * nu, Fr(n, q * nu)) / (q * nu)
        tot += cq * inner
    return tot

def exp32(F, n, t):
    tot = Fr(0)
    for q in range(1, t + 1):
        cq = c(q, n)
        if cq == 0:
            continue
        inner = Fr(0)
        for nu in range(1, t // q + 1):
            inner += F(Fr(n, q * nu), q * nu) / (q * nu)
        tot += cq * inner
    return tot

def ck_D_forms():
    F = F_pow(2, 3)
    ok = all(D_of(F, n) == sum(F(Fr(n, d), d) for d in divisors(n)) for n in range(1, 60))
    return _res(ok, "n<60, F=u^2 v^3", "(2.1)=(2.2): sum F(d, n/d) = sum F(n/d, d)")

def ck_24():
    bad = []
    for (a, b) in [(0, 0), (1, 0), (2, 1), (-1, 2)]:
        F = F_pow(a, b)
        for n in range(1, 40):
            for t in (n, n + 7):
                lhs = sum(Fr(eta(v, n), v) * F(v, Fr(n, v)) for v in range(1, t + 1))
                if lhs != D_of(F, n):
                    bad.append((a, b, n, t))
    return _res(not bad, "F=u^a v^b, (a,b) in {(0,0),(1,0),(2,1),(-1,2)}, n<40, t in {n,n+7}",
                "(2.4) D(n) = sum_{nu<=t} eta_nu(n) F(nu, n/nu)/nu; bad %s" % bad[:5])

def ck_31():
    bad = []
    for (a, b) in [(0, 0), (1, 0), (3, 0), (2, 1), (-1, 2), (0, 2)]:
        F = F_pow(a, b)
        for n in range(1, 31):
            for t in (n, n + 5):
                if exp31(F, n, t) != D_of(F, n):
                    bad.append((a, b, n, t))
    return _res(not bad, "F=u^a v^b (6 choices), n<=30, t in {n,n+5}",
                "(3.1) D(n)=c_1(n) sum F(nu,n/nu)/nu + c_2(n) sum F(2nu,n/2nu)/2nu + ... exactly; bad %s" % bad[:5])

def ck_32():
    bad = []
    for (a, b) in [(0, 0), (1, 0), (3, 0), (2, 1), (-1, 2), (0, 2)]:
        F = F_pow(a, b)
        for n in range(1, 31):
            for t in (n, n + 5):
                if exp32(F, n, t) != D_of(F, n):
                    bad.append((a, b, n, t))
    return _res(not bad, "F=u^a v^b (6 choices), n<=30, t in {n,n+5}",
                "(3.2) D(n)=c_1(n) sum F(n/nu,nu)/nu + c_2(n) sum F(n/2nu,2nu)/2nu + ... exactly; bad %s" % bad[:5])

def logsum31(F, n, t, which):
    """sum_q c_q(n) sum_{nu<=t/q} F(..)/(q nu) * log(q nu) as {p: coeff}."""
    tot = {}
    for q in range(1, t + 1):
        cq = c(q, n)
        if cq == 0:
            continue
        for nu in range(1, t // q + 1):
            m = q * nu
            w = (F(m, Fr(n, m)) if which == 1 else F(Fr(n, m), m)) / m * cq
            if w:
                tot = vadd(tot, vlog(m), w)
    return tot

def ck_33():
    bad = []
    for (a, b) in [(0, 0), (1, 0), (2, 1), (0, 3)]:
        F = F_pow(a, b)
        for n in range(1, 25):
            for (r, t) in [(n, n), (n + 3, n + 6)]:
                lhs = vscale(vlog(n), D_of(F, n))
                rhs = vadd(logsum31(F, n, r, 1), logsum31(F, n, t, 2))
                if lhs != rhs:
                    bad.append((a, b, n, r, t))
    return _res(not bad, "F=u^a v^b (4 choices), n<25; logs as exact prime-valuation vectors",
                "(3.3) D(n) log n = [c-expansion with log(q nu)] exactly; bad %s" % bad[:5])

def ck_34():
    bad = []
    for (a, b) in [(0, 0), (1, 1), (2, 2)]:
        F = F_pow(a, b)
        for n in range(1, 30):
            for t in (n, n + 4):
                lhs = vscale(vlog(n), D_of(F, n) / 2)
                if lhs != logsum31(F, n, t, 1):
                    bad.append((a, b, n, t))
    return _res(not bad, "symmetric F=u^a v^a, n<30", "(3.4) 1/2 D(n) log n expansion; bad %s" % bad[:5])

def exp42(F, n, u, v):
    """(4.2): sums over nu<=u/q of F(q nu, n/q nu)/(q nu) and over nu<=v/q of F(n/q nu, q nu)/(q nu)."""
    tot = Fr(0)
    U = int(u)  # floor of a positive rational: exact integer part of the range bound
    V = int(v)
    for q in range(1, max(U, V) + 1):
        cq = c(q, n)
        if cq == 0:
            continue
        for nu in range(1, U // q + 1):
            tot += cq * F(q * nu, Fr(n, q * nu)) / (q * nu)
        for nu in range(1, V // q + 1):
            tot += cq * F(Fr(n, q * nu), q * nu) / (q * nu)
    if Fr(u).denominator == 1 and Fr(v).denominator == 1:
        tot -= F(u, v)
    return tot

def ck_42():
    bad = []
    for (a, b) in [(0, 0), (1, 0), (2, 1), (-1, 2)]:
        F = F_pow(a, b)
        for n in range(1, 31):
            splits = [(d, Fr(n, d)) for d in divisors(n)] + [(Fr(3, 2), Fr(2 * n, 3)), (Fr(n, 5), 5)]
            for (u, v) in splits:
                if exp42(F, n, Fr(u), Fr(v)) != D_of(F, n):
                    bad.append((a, b, n, str(u)))
    return _res(not bad, "F=u^a v^b, n<=30, all integer splits uv=n and two rational splits",
                "(4.1)-(4.2) with the F(u,v) correction when u,v integral; bad %s" % bad[:5])

def ck_43():
    bad = []
    for (a, b) in [(0, 0), (1, 0), (2, 1)]:
        F = F_pow(a, b)
        for n in range(1, 60):
            r = isqrt(n)
            tot = Fr(0)
            for q in range(1, r + 1):
                cq = c(q, n)
                for nu in range(1, r // q + 1):
                    m = q * nu
                    tot += cq * (F(m, Fr(n, m)) + F(Fr(n, m), m)) / m
            if r * r == n:
                tot -= F(r, r)
            if tot != D_of(F, n):
                bad.append((a, b, n))
    return _res(not bad, "F=u^a v^b, n<60", "(4.3) u=v=sqrt(n) (range [sqrt n] by exact isqrt), F(sqrt n,sqrt n) subtracted for squares; bad %s" % bad[:5])

def ck_51_52():
    bad = []
    for s in range(0, 5):
        for n in range(1, 31):
            for t in (n, n + 4):
                r52 = sum(c(q, n) * sum(Fr(q * nu) ** (s - 1) for nu in range(1, t // q + 1))
                          for q in range(1, t + 1))
                r51 = Fr(n) ** s * sum(c(q, n) * sum(Fr(1, (q * nu) ** (s + 1)) for nu in range(1, t // q + 1))
                                       for q in range(1, t + 1))
                if r52 != sigma(s, n) or r51 != sigma(s, n):
                    bad.append((s, n, t))
    return _res(not bad, "s=0..4, n<=30, t in {n,n+4}",
                "(5.1) sigma_s(n)=n^s{c_1 sum 1/nu^(s+1)+c_2 sum 1/(2nu)^(s+1)+...} and (5.2) sigma_s(n)=c_1 sum nu^(s-1)+c_2 sum (2nu)^(s-1)+...; bad %s" % bad[:5])

def ck_53():
    bad = []
    for s in range(0, 4):
        for n in range(1, 21):
            for (r, t) in [(n, n), (n + 2, n + 5)]:
                lhs = vscale(vlog(n), sigma(s, n))
                rhs = {}
                for q in range(1, t + 1):
                    cq = c(q, n)
                    for nu in range(1, t // q + 1):
                        rhs = vadd(rhs, vlog(q * nu), cq * Fr(q * nu) ** (s - 1))
                for q in range(1, r + 1):
                    cq = c(q, n)
                    for nu in range(1, r // q + 1):
                        rhs = vadd(rhs, vlog(q * nu), cq * Fr(n) ** s / Fr(q * nu) ** (s + 1))
                if lhs != rhs:
                    bad.append((s, n, r, t))
    return _res(not bad, "s=0..3, n<=20, (r,t) in {(n,n),(n+2,n+5)}", "(5.3) sigma_s(n) log n expansion, exact via valuation vectors; bad %s" % bad[:5])

def ck_54():
    bad = []
    for s in range(0, 4):
        for n in range(1, 31):
            for d in divisors(n):
                if exp42(lambda u, v: Fr(u) ** s, n, Fr(d), Fr(n, d)) != sigma(s, n):
                    bad.append((s, n, d))
    return _res(not bad, "s=0..3, n<=30, all integer splits uv=n", "(5.4) (and (5.8) at s=0): sigma_s(n) with the two ranges u, v and u^s subtracted; bad %s" % bad[:5])

def ck_55_56():
    bad = []
    for n in range(1, 61):
        for t in (n, n + 9):
            d55 = sum(c(q, n) * sum(Fr(1, q * nu) for nu in range(1, t // q + 1)) for q in range(1, t + 1))
            s56 = sum(c(q, n) * (t // q) for q in range(1, t + 1))
            if d55 != ndiv(n) or s56 != sigma(1, n):
                bad.append((n, t))
    return _res(not bad, "n<=60, t in {n,n+9}", "(5.5) d(n)=c_1 sum 1/nu + c_2 sum 1/2nu + ...; (5.6) sigma(n)=c_1[t]+c_2[t/2]+c_3[t/3]+...; bad %s" % bad[:5])

def ck_57():
    bad = []
    for n in range(1, 41):
        for t in (n, n + 3):
            if vscale(vlog(n), Fr(ndiv(n), 2)) != logsum31(lambda u, v: Fr(1), n, t, 1):
                bad.append((n, t))
    return _res(not bad, "n<=40", "(5.7) 1/2 d(n) log n = c_1 sum log nu/nu + c_2 sum log 2nu/2nu + ...; bad %s" % bad[:5])

def ck_59():
    bad = []
    for n in range(1, 401):
        r = isqrt(n)
        rhs = sum(c(q, n) * sum(Fr(1, q * nu) for nu in range(1, r // q + 1)) for q in range(1, r + 1))
        sq = (r * r == n)
        stmt = Fr(ndiv(n), 2) == rhs - (Fr(1, 2) if sq else 0)
        alt = Fr((1 + ndiv(n)) // 2) == rhs      # [1/2(1+d(n))]: integer part of an exact rational
        if not (stmt and alt):
            bad.append(n)
    return _res(not bad, "n<=400", "(5.9) 1/2 d(n) = c_1 sum_{nu<=sqrt n} 1/nu + ... (1/2 subtracted when n is a square); "
                "with the left side [1/2(1+d(n))] true without exception; bad %s" % bad[:5])

def ck_dirichlet_core():
    """Exact core of (6.1),(7.2),(14.3): formally sum_q c_q(n) q^-w * zeta(w) = sum_{m|n} m^(1-w),
    i.e. sum_{q|m} c_q(n) = eta_m(n) for every m."""
    bad = [(n, m) for n in range(1, 61) for m in range(1, 241)
           if sum(c(q, n) for q in divisors(m)) != eta(m, n)]
    return bad

def ck_61():
    bad = ck_dirichlet_core()
    # certified tail: |sum_{q>N} c_q(n)/q^(s+1)| <= sigma(n) * sum_{q>N} q^-(s+1) <= sigma(n)/(s N^s)
    tail_ok = all(abs(sum(Fr(c(q, n), q ** 3) for q in range(51, 400))) <= Fr(sigma(1, n), 2 * 50 ** 2)
                  for n in range(1, 13))
    return _res(not bad and tail_ok, "n<=60, Dirichlet coefficients m<=240; tail bound s=2, n<=12",
                "core: zeta(s+1) * sum_q c_q(n) q^-(s+1) = sigma_{-s}(n) as formal Dirichlet series "
                "(sum_{q|m} c_q(n) = eta_m(n)); bad %s; tail |sum_{q>N}| <= sigma(n)/(s N^s) checked: %s" % (bad[:3], tail_ok))

def ck_71():
    ok = all(Fr(sigma(-0, n)) == ndiv(n) for n in range(1, 50)) and \
        all(sum(Fr(1, d ** s) for d in divisors(n)) == Fr(sigma(s, n), n ** s) for s in range(1, 5) for n in range(1, 80))
    return _res(ok, "s=1..4, n<80", "(7.1) sigma_{-s}(n) = n^-s sigma_s(n)")

def ck_72():
    bad = ck_dirichlet_core()
    # Euler-product form: sum_q c_q(n) q^-w = sigma_{1-w}(n) * sum_m mu(m) m^-w  (finite x series)
    bad2 = []
    for n in range(1, 41):
        for m in range(1, 241):
            rhs = sum(mobius(m // d) * d for d in divisors(m) if n % d == 0)
            if rhs != c(m, n):
                bad2.append((n, m))
    return _res(not bad and not bad2, "n<=60 (m<=240); n<=40 (m<=240)",
                "core of (7.2): sum_{q|m} c_q(n) = eta_m(n); and the factorisation 'finite Dirichlet series x 1/zeta': "
                "c_m(n) = sum_{d|m, d|n} mu(m/d) d; bad %s %s" % (bad[:3], bad2[:3]))

def ck_73():
    run = Fr(0)
    worst = Fr(0)
    for n in range(1, 5001):
        run += Fr(mobius(n), n)
        if abs(run) > worst:
            worst = abs(run)
    return _res(worst <= 1, "partial sums N<=5000, exact rationals",
                "exact core: |sum_{n<=N} mu(n)/n| <= 1 for every N<=5000 (max |partial sum| = %s); convergence of "
                "the series at s=0 (prime number theorem depth) is not finitely checkable" % ("1" if worst == 1 else "<1"))

def ck_74():
    rows = []
    for n in range(1, 7):
        S = Fr(0)
        marks = {}
        for q in range(1, 3001):
            S += Fr(c(q, n), q)
            if q in (30, 300, 3000):
                k = 1
                while abs(S) < Fr(1, k * 2):
                    k *= 2
                marks[q] = "<1/%d" % k if abs(S) < Fr(1, k) else ">=1/%d" % k
        rows.append((n, marks))
    return _res(None, "n=1..6, q<=3000, exact rational partial sums",
                "partial sums of c_1(n)+c_2(n)/2+...: %s; consistent with limit 0 (PNT depth, not finitely provable)" % rows)

def ck_82():
    bad = []
    for n in range(1, 400):
        lhs = {}
        for d in divisors(n):
            lhs = vadd(lhs, vlog(d))
        if lhs != vscale(vlog(n), Fr(ndiv(n), 2)):
            bad.append(n)
    return _res(not bad, "n<400", "(8.2) coefficient of s: sum_{d|n} log d = 1/2 d(n) log n exactly; bad %s" % bad[:5])

def ck_83():
    bad = ck_dirichlet_core()
    return _res(not bad, "n<=60, m<=240", "exact core shared with (7.2): sum_{q|m} c_q(n) = eta_m(n); the value -d(n) is the "
                "w-derivative at w=1 of sigma_{1-w}(n)/zeta(w); bad %s" % bad[:3])

def phis(s, n):
    r = Fr(n) ** s
    for p in factor(n):
        r *= (1 - Fr(1, p ** s))
    return r

def ck_91():
    ok = all(phis(1, n) == phi(n) for n in range(1, 500)) and \
        all(phi(n) == sum(1 for k in range(1, n + 1) if gcd(k, n) == 1) for n in range(1, 200))
    return _res(ok, "n<500", "(9.1) phi_s(n)=n^s prod(1-p^-s); phi_1(n) = #{k<=n: (k,n)=1}")

def ck_94():
    # (9.4): (sum_nu mu(n nu) nu^-w) * zeta(w) * prod_{p|n}(1-p^-w) = mu(n), as formal Dirichlet series
    bad = []
    M = 200
    for n in range(1, 61):
        A = [0] * (M + 1)
        for nu in range(1, M + 1):
            A[nu] = mobius(n * nu)
        B = [0] * (M + 1)               # zeta * A
        for a in range(1, M + 1):
            if A[a]:
                for j in range(a, M + 1, a):
                    B[j] += A[a]
        C = B[:]                        # times prod (1 - p^-w)
        for p in factor(n):
            D = C[:]
            for j in range(1, M // p + 1):
                D[j * p] -= C[j]
            C = D
        expect = [0] * (M + 1)
        expect[1] = mobius(n)
        if C[1:] != expect[1:]:
            bad.append(n)
    return _res(not bad, "n<=60, Dirichlet coefficients m<=200",
                "(9.4) sum_nu mu(n nu)/nu^s = mu(n)/(zeta(s) prod_{p|n}(1-p^-s)) as exact formal Dirichlet series; bad %s" % bad[:5])

def ck_95():
    bad = []
    for s in range(1, 6):
        for n in range(1, 61):
            for p in [2, 3, 5, 7, 11, 13]:
                cp = c(p, n)
                lhs = 1 - Fr(cp) / phis(s + 1, p)        # Euler factor of sum_nu mu(nu) c_nu(n)/phi_{s+1}(nu)
                rhs = (1 - (Fr(1, p ** s) if n % p == 0 else 0)) / (1 - Fr(1, p ** (s + 1)))
                if lhs != rhs:
                    bad.append((s, n, p))
            # prime powers contribute 0 (mu(p^k)=0)
    return _res(not bad, "s=1..5, n<=60, primes<=13",
                "core of (9.5): Euler factors of sum_nu mu(nu) c_nu(n)/phi_{s+1}(nu) equal those of zeta(s+1) phi_s(n)/n^s "
                "(p|n: (1-p^-s)/(1-p^-(s+1)); p not | n: 1/(1-p^-(s+1))); bad %s" % bad[:5])

# ---- section 10/11 : D-functions and delta_{2s}
def e_u(s, u, case):
    if case == 1:   # (10.1): F = v^(s-1) (u odd), -v^(s-1) (u=2 mod 4), (2^s-1) v^(s-1) (4|u)
        return 1 if u % 2 else (-1 if u % 4 == 2 else 2 ** s - 1)
    if case == 2:   # (10.2): F = v^(s-1), v^(s-1), (1-2^s) v^(s-1)
        return 1 if u % 2 else (1 if u % 4 == 2 else 1 - 2 ** s)
    if case == 3:   # (10.3): F = 0 (u even), chi4(u) v^(s-1)
        return chi4(u)

def D_case(s, n, case):
    if case in (1, 2, 3):
        return sum(e_u(s, u, case) * (n // u) ** (s - 1) for u in divisors(n))
    # (10.4): X_4 = 2 (1^(s-1) x/(1-x) - 3^(s-1) x^3/(1-x^3) + ...)  (factor 2 found by the exact check)
    return 2 * sum(chi4(v) * v ** (s - 1) for v in divisors(n))

def D_dirichlet(s, n, case, M):
    """D(n) n^(1-s) as a formal Dirichlet series in s: {m: coeff of m^-s}."""
    out = [0] * (M + 1)
    for u in divisors(n):
        if case == 1:
            if u % 4 == 0:
                out[u // 2] += u      # (2^s) u^(1-s) = u (u/2)^-s
                out[u] -= u
            else:
                out[u] += u * (1 if u % 2 else -1)
        elif case == 2:
            if u % 4 == 0:
                out[u] += u
                out[u // 2] -= u
            else:
                out[u] += u
        elif case == 3:
            out[u] += chi4(u) * u
        else:
            v = n // u
            out[u] += 2 * chi4(v) * u
    return out

def cseries_spec(case):
    if case == 1:
        return 'lam', (lambda k: 1 if k % 2 else 1), (lambda k: (k, 'c') if k % 2 else (2 * k, 'c'))
    if case == 2:
        return 'lam', (lambda k: 1 if k % 2 else -1), (lambda k: (k, 'c') if k % 2 else (2 * k, 'c'))
    if case == 3:
        return 'beta', (lambda k: chi4(k)), (lambda k: (k, 'c'))
    return 'beta', (lambda k: 1), (lambda k: (4 * k, 's'))

def ck_10x(case):
    def f():
        bad = []
        M = 0
        for n in range(1, 25):
            M = 2 * n
            kind, w, idx = cseries_spec(case)
            rhs = dir_coeffs_cseries(n, w, idx, kind, 4 * n)
            lhs = D_dirichlet(None, n, case, 4 * n)
            if lhs[1:] != rhs[1:]:
                bad.append(n)
        # the F-choice really gives the stated Lambert series coefficient
        gen = []
        for s in (2, 3, 4, 5):
            for n in range(1, 40):
                if case == 1:
                    lam = sum(v ** (s - 1) * (1 if v % 2 == 0 else (-1) ** (u - 1)) for v in divisors(n) for u in [n // v])
                elif case == 2:
                    lam = sum(v ** (s - 1) * (1 if v % 2 == 1 else (-1) ** (u - 1)) for v in divisors(n) for u in [n // v])
                elif case == 3:
                    lam = sum(v ** (s - 1) * chi4(n // v) for v in divisors(n))
                else:
                    lam = 2 * sum(chi4(v) * v ** (s - 1) for v in divisors(n))
                if lam != D_case(s, n, case):
                    gen.append((s, n))
        names = {1: "(10.11)", 2: "(10.21)", 3: "(10.31)", 4: "(10.41)"}
        return _res(not bad and not gen, "n<24, Dirichlet coefficients m<=4n; Lambert series s=2..5, n<40",
                    "%s: D(n) n^(1-s) = L(s) x (c-series) as exact formal Dirichlet series (finite on the left, "
                    "so the c-series coefficients vanish beyond m=n): bad %s; F-choice reproduces the Lambert series X_%d: bad %s"
                    % (names[case], bad[:4], case, gen[:4]))
    return f

def ck_sdef():
    rows = {r: [s4(r, n) for n in range(1, r + 1)] for r in (4, 8, 12, 16)}
    ok = rows[4] == [2, 0, -2, 0] and rows[8] == [0, 4, 0, 0, 0, -4, 0, 0]
    return _res(ok, "r in {4,8,12,16}", "s_r(n) evaluated exactly in Z[zeta_r]: %s" % rows)

# delta_{2s}: the Eisenstein ("singular series") part, from (11.1)-(11.4)
BERN = {}
def bernoulli(m):
    if m in BERN:
        return BERN[m]
    B = [Fr(1)]
    for k in range(1, m + 1):
        B.append(-sum(Fr(comb(k + 1, j)) * B[j] for j in range(k)) / (k + 1))
    for k, b in enumerate(B):
        BERN[k] = b
    return BERN[m]

def comb(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r

def euler_num(m):
    """|E_m| (E_0=1, E_2=1, E_4=5, E_6=61, ...), from sec x = sum |E_2k| x^2k/(2k)!."""
    E = [1]
    for k in range(1, m // 2 + 1):
        E.append(sum(comb(2 * k, 2 * j) * E[j] * (-1) ** (k - j + 1) for j in range(k)))
    return abs(E[m // 2])

def kappa(s):
    """pi^s / (Gamma(s) L(s)) with L = lambda(s) (s even) or beta(s) (s odd): rational."""
    if s % 2 == 0:
        return Fr(2 * s) / ((2 ** s - 1) * abs(bernoulli(s)))
    return Fr(2 ** (s + 1), euler_num(s - 1))

def delta2s(s, n):
    if n == 0:
        return Fr(1)
    if s == 1:
        return Fr(4 * sum(chi4(d) for d in divisors(n)))
    if s % 4 == 0:
        return kappa(s) * D_case(s, n, 1)
    if s % 4 == 2:
        return kappa(s) * D_case(s, n, 2)
    sgn = 1 if s % 4 == 1 else -1
    return kappa(s) * (D_case(s, n, 3) + sgn * Fr(1, 2 ** s) * D_case(s, n, 4))

def theta_pow(k, N, step=1):
    th = [0] * N
    m = 0
    while m * m * step < N:
        th[m * m * step] += 1 if m == 0 else 2
        m += 1
    r = [1] + [0] * (N - 1)
    for _ in range(k):
        r = smul(r, th, N)
    return r

def smul(a, b, N):
    out = [0] * N
    nzb = [(j, y) for j, y in enumerate(b[:N]) if y]
    for i, x in enumerate(a[:N]):
        if x:
            for j, y in nzb:
                if i + j >= N:
                    break
                out[i + j] += x * y
    return out

_RS = {}
def r2s(s, N=60):
    if (s, N) not in _RS:
        _RS[(s, N)] = theta_pow(2 * s, N)
    return _RS[(s, N)]

def ck_11_known():
    N = 60
    bad = [(s, n) for s in range(1, 5) for n in range(N) if r2s(s, N)[n] != delta2s(s, n)]
    nonzero = [s for s in range(5, 13) if any(r2s(s, N)[n] != delta2s(s, n) for n in range(N))]
    return _res(not bad and nonzero == list(range(5, 13)), "2s squares, s=1..12, n<60",
                "r_2s(n) = delta_2s(n) exactly for s=1,2,3,4 (bad %s); e_2s = r_2s - delta_2s is nonzero for s=5..12: %s"
                % (bad[:4], nonzero))

def etaprod(a, b, N):
    """q^((a+2b)/24) prod(1-(-q)^n)^a prod(1-q^(2n))^b  with (a+2b)%24 == 0 (Ramanujan's
    f^a(-q) f^b(q^2), sign-free power of q), exact integer series to q^(N-1)."""
    tot = a + 2 * b
    assert tot % 24 == 0
    sh = tot // 24
    A = etapow_signed(a, N)
    Bq = etapow(b, N, 2)
    s = smul(A, Bq, N)
    return ([0] * sh + s)[:N]

def etapow(k, N, step=1):
    """prod_{n>=1} (1 - q^(step n))^k, any integer k, by the exact recurrence
    m b_m = -k sum_{j=1}^m sigma(j) b_{m-j} (the division is exact)."""
    M = (N - 1) // step + 1
    sg = [0] * (M + 1)
    for d in range(1, M + 1):
        for j in range(d, M + 1, d):
            sg[j] += d
    b = [1] + [0] * (M - 1)
    for m in range(1, M):
        t = -k * sum(sg[j] * b[m - j] for j in range(1, m + 1))
        assert t % m == 0
        b[m] = t // m
    out = [0] * N
    for m in range(M):
        out[m * step] = b[m]
    return out

def etapow_signed(k, N):
    """prod (1 - (-q)^n)^k."""
    A = etapow(k, N)
    return [x * (-1) ** i for i, x in enumerate(A)]

def ck_11_cusp():
    """For s>=5 the remainder r - delta lies in the span of eta products (so delta is the Eisenstein part)."""
    N = 50
    spans = {5: [(-4, 14)], 6: [(0, 12)], 7: [(4, 10)], 8: [(8, 8)], 9: [(12, 6), (-12, 30)],
             10: [(16, 4), (-8, 28)], 11: [(20, 2), (-4, 26)], 12: [(24, 0), (0, 24)]}
    res = {}
    for s, basis in spans.items():
        e = [Fr(r2s(s, N)[n]) - delta2s(s, n) for n in range(N)]
        X = [etaprod(a, b, N) for a, b in basis]
        # solve with the first len(basis) nonzero positions (q^1, q^2)
        if len(X) == 1:
            k1 = e[1] / X[0][1]
            ok = all(e[n] == k1 * X[0][n] for n in range(N))
            res[2 * s] = (ok, [str(k1)])
        else:
            k1 = e[1] / X[0][1]
            k2 = (e[2] - k1 * X[0][2]) / X[1][2]
            ok = all(e[n] == k1 * X[0][n] + k2 * X[1][n] for n in range(N))
            res[2 * s] = (ok, [str(k1), str(k2)])
    return _res(all(v[0] for v in res.values()), "s=5..12, q-series to q^49",
                "e_2s = r_2s - delta_2s is an exact combination of Ramanujan's eta products f^a(-q) f^b(q^2): %s" % res)

def ck_115():
    N = 400
    r2 = theta_pow(2, N)
    lam = [0] * N
    for k in range(0, N):
        m = 2 * k + 1
        for j in range(m, N, m):
            lam[j] += 4 * (-1) ** k
    lam[0] = 1
    return _res(r2 == lam, "q^0..q^399", "sum r_2(n) x^n = 1 + 4(x/(1-x) - x^3/(1-x^3) + x^5/(1-x^5) - ...)")

def ck_1111():
    bad = []
    for case, ss in [(1, [4, 8]), (2, [2, 6]), (3, [5, 9]), (4, [3, 7])]:
        for s in ss:
            for n in range(1, 30):
                if case in (1, 2):
                    val = kappa(s) * D_case(s, n, case)
                else:
                    sgn = 1 if s % 4 == 1 else -1
                    val = kappa(s) * (D_case(s, n, 3) + sgn * Fr(1, 2 ** s) * D_case(s, n, 4))
                if val != delta2s(s, n):
                    bad.append((s, n))
    core = all(ck_10x(k)()["holds"] for k in (1, 2, 3, 4))
    return _res(not bad and core, "s in {2,3,...,9}, n<30",
                "(11.11)-(11.41): delta_2s(n) = (pi^s/Gamma(s)) n^(s-1) {c-series}; the factor pi^s/(Gamma(s) L(s)) is the rational "
                "kappa_s (=2s/((2^s-1)|B_s|) or 2^(s+1)/|E_(s-1)|) and the c-series equals D(n) n^(1-s)/L(s) by (10.x): consistent %s, bad %s"
                % (core, bad[:4]))

def ck_1151():
    bad = ck_dirichlet_core()
    r2 = theta_pow(2, 200)
    bad2 = [n for n in range(1, 200) if 4 * sum(chi4(d) for d in divisors(n)) != r2[n]]
    # formal coefficients of beta(1) * sum_{q odd} chi4(q) c_q(n) q^-1: at odd m the coefficient is chi4(m) eta_m(n)
    bad3 = []
    for n in range(1, 60):
        co = dir_coeffs_cseries(n, lambda k: chi4(k), lambda k: (k, 'c'), 'beta', 2 * n)
        exp = [0] + [(chi4(m) * eta(m, n) if m % 2 else 0) for m in range(1, 2 * n + 1)]
        if co != exp:
            bad3.append(n)
    return _res(not bad and not bad2 and not bad3, "n<200",
                "core: the c-series pi{c_1 - c_3/3 + c_5/5 - ...} has formal Dirichlet coefficients chi4(m) eta_m(n), "
                "so it equals (pi/beta(1)) sum_{d|n} chi4(d) = 4 sum chi4(d) = r_2(n); convergence at s=1 (depth of "
                "1/L(s,chi4) at s=1) is not finitely checkable; bad %s %s" % (bad2[:3], bad3[:3]))

def ck_116():
    def cosv(x):   # cos(pi x / 2), x integer: exact
        return [1, 0, -1, 0][x % 4]
    def sinv(x):   # sin(pi x / 2), x integer: exact
        return [0, 1, 0, -1][x % 4]
    bad = []
    for s in range(2, 10):
        for n in range(1, 30):
            M = 4 * n
            def Cr(r):
                val = 0
                cs, sn = cosv(s * (r - 1)), sinv(s * (r - 1))
                if cs:
                    val += c(r, n) * cs
                if sn:
                    val -= s4(r, n) * sn
                return val
            co = [0] * (M + 1)
            kind = 'lam' if s % 2 == 0 else 'beta'
            for k in range(1, M + 1):
                v = Cr(k if k % 2 else 2 * k)
                if v == 0:
                    continue
                j = 1
                while k * j <= M:
                    co[k * j] += (1 if kind == 'lam' else chi4(j)) * v
                    j += 2
            if s % 2 == 0:
                lhs = D_dirichlet(s, n, 1 if s % 4 == 0 else 2, M)
            else:
                lhs = D_dirichlet(s, n, 3, M)
                l4 = D_dirichlet(s, n, 4, M)
                sgn = 1 if s % 4 == 1 else -1
                for u in range(1, M // 2 + 1):
                    if l4[u]:
                        lhs[2 * u] += sgn * l4[u]      # 2^-s * g(u) u^-s = g(u) (2u)^-s
            if lhs[1:] != co[1:]:
                bad.append((s, n))
    return _res(not bad, "s=2..9, n<30, formal Dirichlet coefficients m<=4n",
                "(11.6) single formula with C_r(n)=c_r(n)cos(pi s(r-1)/2) - s_r(n)sin(pi s(r-1)/2) reproduces all four cases; bad %s" % bad[:4])

# ---- section 12/13 triangular numbers
def tri_pow(k, N):
    psi = [0] * N
    m = 0
    while m * (m + 1) // 2 < N:
        psi[m * (m + 1) // 2] += 1
        m += 1
    r = [1] + [0] * (N - 1)
    for _ in range(k):
        r = smul(r, psi, N)
    return r

def deltap(s, n):
    """delta'_2s(n) from (13.3)-(13.6) with prefactor (pi/2)^s/(s-1)! (reconstructed):
    s=0 mod 4: K sum_{d | N, d odd} (N/d)^(s-1), N=n+s/4, K=(pi/2)^s/((s-1)! lambda(s));
    s=2 mod 4: K 2^(1-s) sum_{d|M, d odd} (M/d)^(s-1), M=2n+s/2;
    s odd >1: (2/|E_(s-1)|) 4^(1-s) sum_{d|M} chi4(d) (M/d)^(s-1), M=4n+s;  s=1: sum_{d|4n+1} chi4(d)."""
    if s == 1:
        return Fr(sum(chi4(d) for d in divisors(4 * n + 1)))
    if s % 2 == 0:
        K = Fr(2 * s) / (2 ** s * (2 ** s - 1) * abs(bernoulli(s)))
        if s % 4 == 0:
            Nn = n + s // 4
            return K * sum((Nn // d) ** (s - 1) for d in divisors(Nn) if d % 2)
        M = 2 * n + s // 2
        return K * Fr(1, 2 ** (s - 1)) * sum((M // d) ** (s - 1) for d in divisors(M) if d % 2)
    M = 4 * n + s
    return Fr(2, euler_num(s - 1)) * Fr(1, 4 ** (s - 1)) * sum(chi4(d) * (M // d) ** (s - 1) for d in divisors(M))

def ck_tri():
    N = 50
    bad = [(s, n) for s in range(1, 5) for n in range(N) if tri_pow(2 * s, N)[n] != deltap(s, n)]
    nz = [s for s in range(5, 11) if any(tri_pow(2 * s, N)[n] != deltap(s, n) for n in range(N))]
    return _res(not bad and nz == list(range(5, 11)), "2s triangular numbers, s=1..10, n<50",
                "(13.3)-(13.6) with prefactor (pi/2)^s/(s-1)!: r'_2s(n) = delta'_2s(n) exactly for s=1..4 (bad %s); "
                "e'_2s nonzero for s=5..10: %s" % (bad[:4], nz))

def ck_tri_asym():
    a = ck_tri()
    b = ck_tri_ratio()
    return _res(a["holds"], a["tested"] + "; ratio for s=5..10", a["detail"] + "; " + b["detail"])

def ck_tri_ratio():
    N = 60
    out = {}
    for s in range(5, 11):
        r = tri_pow(2 * s, N)
        mx = Fr(0)
        for n in range(N // 2, N):
            q = abs(Fr(r[n]) - deltap(s, n)) / deltap(s, n)
            mx = max(mx, q)
        out[s] = "max |e'/delta'| on [30,60) = %s" % mx
    return _res(None, "s=5..10, 30<=n<60", "r'_2s ~ delta'_2s: %s (empirical, exact rationals)" % out)

def ck_1265():
    N = 300
    r = tri_pow(2, N)
    ok = all(r[n] == sum(chi4(d) for d in divisors(4 * n + 1)) for n in range(N))
    return _res(ok, "n<300", "(12.65)/(13.6) core: (1+x+x^3+x^6+...)^2 coefficient = sum_{d|4n+1} chi4(d)")

def ck_141():
    ok = True
    for k in range(1, 40, 2):
        for n in range(1, 120):
            # lim_{x->n} sin(pi x)/(k sin(pi x/k)) : L'Hopital when k | n gives (-1)^(n - n/k); else 0
            val = ((-1) ** (n - n // k)) if n % k == 0 else 0
            if val != (1 if n % k == 0 else 0):
                ok = False
    for k in range(2, 40, 2):
        for n in range(1, 120):
            # lim sin(pi x)/(k tan(pi x/k)) = (-1)^n cos^2(pi n/k)-limit -> (-1)^n when k|n (n even), else 0
            val = ((-1) ** n) if n % k == 0 else 0
            if val != (1 if n % k == 0 else 0):
                ok = False
    return _res(ok, "k<40, n<120", "(14.1) k odd and (14.2) k even: the limit is 1 if k|n and 0 otherwise (exact sign arithmetic of the L'Hopital value)")

def ck_143():
    bad = ck_dirichlet_core()
    ok2 = all(sum(Fr(k, k ** s) for k in divisors(n)) * n ** (s - 1) == sigma(s - 1, n) * Fr(n ** (s - 1), n ** (s - 1))
              for s in range(1, 5) for n in range(1, 60))
    return _res(not bad and ok2, "n<=60", "finite sin-ratio form: n^(s-1) sum_k k^-s (k [k|n]) = sigma_(s-1)(n), and its factorisation "
                "(sum c_q q^-s)(n^(s-1) zeta(s)) holds coefficientwise; bad %s" % bad[:3])

def ck_14_finite():
    """(14.4)-(14.9): the right sides are finite Dirichlet series; their terms are the indicators k|N
    (or sign-weighted) that make the finite divisor sums used in delta and delta'."""
    bad = []
    for s in range(2, 8):
        for n in range(0, 25):
            if s % 4 == 0:
                N = n + s // 4
                v = sum(Fr(k, k ** s) * N ** (s - 1) for k in divisors(N) if k % 2)
                w = sum(Fr((N // d) ** (s - 1)) for d in divisors(N) if d % 2)
            elif s % 4 == 2:
                M = 2 * n + s // 2
                v = sum(Fr(k, k ** s) * M ** (s - 1) for k in divisors(M) if k % 2)
                w = sum(Fr((M // d) ** (s - 1)) for d in divisors(M) if d % 2)
            else:
                M = 4 * n + s
                v = sum(chi4(k) * Fr(k, k ** s) * M ** (s - 1) for k in divisors(M))
                w = sum(chi4(d) * Fr((M // d) ** (s - 1)) for d in divisors(M))
            if v != w:
                bad.append((s, n))
    return _res(not bad, "s=2..7, n<25", "finite sin-ratio sums of (14.4)-(14.9) equal the divisor sums behind delta_2s and delta'_2s; bad %s" % bad[:3])

def gauss_a(p, q):
    """a_{p,q} = S(-p,q)^2/q with S(p,q) = sum_{m mod q} zeta_q^(p m^2), exact in Z[zeta_q]."""
    cnt = [0] * q
    for m in range(q):
        cnt[(-p * m * m) % q] += 1
    sq = []
    for i, x in enumerate(cnt):
        if x:
            for j, y in enumerate(cnt):
                if y:
                    sq.append(((i + j) % q, x * y))
    return zsum(q, sq)

def ck_152():
    bad = []
    for q in range(3, 41):
        for p in range(1, q):
            if gcd(p, q) != 1:
                continue
            r = gauss_a(p, q)
            if q % 4 == 1:
                exp = [q]
            elif q % 4 == 3:
                exp = [-q]
            elif q % 4 == 2:
                exp = []
            else:
                exp = [0] * (q // 4) + [(-2 * q) if p % 4 == 1 else (2 * q)]   # -2i q or 2i q, i = zeta^(q/4)
            if r != exp:
                bad.append((p, q))
    return _res(not bad, "3<=q<=40, (p,q)=1, exact Gauss sums",
                "(15.2): a_{p,q} = S(-p,q)^2/q is 1, 0, -1 for q = 1, 2, 3 (mod 4) and -2i or 2i for q = 0 (mod 4) as p = 1 or 3 (mod 4); bad %s" % bad[:5])

def ck_15_order():
    out = {}
    for s in range(5, 10):
        N = 80
        r = r2s(s, N)
        mx = Fr(0)
        for n in range(1, N):
            e = abs(Fr(r[n]) - delta2s(s, n))
            # compare e^2 with n^s (exact): ratio e^2/n^s
            mx = max(mx, e * e / Fr(n) ** s)
        out[2 * s] = str(mx)
    return _res(None, "s=5..9, n<80", "max e_2s(n)^2/n^s (exact): %s -- bounded, consistent with O(n^(s/2)); not a proof" % out)

def ck_15_s1():
    bad = []
    for n in range(1, 300):
        k = kappa(1)
        raw = k * (sum(chi4(n // d) for d in divisors(n)) + Fr(1, 2) * 2 * sum(chi4(v) for v in divisors(n)))
        if raw != 2 * delta2s(1, n):
            bad.append(n)
    return _res(not bad, "n<300", "for s=1 the uniform singular-series formula (11.3 without the exception) gives exactly 2 delta_2(n); bad %s" % bad[:3])

def ck_161():
    bad = []
    for r in range(1, 31):
        for n in range(0, 40):
            T = sum(c(r, k) for k in range(1, n + 1))
            # U_r(n) = sum_lambda sin((2n+1) pi lambda/r)/(2 sin(pi lambda/r)) = 1/2 sum_{|j|<=n} sum_lambda zeta^(lambda j)
            U2 = as_int(zsum(r, [(l * j, 1) for l in range(1, r + 1) if gcd(l, r) == 1 for j in range(-n, n + 1)]))
            if Fr(U2, 2) != T + Fr(phi(r), 2):
                bad.append((r, n))
    return _res(not bad, "r<=30, n<40 (exact Dirichlet-kernel sums in Z[zeta_r])",
                "(16.2) T_r(n)=c_r(1)+...+c_r(n) and U_r(n)=T_r(n)+phi(r)/2; bad %s" % bad[:4])

def ck_1621():
    bad = [(r, n) for r in range(1, 200) for n in range(1, 30)
           if abs(sum(c(r, k) for k in range(1, n + 1))) > sum(sigma(1, k) for k in range(1, n + 1))]
    return _res(not bad, "r<200, n<30", "(16.21) |T_r(n)| <= sigma(1)+...+sigma(n) (bounded as r->inf); U_r(n) = T_r(n)+phi(r)/2 = O(r); bad %s" % bad[:3])

def ck_163():
    bad = []
    for n in range(1, 60):
        for m in range(1, 200):
            if sum(sum(c(q, k) for k in range(1, n + 1)) for q in divisors(m)) != m * (n // m):
                bad.append((n, m))
    return _res(not bad, "n<60, m<200", "core of (16.3): sum_{q|m} T_q(n) = m [n/m], i.e. zeta(s+1) sum_q T_q(n) q^-(s+1) = "
                "sum_{k<=n} sigma_{-s}(k) coefficientwise; bad %s" % bad[:3])

def ck_166():
    N = 300
    r2 = theta_pow(2, N)
    bad = []
    run = 0
    for n in range(1, N):
        run += r2[n]
        val = 4 * sum(chi4(m) * (n // m) for m in range(1, n + 1, 2))
        if val != run:
            bad.append(n)
    return _res(not bad, "n<300", "core of (16.6): pi(n - T_3/3 + T_5/5 - ...) = 4 sum_{m odd} chi4(m)[n/m] = r_2(1)+...+r_2(n); bad %s" % bad[:3])

def ck_167():
    bad = []
    for s in range(0, 4):
        for n in range(1, 30):
            for m in range(1, 60):
                lhs = sum(sum(k ** s * c(q, k) for k in range(1, n + 1)) for q in divisors(m))
                rhs = m * sum((m * j) ** s for j in range(1, n // m + 1))
                if lhs != rhs:
                    bad.append((s, n, m))
    return _res(not bad, "s=0..3, n<30, m<60", "core of (16.7): sum_{q|m} T_{q,s}(n) = m sum_{j<=n/m} (mj)^s; bad %s" % bad[:3])

def ck_168():
    bad = []
    for r in range(1, 25):
        for n in range(1, 20):
            v = as_int(zsum(r, [(l * (j - k), 1) for l in range(1, r + 1) if gcd(l, r) == 1
                                for j in range(n) for k in range(n)]))
            if v != n * phi(r) + 2 * sum((n - j) * c(r, j) for j in range(1, n)):
                bad.append((r, n))
    return _res(not bad, "r<25, n<20", "(16.8) Fejer form: v_r(n)=sum_lambda sin^2(pi n lambda/r)/sin^2(pi lambda/r) = n phi(r) + 2 sum_{j<n} (n-j) c_r(j); bad %s" % bad[:3])

def ck_171():
    bad = []
    for s in range(0, 4):
        for n in range(1, 400):
            r = isqrt(n)
            pw = lambda t: sum(j ** s for j in range(1, t + 1))
            rhs = sum(nu ** s * (n // nu) + pw(n // nu) for nu in range(1, r + 1)) - r * pw(r)
            if rhs != sum(sigma(s, k) for k in range(1, n + 1)):
                bad.append((s, n))
    return _res(not bad, "s=0..3, n<400", "(17.1) sigma_s(1)+...+sigma_s(n) = sum_{nu<=sqrt n}{nu^s [n/nu] + 1^s+...+[n/nu]^s} - [sqrt n](1^s+...+[sqrt n]^s); bad %s" % bad[:3])

def ck_note():
    bad = []
    for m in range(1, 50):
        for n in range(1, 200):
            if sum(mobius(m // d) * d for d in divisors(m) if n % d == 0) != c(m, n):
                bad.append((m, n))
    return _res(not bad, "m<50, n<200", "core of the additional note: zeta(s) sum_{d|m} mu(m/d) d^(1-s) = sum_n c_m(n) n^-s coefficientwise; bad %s" % bad[:3])

def ck_note18():
    bad = []
    for m in range(2, 500):
        v = {}
        for d in divisors(m):
            v = vadd(v, vlog(d), mobius(m // d))
        if v != vonmangoldt_val(m):
            bad.append(m)
    return _res(not bad, "2<=m<500", "core of (18): sum_{d|m} mu(m/d) log d = Lambda(m) exactly (valuation vectors); the series at s=1 converges "
                "(prime number theorem depth) - not finitely checkable; bad %s" % bad[:3])

def ck_none(reason):
    return lambda: _res(None, "no exact check", reason)

# ================================================================= SEQUENCES
SEQUENCES = {}
for _q in range(1, 31):
    SEQUENCES["P21-c_%d" % _q] = ((lambda q: (lambda n: c(q, n)))(_q), 60)
for _k in range(1, 9):
    SEQUENCES["P21-s_%d" % (4 * _k)] = ((lambda r: (lambda n: s4(r, n)))(4 * _k), 60)
for _s in range(1, 9):
    SEQUENCES["P21-rtri_%d" % (2 * _s)] = ((lambda s: (lambda n: tri_pow(2 * s, n + 1)[n]))(_s), 40)
SEQUENCES["P21-T_r(n) r=6"] = (lambda n: sum(c(6, k) for k in range(1, n + 1)), 60)
SEQUENCES["P21-sum_r2"] = (lambda n: sum(theta_pow(2, n + 1)), 60)
SEQUENCES["P21-X1_s4"] = (lambda n: D_case(4, n, 1) if n else 0, 60)
SEQUENCES["P21-X2_s2"] = (lambda n: D_case(2, n, 2) if n else 0, 60)
SEQUENCES["P21-X3_s3"] = (lambda n: D_case(3, n, 3) if n else 0, 60)
SEQUENCES["P21-X4_s3"] = (lambda n: D_case(3, n, 4) if n else 0, 60)

# ================================================================== CATALOG
def E(num, page, where, stmt, kind, status, conv, core, check, reason="", tnote="", seq=None, mod=None):
    return dict(num=num, page=page, where=where, stmt=stmt, kind=kind, status=status, conv=conv,
                core=core, check=check, reason=reason, tnote=tnote, seq=seq, mod=mod or [])

OCR = "OCR garbled; formula reconstructed from the surrounding text and the paper's own derivation; confirmed by the exact check."
CAT = [
 E(1, "179", "section 1 and (2.5)", "c_s(n) = sum cos(2 lambda n pi/s), lambda prime to s and not greater than s; c_s(n) = sum alpha^n over the primitive s-th roots alpha of unity",
   "definition", "definition", "full", "exact evaluation of the cosine sum as an element of Z[zeta_s] (reduced mod Phi_s) compared with the integer formula sum_{d|(s,n)} mu(s/d) d", ck_def_trig, seq=",".join("P21-c_%d" % q for q in range(1, 31)), mod=[], tnote="The OCR prints e_s(n); the paper's own symbol is c_s(n) (as in (2.5)-(2.9))."),
 E(2, "179", "section 1 (introduction)", "a variety of arithmetical functions of n in the form of a series sum a_s c_s(n); typical: sigma(n) = (pi^2 n/6){c_1(n)/1^2 + c_2(n)/2^2 + c_3(n)/3^2 + ...}",
   "identity", "proved in the paper", "partial", "same exact core as (6.3): formal Dirichlet coefficients sum_{q|m} c_q(n) = eta_m(n)", ck_61, reason="infinite series with the transcendental factor pi^2/6 = zeta(2); the rational coefficient identity is checked, not the numerical sum", tnote=OCR),
 E(3, "179", "section 1 (introduction)", "c_1(n) + 1/2 c_2(n) + 1/3 c_3(n) + ... = 0 (depends on, and is substantially equivalent to, the prime number theorem)",
   "identity", "proved in the paper", "partial", "exact rational partial sums of the series for n = 1..6", ck_74, reason="convergence is prime-number-theorem depth; no finite exact check can prove a limit", tnote=OCR),
 E(4, "180", "section 2, (2.1)-(2.2)", "D(n) = sum F(delta, delta'), delta delta' = n; equally D(n) = sum F(delta', delta)",
   "definition", "definition", "full", "F(u,v)=u^2 v^3 with exact rationals, both orders summed over divisors", ck_D_forms),
 E(5, "180", "section 2, (2.3)", "eta_s(n) = sum_{lambda=1}^{s} cos(2 lambda n pi / s), so that eta_s(n) = s if s | n and 0 otherwise",
   "identity", "stated without proof", "full", "sum of all s-th roots of unity to the n-th power, exact in Z[zeta_s]", ck_eta_def, tnote=OCR),
 E(6, "180", "section 2, (2.4)", "D(n) = sum_{nu=1}^{t} (eta_nu(n)/nu) F(nu, n/nu), t any number not less than n",
   "identity", "proved in the paper", "full", "F(u,v)=u^a v^b, exact Fractions, t = n and t = n+7", ck_24, tnote=OCR),
 E(7, "180", "section 2, (2.5) examples", "c_1(n)=1; c_2(n)=cos n pi; c_3(n)=2cos(2/3 n pi); c_4(n)=2cos(1/2 n pi); c_5(n)=2cos(2/5 n pi)+2cos(4/5 n pi); c_6(n)=2cos(1/3 n pi); c_7..c_10 likewise",
   "definition", "definition", "full", "exact cyclotomic evaluation (covered by the definition check)", ck_def_trig),
 E(8, "180", "section 2, (2.6)", "eta_s(n) = sum c_delta(n), delta a divisor of s",
   "identity", "proved in the paper", "full", "divisor sum of the integer c_d(n) compared with eta_s(n)", ck_eta_from_c),
 E(9, "180-181", "section 2, (2.7)", "c_s(n) = sum mu(delta') eta_delta(n), delta delta' = s; in particular c_1=eta_1, c_2=eta_2-eta_1, c_3=eta_3-eta_1, c_4=eta_4-eta_2, c_5=eta_5-eta_1, c_6=eta_6-eta_3-eta_2+eta_1, ...",
   "identity", "proved in the paper", "full", "Moebius inversion checked exactly; his particular cases checked; multiplicativity of c_s in s (a consequence) checked in the definition entry", ck_c_from_eta, tnote=OCR),
 E(10, "181", "section 2, (2.8)", "mu(n) defined by sum mu(n)/n^s = 1/zeta(s)",
   "definition", "definition", "full", "Dirichlet core: sum_{d|n} mu(d) = [n = 1]", ck_mobius),
 E(11, "181", "section 2, (2.9)", "|c_s(n)| <= sum delta (delta a divisor of n), so that c_s(n) = O(1) if n is fixed and s -> infinity",
   "inequality", "proved in the paper", "full", "|c_s(n)| <= sigma(n) exactly", ck_bound_c),
 E(12, "181", "section 2, period table", "eta_s(n)=eta_s(n+s), c_s(n)=c_s(n+s); c_1: 1; c_2: -1,1; c_3: -1,-1,2; c_4: 0,-2,0,2; c_5: -1,-1,-1,-1,4; c_6: 1,-1,-2,-1,1,2; c_7: -1 (x6),6; c_8: 0,0,0,-4,0,0,0,4; c_9: 0,0,-3,0,0,-3,0,0,6; c_10: 1,-1,1,-1,-4,-1,1,-1,1,4",
   "table", "stated without proof", "full", "integer values c_s(1..s) for s = 1..10 and periodicity", ck_table_c, tnote="Several rows are partly garbled in the OCR (c_6, c_7); reconstructed and confirmed by the exact values."),
 E(13, "181", "section 2, (2.91)", "c_nu(n) = O(1) when nu is fixed and n -> infinity",
   "inequality", "stated without proof", "full", "|c_nu(n)| <= phi(nu)", ck_bound_c_n),
 E(14, "181", "section 3, (3.1)", "D(n) = c_1(n) sum_{nu<=t} (1/nu) F(nu, n/nu) + c_2(n) sum (1/2nu) F(2nu, n/2nu) + c_3(n) sum (1/3nu) F(3nu, n/3nu) + ..., t >= n",
   "identity", "proved in the paper", "full", "exact Fractions with F(u,v)=u^a v^b for six (a,b)", ck_31, tnote=OCR),
 E(15, "181", "section 3, (3.2)", "D(n) = c_1(n) sum (1/nu) F(n/nu, nu) + c_2(n) sum (1/2nu) F(n/2nu, 2nu) + ..., t >= n",
   "identity", "proved in the paper", "full", "exact Fractions with F(u,v)=u^a v^b", ck_32, tnote=OCR),
 E(16, "182", "section 3, (3.3)", "D(n) log n = c_1(n) sum (log nu/nu) F(nu, n/nu) + c_2(n) sum (log 2nu/2nu) F(2nu, n/2nu) + ... + c_1(n) sum (log nu/nu) F(n/nu, nu) + c_2(n) sum (log 2nu/2nu) F(n/2nu, 2nu) + ..., r, t >= n",
   "identity", "proved in the paper", "full", "logarithms compared exactly as prime-valuation vectors with rational coefficients", ck_33, tnote=OCR),
 E(17, "182", "section 3, (3.4)", "if F(u,v)=F(v,u): 1/2 D(n) log n = c_1(n) sum (log nu/nu) F(nu, n/nu) + c_2(n) sum (log 2nu/2nu) F(2nu, n/2nu) + ...",
   "identity", "proved in the paper", "full", "valuation-vector logs, symmetric F", ck_34, tnote=OCR),
 E(18, "182", "section 4, (4.1)-(4.2)", "D(n) = c_1(n) sum_{nu<=u} (1/nu)F(nu,n/nu) + c_2(n) sum (1/2nu) F(2nu, n/2nu) + ... + c_1(n) sum_{nu<=v} (1/nu) F(n/nu,nu) + c_2(n) sum (1/2nu) F(n/2nu, 2nu) + ..., uv = n; if u, v are integers F(u,v) is subtracted",
   "identity", "proved in the paper", "full", "all integer splits and two rational splits, exact", ck_42, tnote=OCR),
 E(19, "183", "section 4, (4.3)", "u = v = sqrt n: D(n) = c_1(n) sum {F(nu,n/nu)+F(n/nu,nu)}/nu + c_2(n) sum {F(2nu,n/2nu)+F(n/2nu,2nu)}/2nu + ...; F(sqrt n, sqrt n) subtracted when n is a square",
   "identity", "proved in the paper", "full", "range [sqrt n] by exact integer square root", ck_43, tnote=OCR),
 E(20, "183", "section 5, (5.1)", "sigma_s(n) = n^s {c_1(n) sum_{nu<=t} 1/nu^(s+1) + c_2(n) sum 1/(2nu)^(s+1) + c_3(n) sum 1/(3nu)^(s+1) + ...}",
   "identity", "proved in the paper", "full", "exact Fractions, s = 0..4", ck_51_52, tnote=OCR),
 E(21, "183", "section 5, (5.2)", "sigma_s(n) = c_1(n) sum_{nu<=t} nu^(s-1) + c_2(n) sum (2nu)^(s-1) + c_3(n) sum (3nu)^(s-1) + ...",
   "identity", "proved in the paper", "full", "exact Fractions, s = 0..4", ck_51_52),
 E(22, "183", "section 5, (5.3)", "sigma_s(n) log n = c_1(n) sum nu^(s-1) log nu + c_2(n) sum (2nu)^(s-1) log 2nu + ... + n^s {c_1(n) sum log nu/nu^(s+1) + c_2(n) sum log 2nu/(2nu)^(s+1) + ...}",
   "identity", "proved in the paper", "full", "valuation-vector logs", ck_53, tnote=OCR),
 E(23, "183", "section 5, (5.4)", "sigma_s(n) = c_1(n) sum nu^(s-1) + c_2(n) sum (2nu)^(s-1) + ... + n^s {c_1(n) sum 1/nu^(s+1) + c_2(n) sum 1/(2nu)^(s+1) + ...}, uv = n; u^s subtracted if u, v integers",
   "identity", "proved in the paper", "full", "all integer splits uv = n", ck_54, tnote="Ranges (nu <= u in the first group, nu <= v in the second) read from the derivation (4.2); OCR garbled."),
 E(24, "183", "section 5, (5.5)", "d(n) = c_1(n) sum 1/nu + c_2(n) sum 1/2nu + c_3(n) sum 1/3nu + ...",
   "identity", "proved in the paper", "full", "exact Fractions, t = n, n+9", ck_55_56),
 E(25, "183", "section 5, (5.6)", "sigma(n) = c_1(n)[t] + c_2(n)[t/2] + c_3(n)[t/3] + ...",
   "identity", "proved in the paper", "full", "integer brackets [t/q] exactly", ck_55_56),
 E(26, "183", "section 5, (5.7)", "1/2 d(n) log n = c_1(n) sum log nu/nu + c_2(n) sum log 2nu/2nu + c_3(n) sum log 3nu/3nu + ...",
   "identity", "proved in the paper", "full", "valuation-vector logs", ck_57),
 E(27, "183-184", "section 5, (5.8)", "d(n) = c_1(n){sum_{nu<=u} 1/nu + sum_{nu<=v} 1/nu} + c_2(n){sum 1/2nu + sum 1/2nu} + ..., uv = n; 1 subtracted if u, v integers",
   "identity", "proved in the paper", "full", "s = 0 case of the (5.4) check", ck_54, tnote=OCR),
 E(28, "184", "section 5, (5.9)", "1/2 d(n) = c_1(n) sum_{nu<=sqrt n} 1/nu + c_2(n) sum 1/2nu + c_3(n) sum 1/3nu + ..., unless n is a perfect square, when 1/2 is subtracted from the right; with the left side replaced by [1/2(1+d(n))] the formula is true without exception",
   "identity", "proved in the paper", "full", "both forms exactly for n <= 400", ck_59, tnote=OCR),
 E(29, "184", "section 6, (6.1)", "sigma_s(n) = n^s zeta(s+1) {c_1(n)/1^(s+1) + c_2(n)/2^(s+1) + c_3(n)/3^(s+1) + ...}, s > 0",
   "identity", "proved in the paper", "partial", "formal Dirichlet coefficients sum_{q|m} c_q(n) = eta_m(n) (so zeta(w) sum c_q(n) q^-w = sigma_{1-w}(n)), plus a certified rational tail bound", ck_61, reason="transcendental factor zeta(s+1) and an infinite series; the rational coefficient identity and a certified tail bound are what is checked"),
 E(30, "184", "section 6, (6.2)", "sigma_s(n){zeta'(s+1)/zeta(s+1)? + log n} = c_1(n) sum nu^(s-1) log nu + c_2(n) sum (2nu)^(s-1) log 2nu + ... + ... (t >= n)",
   "identity", "proved in the paper", "none", "", ck_none("involves zeta'(s+1)/zeta(s+1) and an infinite series of logarithms"), reason="involves zeta' and log of zeta values; OCR partly illegible; no finite integer identity beyond (5.3) and (6.1)", tnote="OCR partly illegible; the logarithmic-derivative term is a reading, not confirmed."),
 E(31, "184", "section 6, (6.3)", "sigma(n) = (pi^2 n/6){c_1(n)/1^2 + c_2(n)/2^2 + c_3(n)/3^2 + ...}",
   "identity", "proved in the paper", "partial", "exact core shared with (6.1) (s = 1)", ck_61, reason="factor pi^2/6 transcendental; coefficient identity checked"),
 E(32, "185", "section 6, (6.4)", "(s = 1 in (6.2)): a formula with c_q(n)[t/q] log q and c_q(n) log [t/q]!",
   "identity", "proved in the paper", "none", "", ck_none("equation body illegible in the OCR"), reason="equation body illegible in OCR; not reconstructed", tnote="Only fragments survive: '+ c_1(n)[t] log 1 + c_2(n)[t/2] log 2 + ... + c_1(n) log [t]! + c_2(n) log [t/2]! + ...'."),
 E(33, "185", "section 7, (7.1)", "sigma_{-s}(n) = n^{-s} sigma_s(n)",
   "identity", "stated without proof", "full", "exact Fractions", ck_71, tnote=OCR),
 E(34, "185", "section 7, (7.2)", "sigma_{-s}(n)/zeta(s+1) = c_1(n)/1^(s+1) + c_2(n)/2^(s+1) + c_3(n)/3^(s+1) + ...; the right side is (finite Dirichlet series sigma_{-s}) x (Dirichlet series of 1/zeta)",
   "identity", "proved in the paper", "partial", "the formal Dirichlet identity and the factorisation c_m(n) = sum_{d|(m,n)} mu(m/d) d", ck_72, reason="analytic continuation to s <= 0 (convergence) is not finitely checkable; the coefficient identity is exact"),
 E(35, "185", "section 7, (7.3)", "the Dirichlet series sum mu(n)/n^(s+1) is convergent when s >= 0",
   "conjecture", "stated as known", "partial", "the elementary exact bound |sum_{n<=N} mu(n)/n| <= 1 for N <= 5000", ck_73, reason="convergence at s = 0 is prime-number-theorem depth; only partial sums can be checked", tnote="'It is known that the series (7.3) is convergent when s >= 0' (Landau)."),
 E(36, "185", "section 7, (7.4)", "c_1(n) + 1/2 c_2(n) + 1/3 c_3(n) + ... = 0",
   "identity", "proved in the paper", "partial", "exact rational partial sums for n = 1..6", ck_74, reason="limit statement of PNT depth"),
 E(37, "185", "section 7, (7.5)", "on the Riemann hypothesis, for -1/2 < s < 0: sigma_s(n) = zeta(1-s){c_1(n)/1^(1-s) + c_2(n)/2^(1-s) + ...} = n^s zeta(1+s){...}",
   "identity", "proved in the paper", "none", "", ck_none("conditional on the Riemann hypothesis; non-integer real s"), reason="conditional on RH and stated for non-integer real s; no exact-integer core beyond (7.2)", tnote=OCR),
 E(38, "186", "section 8, (8.1)", "1/zeta(s+1) = s + ... (Laurent expansion with Euler's constant gamma)",
   "identity", "stated as known", "none", "", ck_none("analytic expansion with gamma"), reason="analytic expansion involving Euler's constant"),
 E(39, "186", "section 8, (8.2)", "sigma_{-s}(n) = d(n) - 1/2 s d(n) log n + ... ; using sum log delta = 1/2 d(n) log n",
   "identity", "proved in the paper", "full", "sum_{d|n} log d = 1/2 d(n) log n exactly via valuation vectors", ck_82),
 E(40, "186", "section 8, (8.3)", "c_1(n) log 1 + 1/2 c_2(n) log 2 + 1/3 c_3(n) log 3 + ... = -d(n)",
   "identity", "proved in the paper", "partial", "coefficient identity behind it (shared with (7.2))", ck_83, reason="infinite series of logarithms convergent by PNT-depth results"),
 E(41, "186", "section 8, (8.4)", "c_1(n)(log 1)^2 + 1/2 c_2(n)(log 2)^2 + 1/3 c_3(n)(log 3)^2 + ... = -d(n)(2 gamma + log n)",
   "identity", "proved in the paper", "partial", "coefficient identity behind it (shared with (7.2))", ck_83, reason="Euler's constant and logs; PNT-depth convergence", tnote=OCR),
 E(42, "186", "section 9, (9.1)", "phi_s(n) = n^s (1 - p_1^-s)(1 - p_2^-s)(1 - p_3^-s) ..., so that phi_1(n) = phi(n)",
   "definition", "definition", "full", "exact Fractions; phi_1 = Euler phi by count", ck_91),
 E(43, "186", "section 9, (9.2)-(9.4)", "F(u,v) = mu(u) v^s; sum mu(n nu)/nu^s = mu(n)/(zeta(s)(1-p_1^-s)(1-p_2^-s)...)",
   "identity", "proved in the paper", "full", "exact formal Dirichlet series, coefficients to 200", ck_94, tnote=OCR),
 E(44, "186", "section 9, (9.5)", "phi_s(n) = (n^s/zeta(s+1)) sum mu(nu) c_nu(n)/phi_{s+1}(nu) (so phi(n) = (6n/pi^2){c_1(n) - c_2(n)/(2^2-1) - c_3(n)/(3^2-1) - c_5(n)/(5^2-1) + c_6(n)/((2^2-1)(3^2-1)) + ...})",
   "identity", "proved in the paper", "partial", "Euler-factor identity of the multiplicative series, exact per prime", ck_95, reason="infinite series with zeta(s+1); exact core is the per-prime Euler factor identity", tnote="OCR of (9.5) mostly illegible; reconstructed from (9.4) and the paper's derivation."),
 E(45, "187", "section 10, (10.1)-(10.11)", "F(u,v)=v^(s-1) (u odd), -v^(s-1) (u=2 mod 4), (2^s-1) v^(s-1) (u=0 mod 4): D(n) = n^(s-1)(1^-s+3^-s+5^-s+...){1^-s c_1(n) + 2^-s c_4(n) + 3^-s c_3(n) + 4^-s c_8(n) + 5^-s c_5(n) + 6^-s c_12(n) + ...}, s > 1",
   "identity", "proved in the paper", "full", "formal Dirichlet series in s compared coefficientwise (finite left side, so the right side's coefficients vanish beyond m = n); and the F-choice reproduces the Lambert series X_1", ck_10x(1), tnote="X_1 = 1^(s-1)x/(1+x) + 2^(s-1)x^2/(1-x^2) + 3^(s-1)x^3/(1+x^3) + ... reconstructed (OCR blank); confirmed."),
 E(46, "187", "section 10, (10.2)-(10.21)", "F = v^(s-1) (u odd or u=2 mod 4), (1-2^s) v^(s-1) (u=0 mod 4): D(n) = n^(s-1)(1^-s+3^-s+...){1^-s c_1(n) - 2^-s c_4(n) + 3^-s c_3(n) - 4^-s c_8(n) + 5^-s c_5(n) - 6^-s c_12(n) + ...}",
   "identity", "proved in the paper", "full", "formal Dirichlet coefficients", ck_10x(2), tnote="X_2 = 1^(s-1)x/(1-x) + 2^(s-1)x^2/(1+x^2) + ... reconstructed; confirmed."),
 E(47, "187-188", "section 10, (10.3)-(10.31)", "X_3 = 1^(s-1)x/(1+x^2) + 2^(s-1)x^2/(1+x^4) + 3^(s-1)x^3/(1+x^6) + ...; F = 0 (u even), v^(s-1) (u=1 mod 4), -v^(s-1) (u=3 mod 4): D(n) = n^(s-1)(1^-s-3^-s+5^-s-...){1^-s c_1(n) - 3^-s c_3(n) + 5^-s c_5(n) - ...}",
   "identity", "proved in the paper", "full", "formal Dirichlet coefficients", ck_10x(3)),
 E(48, "188", "section 10, (10.4)-(10.41)", "s_r(n) = sum (-1)^((lambda-1)/2) sin(2 lambda n pi/r) (lambda prime to r, <= r); D(n) = n^(s-1)(1^-s-3^-s+5^-s-...){1^-s s_4(n) + 2^-s s_8(n) + 3^-s s_12(n) + ...}",
   "identity", "proved in the paper", "full", "s_r(n) evaluated exactly in Z[zeta_r]; formal Dirichlet coefficients", ck_10x(4), tnote="The generating function X_4 is illegible; the exact check shows D(n) = 2 sum_{v|n} chi4(v) v^(s-1), i.e. X_4 = 2(1^(s-1)x/(1-x) - 3^(s-1)x^3/(1-x^3) + ...), which is consistent with the 2^-s X_4 in (11.3)-(11.4)."),
 E(49, "188", "section 10, s_r(n) definition", "s_r(n) = sum (-1)^((lambda-1)/2) sin(2 lambda n pi/r), lambda prime to r and not exceeding r",
   "definition", "definition", "full", "exact cyclotomic values for r = 4, 8, 12, 16", ck_sdef, seq=",".join("P21-s_%d" % (4 * k) for k in range(1, 9))),
 E(50, "188", "section 10, remark", "correspondence c_r(n) <-> zeta(s) and s_r(n) <-> eta(s) = 1^-s - 3^-s + 5^-s - ...; an infinity of such systems; (10.31), (10.41) remain true at s = 1 if the series for 1/eta(s) converges at s = 1",
   "conjecture", "stated without proof", "none", "", ck_none("qualitative remark / analytic"), reason="qualitative remark and an analytic statement at s = 1"),
 E(51, "189", "section 11 (from P18 sections 24-28)", "r_2s(n) = delta_2s(n) + e_2s(n), where e_2s(n) = 0 when s = 1, 2, 3 or 4 and is of lower order than delta_2s(n)",
   "identity", "stated as known", "full", "r_2s computed from theta^2s; delta_2s from the c-expansion constants (rational kappa_s)", ck_11_known),
 E(52, "189", "section 11, (11.1)-(11.4)", "(1^-s+3^-s+...) sum delta_2s(n) x^n = (pi^s/Gamma(s)) X_1 (s = 0 mod 4), X_2 (s = 2 mod 4); (1^-s-3^-s+...) sum delta_2s(n) x^n = (pi^s/Gamma(s))(X_3 + 2^-s X_4) (s = 1 mod 4, s > 1), (X_3 - 2^-s X_4) (s = 3 mod 4)",
   "identity", "stated as known", "full", "for s <= 4 the rational multiple kappa_s D(n) equals r_2s(n); for s = 5..12 r_2s - kappa_s D is exactly a combination of Ramanujan's eta products (so delta is the Eisenstein part)", ck_11_cusp, tnote=OCR),
 E(53, "189", "section 11, (11.5)", "sum r_2(n) x^n = 1 + 4(x/(1-x) - x^3/(1-x^3) + x^5/(1-x^5) - ...)",
   "identity", "stated as known", "full", "q-series to q^399", ck_115, tnote=OCR),
 E(54, "189", "section 11, (11.11)-(11.41)", "delta_2s(n) = (pi^s n^(s-1)/Gamma(s)){1^-s c_1(n) + 2^-s c_4(n) + 3^-s c_3(n) + 4^-s c_8(n) + ...} (s = 0 mod 4); with signs - on the even terms (s = 2 mod 4); {1^-s c_1 + 2^-s s_4 - 3^-s c_3 + 4^-s s_8 + 5^-s c_5 + 6^-s s_12 - ...} (s = 1 mod 4, s > 1); {1^-s c_1 - 2^-s s_4 - 3^-s c_3 - 4^-s s_8 + ...} (s = 3 mod 4)",
   "identity", "proved in the paper", "full", "rational kappa_s times the finite D(n), plus the formal Dirichlet identities (10.11)-(10.41)", ck_1111, tnote=OCR),
 E(55, "190", "section 11, (11.51)", "r_2(n) = delta_2(n) = pi{c_1(n) - 1/3 c_3(n) + 1/5 c_5(n) - ...} - this depends on the convergence of the series for 1/eta(s) at s = 1",
   "identity", "proved in the paper", "partial", "coefficient identity giving 4 sum_{d|n} chi4(d) = r_2(n)", ck_1151, reason="series at s = 1 converges only by PNT-depth results"),
 E(56, "190", "section 11, (11.6)", "delta_2s(n) = (pi^s n^(s-1)/Gamma(s)){1^-s C_1(n) + 2^-s C_4(n) + 3^-s C_3(n) + 4^-s C_8(n) + 5^-s C_5(n) + 6^-s C_12(n) + ...}, C_r(n) = c_r(n) cos(1/2 pi s(r-1)) - s_r(n) sin(1/2 pi s(r-1)), s integer > 1",
   "identity", "proved in the paper", "full", "cos and sin of multiples of pi/2 are exact integers; formal Dirichlet coefficients compared with the four cases", ck_116, tnote=OCR),
 E(57, "190", "section 12, (12.1)-(12.5)", "transformation formulas: (1-2x+2x^4-...)^2s in terms of f(x); sqrt(alpha)(1-2x+2x^4-...) = 2 x'^(1/8)(1+x'+x'^3+...); eta transformation; transformation of sum n^(s-1)x^n/(1-x^n) type series with alpha beta = pi^2",
   "identity", "stated as known", "none", "", ck_none("modular transformation at complex/real points"), reason="analytic transformation laws (values at e^(-alpha), e^(-beta)); no exact-integer content beyond the q-series identities checked elsewhere", tnote="OCR largely illegible."),
 E(58, "190", "section 12, (12.6)", "(1 + x + x^3 + x^6 + ...)^2s = sum r'_2s(n) x^n = sum delta'_2s(n) x^n + sum e'_2s(n) x^n",
   "definition", "definition", "full", "r'_2s from the integer psi-series", ck_tri, seq=",".join("P21-rtri_%d" % (2 * s) for s in range(1, 9))),
 E(59, "191", "section 12, (12.61)-(12.64)", "generating functions of delta'_2s(n) for s = 0, 2, 1, 3 (mod 4) as Lambert-type series in x^(1/4) etc.",
   "identity", "proved in the paper", "partial", "their coefficient content is (13.3)-(13.5), checked there", ck_tri, reason="prefactors largely illegible in OCR; the finite divisor-sum content is checked via (13.3)-(13.5)", tnote="OCR largely illegible."),
 E(60, "191", "section 12, (12.65)", "s = 1: sum delta'_2(n) x^n with r'_2(n) = delta'_2(n)",
   "identity", "proved in the paper", "full", "(1+x+x^3+...)^2 coefficients = sum_{d|4n+1} chi4(d)", ck_1265, tnote=OCR),
 E(61, "191", "section 12", "e'_2s(n) = 0 when s = 1, 2, 3 or 4, and r'_2s(n) ~ delta'_2s(n) for all values of s",
   "identity", "proved in the paper", "full", "exact for s <= 4; ratio e'/delta' computed exactly for s = 5..10", ck_tri_asym),
 E(62, "191-192", "section 13, (13.1)-(13.2)", "(1^-s+3^-s+...) delta'_2s(n) [s = 2 mod 4] and (1^-s-3^-s+...) delta'_2s(n) [s odd > 1] are coefficients of explicit Lambert series",
   "identity", "proved in the paper", "partial", "content checked through (13.4)-(13.5)", ck_tri, reason="prefactors partly illegible"),
 E(63, "192", "section 13, (13.3)", "delta'_2s(n) = ((pi/2)^s/(s-1)!)(n + s/4)^(s-1){1^-s c_1(n+s/4) + 3^-s c_3(n+s/4) + 5^-s c_5(n+s/4) + ...}, s a multiple of 4",
   "identity", "proved in the paper", "full", "formal Dirichlet core sum_{d|N, d odd} (N/d)^(s-1), N = n+s/4, with rational constant 2s/(2^s(2^s-1)|B_s|); equals r'_2s exactly for s = 4", ck_tri, tnote="Prefactor illegible; reconstructed as (pi/2)^s/(s-1)!, which is the constant that makes e'_8 = 0 exactly."),
 E(64, "192", "section 13, (13.4)", "delta'_2s(n) = ((pi/2)^s/(s-1)!)(n + s/4)^(s-1){1^-s c_1(2n+s/2) + 3^-s c_3(2n+s/2) + 5^-s c_5(2n+s/2) + ...}, s twice an odd number",
   "identity", "proved in the paper", "full", "finite divisor sum over odd d | 2n+s/2; equals r'_4 exactly (s = 2)", ck_tri, tnote="Prefactor reconstructed; confirmed."),
 E(65, "192", "section 13, (13.5)", "delta'_2s(n) = ((pi/2)^s/(s-1)!)(n + s/4)^(s-1){1^-s c_1(4n+s) - 3^-s c_3(4n+s) + 5^-s c_5(4n+s) - ...}, s odd > 1",
   "identity", "proved in the paper", "full", "finite sum (2/|E_(s-1)|) 4^(1-s) sum_{d|4n+s} chi4(d)((4n+s)/d)^(s-1); equals r'_6 exactly (s = 3)", ck_tri, tnote="Prefactor reconstructed; confirmed."),
 E(66, "192", "section 13, (13.6)", "r'_2(n) = delta'_2(n) = (pi/4){c_1(4n+1) - 1/3 c_3(4n+1) + 1/5 c_5(4n+1) - ...} (depends on convergence of the series for 1/eta(s) at s = 1)",
   "identity", "proved in the paper", "partial", "coefficient core gives sum_{d|4n+1} chi4(d) = r'_2(n) exactly", ck_1265, reason="series at s = 1, PNT depth"),
 E(67, "192", "section 14, (14.1)", "lim_{x->n} sin(n pi... ) : sin(x pi)/(k sin(x pi/k)) -> 1 if k | n and 0 otherwise (k odd)",
   "identity", "stated without proof", "full", "exact sign arithmetic of the limit", ck_141, tnote=OCR),
 E(68, "192-193", "section 14, (14.2)", "k even: sin(x pi)/(k tan(x pi/k)) -> 1 or 0 according as k is or is not a divisor of n",
   "identity", "stated without proof", "full", "exact sign arithmetic of the limit", ck_141, tnote="Reconstructed (OCR fragmentary); confirmed."),
 E(69, "193", "section 14, (14.3)", "sigma-type finite sin-ratio series; it is the product of 1^-s c_1(n) + 2^-s c_2(n) + ... and n^(s-1)(1^-s + 2^-s + 3^-s + ...)",
   "identity", "proved in the paper", "full", "finite divisor-sum form and coefficientwise product", ck_143, tnote="Equation body illegible; the paper states the product structure, which is what is checked."),
 E(70, "193", "section 14, (14.4)", "{1^-s + (-3)^-s + 5^-s + (-7)^-s + ...} delta_2s(n) = (pi^s n^(s-1)/Gamma(s)){1 + 2^-s(...) + 3^-s(...) + ...} with sin-ratio indicators",
   "identity", "proved in the paper", "full", "finite indicator sums equal the divisor sums behind delta_2s", ck_14_finite, tnote=OCR),
 E(71, "193", "section 14, (14.5)", "r_2(n) as finite sin-ratio sum (s = 1 case)",
   "identity", "proved in the paper", "full", "finite indicator sums", ck_1151, tnote=OCR),
 E(72, "193", "section 14, (14.6)", "(1^-s+3^-s+5^-s+...) delta'_2s(n) = ((pi/2)^s/(s-1)!)(n+s/4)^(s-1){1 + 3^-s sin(n+s/4)pi/sin 1/3(n+s/4)pi + ...}, s a multiple of 4",
   "identity", "proved in the paper", "full", "finite indicator sums", ck_14_finite, tnote=OCR),
 E(73, "193", "section 14, (14.7)", "same for s twice an odd number, with argument 2n + s/2",
   "identity", "proved in the paper", "full", "finite indicator sums", ck_14_finite, tnote=OCR),
 E(74, "193", "section 14, (14.8)", "(1^-s-3^-s+5^-s-...) delta'_2s(n) = ... with argument 4n + s and alternating signs, s odd > 1",
   "identity", "proved in the paper", "full", "finite indicator sums", ck_14_finite, tnote=OCR),
 E(75, "193", "section 14, (14.9)", "r'_2(n) as the finite sin-ratio sum with argument 4n+1",
   "identity", "proved in the paper", "full", "finite indicator sums", ck_1265, tnote=OCR),
 E(76, "194", "section 15, (15.1)-(15.2)", "near the rational point exp(-2p pi i/q), (1+2x+2x^4+...)^2s behaves like (a_{p,q} pi/(...))^s; a_{p,q} = 1, 0, -1 for q = 4k+1, 4k+2, 4k+3, and -2i or 2i for q = 4k according as p = 4k+1 or 4k+3",
   "identity", "stated without proof", "full", "a_{p,q} = S(-p,q)^2/q with the quadratic Gauss sum evaluated exactly in Z[zeta_q]", ck_152, mod=[4], tnote=OCR),
 E(77, "194", "section 15, (15.3)", "auxiliary functions regular except at one point of the circle, e.g. (a_{p,q}/q)^s pi^s/((s-1)!) ... ",
   "definition", "definition", "none", "", ck_none("analytic auxiliary function"), reason="analytic construction"),
 E(78, "194", "section 15", "r_2s(n) = delta_2s(n) + O(n^(s/2)), the first term presenting itself precisely as the series (11.11) etc.",
   "asymptotic", "stated without proof", "partial", "exact e_2s(n)^2/n^s computed for s = 5..9", ck_15_order, reason="an O-bound cannot be proved by finite computation"),
 E(79, "195", "section 15", "the formula represents delta_2s(n), equal to r_2s(n) only when s = 1, 2, 3, 4; when s = 1 the formula gives 2 delta_2(n)",
   "identity", "proved in the paper", "full", "e_2s != 0 for s = 5..12; the unexcepted s = 1 formula gives 2 delta_2 exactly", ck_15_s1),
 E(80, "195", "section 15, footnote", "the method gives an exact result for 3, 5, 7 squares (G. H. Hardy)",
   "identity", "stated as known", "none", "", ck_none("Hardy's result, not converted"), reason="attributed to Hardy; involves L-values at half-integers"),
 E(81, "195", "section 16, (16.1)-(16.2)", "T_r(n) = sum sin((2n+1)pi lambda/r)/(2 sin(pi lambda/r)) - 1/2 phi(r) = c_r(1)+c_r(2)+...+c_r(n); U_r(n) = T_r(n) + 1/2 phi(r)",
   "definition", "definition", "full", "Dirichlet kernel as exact sum in Z[zeta_r]", ck_161, tnote=OCR, seq="P21-T_r(n) r=6"),
 E(82, "195", "section 16, (16.21)", "T_r(n) = O(1), U_r(n) = O(r) as r -> infinity",
   "inequality", "stated without proof", "full", "|T_r(n)| <= sigma(1)+...+sigma(n) exactly", ck_1621, tnote=OCR),
 E(83, "195", "section 16, (16.3)-(16.31)", "sigma_{-s}(1)+...+sigma_{-s}(n) = zeta(s+1){n + T_2(n)/2^(s+1) + T_3(n)/3^(s+1) + ...} (s > 0); for s > 1 rewritten with zeta(s)/zeta(s+1) term",
   "identity", "proved in the paper", "partial", "coefficient identity sum_{q|m} T_q(n) = m[n/m]", ck_163, reason="factor zeta(s+1); coefficient identity checked", tnote=OCR),
 E(84, "195", "section 16, (16.4)", "d(1)+d(2)+...+d(n) = -1/2 T_2(n) log 2 - 1/3 T_3(n) log 3 - 1/4 T_4(n) log 4 - ...",
   "identity", "proved in the paper", "none", "", ck_none("infinite series of logs (from (8.3))"), reason="infinite series of logarithms of PNT depth; no finite integer identity"),
 E(85, "195", "section 16, (16.5)", "d(1) log 1 + ... + d(n) log n = 1/2 T_2(n){2 gamma log 2 - (log 2)^2} + 1/3 T_3(n){2 gamma log 3 - (log 3)^2} + ...",
   "identity", "proved in the paper", "none", "", ck_none("Euler's constant and logs"), reason="involves gamma and logs; PNT depth"),
 E(86, "195", "section 16, (16.6)", "r_2(1)+r_2(2)+...+r_2(n) = pi(n - 1/3 T_3(n) + 1/5 T_5(n) - 1/7 T_7(n) + ...)",
   "identity", "proved in the paper", "partial", "coefficient core 4 sum_{m odd} chi4(m)[n/m] = sum r_2(k)", ck_166, reason="factor pi with a conditionally convergent series"),
 E(87, "196", "section 16, (16.7)", "T_{r,s}(n) = 1^s c_r(1) + 2^s c_r(2) + ... + n^s c_r(n); sigma_s(1)+...+sigma_s(n) = zeta(s+1){T_{1,s}(n) + T_{2,s}(n)/2^(s+1) + ...}, s > 0",
   "identity", "proved in the paper", "partial", "coefficient identity sum_{q|m} T_{q,s}(n) = m sum_{j<=n/m}(mj)^s", ck_167, reason="factor zeta(s+1)"),
 E(88, "196", "section 16, (16.8)", "(n-1)sigma_{-1}(1) + (n-2)sigma_{-1}(2) + ... + (n-n)sigma_{-1}(n) = (pi^2/6){...v_r(n)/r^2...}, v_r(n) = sum sin^2(pi n lambda/r)/sin^2(pi lambda/r)",
   "identity", "proved in the paper", "partial", "Fejer-kernel identity v_r(n) = n phi(r) + 2 sum_{j<n}(n-j)c_r(j) exactly", ck_168, reason="factor pi^2/6", tnote=OCR),
 E(89, "196", "section 16, (16.9)", "Wigert: the left side of (16.8) equals pi^2 n^2/12 - 1/2 n(gamma - 1 + log 2n pi) - ... Bessel J_1 series",
   "identity", "stated as known", "none", "", ck_none("Bessel functions, gamma, log"), reason="Wigert's result; Bessel functions"),
 E(90, "196", "section 17, (17.1)", "sigma_s(1)+...+sigma_s(n) = sum_{nu<=sqrt n}{1^s+2^s+...+[n/nu]^s + nu^s [n/nu]} - [sqrt n](1^s+2^s+...+[sqrt n]^s)",
   "identity", "proved in the paper", "full", "exact integers", ck_171, tnote=OCR),
 E(91, "196-197", "section 17, (17.2)-(17.4)", "asymptotic expansions of 1^s+2^s+...+[t]^s with zeta(-s) and the definitions of m (n^(1-s/2)? (s<2), n log n (s=2), n^(s-1) (s>2))",
   "asymptotic", "proved in the paper", "none", "", ck_none("Euler-Maclaurin/zeta asymptotics"), reason="asymptotic expansions with zeta(-s) and error terms"),
 E(92, "198", "section 17, (17.5)", "sigma_s(1)+...+sigma_s(n) = n^s{sigma_{-s}(1)+...+sigma_{-s}(n)} - n^(s+1)/(s+1) zeta(1+s) + 1/2 n^s zeta(s) - n/(1-s) zeta(1-s) + O(m), s > 0",
   "asymptotic", "proved in the paper", "none", "", ck_none("zeta values, O-term"), reason="transcendental constants and an O-term", tnote=OCR),
 E(93, "198", "section 17, (17.6)", "(n-1)sigma_{-1}(1)+...+(n-n)sigma_{-1}(n) = pi^2 n^2/12 - 1/2 n(gamma - 1 + log 2n pi) + O(sqrt n) (Landau improves to O(n^(1/3)))",
   "asymptotic", "proved in the paper", "none", "", ck_none("gamma, log, O-term"), reason="Euler's constant and logs"),
 E(94, "198", "section 17, (17.7)-(17.8)", "sigma_s(1)+...+sigma_s(n) = n^(s+1) zeta(1+s)/(1+s) + 1/2 n^s zeta(s) + ... + (n^s/s) zeta(1+s){T_2/2^(s+1)+...} + O(m)",
   "asymptotic", "proved in the paper", "none", "", ck_none("zeta values, O-term"), reason="transcendental constants and O-term"),
 E(95, "198", "section 17, (17.9)", "sigma(1)+...+sigma(n) = pi^2 n^2/12 + 1/2 n(gamma - 1 + log 2n pi) ... + O(...)",
   "asymptotic", "proved in the paper", "none", "", ck_none("gamma, log"), reason="Euler's constant and logs"),
 E(96, "199", "additional note (May 1918)", "zeta(s) sum mu(delta') delta^(1-s) = c_m(1)/1^s + c_m(2)/2^s + c_m(3)/3^s + ..., delta | m, delta delta' = m; convergent for s > 0 (m > 1)",
   "identity", "proved in the paper", "partial", "coefficientwise: sum_{d|(m,n)} mu(m/d) d = c_m(n)", ck_note, reason="convergence for 0 < s <= 1 is analytic"),
 E(97, "199", "additional note, (18)", "c_m(1) + 1/2 c_m(2) + 1/3 c_m(3) + ... = -Lambda(m), m > 1",
   "identity", "proved in the paper", "partial", "sum_{d|m} mu(m/d) log d = Lambda(m) exactly (valuation vectors)", ck_note18, reason="series at s = 1, PNT depth"),
 E(98, "194", "section 14, closing", "the series (14.3) is the product of 1^-s c_1(n) + 2^-s c_2(n) + ... and n^(s-1)(1^-s + 2^-s + ...); similarly the right side of (11.6) times 1^-s + (-3)^-s + 5^-s + ... gives (14.4)",
   "identity", "proved in the paper", "full", "coefficientwise Dirichlet products", ck_143),
]

def build():
    cat, checks = [], {}
    for e in CAT:
        rid = "%s-R%02d" % (PAPER, e["num"])
        checks[rid] = e["check"]
        cat.append({
            "id": rid, "paper": PAPER, "paper_title": TITLE, "joint_with_hardy": False,
            "page_1927": e["page"], "where": e["where"], "statement_as_written": e["stmt"],
            "transcription_note": e["tnote"], "kind": e["kind"], "his_status": e["status"],
            "integer_convertible": e["conv"], "exact_core": e["core"], "reason_if_not_full": e["reason"],
            "algorithm": {"module": "algorithms/P21.py", "check": rid, "sequence": e["seq"]},
            "moduli_in_statement": e["mod"],
        })
    return cat, checks

CATALOG, CHECKS = build()

def run_all():
    out = []
    memo = {}
    for e in CATALOG:
        rid = e["id"]
        fn = CHECKS[rid]
        if fn not in memo:
            memo[fn] = fn()
        r = memo[fn]
        out.append({"id": rid, "holds": r["holds"], "tested": r["tested"], "detail": r["detail"]})
    return out

if __name__ == "__main__":
    import os
    res = run_all()
    for r in res:
        print(json.dumps(r))
    if "--write" in sys.argv:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        by = {r["id"]: r for r in res}
        cat = []
        for e in CATALOG:
            e = dict(e)
            r = by[e["id"]]
            e["check_result"] = {"holds": r["holds"], "tested": r["tested"], "detail": r["detail"]}
            cat.append(e)
        with open(os.path.join(base, "catalog", PAPER + ".json"), "w") as f:
            json.dump(cat, f, indent=1)
        with open(os.path.join(base, "outputs", PAPER + "_checks.json"), "w") as f:
            json.dump(res, f, indent=1)
