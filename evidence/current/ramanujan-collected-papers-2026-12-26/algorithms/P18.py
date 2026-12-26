#!/usr/bin/env python3
# P18  Ramanujan, "On certain arithmetical functions", Trans. Camb. Phil. Soc. 22
#      (1916) 159-184; 1927 Collected Papers pp. 136-162.
#
# Exact-integer algorithms only (stdlib; no floating point anywhere, no rounding, no
# truncation of values, no Garner / mixed radix / CRT reconstruction, no Fermat
# inverses).  q-series are exact coefficient lists up to a declared order; rationals
# are fractions.Fraction; inequalities with irrational sides are compared through exact
# integer powers (e.g. tau(p)^2 <= 4 p^11 instead of |tau(p)| <= 2 p^(11/2)).
import json, sys, os
from fractions import Fraction as Fr
from math import gcd, isqrt

PAPER = "P18"
TITLE = "On certain arithmetical functions"

# ================================================================ arithmetic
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

def primes_upto(N):
    s = bytearray([1]) * (N + 1)
    s[0] = s[1] = 0
    for i in range(2, isqrt(N) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(N + 1) if s[i]]

def ndiv(n):
    return len(divisors(n))

_SIG = {}
def sigma(k, n):
    """sigma_k(n) for n >= 1 (exact integer; k may be negative -> Fraction)."""
    key = (k, n)
    if key not in _SIG:
        if k >= 0:
            _SIG[key] = sum(d ** k for d in divisors(n))
        else:
            _SIG[key] = sum(Fr(1, d ** (-k)) for d in divisors(n))
    return _SIG[key]

def chi4(d):
    return 0 if d % 2 == 0 else (1 if d % 4 == 1 else -1)

def comb(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r

_B = [Fr(1)]
def bernoulli(m):
    while len(_B) <= m:
        k = len(_B)
        _B.append(-sum(comb(k + 1, j) * _B[j] for j in range(k)) / (k + 1))
    return _B[m]

def euler_num(m):
    E = [1]
    for k in range(1, m // 2 + 1):
        E.append(sum(comb(2 * k, 2 * j) * E[j] * (-1) ** (k - j + 1) for j in range(k)))
    return abs(E[m // 2])

def sig0(r):
    """sigma_r(0) = zeta(-r)/2 = -B_{r+1}/(2(r+1))  (r odd)."""
    return -bernoulli(r + 1) / (2 * (r + 1))

def zeta_one_minus(r):
    """zeta(1-r) for odd r >= 1: zeta(0) = -1/2, zeta(negative even) = 0."""
    return Fr(-1, 2) if r == 1 else -bernoulli(r) / r

def A_const(r, s):
    """Gamma(r+1)Gamma(s+1)zeta(r+1)zeta(s+1)/(Gamma(r+s+2)zeta(r+s+2)) for odd r, s (rational)."""
    return -bernoulli(r + 1) * bernoulli(s + 1) * (r + s + 2) / (2 * (r + 1) * (s + 1) * bernoulli(r + s + 2))

def B_const(r, s):
    return (zeta_one_minus(r) + zeta_one_minus(s)) / (r + s)

# ================================================================ q-series
def smul(a, b, N=None):
    if N is None:
        N = min(len(a), len(b))
    out = [0] * N
    nzb = [(j, y) for j, y in enumerate(b[:N]) if y]
    for i, x in enumerate(a[:N]):
        if x:
            for j, y in nzb:
                if i + j >= N:
                    break
                out[i + j] += x * y
    return out

def sadd(*terms):
    """sadd((c1, a1), (c2, a2), ...) = sum c_i a_i."""
    N = min(len(a) for _, a in terms)
    out = [0] * N
    for cc, a in terms:
        for i in range(N):
            out[i] += cc * a[i]
    return out

def spow(a, k, N=None):
    if N is None:
        N = len(a)
    r = [1] + [0] * (N - 1)
    b = a[:N]
    while k:
        if k & 1:
            r = smul(r, b, N)
        k >>= 1
        if k:
            b = smul(b, b, N)
    return r

def subst(a, k, N):
    out = [0] * N
    for i, x in enumerate(a):
        if i * k >= N:
            break
        out[i * k] = x
    return out

def shift(a, s, N):
    return ([0] * s + a)[:N]

def etapow(k, N, step=1):
    """prod_{n>=1}(1 - q^(step n))^k for any integer k, by the exact recurrence
    m b_m = -k sum_j sigma(j) b_{m-j} (division exact)."""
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

def phi_th(N, step=1, sign=1):
    """phi(q^step) = 1 + 2 sum q^(step n^2); sign=-1 gives phi(-q)."""
    a = [0] * N
    m = 0
    while step * m * m < N:
        a[step * m * m] += (1 if m == 0 else 2) * (sign ** m if sign == -1 else 1)
        m += 1
    return a

def psi_th(N, step=1):
    """psi(q^step) = sum_{m>=0} q^(step m(m+1)/2)."""
    a = [0] * N
    m = 0
    while step * m * (m + 1) // 2 < N:
        a[step * m * (m + 1) // 2] += 1
        m += 1
    return a

# ---------------------------------------------------------- Eisenstein P, Q, R
NQ = 150
_PHI = {}
def Phi(r, s, N=NQ):
    """Phi_{r,s}(x) = sum m^r n^s x^(mn) = sum_N N^r sigma_{s-r}(N) x^N (r <= s), symmetric."""
    if r > s:
        r, s = s, r
    key = (r, s, N)
    if key not in _PHI:
        _PHI[key] = [0] + [n ** r * sigma(s - r, n) for n in range(1, N)]
    return _PHI[key]

def lambert(r, s, N=NQ):
    """direct double sum sum_{m,n>=1, mn<N} m^r n^s x^(mn)."""
    a = [0] * N
    for m in range(1, N):
        for n in range(1, (N - 1) // m + 1):
            a[m * n] += m ** r * n ** s
    return a

_PQR = {}
def PQR(name, N=NQ):
    key = (name, N)
    if key not in _PQR:
        c = {"P": (1, -24, 1), "Q": (1, 240, 3), "R": (1, -504, 5)}[name]
        a = [c[1] * x for x in Phi(0, c[2], N)]
        a[0] = 1
        _PQR[key] = a
    return _PQR[key]

_MONO = {}
def mono(l, m, n, N=NQ):
    key = (l, m, n, N)
    if key not in _MONO:
        if (l, m, n) == (0, 0, 0):
            _MONO[key] = [1] + [0] * (N - 1)
        elif l:
            _MONO[key] = smul(mono(l - 1, m, n, N), PQR("P", N), N)
        elif m:
            _MONO[key] = smul(mono(0, m - 1, n, N), PQR("Q", N), N)
        else:
            _MONO[key] = smul(mono(0, 0, n - 1, N), PQR("R", N), N)
    return _MONO[key]

def lcm(a, b):
    return a * b // gcd(a, b)

def eval_poly(poly, N=NQ):
    """polynomial {(l,m,n): Fraction} in P,Q,R -> (integer series, common denominator L)."""
    L = 1
    for v in poly.values():
        L = lcm(L, Fr(v).denominator)
    out = [0] * N
    for (l, m, n), v in poly.items():
        cc = int(Fr(v) * L)
        mm = mono(l, m, n, N)
        for i in range(N):
            out[i] += cc * mm[i]
    return out, L

def padd(a, b, k=1):
    r = dict(a)
    for key, v in b.items():
        r[key] = r.get(key, 0) + k * v
        if r[key] == 0:
            del r[key]
    return r

def Dpoly(a):
    """x d/dx on polynomials in P,Q,R using (30): xP'=(P^2-Q)/12, xQ'=(PQ-R)/3, xR'=(PR-Q^2)/2."""
    r = {}
    for (l, m, n), v in a.items():
        if l:
            r = padd(r, {(l + 1, m, n): Fr(l, 12) * v, (l - 1, m + 1, n): -Fr(l, 12) * v})
        if m:
            r = padd(r, {(l + 1, m, n): Fr(m, 3) * v, (l, m - 1, n + 1): -Fr(m, 3) * v})
        if n:
            r = padd(r, {(l + 1, m, n): Fr(n, 2) * v, (l, m + 2, n - 1): -Fr(n, 2) * v})
    return r

def monomials(weight, maxl=0):
    """all (l,m,n) with 2l+4m+6n = weight, l <= maxl."""
    out = []
    for l in range(0, maxl + 1):
        for n in range(0, weight // 6 + 1):
            rem = weight - 2 * l - 6 * n
            if rem >= 0 and rem % 4 == 0:
                out.append((l, rem // 4, n))
    return out

def solve_exact(rows, rhs):
    """least-structure exact solve: returns solution (list of Fr) of rows x = rhs if consistent
    (rows may be overdetermined), else None.  Gaussian elimination over Q."""
    m = len(rows[0])
    A = [[Fr(x) for x in row] + [Fr(b)] for row, b in zip(rows, rhs)]
    piv = []
    r = 0
    for col in range(m):
        p = None
        for i in range(r, len(A)):
            if A[i][col] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][col]
        A[r] = [x / pv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][col] != 0:
                f = A[i][col]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(col)
        r += 1
    for i in range(r, len(A)):
        if A[i][m] != 0:
            return None
    sol = [Fr(0)] * m
    for i, col in enumerate(piv):
        sol[col] = A[i][m]
    return sol

def fit_in_span(target, basis, N):
    """target (list of Fr/int) = sum c_j basis_j exactly for all coefficients < N ?"""
    rows = [[b[i] for b in basis] for i in range(N)]
    sol = solve_exact(rows, [target[i] for i in range(N)])
    return sol

# ---------------------------------------------------------------- tau
NT = 2000
_TAU = None
def tau_list():
    """tau(0..NT-1) by Ramanujan's recurrence (99): (n-1) tau(n) = -24 sum_{k<n} sigma(k) tau(n-k)."""
    global _TAU
    if _TAU is None:
        sg = [0] * NT
        for d in range(1, NT):
            for j in range(d, NT, d):
                sg[j] += d
        t = [0] * NT
        t[1] = 1
        for n in range(2, NT):
            s = 0
            for k in range(1, n):
                s += sg[k] * t[n - k]
            assert (-24 * s) % (n - 1) == 0
            t[n] = -24 * s // (n - 1)
        _TAU = t
    return _TAU

def tau(n):
    return tau_list()[n] if 0 <= n < NT else None

def _res(holds, tested, detail):
    return {"holds": None if holds is None else bool(holds), "tested": tested, "detail": detail}

# ======================================================= Sigma_{r,s}, E_{r,s}
NE = 300
_SIGL = {}
def sig_list(r, N=NE):
    key = (r, N)
    if key not in _SIGL:
        _SIGL[key] = [sig0(r)] + [Fr(sigma(r, n)) for n in range(1, N)]
    return _SIGL[key]

_E = {}
def Sigma_rs(r, s, n):
    a, b = sig_list(r), sig_list(s)
    return sum(a[k] * b[n - k] for k in range(n + 1))

def E_rs(r, s, N=NE):
    key = (r, s, N)
    if key not in _E:
        A, Bc = A_const(r, s), B_const(r, s)
        a, b = sig_list(r, N), sig_list(s, N)
        out = []
        for n in range(N):
            S = sum(a[k] * b[n - k] for k in range(n + 1))
            if n == 0:
                out.append(S - A * sig0(r + s + 1))
            else:
                out.append(S - A * sigma(r + s + 1, n) - Bc * n * sigma(r + s - 1, n))
        _E[key] = out
    return _E[key]

def odd_pairs(maxsum):
    return [(r, s) for r in range(1, maxsum, 2) for s in range(r, maxsum, 2) if r + s <= maxsum]

NINE = [(1, 1), (1, 3), (1, 5), (1, 7), (1, 11), (3, 3), (3, 5), (3, 9), (5, 7)]

# =================================================================== CHECKS
def ck_sig0():
    ok = sig0(1) == Fr(-1, 24) and sig0(3) == Fr(1, 240) and sig0(5) == Fr(-1, 504) and \
        sig0(7) == Fr(1, 480) and sig0(9) == Fr(-1, 264) and sig0(11) == Fr(691, 65520) and sig0(13) == Fr(-1, 24)
    return _res(ok, "s = 1..13 odd", "sigma_s(0) = zeta(-s)/2 = -B_(s+1)/(2(s+1)): -1/24, 1/240, -1/504, 1/480, -1/264, 691/65520, -1/24 "
                "(the constants of P, Q, R and Table I): %s" % ok)

def ck_def_Sigma():
    ok = all(Sigma_rs(r, s, n) == sum(sig_list(r)[k] * sig_list(s)[n - k] for k in range(n + 1)) and
             Sigma_rs(r, s, n) == Sigma_rs(s, r, n) for (r, s) in [(1, 3), (3, 5)] for n in range(30))
    return _res(ok, "two pairs, n < 30", "(1) Sigma_{r,s}(n) = sigma_r(0)sigma_s(n) + ... + sigma_r(n)sigma_s(0), symmetric in r,s")

def ck_nine():
    bad = []
    for (r, s) in NINE:
        E = E_rs(r, s)
        if any(E[n] != 0 for n in range(NE)):
            bad.append((r, s))
    other = []
    for (r, s) in odd_pairs(26):
        if r + s in (2, 4, 6, 8, 12):
            continue
        E = E_rs(r, s, 40)
        if all(E[n] == 0 for n in range(40)):
            other.append((r, s))
    return _res(not bad and not other, "n < %d for the nine pairs; all other odd pairs with r+s <= 26, n < 40" % NE,
                "(2) has no error term exactly for (1,1),(1,3),(1,5),(1,7),(1,11),(3,3),(3,5),(3,9),(5,7): failures %s; "
                "other odd pairs with E identically 0: %s (none expected)" % (bad, other))

def order_profile(seq, num, den, n0=1):
    """max over the two halves of [n0, len) of |a_n|^den / n^num (exact Fractions)."""
    N = len(seq)
    mid = (n0 + N) // 2
    def mx(lo, hi):
        best = Fr(0)
        for n in range(max(lo, 1), hi):
            v = Fr(abs(seq[n])) ** den / Fr(n) ** num
            if v > best:
                best = v
        return best
    return mx(n0, mid), mx(mid, N)

def ck_err_23():
    rows = []
    for (r, s) in [(1, 9), (3, 7), (5, 5), (1, 13), (3, 11), (5, 9), (7, 7), (3, 13), (1, 17)]:
        E = E_rs(r, s, 200)
        lo, hi = order_profile(E, 2 * (r + s + 1), 3)
        rows.append(((r, s), "first half max %s, second half max %s, decreasing: %s" % (_short(lo), _short(hi), hi <= lo)))
    return _res(None, "9 odd pairs with error term, n < 200",
                "(2): |E_{r,s}(n)|^3 / n^(2(r+s+1)) (exact) - consistent with O(n^(2/3(r+s+1))): %s" % rows)

def _short(x):
    """exact rational x, or for large numerators/denominators the exact dyadic bracket 2^k <= x < 2^(k+1)."""
    x = Fr(x)
    if x == 0:
        return "0"
    if x.numerator < 10 ** 12 and x.denominator < 10 ** 12:
        return str(x)
    k = 0
    if x >= 1:
        while Fr(2) ** (k + 1) <= x:
            k += 1
    else:
        while Fr(2) ** k > x:
            k -= 1
    return "in [2^%d, 2^%d)" % (k, k + 1)

TAUFAM = {10: (0, 0, 0), 14: (0, 1, 0), 16: (0, 0, 1), 18: (0, 2, 0), 20: (0, 1, 1), 24: (0, 2, 1)}
REP = {10: (1, 9), 14: (1, 13), 16: (3, 13), 18: (1, 17), 20: (3, 17), 24: (1, 23)}

_NORM = {}
def normE(w, N=NE):
    """E_{r,s}(n)/E_{r,s}(1) for the representative pair with r+s = w (integer sequence)."""
    key = (w, N)
    if key not in _NORM:
        r, s = REP[w]
        E = E_rs(r, s, N)
        a = [e / E[1] for e in E]
        assert all(x.denominator == 1 for x in a)
        _NORM[key] = [int(x) for x in a]
    return _NORM[key]

def hecke_ok(a, k, plist, N):
    """a multiplicative, normalised (a(1)=1), with a(p^(j+1)) = a(p)a(p^j) - p^(k-1) a(p^(j-1))."""
    bad = []
    for m in range(2, N):
        for n in range(2, N // m + 1):
            if m * n < N and gcd(m, n) == 1 and a[m * n] != a[m] * a[n]:
                bad.append(("mult", m, n))
                break
        if len(bad) > 3:
            break
    for p in plist:
        pk = p
        while pk * p < N:
            prev = pk // p
            if a[pk * p] != a[p] * a[pk] - p ** (k - 1) * a[prev]:
                bad.append(("hecke", p, pk * p))
            pk *= p
    return bad

def ck_conj_family(bound_only=False):
    def f():
        out = {}
        allok = True
        for w in sorted(TAUFAM):
            a = normE(w)
            N = len(a)
            ps = primes_upto(N - 1)
            hb = hecke_ok(a, w + 2, ps, N)
            ram = all(a[p] ** 2 <= 4 * p ** (w + 1) for p in ps)
            dbound = all(a[n] ** 2 <= n ** (w + 1) * ndiv(n) ** 2 for n in range(1, N))
            ok = (not hb) and ram and dbound
            if bound_only:
                ok = ram and dbound
            allok = allok and ok
            out[w] = "Hecke/multiplicative: %s; c_p^2 <= p^(r+s+1): %s; |E(n)/E(1)| <= n^((r+s+1)/2) d(n): %s" % (not hb, ram, dbound)
        return _res(allok, "r+s in {10,14,16,18,20,24}, n < %d" % NE, str(out))
    return f

def ck_err_lower():
    out = {}
    for w in sorted(TAUFAM):
        a = normE(w)
        ex = [n for n in range(2, len(a)) if a[n] ** 2 > n ** (w + 1)]
        out[w] = "n < %d with |E(n)| > |E(1)| n^((r+s+1)/2): %d values, e.g. %s" % (len(a), len(ex), ex[:4])
    return _res(None, "r+s in {10,...,24}, n < %d" % NE,
                "lower-order evidence (exact integer comparisons; an Omega/not-o statement is not finitely checkable): %s" % out)

def ck_8():
    rows = []
    for (r, s) in [(1, 1), (1, 9), (3, 7), (5, 5), (3, 11)]:
        A = A_const(r, s)
        N = 300
        def rel(n):
            return abs(Sigma_rs(r, s, n) / (A * sigma(r + s + 1, n)) - 1)
        rows.append(((r, s), "rel. error at n=30: %s ; at n=299: %s ; decreased: %s" % (_short(rel(30)), _short(rel(299)), rel(299) < rel(30))))
    return _res(None, "odd r,s", "(8) Sigma_{r,s}(n) ~ A sigma_{r+s+1}(n): exact relative errors %s; asymptotic claim, not finitely provable; the conjecture "
                "for non-integer r,s involves irrational zeta values and is not checked" % rows)

def ck_9():
    bad = []
    for r in range(0, 5):
        for n in range(1, 300):
            lhs = sum(sigma(r, k) for k in range(1, n + 1))
            rhs = sum(sum(j ** r for j in range(1, n // m + 1)) for m in range(1, n + 1))
            if lhs != rhs:
                bad.append((r, n))
    return _res(not bad, "r = 0..4, n < 300", "(9) sigma_r(1)+...+sigma_r(n) = u_n + u_[n/2] + u_[n/3] + ..., u_t = 1^r+...+t^r; bad %s" % bad[:3])

def zeta_bounds(k, M=200):
    """certified rational bounds lo < zeta(k) < hi (k >= 2): partial sum, tail <= 1/((k-1) M^(k-1))."""
    s = sum(Fr(1, m ** k) for m in range(1, M + 1))
    return s, s + Fr(1, (k - 1) * M ** (k - 1))

def ck_10():
    bad = []
    for r in range(2, 5):
        lo, hi = zeta_bounds(r + 1)
        for n in range(1, 400, 7):
            S = sum(sigma(r, k) for k in range(1, n + 1))
            # |S - zeta(r+1) n^(r+1)/(r+1)| <= 2 n^r   (certified: both bounds of zeta)
            e1 = abs(S - lo * Fr(n) ** (r + 1) / (r + 1))
            e2 = abs(S - hi * Fr(n) ** (r + 1) / (r + 1))
            if max(e1, e2) > 2 * Fr(n) ** r * Fr(r + 1, r):
                bad.append((r, n))
    return _res(not bad, "r = 2..4, n < 400 (certified zeta(r+1) enclosure)",
                "(10) sigma_r(1)+...+sigma_r(n) = zeta(r+1) n^(r+1)/(r+1) + O(n^r): explicit |error| <= 2(r+1)/r n^r holds on the range; bad %s" % bad[:3])

def ck_11():
    rows = []
    for (r, s) in [(1, 1), (3, 1), (1, 2), (2, 2)]:
        lo, hi = zeta_bounds(r + 1)
        G = Fr(1)
        # Gamma(r+1)Gamma(s+1)/Gamma(r+s+2) = r! s!/(r+s+1)!
        fac = lambda t: 1 if t <= 1 else t * fac(t - 1)
        G = Fr(fac(r) * fac(s), fac(r + s + 1))
        mx = Fr(0)
        for n in range(2, 300, 11):
            S = sum(sigma(r, k) * (n - k) ** s for k in range(1, n))
            e = max(abs(S - G * lo * Fr(n) ** (r + s + 1)), abs(S - G * hi * Fr(n) ** (r + s + 1))) / Fr(n) ** (r + s)
            mx = max(mx, e)
        rows.append(((r, s), _short(mx)))
    return _res(None, "(r,s) in {(1,1),(3,1),(1,2),(2,2)}, n < 300", "(11) error/n^(r+s) with certified zeta(r+1) enclosure, max: %s (bounded on range; O-claim not finitely provable)" % rows)

def ck_12():
    bad = []
    for s in range(2, 6):
        lo, hi = zeta_bounds(s)
        for n in range(1, 500):
            if not (sigma(s, n) >= n ** s and sigma(-s, n) < lo):
                bad.append((s, n))
    return _res(not bad, "s = 2..5, n < 500 (certified zeta lower bound)", "sigma_s(n) >= n^s and sigma_s(n) < n^s zeta(s); bad %s" % bad[:3])

def ck_13():
    rows = []
    ok = True
    for k in (3, 5, 9, 11):
        lo, hi = zeta_bounds(k)
        # near 1 at primes; near zeta(k) at n = lcm(1..M)
        p = 997
        v1 = sigma(-k, p)
        L = 1
        for m in range(2, 31):
            L = lcm(L, m)
        vL = Fr(1)
        for q, e in factor(L).items():
            vL *= sum(Fr(1, q ** (k * j)) for j in range(e + 1))
        partial = sum(Fr(1, m ** k) for m in range(1, 31))
        ok = ok and v1 - 1 == Fr(1, p ** k) and vL >= partial and vL < hi
        rows.append(k)
    return _res(ok, "k in {3,5,9,11}", "n^-k sigma_k(n) lies in [1, zeta(k)): equals 1 + p^-k at a prime p, and at n = lcm(1..30) exceeds sum_{m<=30} m^-k "
                "(so comes as near zeta(k) as we please): %s" % ok)

def ck_15():
    ok = True
    for r in range(1, 12, 2):
        for s in range(1, 12, 2):
            # termwise: m^-(s+1) > m^-(r+s+2) for m >= 2, and zeta(r+s+1) > 1
            ok = ok and all(Fr(1, m ** (s + 1)) > Fr(1, m ** (r + s + 2)) for m in range(2, 50))
    return _res(ok, "odd r,s <= 11", "zeta(r+1) < zeta(r+1)zeta(s+1)/zeta(r+s+2) < zeta(r+1)zeta(s+1)zeta(r+s+1)/zeta(r+s+2): termwise comparison of the Dirichlet series (exact)")

# ---- section 4
def theta_coeff_17(m, N):
    """For (17): returns (lhs, rhs) lists of x^N coefficients (N=1..) of the theta^(2m) coefficient."""
    fact = lambda t: 1 if t <= 1 else t * fact(t - 1)
    S = lambda r: sig_list(r, N)
    lhs = [Fr(0)] * N
    # linear term 2*(1/(2 theta)) * sum_j (-1)^j S_{2j+1} theta^(2j+1)/(2j+1)!  ->  theta^(2m): (-1)^m S_{2m+1}/(2m+1)!
    for n in range(1, N):
        lhs[n] += Fr((-1) ** m) * S(2 * m + 1)[n] / fact(2 * m + 1)
    # square term
    for i in range(0, m):
        j = m - 1 - i
        a, b = S(2 * i + 1), S(2 * j + 1)
        for n in range(1, N):
            conv = sum(a[k] * b[n - k] for k in range(n + 1))
            lhs[n] += Fr((-1) ** (m - 1)) * conv / (fact(2 * i + 1) * fact(2 * j + 1))
    rhs = [Fr(0)] * N
    for n in range(1, N):
        rhs[n] += Fr((-1) ** m, fact(2 * m)) * sum(Fr(n // d) * d ** (2 * m) for d in divisors(n))
        if m >= 1:
            rhs[n] -= Fr(1, 2) * Fr((-1) ** m, fact(2 * m)) * sigma(2 * m + 1, n)
    return lhs, rhs

def ck_17():
    bad = []
    for m in range(0, 7):
        l, r = theta_coeff_17(m, 40)
        if l[1:] != r[1:]:
            bad.append(m)
    return _res(not bad, "theta^(2m), m = 0..6; x^1..x^39",
                "(17) (1/4 cot(t/2) + sum x^n/(1-x^n) sin nt)^2 = (1/4 cot(t/2))^2 + sum x^n/(1-x^n)^2 cos nt + 1/2 sum n x^n/(1-x^n)(1 - cos nt), "
                "compared coefficientwise in t and x with exact Fractions; bad m: %s" % bad)

def cheb_T(n):
    T = [[1], [0, 1]]
    while len(T) <= n:
        a, b = T[-1], T[-2]
        c = [0] + [2 * x for x in a]
        for i, x in enumerate(b):
            c[i] -= x
        T.append(c)
    return T[n]

def polyadd(a, b, k=1):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + k * (b[i] if i < len(b) else 0) for i in range(n)]

def polymul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out

def ck_cot2():
    bad = []
    for n in range(1, 30):
        lhs = polymul([1, 1], polyadd([1], cheb_T(n), -1))
        inner = [2 * n - 1]
        for k in range(1, n):
            inner = polyadd(inner, [4 * (n - k) * x for x in cheb_T(k)])
        inner = polyadd(inner, cheb_T(n))
        rhs = polymul([1, -1], inner)
        while lhs and lhs[-1] == 0:
            lhs.pop()
        while rhs and rhs[-1] == 0:
            rhs.pop()
        if lhs != rhs:
            bad.append(n)
    return _res(not bad, "n = 1..29, polynomial identity in cos t (Chebyshev)",
                "cot^2(t/2)(1 - cos nt) = (2n-1) + 4(n-1)cos t + 4(n-2)cos 2t + ... + 4cos(n-1)t + cos nt; bad %s" % bad)

def ck_22():
    N = 60
    bad = []
    for n in range(4, 30, 2):
        lhs = [(n + 3) * (n - 4) * x for x in sig_list(n + 1, N)]
        rhs = [Fr(0)] * N
        for a in range(3, n - 2, 2):
            A, Bq = sig_list(a, N), sig_list(n - a, N)
            w = 12 * a * (n - a) * comb(n, a)
            for k in range(N):
                rhs[k] += w * sum(A[i] * Bq[k - i] for i in range(k + 1))
        if lhs != rhs:
            bad.append(n)
    return _res(not bad, "even n = 4..28, coefficients x^0..x^59 (constant term included)",
                "(22) reconstructed: (n+3)(n-4) S_(n+1) = 12 sum_{a odd, 3<=a<=n-3} a(n-a) C(n,a) S_a S_(n-a), S_r = sigma_r(0) + Phi_{0,r}; bad %s" % bad)

def ck_28():
    N = 60
    bad = []
    for n in range(2, 30, 2):
        lhs = [Fr(n + 3, 2 * (n + 1)) * x for x in sig_list(n + 1, N)]
        ph = Phi(1, n, N)
        lhs = [lhs[k] - ph[k] for k in range(N)]
        rhs = [Fr(0)] * N
        for a in range(1, n, 2):
            A, Bq = sig_list(a, N), sig_list(n - a, N)
            for k in range(N):
                rhs[k] += comb(n, a) * sum(A[i] * Bq[k - i] for i in range(k + 1))
        if lhs != rhs:
            bad.append(n)
    return _res(not bad, "even n = 2..28, x^0..x^59",
                "(28) (n+3)/(2(n+1)) S_(n+1) - Phi_{1,n}(x) = nC1 S_1 S_(n-1) + nC3 S_3 S_(n-3) + ... + nC(n-1) S_(n-1) S_1; bad %s" % bad)

def ck_24():
    N = 80
    ok = all(Phi(r, s, N) == lambert(r, s, N) and Phi(r, s, N) == Phi(s, r, N) for r in range(0, 4) for s in range(r, 8))
    # Lambert forms: Phi_{0,s} = sum n^s x^n/(1-x^n); Phi_{1,s} = sum n^s x^n/(1-x^n)^2
    l0 = [0] * N
    l1 = [0] * N
    for nn in range(1, N):
        for j in range(1, (N - 1) // nn + 1):
            l0[nn * j] += nn ** 3
            l1[nn * j] += nn ** 3 * j
    ok = ok and l0 == Phi(0, 3, N) and l1 == Phi(1, 3, N)
    return _res(ok, "r <= 3, s <= 7, x^0..x^79", "(23)-(24) Phi_{r,s} = sum m^r n^s x^(mn) = Phi_{s,r}; Phi_{0,s} = sum n^s x^n/(1-x^n), Phi_{1,s} = sum n^s x^n/(1-x^n)^2")

def ck_25():
    N = NQ
    ok = PQR("P")[:5] == [1, -24, -72, -96, -168] and PQR("Q")[:4] == [1, 240, 2160, 6720] and PQR("R")[:4] == [1, -504, -16632, -122976]
    ok = ok and all(PQR("P")[k] == -24 * sig_list(1, N)[k] for k in range(1, N))
    return _res(ok, "x^0..x^149", "(25) P = -24 S_1 = 1 - 24 sum, Q = 240 S_3 = 1 + 240 sum, R = -504 S_5 = 1 - 504 sum")

def ck_footnote25():
    N = 120
    ph, phm, ps2 = phi_th(N), phi_th(N, 1, -1), psi_th(N, 2)
    k2 = shift(sadd((16, spow(ps2, 4, N))), 1, N)                 # 16 q psi(q^2)^4  (= k^2 phi^4)
    kp2 = spow(phm, 4, N)                                          # phi(-q)^4 (= k'^2 phi^4)
    Q2 = subst(PQR("Q", N), 2, N)
    R2 = subst(PQR("R", N), 2, N)
    lhsQ = sadd((1, spow(ph, 8, N)), (-1, smul(k2, kp2, N)))       # phi^8 (1 - k^2 k'^2)
    lhsR = smul(sadd((1, kp2), (-1, k2)), sadd((2, spow(ph, 8, N)), (1, smul(k2, kp2, N))), N)   # 2 phi^12 (k'^2-k^2)(1 + k^2k'^2/2)
    okQ = lhsQ == Q2
    okR = lhsR == [2 * x for x in R2]
    okJ = sadd((1, kp2), (1, k2)) == spow(ph, 4, N)                # k^2 + k'^2 = 1
    D = sadd((1, spow(Q2, 3, N)), (-1, smul(R2, R2, N)))
    third = shift([1728 * x for x in smul(smul(spow(ps2, 8, N), spow(ph, 8, N), N), spow(phm, 8, N), N)], 2, N)
    ok3 = D == third
    return _res(okQ and okR and okJ, "x = q^2, q-series to q^119",
                "footnote to (25) and (60): Q(q^2) = (2K/pi)^4 (1 - k^2 + k^4) = phi^8(1 - k^2k'^2): %s; R(q^2) = (2K/pi)^6 (1+k^2)(1-2k^2)(1-k^2/2) "
                "= phi^12 (k'^2-k^2)(1 + k^2k'^2/2): %s; (k^2 + k'^2 = 1: %s); third line of (60) read as Q^3 - R^2 = (27/4) phi^24 (kk')^4: %s"
                % (okQ, okR, okJ, ok3))

TABLE1 = [  # (s, constant, coefficient of Phi_{0,s}, polynomial {(l,m,n): coeff})
    (1, 1, -24, {(1, 0, 0): 1}), (3, 1, 240, {(0, 1, 0): 1}), (5, 1, -504, {(0, 0, 1): 1}),
    (7, 1, 480, {(0, 2, 0): 1}), (9, 1, -264, {(0, 1, 1): 1}),
    (11, 691, 65520, {(0, 3, 0): 441, (0, 0, 2): 250}), (13, 1, -24, {(0, 2, 1): 1}),
    (15, 3617, 16320, {(0, 4, 0): 1617, (0, 1, 2): 2000}),
    (17, 43867, -28728, {(0, 3, 1): 38367, (0, 0, 3): 5500}),
    (19, 174611, 13200, {(0, 5, 0): 53361, (0, 2, 2): 121250}),
    (21, 77683, -552, {(0, 4, 1): 57183, (0, 1, 3): 20500}),
    (23, 236364091, 131040, {(0, 6, 0): 49679091, (0, 3, 2): 176400000, (0, 0, 4): 10285000}),
    (25, 657931, -24, {(0, 5, 1): 392931, (0, 2, 3): 265000}),
    (27, 3392780147, 6960, {(0, 7, 0): 489693897, (0, 4, 2): 2507636250, (0, 1, 4): 395450000}),
    (29, 1723168255201, -171864, {(0, 6, 1): 815806500201, (0, 3, 3): 881340705000, (0, 0, 5): 26021050000}),
    (31, 7709321041217, 32640, {(0, 8, 0): 764412173217, (0, 5, 2): 5323905468000, (0, 2, 4): 1621003400000}),
]

def polystr(poly, names="PQR"):
    terms = []
    for (l, m, n), v in sorted(poly.items(), key=lambda kv: (-kv[0][0], -kv[0][1], -kv[0][2])):
        mon = "".join(("%s%s" % (names[i], ("^%d" % e) if e > 1 else "")) for i, e in enumerate((l, m, n)) if e)
        terms.append("%s%s" % (v, mon or ""))
    return " + ".join(terms).replace("+ -", "- ")

def ck_table1(i):
    s, const, cf, poly = TABLE1[i]
    def f():
        lhs = [cf * x for x in Phi(0, s)]
        lhs[0] = const
        rhs, L = eval_poly(poly)
        ok = (L == 1 and lhs == rhs)
        consts = (const == sum(poly.values())) and Fr(const, cf) == sig0(s)
        return _res(ok and consts, "x^0..x^%d" % (NQ - 1),
                    "Table I: %d %+d Phi_{0,%d}(x) = %s exactly: %s; constant = sum of coefficients and const/coeff = zeta(-%d)/2: %s"
                    % (const, cf, s, polystr(poly), ok, s, consts))
    return f

def ck_26():
    bad = []
    for s in range(3, 44, 2):
        w = s + 1
        basis = [mono(l, m, n) for (l, m, n) in monomials(w)]
        target = [sig0(s)] + [Fr(x) for x in Phi(0, s)[1:]]
        sol = fit_in_span(target, basis, NQ)
        if sol is None:
            bad.append(s)
    return _res(not bad, "odd s = 3..43, x^0..x^%d" % (NQ - 1),
                "(26)/(33) zeta(-s)/2 + Phi_{0,s}(x) = sum K_{m,n} Q^m R^n with 4m+6n = s+1 (exact solve and verification of all coefficients); failures %s" % bad)

TABLE2 = [  # (s, denominator, polynomial)  den * Phi_{1,s} = poly
    (2, 288, {(0, 1, 0): 1, (2, 0, 0): -1}), (4, 720, {(1, 1, 0): 1, (0, 0, 1): -1}),
    (6, 1008, {(0, 2, 0): 1, (1, 0, 1): -1}), (8, 720, {(1, 2, 0): 1, (0, 1, 1): -1}),
    (10, 1584, {(0, 3, 0): 3, (0, 0, 2): 2, (1, 1, 1): -5}),
    (12, 65520, {(1, 3, 0): 441, (1, 0, 2): 250, (0, 2, 1): -691}),
    (14, 144, {(0, 4, 0): 3, (0, 1, 2): 4, (1, 2, 1): -7}),
]

def ck_table2(i):
    s, den, poly = TABLE2[i]
    def f():
        lhs = [den * x for x in Phi(1, s)]
        rhs, L = eval_poly(poly)
        ok = L == 1 and lhs == rhs
        return _res(ok, "x^0..x^%d" % (NQ - 1), "Table II: %d Phi_{1,%d}(x) = %s: %s" % (den, s, polystr(poly), ok))
    return f

def ck_29():
    bad = []
    for s in range(2, 30, 2):
        basis = [mono(l, m, n) for (l, m, n) in monomials(s + 2, 2)]
        sol = fit_in_span([Fr(x) for x in Phi(1, s)], basis, NQ)
        if sol is None:
            bad.append(s)
    return _res(not bad, "even s = 2..28", "(29) Phi_{1,s} = sum K P^l Q^m R^n, l <= 2, 2l+4m+6n = s+2 (exact solve + verification); failures %s" % bad)

def ck_30():
    N = NQ
    P, Q, R = PQR("P"), PQR("Q"), PQR("R")
    D = lambda a: [k * a[k] for k in range(N)]
    ok1 = [12 * x for x in D(P)] == sadd((1, smul(P, P)), (-1, Q))
    ok2 = [3 * x for x in D(Q)] == sadd((1, smul(P, Q)), (-1, R))
    ok3 = [2 * x for x in D(R)] == sadd((1, smul(P, R)), (-1, smul(Q, Q)))
    return _res(ok1 and ok2 and ok3, "x^0..x^%d" % (N - 1), "(30) x dP/dx = (P^2-Q)/12, x dQ/dx = (PQ-R)/3, x dR/dx = (PR-Q^2)/2: %s %s %s" % (ok1, ok2, ok3))

def ck_31():
    N = NQ
    bad = []
    for r in range(0, 5):
        for s in range(r, 14):
            base = Phi(0, s - r)
            a = [k ** r * base[k] for k in range(N)]
            if a != Phi(r, s):
                bad.append((r, s))
    return _res(not bad, "r <= 4, s <= 13", "(31) Phi_{r,s} = (x d/dx)^r Phi_{0,s-r}; bad %s" % bad)

TABLE3 = [(2, 3, 1728), (2, 5, 1728), (2, 7, 1728), (2, 9, 8640), (2, 11, 1728), (3, 4, 6912), (3, 6, 3456), (3, 8, 5184), (4, 5, 20736), (4, 7, 41472)]

def phi0_poly(s):
    for (ss, const, cf, poly) in TABLE1:
        if ss == s:
            p = {k: Fr(v, cf) for k, v in poly.items()}
            return padd(p, {(0, 0, 0): Fr(-const, cf)})
    raise KeyError(s)

def table3_poly(r, s, den):
    p = phi0_poly(s - r)
    for _ in range(r):
        p = Dpoly(p)
    return {k: v * den for k, v in p.items() if k != (0, 0, 0)}

def ck_table3(i):
    r, s, den = TABLE3[i]
    def f():
        poly = table3_poly(r, s, den)
        rhs, L = eval_poly(poly)
        lhs = [den * x for x in Phi(r, s)]
        ok = L == 1 and lhs == rhs and all(Fr(v).denominator == 1 for v in poly.values())
        maxl = max(k[0] for k in poly)
        return _res(ok, "x^0..x^%d" % (NQ - 1), "Table III: %d Phi_{%d,%d}(x) = %s: %s (P-degree %d <= min(r,s)+1)" % (den, r, s, polystr(poly), ok, maxl))
    return f

def ck_32():
    bad = []
    for r in range(2, 5):
        for s in range(r + 1, 16):
            if (r + s) % 2 == 0:
                continue
            basis = [mono(l, m, n) for (l, m, n) in monomials(r + s + 1, min(r, s) + 1)]
            sol = fit_in_span([Fr(x) for x in Phi(r, s)], basis, NQ)
            if sol is None:
                bad.append((r, s))
    return _res(not bad, "r = 2..4, s < 16, r+s odd", "(32) Phi_{r,s} = sum K P^l Q^m R^n, l <= min(r,s)+1, 2l+4m+6n = r+s+1; failures %s" % bad)

def ck_34():
    bad = []
    for m in range(0, 4):
        for n in range(0, 4):
            if m + n == 0:
                continue
            lhs_poly = Dpoly({(0, m, n): Fr(1)})
            rhs_poly = {(1, m, n): Fr(m, 3) + Fr(n, 2)}
            if m:
                rhs_poly = padd(rhs_poly, {(0, m - 1, n + 1): -Fr(m, 3)})
            if n:
                rhs_poly = padd(rhs_poly, {(0, m + 2, n - 1): -Fr(n, 2)})
            a, La = eval_poly(lhs_poly)
            series = mono(0, m, n)
            d = [k * series[k] * La for k in range(NQ)]
            b, Lb = eval_poly(rhs_poly)
            if d != a or [x * La for x in b] != [x * Lb for x in a]:
                bad.append((m, n))
    return _res(not bad, "m, n <= 3", "(34) x d/dx (Q^m R^n) = (m/3 + n/2) P Q^m R^n - (m/3) Q^(m-1) R^(n+1) - (n/2) Q^(m+2) R^(n-1) (on the q-series); bad %s" % bad)

def ck_35():
    bad = []
    for s in range(3, 30, 2):
        target = [Fr(x) for x in Phi(1, s + 1)]
        g = [sig0(s)] + [Fr(x) for x in Phi(0, s)[1:]]
        Pg = [sum(PQR("P")[i] * g[k - i] for i in range(k + 1)) for k in range(NQ)]
        rest = [target[k] - Fr(s + 1, 12) * Pg[k] for k in range(NQ)]
        basis = [mono(l, m, n) for (l, m, n) in monomials(s + 3)]
        if fit_in_span(rest, basis, NQ) is None:
            bad.append(s)
    return _res(not bad, "odd s = 3..29", "(35) Phi_{1,s+1} = (s+1)/12 P {zeta(-s)/2 + Phi_{0,s}} + sum K Q^m R^n, 4m+6n = s+3; failures %s" % bad)

def F_series(r, s, N=NQ):
    a, b = sig_list(r, N), sig_list(s, N)
    A, Bc = A_const(r, s), B_const(r, s)
    out = []
    ph = Phi(1, r + s, N)
    c = sig_list(r + s + 1, N)
    for n in range(N):
        out.append(sum(a[k] * b[n - k] for k in range(n + 1)) - Bc * ph[n] - A * c[n])
    return out

def ck_38():
    bad = []
    for (r, s) in odd_pairs(30):
        F = F_series(r, s, 100)
        basis = [mono(l, m, n, 100) for (l, m, n) in monomials(r + s + 2)]
        if not basis or fit_in_span(F, basis, 100) is None:
            if not all(x == 0 for x in F):
                bad.append((r, s))
    return _res(not bad, "odd r <= s, r+s <= 30, x^0..x^99", "(37)-(38) F_{r,s}(x) = sum K Q^m R^n, 4m+6n = r+s+2; failures %s" % bad)

def ck_39():
    ok = True
    fact = lambda t: 1 if t <= 1 else t * fact(t - 1)
    for k in range(1, 12):
        # s = 2k: (2pi)^(-2k) Gamma(2k) zeta(2k) cos(pi k) = 1/2 zeta(1-2k), with zeta(2k) = (-1)^(k+1) B_2k (2pi)^2k/(2(2k)!)
        lhs = fact(2 * k - 1) * (-1) ** (k + 1) * bernoulli(2 * k) / (2 * fact(2 * k)) * (-1) ** k
        rhs = Fr(1, 2) * (-bernoulli(2 * k) / (2 * k))
        ok = ok and lhs == rhs
    return _res(ok, "s = 2, 4, ..., 22", "(39) (2pi)^-s Gamma(s) zeta(s) cos(pi s/2) = zeta(1-s)/2 at even s: the pi-powers cancel and the rational parts agree exactly")

def ck_40():
    bad = [(r, s) for (r, s) in odd_pairs(60)
           if sig0(r) * sig0(s) != A_const(r, s) * sig0(r + s + 1)]
    return _res(not bad, "odd r <= s, r+s <= 60", "(40) F_{r,s}(0) = 0, i.e. zeta(-r)zeta(-s)/4 = A_{r,s} zeta(-r-s-1)/2 exactly; failures %s" % bad)

def ck_41():
    bad = []
    D = sadd((1, spow(PQR("Q"), 3)), (-1, smul(PQR("R"), PQR("R"))))
    for (r, s) in odd_pairs(32):
        if r + s < 10:
            continue
        F = F_series(r, s, 100)
        if r + s == 12:
            if any(x != 0 for x in F):
                bad.append((r, s))
            continue
        basis = [smul(D[:100], mono(l, m, n, 100), 100) for (l, m, n) in monomials(r + s - 10)]
        if fit_in_span(F, basis, 100) is None:
            bad.append((r, s))
    return _res(not bad, "odd pairs, 10 <= r+s <= 32", "(41) F_{r,s} = (Q^3 - R^2) sum K Q^m R^n, 4m+6n = r+s-10 (F = 0 when r+s = 12); failures %s" % bad)

def ck_42_44():
    N = NQ
    D = sadd((1, spow(PQR("Q"), 3)), (-1, smul(PQR("R"), PQR("R"))))
    ok42 = [k * D[k] for k in range(N)] == smul(PQR("P"), D)
    eta24 = shift(etapow(24, N), 1, N)
    ok44 = D == [1728 * x for x in eta24]
    lg = [k * eta24[k] for k in range(N)]
    ok43 = lg == smul(PQR("P"), eta24)
    return ok42, ok43, ok44

def ck_42():
    a, b, c = ck_42_44()
    return _res(a, "x^0..x^%d" % (NQ - 1), "(42) x d/dx log(Q^3 - R^2) = P: %s" % a)

def ck_43():
    a, b, c = ck_42_44()
    return _res(b, "x^0..x^%d" % (NQ - 1), "(43) P = x d/dx log[x{(1-x)(1-x^2)...}^24]: %s" % b)

def ck_44():
    a, b, c = ck_42_44()
    return _res(c, "x^0..x^%d" % (NQ - 1), "(44) Q^3 - R^2 = 1728 x {(1-x)(1-x^2)...}^24: %s" % c)

def jacobi3(N):
    a = [0] * N
    k = 0
    while k * (k + 1) // 2 < N:
        a[k * (k + 1) // 2] += (-1) ** k * (2 * k + 1)
        k += 1
    return a

def ck_45():
    N = 600
    ok = etapow(3, N) == jacobi3(N)
    N2 = NQ
    D = sadd((1, spow(PQR("Q"), 3)), (-1, smul(PQR("R"), PQR("R"))))
    ok46 = D == shift([1728 * x for x in spow(jacobi3(N2), 8, N2)], 1, N2)
    return _res(ok and ok46, "x^0..x^599; (46) to x^149", "(45) {(1-x)(1-x^2)...}^3 = 1 - 3x + 5x^3 - 7x^6 + 9x^10 - ...: %s; (46) Q^3-R^2 = 1728x(1-3x+5x^3-...)^8: %s" % (ok, ok46))

def ck_46b():
    bad = []
    k = 0
    while k * (k + 1) // 2 < 200000:
        nu = k * (k + 1) // 2 + 1
        if not (2 * k + 1) ** 2 < 8 * nu:
            bad.append(nu)
        k += 1
    return _res(not bad, "all Jacobi exponents < 200000", "the coefficient of x^(nu-1) in 1 - 3x + 5x^3 - ... is numerically less than sqrt(8 nu): (2k+1)^2 = 8nu - 7 < 8nu; bad %s" % bad[:3])

def ck_47():
    N = 400
    lhs = shift(spow(psi_th(N), 8, N), 1, N)
    rhs = [0] * N
    for n in range(1, N):
        for j in range(0, N):
            e = n * (2 * j + 1)
            if e >= N:
                break
            rhs[e] += n ** 3
    lo, hi = zeta_bounds(3)
    pos = all(0 < lhs[nu] and Fr(lhs[nu], nu ** 3) < lo for nu in range(1, N))
    return _res(lhs == rhs and pos, "x^0..x^399", "(47) x(1+x+x^3+x^6+...)^8 = 1^3x/(1-x^2) + 2^3x^2/(1-x^4) + 3^3x^3/(1-x^6) + ...: %s; coefficient of x^nu positive and < nu^3 zeta(3): %s" % (lhs == rhs, pos))

def ck_48():
    t = tau_list()
    N = len(t)
    c8 = shift(spow(psi_th(N), 8, N), 1, N)   # coefficient of x^nu in x psi^8
    bad = [nu for nu in range(1, N) if abs(t[nu]) > 4096 * nu ** 4 * c8[nu]]
    bad2 = [nu for nu in range(1, N) if abs(t[nu]) >= 8192 * nu ** 7]
    return _res(not bad and not bad2, "nu < %d" % N,
                "(48) his bound: |coefficient of x^nu in (Q^3-R^2)/1728| = |tau(nu)| <= (8nu)^4 [x^nu] x psi(x)^8 <= 4096 nu^4 sigma_3(nu) < 8192 nu^7, "
                "so Q^3 - R^2 = sum O(nu^7) x^nu; violations %s %s" % (bad[:3], bad2[:3]))

def ck_49():
    N = NQ
    D = sadd((1, spow(PQR("Q"), 3)), (-1, smul(PQR("R"), PQR("R"))))
    PD = smul(PQR("P"), D)
    ok = all(PD[nu] == 1728 * nu * tau(nu) for nu in range(1, N))
    return _res(ok, "x^1..x^%d" % (N - 1), "(49) P(Q^3-R^2) = sum 1728 nu tau(nu) x^nu exactly (hence O(nu^8) from (48)): %s" % ok)

def ck_50_52():
    N = 200
    D = sadd((1, spow(PQR("Q", N), 3, N)), (-1, smul(PQR("R", N), PQR("R", N), N)))
    rows = []
    for (m, n, e) in [(1, 0, 10), (0, 1, 12), (2, 0, 14), (1, 1, 16), (3, 0, 18), (2, 1, 20)]:
        s = smul(D, mono(0, m, n, N), N)
        lo, hi = order_profile(s, e, 1)
        rows.append(("Q^%dR^%d" % (m, n), "|c|/nu^%d max halves: %s, %s" % (e, _short(lo), _short(hi))))
    return _res(None, "nu < 200", "(50)-(52) (Q^3-R^2)Q^mR^n = sum O(nu^(4m+6n+6)) x^nu: exact coefficient/power ratios %s (bounded; O-claim not finitely provable)" % rows)

def ck_54():
    bad = []
    for (r, s) in [(1, 9), (3, 7), (5, 5)]:
        E = E_rs(r, s, 400)
        if any(E[n] != E[1] * tau(n) for n in range(400)):
            bad.append((r, s))
    t = tau_list()
    cert = all(abs(t[n]) < 8192 * n ** 7 for n in range(1, len(t)))
    return _res(not bad and cert, "n < 400; bound n < %d" % NT, "(54) F_{r,s} = E(1) sum tau(n) x^n for r+s = 10 (exact; bad %s), so O(nu^7) by the certified (48) bound: %s" % (bad, cert))

def ck_55():
    rows = []
    for w in (14, 16, 18, 20, 24):
        a = normE(w)
        lo, hi = order_profile(a, w - 1, 1)
        rows.append((w, "max |E/E(1)|/n^(r+s-1) halves %s, %s" % (_short(lo), _short(hi))))
    return _res(None, "n < %d" % NE, "(55) F_{r,s} = sum O(nu^(r+s-1)) x^nu for r+s >= 14: %s" % rows)

def ck_56():
    ok = True
    for (r, s) in odd_pairs(30):
        A, Bc = A_const(r, s), B_const(r, s)
        # Bernoulli closed form of A and B
        ok = ok and A == -bernoulli(r + 1) * bernoulli(s + 1) * (r + s + 2) / (2 * (r + 1) * (s + 1) * bernoulli(r + s + 2))
        ok = ok and E_rs(r, s, 20)[0] == 0
    return _res(ok, "odd pairs r+s <= 30", "(56)/(82): E_{r,s}(n) = coefficient of x^n in F_{r,s}; constants A_{r,s}, B_{r,s} rational; E_{r,s}(0) = 0: %s" % ok)

def table4_entry(r, s):
    A, Bc = A_const(r, s), B_const(r, s)
    L = lcm(A.denominator, Bc.denominator)
    return A, Bc, L

def ck_table4(i):
    r, s = NINE[i]
    def f():
        A, Bc, L = table4_entry(r, s)
        bad = [n for n in range(1, NE) if Sigma_rs(r, s, n) != A * sigma(r + s + 1, n) + Bc * n * sigma(r + s - 1, n)]
        return _res(not bad, "n < %d" % NE, "Table IV: Sigma_{%d,%d}(n) = (%d sigma_%d(n) %+d n sigma_%d(n))/%d exactly; bad %s"
                    % (r, s, A * L, r + s + 1, Bc * L, r + s - 1, L, bad[:3]))
    return f

def ck_58():
    bad = []
    for n in range(0, 300):
        lhs = sum(sigma(1, 2 * k + 1) * sig_list(3)[n - k] for k in range(n + 1))
        if lhs != Fr(sigma(5, 2 * n + 1), 240):
            bad.append(n)
    return _res(not bad, "n < 300", "(58) sigma_1(1)sigma_3(n) + sigma_1(3)sigma_3(n-1) + ... + sigma_1(2n+1)sigma_3(0) = sigma_5(2n+1)/240; bad %s" % bad[:3])

def ck_59():
    N = 300
    odd5 = [sigma(5, m) if m % 2 else 0 for m in range(N)]
    odd5[0] = 0
    odd1 = [sigma(1, m) if m % 2 else 0 for m in range(N)]
    odd1[0] = 0
    rhs = smul(odd1, subst(PQR("Q", N), 2, N), N)
    lam = [0] * N
    for k in range(0, N):
        d = 2 * k + 1
        if d >= N:
            break
        for j in range(0, N):
            e = d * (2 * j + 1)
            if e >= N:
                break
            lam[e] += d ** 5
    return _res(odd5 == rhs and lam == odd5, "x^0..x^299",
                "(59) reconstructed: 1^5x/(1-x^2) + 3^5x^3/(1-x^6) + 5^5x^5/(1-x^10) + ... = (x/(1-x^2) + 3x^3/(1-x^6) + ...)(1 + 240(1^3x^2/(1-x^2) + 2^3x^4/(1-x^4) + ...)): %s"
                % (odd5 == rhs))

def ck_61():
    N = 200
    ph, phm, ps2 = phi_th(N), phi_th(N, 1, -1), psi_th(N, 2)
    e1 = etapow(12, N) == smul(smul(spow(ps2, 2, N), spow(phm, 8, N), N), spow(ph, 2, N), N)
    e2 = etapow(6, N, 2) == smul(smul(spow(ps2, 2, N), spow(phm, 2, N), N), spow(ph, 2, N), N)
    e3 = etapow(12, N, 4) == smul(smul(spow(ps2, 8, N), spow(phm, 2, N), N), spow(ph, 2, N), N)
    return _res(e1 and e2 and e3, "q-series to q^199",
                "(61) 2^(1/6) f(q) = k^(1/12) k'^(1/3) phi(q), 2^(1/3) f(q^2) = (kk')^(1/6) phi(q), 2^(2/3) f(q^4) = k^(1/3) k'^(1/12) phi(q): "
                "their 12th powers as integer identities (prod(1-q^n)^12 = psi(q^2)^2 phi(-q)^8 phi(q)^2 etc.): %s %s %s" % (e1, e2, e3))

def ck_64():
    N = 400
    a = etapow(3, N) == jacobi3(N)
    b_l = smul(etapow(5, N, 2), [x * (-1) ** i for i, x in enumerate(etapow(-2, N))], N)   # f^5(q^2)/f^2(-q)
    b_r = [0] * N
    for k in range(-30, 31):
        e = 3 * k * k + 2 * k
        if 0 <= e < N:
            b_r[e] += 3 * k + 1
    c_l = smul(etapow(5, N), etapow(-2, N, 2), N)
    c_r = [0] * N
    for k in range(-30, 31):
        e = k * (3 * k + 1) // 2
        if 0 <= e < N:
            c_r[e] += 6 * k + 1
    return _res(a and b_l == b_r and c_l == c_r, "q-series to q^399",
                "(64) reconstructed: f^3(q) = q^(1/8) - 3q^(9/8) + 5q^(25/8) - ...: %s; f^5(q^2)/f^2(-q) = q^(1/3) - 2q^(4/3) + 4q^(16/3) - 5q^(25/3) + ... "
                "(1,2,4,5,... the numbers prime to 3): %s; f^5(q)/f^2(q^2) = q^(1/24) - 5q^(25/24) + 7q^(49/24) - 11q^(121/24) + ... (1,5,7,11,...): %s"
                % (a, b_l == b_r, c_l == c_r))

def ck_66():
    N = 500
    ok = sadd((1, phi_th(N)), (1, phi_th(N, 1, -1))) == [2 * x for x in phi_th(N, 4)]
    return _res(ok, "q^0..q^499", "(66) phi(q) + phi(-q) = 2 phi(q^4)")

def ck_67():
    N = 600
    r6 = spow(phi_th(N), 6, N)
    r2 = spow(phi_th(N), 2, N)
    ok = all(r6[n] <= 40 * n * n for n in range(1, N)) and all(r2[n] <= 4 * ndiv(n) for n in range(1, N))
    return _res(ok, "n < 600", "(67) phi^6(q) = sum O(nu^2) q^nu: r_6(n) <= 40 n^2 (since r_6 <= 20 sigma_2 < 20 zeta(2) n^2); "
                "and (section 26) phi^2(q) = sum O(nu^eps) q^nu: r_2(n) <= 4 d(n): %s" % ok)

def ck_order_family(label):
    def f():
        rows = []
        for w in (10, 14, 16, 18, 20, 24):
            a = normE(w)
            lo, hi = order_profile(a, w + 1, 2)
            rows.append((w, "max (E/E(1))^2/n^(r+s+1) halves: %s, %s" % (_short(lo), _short(hi))))
        return _res(None, "n < %d" % NE, "%s: exact ratios %s; implied by the certified inequality of (109); O-claims not finitely provable" % (label, rows))
    return f

def ck_84():
    zero = [(r, s) for (r, s) in odd_pairs(60) if (sig0(r) + sig0(s) - B_const(r, s) - A_const(r, s) == 0)]
    expect = [(r, s) for (r, s) in odd_pairs(60) if r + s in (2, 4, 6, 8, 12)]
    ok = zero == expect and all(E_rs(r, s, 5)[1] == sig0(r) + sig0(s) - B_const(r, s) - A_const(r, s) for (r, s) in [(1, 9), (3, 11)])
    return _res(ok, "odd r <= s, r+s <= 60", "(84) E_{r,s}(1) = sigma_r(0)+sigma_s(0) - B - A is 0 exactly for r+s in {2,4,6,8,12} and nonzero otherwise: %s" % ok)

def ck_91():
    rows = []
    for w in (10, 14, 16):
        a = normE(w)
        big = max(Fr(a[n] * a[n], n ** w) for n in range(1, len(a)))
        rows.append((w, "max (E/E(1))^2/n^(r+s) = %s" % _short(big)))
    return _res(None, "n < %d" % NE, "(91) E_{r,s}(n) != o(n^((r+s)/2)): exact maxima of (E/E(1))^2/n^(r+s) grow: %s (not finitely provable)" % rows)

def ck_92():
    N = 400
    ok = tau_list()[:N] == shift(etapow(24, N), 1, N)
    return _res(ok, "n < 400 (and recurrence to %d)" % NT, "(92) sum tau(n) x^n = x{(1-x)(1-x^2)...}^24; the recurrence (99) sequence equals the product: %s" % ok)

def ck_93():
    bad = []
    N = 150
    Dl = shift(etapow(24, N), 1, N)
    for w, (l, m, n) in TAUFAM.items():
        for (r, s) in odd_pairs(w):
            if r + s != w:
                continue
            E = E_rs(r, s, N)
            G = mono(l, m, n, N)
            rhs = [E[1] * x for x in smul(Dl, G, N)]
            if E != rhs:
                bad.append((r, s))
    return _res(not bad, "all odd pairs with r+s in {10,14,16,18,20,24}, x^0..x^149",
                "(93) sum E_{r,s}(n) x^n = E_{r,s}(1) x prod(1-x^n)^24 x {1, Q, R, Q^2, QR, Q^2R}: failures %s" % bad)

def ck_94():
    bad = [(r, s) for (r, s) in odd_pairs(10) if r + s == 10 and any(E_rs(r, s)[n] != E_rs(r, s)[1] * tau(n) for n in range(NE))]
    return _res(not bad, "r+s = 10, n < %d" % NE, "(94) E_{r,s}(n) = E_{r,s}(1) tau(n); failures %s" % bad)

def ck_95():
    bad = []
    for w in (14, 16, 18, 20, 24):
        k = w - 11
        for (r, s) in odd_pairs(w):
            if r + s != w:
                continue
            E = E_rs(r, s, 200)
            sl = sig_list(k, 200)
            for n in range(1, 200):
                rhs = E[1] * (sl[0] * tau(n) + sum(sl[j] * tau(n - j) for j in range(1, n)))
                if sl[0] * E[n] != rhs:
                    bad.append((r, s, n))
                    break
    return _res(not bad, "r+s in {14,16,18,20,24}, n < 200", "(95) sigma_{r+s-11}(0) E_{r,s}(n) = E_{r,s}(1){sigma(0)tau(n) + sigma(1)tau(n-1) + ... + sigma(n-1)tau(1)}; failures %s" % bad[:3])

def ck_96_97():
    bad = []
    for w in (10, 14, 16, 18, 20, 24):
        pairs = [(r, s) for (r, s) in odd_pairs(w) if r + s == w]
        for (r, s) in pairs:
            for (r2, s2) in pairs:
                E1, E2 = E_rs(r, s, 60), E_rs(r2, s2, 60)
                for m in range(1, 60):
                    if E1[m] * E2[1] != E1[1] * E2[m]:
                        bad.append((r, s, r2, s2, m))
                    for n in range(1, 60, 7):
                        if E1[m] * E2[n] != E1[n] * E2[m]:
                            bad.append((r, s, r2, s2, m, n))
    return _res(not bad, "all pairs with equal r+s in the tau family, m, n < 60", "(96) E_{r,s}(n)E_{r',s'}(1) = E_{r,s}(1)E_{r',s'}(n) and (97) E_{r,s}(m)E_{r',s'}(n) = E_{r,s}(n)E_{r',s'}(m); failures %s" % bad[:3])

def ck_98():
    N = 400
    t = tau_list()[:N]
    ok = [n * t[n] for n in range(N)] == smul(PQR("P", N), t, N)
    return _res(ok, "x^0..x^399", "(98) sum n tau(n) x^n = P sum tau(n) x^n: %s" % ok)

def ck_99():
    N = 600
    ok = tau_list()[:N] == shift(etapow(24, N), 1, N)
    return _res(ok, "n < %d (product comparison to 600)" % NT, "(99) tau(n) = -24/(n-1) {sigma(1)tau(n-1) + sigma(2)tau(n-2) + ... + sigma(n-1)tau(1)} (exact division) reproduces x prod(1-x^n)^24: %s" % ok)

def ck_100():
    t = tau_list()
    bad = []
    for n in range(2, NT):
        tot = 0
        r = 0
        while r * (r + 1) // 2 < n:
            j = r * (r + 1) // 2
            tot += (-1) ** r * (2 * r + 1) * (n - 1 - 9 * j) * t[n - j]
            r += 1
        if tot != 0:
            bad.append(n)
    return _res(not bad, "2 <= n < %d" % NT, "(100) (n-1)tau(n) - 3(n-10)tau(n-1) + 5(n-28)tau(n-3) - 7(n-55)tau(n-6) + ... = 0 (term r: (-1)^r(2r+1)(n-1-9r(r+1)/2) tau(n - r(r+1)/2)); bad %s" % bad[:3])

TABLE5_OCR = {10: -115920, 11: 534612, 13: -577738, 14: 401856, 15: 1217160, 16: 987136, 17: -6905934, 18: 2727432,
              19: 10661420, 23: 18643272, 24: 21288960, 26: 13865712, 27: -73279080, 28: 24647168, 29: 128406630, 30: -29211840}

def ck_table5():
    bad = [(n, v, tau(n)) for n, v in TABLE5_OCR.items() if tau(n) != v]
    return _res(not bad, "the 16 values legible in the OCR (n = 10, 11, 13-19, 23, 24, 26-30)",
                "Table V: legible values equal tau(n) exactly; mismatches %s; tau(1..30) = %s" % (bad, [tau(n) for n in range(1, 31)]))

def ck_101():
    t = tau_list()
    ps = primes_upto(NT - 1)
    bad = hecke_ok(t, 12, ps, NT)
    return _res(not bad, "n < %d" % NT, "(101) sum tau(n) n^-s = prod 1/(1 - tau(p)p^-s + p^(11-2s)) <=> tau multiplicative and tau(p^(k+1)) = tau(p)tau(p^k) - p^11 tau(p^(k-1)); failures %s" % bad[:3])

def ck_102():
    t = tau_list()
    bad = []
    for p in primes_upto(NT - 1):
        a = 1
        pk = p
        while pk < NT:
            val = sum((-1) ** j * comb(a - j, j) * t[p] ** (a - 2 * j) * p ** (11 * j) for j in range(a // 2 + 1))
            if val != t[pk]:
                bad.append(pk)
            pk *= p
            a += 1
    return _res(not bad, "prime powers < %d" % NT, "(102) n^(-11/2) tau(n) = prod sin(1+a)theta_p / sin theta_p, cos theta_p = tau(p)/(2p^(11/2)): exact Chebyshev form "
                "tau(p^a) = sum_j (-1)^j C(a-j,j) tau(p)^(a-2j) p^(11j); bad %s" % bad[:3])

def ck_103():
    t = tau_list()
    bad = [(m, n) for m in range(2, 45) for n in range(2, 45) if gcd(m, n) == 1 and t[m * n] != t[m] * t[n]]
    return _res(not bad, "m, n < 45 coprime", "(103) tau(nn') = tau(n)tau(n') for coprime n, n'; bad %s" % bad[:3])

def ck_104():
    t = tau_list()
    bad = [p for p in primes_upto(NT - 1) if not t[p] ** 2 < 4 * p ** 11]
    return _res(not bad, "primes p < %d" % NT, "(104) |tau(p)| <= 2 p^(11/2), checked exactly as tau(p)^2 < 4 p^11 (strict); violations %s" % bad[:3])

def ck_105():
    t = tau_list()
    bad = [n for n in range(1, NT) if t[n] ** 2 > n ** 11 * ndiv(n) ** 2]
    return _res(not bad, "n < %d" % NT, "(105) |tau(n)| <= n^(11/2) d(n), checked as tau(n)^2 <= n^11 d(n)^2; violations %s" % bad[:3])

def ck_106():
    t = tau_list()
    ex = [n for n in range(1, NT) if t[n] ** 2 > n ** 11]
    return _res(None, "n < %d" % NT, "(106) |tau(n)| > n^(11/2) for an infinity of n: exact examples n < %d with tau(n)^2 > n^11: %d values, first %s (infinitude not finitely checkable)" % (NT, len(ex), ex[:10]))

def ck_18order():
    t = tau_list()
    o7 = all(abs(t[n]) < 8192 * n ** 7 for n in range(1, NT))
    big = [n for n in range(1, NT) if t[n] ** 2 > n ** 10]
    return _res(o7, "n < %d" % NT, "section 18: tau(n) = O(n^7): certified |tau(n)| < 8192 n^7 on the range: %s; not o(n^5): %d values with tau(n)^2 > n^10 (evidence only)" % (o7, len(big)))

def ck_omega():
    N = 400
    a = shift(etapow(12, N, 2), 1, N)    # f^12(x^2) = x prod (1-x^2n)^12
    ps = [p for p in primes_upto(N - 1) if p > 2]
    bad = hecke_ok(a, 6, ps, N)
    even0 = all(a[n] == 0 for n in range(0, N, 2))
    ram = all(a[p] ** 2 <= 4 * p ** 5 for p in ps)
    return _res(not bad and even0 and ram, "n < 400", "section 19: Glaisher's Omega(n) (sum Omega(n) x^n = f^12(x^2)) behaves exactly like tau: multiplicative with "
                "Omega(p^(k+1)) = Omega(p)Omega(p^k) - p^5 Omega(p^(k-1)): %s; Omega(even) = 0: %s; Omega(p)^2 <= 4p^5: %s" % (not bad, even0, ram))

def ck_108():
    a = normE(10)
    ps = primes_upto(len(a) - 1)
    bad = hecke_ok(a, 12, ps, len(a))
    cp = all(a[p] ** 2 <= 4 * p ** 11 for p in ps)
    return _res(not bad and cp, "n < %d" % NE, "(108) for r+s = 10: sum E(n) n^-s = E(1) prod 1/(1 - 2c_p p^-s + p^(r+s+1-2s)), 2c_p E(1) = E(p), c_p^2 <= p^(r+s+1): %s %s" % (not bad, cp))

def ck_109():
    return ck_conj_family(bound_only=True)()

def ck_110():
    return ck_err_lower()

# ---- section 21-23 : psi_a
_PSI = {}
def psi_a(a, N=2000):
    key = (a, N)
    if key not in _PSI:
        _PSI[key] = shift(etapow(a, N, 24 // a), 1, N)
    return _PSI[key]

def chi12(n):
    r = n % 12
    return 1 if r in (1, 11) else (-1 if r in (5, 7) else 0)

def ck_112():
    N = 3000
    a = psi_a(1, N)
    rhs = [0] * N
    for m in range(1, isqrt(N - 1) + 1):
        rhs[m * m] += chi12(m)
    return _res(a == rhs, "x^0..x^2999", "(112) x{(1-x^24)(1-x^48)...} = sum +-x^(n^2), n = 1, 5, 7, 11, ... prime to 6, sign chi12(n): %s" % (a == rhs))

def ck_113():
    N = 3000
    a = psi_a(3, N)
    rhs = [0] * N
    k = 0
    while (2 * k + 1) ** 2 < N:
        rhs[(2 * k + 1) ** 2] += (-1) ** k * (2 * k + 1)
        k += 1
    return _res(a == rhs, "x^0..x^2999", "(113) x{(1-x^8)(1-x^16)...}^3 = x - 3x^9 + 5x^25 - 7x^49 + ...: %s" % (a == rhs))

def mult_check(a, N):
    bad = []
    for m in range(2, N):
        for n in range(2, N // m + 1):
            if m * n < N and gcd(m, n) == 1 and a[m * n] != a[m] * a[n]:
                bad.append((m, n))
                return bad
    return bad

def ck_114():
    N = 3000
    a = psi_a(1, N)
    bad = mult_check(a, N)
    pp = []
    for p in primes_upto(N - 1):
        pk, e = p, 1
        while pk < N:
            exp = (0 if e % 2 else (chi12(p) ** (e // 2) if p > 3 else 0))
            if a[pk] != exp:
                pp.append(pk)
            pk *= p
            e += 1
    return _res(not bad and not pp, "n < 3000", "(114) sum psi_1(n) n^-s = 1/((1+5^-2s)(1+7^-2s)(1-11^-2s)(1-13^-2s)...): multiplicative, psi_1(p^2k) = chi12(p)^k, odd powers 0: %s" % (not bad and not pp))

def ck_115():
    N = 3000
    a = psi_a(3, N)
    bad = mult_check(a, N)
    pp = []
    for p in primes_upto(N - 1):
        pk, e = p, 1
        while pk < N:
            exp = 0 if (e % 2 or p == 2) else (chi4(p) * p) ** (e // 2)
            if a[pk] != exp:
                pp.append(pk)
            pk *= p
            e += 1
    return _res(not bad and not pp, "n < 3000", "(115) sum psi_3(n) n^-s = 1/((1+3^(1-2s))(1-5^(1-2s))(1+7^(1-2s))(1+11^(1-2s))...): multiplicative, psi_3(p^2k) = (chi4(p) p)^k: %s" % (not bad and not pp),)

def ck_116():
    N = 3000
    a1, a3 = psi_a(1, N), psi_a(3, N)
    ok = all(abs(a1[n]) <= 1 for n in range(N)) and all(a3[n] ** 2 <= n for n in range(N))
    return _res(ok, "n < 3000", "(116) |psi_1(n)| <= 1 and |psi_3(n)| <= sqrt n (as psi_3(n)^2 <= n): %s" % ok)

def ck_117():
    N = 3000
    a1, a3 = psi_a(1, N), psi_a(3, N)
    f1 = all(abs(a1[m * m]) == 1 for m in range(1, isqrt(N - 1) + 1) if gcd(m, 6) == 1)
    f3 = all(a3[m * m] ** 2 == m * m for m in range(1, isqrt(N - 1) + 1, 2))
    return _res(f1 and f3, "families m^2 < 3000", "(117) equality for an infinity of n: |psi_1(m^2)| = 1 for every m prime to 6 and |psi_3(m^2)| = m for every odd m (these families are infinite by (112)-(113)): %s" % (f1 and f3))

def two_sq_class(p):
    """p = 1 (mod 12): 'minus' class p = u^2 + (6v)^2, 'plus' class p = u^2 + (6v-3)^2."""
    for b in range(0, isqrt(p) + 1):
        a2 = p - b * b
        a = isqrt(a2)
        if a * a == a2 and b % 2 == 0 and b > 0:
            if b % 3 == 0:
                return "minus"
            if a % 3 == 0:
                return "plus"
    return None

def psi2_pred(n):
    if n % 12 != 1:
        return 0
    val = 1
    for p, e in factor(n).items():
        r = p % 12
        if r == 1:
            cl = two_sq_class(p)
            val *= (e + 1) * ((-1) ** e if cl == "plus" else 1)
        else:
            if e % 2:
                return 0
            val *= (-1) ** (e // 2) if r == 5 else 1
    return val

def ck_118_120():
    N = 3000
    a = psi_a(2, N)
    bad = [n for n in range(1, N) if a[n] != psi2_pred(n)]
    return _res(not bad, "n < 3000", "(118)-(120) psi_2: n = (5^a 7^b 11^c 17^d ...)^2 13^e 37^f 61^g ... gives psi_2(n) = (-1)^(...) (1+a_13)(1+a_37)...; 0 otherwise. "
                "Exact rule confirmed: p = 5 (mod 12): psi_2(p^2k) = (-1)^k; p = 7, 11 (mod 12): +1; p = 1 (mod 12): (1+a) for p = u^2+(6v)^2, (-1)^a(1+a) for p = u^2+(6v-3)^2; bad %s" % bad[:5])

def ck_121_122():
    N = 3000
    a = psi_a(2, N)
    ok = all(abs(a[n]) <= ndiv(n) for n in range(1, N))
    fam = all(abs(a[13 ** k]) == k + 1 for k in range(0, 4) if 13 ** k < N)
    return _res(ok and fam, "n < 3000", "(121) |psi_2(n)| <= d(n): %s; (122) |psi_2(n)| >= 1 infinitely often (e.g. |psi_2(13^k)| = k+1): %s" % (ok, fam))

def ck_123_124():
    N = 3000
    a = psi_a(6, N)
    bad = []
    for n in range(1, N):
        if n % 4 != 1:
            if a[n] != 0:
                bad.append(n)
            continue
        val = 1
        for p, e in factor(n).items():
            if p % 4 == 3:
                if e % 2:
                    val = 0
                    break
                val *= p ** e            # Pi_1 = prod 1/(1 - p^(2-2s))
            else:
                u = next(u for u in range(1, isqrt(p) + 1, 2) if isqrt((p - u * u) // 4) ** 2 * 4 == p - u * u)
                v2 = (p - u * u) // 4
                cp = u * u - 4 * v2
                val *= sum((-1) ** j * comb(e - j, j) * (2 * cp) ** (e - 2 * j) * p ** (2 * j) for j in range(e // 2 + 1))
        if a[n] != val:
            bad.append(n)
    return _res(not bad, "n < 3000", "(123)-(124) psi_6 (x prod(1-x^4n)^6): Pi_1 = prod_{p=3 mod 4} 1/(1-p^(2-2s)), Pi_2 = prod_{p=1 mod 4} 1/(1 - 2c_p p^-s + p^(2-2s)), "
                "c_p = u^2-(2v)^2, p = u^2+(2v)^2; psi_6(n)/n = prod sin(1+a)theta_p/sin theta_p in exact Chebyshev form; bad %s" % bad[:5])

def ck_125_126():
    N = 3000
    a = psi_a(6, N)
    ok = all(abs(a[n]) <= n * ndiv(n) for n in range(1, N))
    ok2 = all(abs(a[n]) < 2 * n * ndiv(n) for n in range(1, N))
    fam = all(a[9 ** k] == 9 ** k for k in range(4) if 9 ** k < N)
    return _res(ok and fam, "n < 3000", "(125) |psi_6(n)| <= n d(n): %s (and the proved |psi_6(n)| < 2n d(n): %s); (126) |psi_6(n)| >= n infinitely often (psi_6(9^k) = 9^k): %s" % (ok, ok2, fam))

def rep_x2_3y2(p):
    """p = x^2 + 3y^2 with x = 1 (mod 3) (x may be negative)."""
    for y in range(1, isqrt(p // 3) + 1):
        x2 = p - 3 * y * y
        x = isqrt(x2)
        if x * x == x2:
            return (x if x % 3 == 1 else -x), y
    return None

def ck_127():
    N = 3000
    a = psi_a(4, N)
    bad = []
    for n in range(1, N):
        if n % 6 != 1:
            if a[n]:
                bad.append(n)
            continue
        val = 1
        for p, e in factor(n).items():
            if p % 6 == 5:
                if e % 2:
                    val = 0
                    break
                val *= (-p) ** (e // 2)
            else:
                x, y = rep_x2_3y2(p)
                val *= sum((-1) ** j * comb(e - j, j) * (2 * x) ** (e - 2 * j) * p ** j for j in range(e // 2 + 1))
        if a[n] != val:
            bad.append(n)
    return _res(not bad, "n < 3000", "(127) psi_4 (x prod(1-x^6n)^4): n = (5^a 11^b 17^c ...)^2 7^d 13^e 19^f ... gives psi_4(n)/sqrt(n) = (-1)^(a+b+...) prod sin(1+a_p)theta_p/sin theta_p "
                "with 2 sqrt(p) cos theta_p = 2x, p = 3u^2 + x^2, x = 1 +- 3v = 1 (mod 3); 0 otherwise; bad %s" % bad[:5])

def ck_128():
    N = 3000
    a = psi_a(8, N)
    bad = []
    for n in range(1, N):
        if n % 3 != 1:
            if a[n]:
                bad.append(n)
            continue
        val = 1
        for p, e in factor(n).items():
            if p % 3 == 2:
                if e % 2:
                    val = 0
                    break
                val *= (-p ** 3) ** (e // 2)
            else:
                x, y = rep_x2_3y2(p)
                ap = 2 * (x ** 3 - 9 * x * y * y)       # 2 p^(3/2) cos 3 theta_p
                val *= sum((-1) ** j * comb(e - j, j) * ap ** (e - 2 * j) * p ** (3 * j) for j in range(e // 2 + 1))
        if a[n] != val:
            bad.append(n)
    return _res(not bad, "n < 3000", "(128) psi_8 (x prod(1-x^3n)^8): n = (2^a 5^b 11^c ...)^2 7^d 13^e ... gives psi_8(n)/n^(3/2) = (-1)^(...) prod sin 3(1+a_p)theta_p/sin 3theta_p "
                "(theta_p as in (127)); 0 otherwise; bad %s" % bad[:5])

# ---- sections 24-28 : sums of squares
def kappa(s):
    if s % 2 == 0:
        return Fr(2 * s) / ((2 ** s - 1) * abs(bernoulli(s)))
    return Fr(2 ** (s + 1), euler_num(s - 1))

def delta2s(s, n):
    """delta_2s(n), Eisenstein ("divisor") part, from (131)-(134) as reconstructed."""
    if n == 0:
        return Fr(1)
    dv = divisors(n)
    if s == 1:
        return Fr(4 * sum(chi4(d) for d in dv))
    if s % 2 == 0:
        def e(u):
            if u % 2:
                return 1
            if u % 4 == 2:
                return -1 if s % 4 == 0 else 1
            return (2 ** s - 1) if s % 4 == 0 else (1 - 2 ** s)
        return kappa(s) * sum(e(u) * (n // u) ** (s - 1) for u in dv)
    sgn = 1 if s % 4 == 1 else -1
    return kappa(s) * (sum(chi4(u) * (n // u) ** (s - 1) for u in dv) + sgn * Fr(1, 2 ** (s - 1)) * sum(chi4(v) * v ** (s - 1) for v in dv))

_R2S = {}
def r2s(s, N=80):
    key = (s, N)
    if key not in _R2S:
        _R2S[key] = spow(phi_th(N), 2 * s, N)
    return _R2S[key]

def e2s(s, N=80):
    r = r2s(s, N)
    return [Fr(r[n]) - delta2s(s, n) for n in range(N)]

def ck_bern_euler():
    ok = [abs(bernoulli(k)) for k in (2, 4, 6, 8)] == [Fr(1, 6), Fr(1, 30), Fr(1, 42), Fr(1, 30)] and \
        [euler_num(k) for k in (0, 2, 4, 6, 8)] == [1, 1, 5, 61, 1385]
    return _res(ok, "first values", "Bernoulli 1/6, 1/30, 1/42, 1/30 and Euler 1, 1, 5, 61, 1385 as listed in section 24: %s" % ok)

def ck_135():
    bad = []
    for s in (2, 6, 10, 14):
        for n in range(1, 200):
            lhs = (2 ** s - 1) * abs(bernoulli(s)) * delta2s(s, n)
            rhs = 2 * s * (sigma(s - 1, n) - (2 ** s * sigma(s - 1, n // 4) if n % 4 == 0 else 0))
            if lhs != rhs:
                bad.append((s, n))
    return _res(not bad, "s in {2,6,10,14}, n < 200", "(135) s+2 a multiple of 4: (2^s - 1) B_s delta_2s(n) = 2s{sigma_(s-1)(n) - 2^s sigma_(s-1)(n/4)} exactly (with factor 2s; the OCR shows 's'); bad %s" % bad[:3])

def ck_137():
    N = 80
    bad = [(s, n) for s in range(1, 5) for n in range(N) if e2s(s, N)[n] != 0]
    return _res(not bad, "s = 1..4, n < 80", "(137) e_2s(n) = 0 for s = 1, 2, 3, 4 (r_2s = delta_2s for 2, 4, 6, 8 squares); bad %s" % bad[:3])

def ck_139():
    rows = []
    for s in range(3, 9):
        vals = [delta2s(s, n) / Fr(n) ** (s - 1) for n in range(1, 400)]
        rows.append((s, "min %s, max %s" % (_short(min(vals)), _short(max(vals)))))
    return _res(None, "s = 3..8, n < 400", "(139) H n^(s-1) < delta_2s(n) < K n^(s-1): exact extrema of delta_2s(n)/n^(s-1) %s (positive and bounded on the range)" % rows)

def ck_140_order():
    rows = []
    for s in range(5, 10):
        e = e2s(s, 80)
        mx = max(abs(e[n]) / delta2s(s, n) for n in range(40, 80))
        rows.append((2 * s, _short(mx)))
    return _res(None, "s = 5..9, 40 <= n < 80", "(138)/(140) e_2s = o(delta_2s): exact max |e/delta| %s (decreasing evidence; asymptotic not finitely provable)" % rows)

def ck_141_144():
    rows = []
    for s in range(5, 10):
        e = e2s(s, 80)
        lo, hi = order_profile(e, s - 1, 2)
        rows.append((2 * s, "max e^2/n^(s-1) halves %s, %s" % (_short(lo), _short(hi))))
    return _res(None, "s = 5..9, n < 80", "(141)-(144),(151)-(154): e_2s(n) of exact order n^((s-1)/2) (times divisor-type factors): %s (not finitely provable)" % rows)

def etaprod(a, b, N):
    """Ramanujan's f^a(-q) f^b(q^2) with the power of q taken sign-free: q^((a+2b)/24) prod(1-(-q)^n)^a prod(1-q^2n)^b."""
    tot = a + 2 * b
    assert tot % 24 == 0
    A = [x * (-1) ** i for i, x in enumerate(etapow(a, N))]
    return shift(smul(A, etapow(b, N, 2), N), tot // 24, N)

TABLE6 = [  # (2s, denominator, [(coefficient_exact, (a,b))], OCR coefficients)
    (10, 5, [(32, (-4, 14))], [16]), (12, 1, [(16, (0, 12))], [8]), (14, 61, [(1456, (4, 10))], [728]),
    (16, 17, [(512, (8, 8))], [256]), (18, 1385, [(48832, (12, 6)), (-512, (-12, 30))], [24416, -286]),
    (20, 31, [(1232, (16, 4)), (-256, (-8, 28))], [616, -128]), (22, 50521, [(2218832, (20, 2)), (-1889536, (-4, 26))], [1103272, -821888]),
    (24, 691, [(33152, (24, 0)), (-65536, (0, 24))], [16576, -32768]),
]

def ck_table6(i):
    w, den, terms, ocr = TABLE6[i]
    def f():
        N = 60
        e = e2s(w // 2, N)
        rhs = [Fr(0)] * N
        for cc, (a, b) in terms:
            X = etaprod(a, b, N)
            for k in range(N):
                rhs[k] += Fr(cc, den) * X[k]
        shape_ok = e == rhs
        printed = [Fr(0)] * N
        for o, (cc, (a, b)) in zip(ocr, terms):
            X = etaprod(a, b, N)
            for k in range(N):
                printed[k] += Fr(o, den) * X[k]
        printed_ok = e == printed
        ratio = [Fr(cc, o) for (cc, _), o in zip(terms, ocr)]
        return _res(printed_ok, "q^0..q^59",
                    "as printed (OCR coefficients %s): %s. The exact identity is %d f_%d(q) = %s: %s; exact/printed coefficient ratios %s "
                    "(2 = a uniform factor 2 against the definition (145) of f_2s)"
                    % (ocr, printed_ok, den, w, " + ".join("%d f^%d(-q) f^%d(q^2)" % (cc, a, b) for cc, (a, b) in terms), shape_ok, [str(x) for x in ratio]))
    return f

def ck_table6_shape():
    res = [ck_table6(i)()["detail"] for i in range(len(TABLE6))]
    ok = all(": True; exact/printed" in d for d in res)
    return _res(ok, "2s = 10..24, q^0..q^59", "e_2s is exactly a combination of the eta products f^a(-q) f^b(q^2) of Table VI for every 2s = 10..24: %s" % ok)

def ck_table6_1():
    return ck_137()

def ck_148():
    N = 200
    e = e2s(12, N)
    t = tau_list()
    ok = all(Fr(691, 128) * e[n] == 259 * (-1) ** (n - 1) * t[n] - 512 * (t[n // 2] if n % 2 == 0 else 0) for n in range(1, N))
    ok64 = all(Fr(691, 64) * e[n] == 259 * (-1) ** (n - 1) * t[n] - 512 * (t[n // 2] if n % 2 == 0 else 0) for n in range(1, N))
    return _res(ok, "n < 200", "(148)/(163) (691/128) e_24(n) = 259(-1)^(n-1) tau(n) - 512 tau(n/2) exactly: %s; with 691/64 (the normalisation of the OCR'd Table VI) it fails: %s" % (ok, not ok64))

_NES = {}
def norm_eseries(w, N):
    if (w, N) in _NES:
        return _NES[(w, N)]
    e = e2s(w // 2, N)
    a = [x / e[1] for x in e]
    assert all(x.denominator == 1 for x in a)
    _NES[(w, N)] = [int(x) for x in a]
    return _NES[(w, N)]

def ck_155_156():
    N = 600
    a = norm_eseries(10, N)
    bad = []
    for n in range(1, N):
        val = 1
        for p, ex in factor(n).items():
            if p == 2:
                val *= (-4) ** ex
            elif p % 4 == 3:
                if ex % 2:
                    val = 0
                    break
                val *= p ** (2 * ex)          # Pi_1 = prod 1/(1 - p^(4-2s))
            else:
                g = next(x for x in range(1, isqrt(p) + 1) if isqrt(p - x * x) ** 2 == p - x * x)
                h = isqrt(p - g * g)
                # (g + h i)^4 real part; also = u^2 - (4v)^2 with u^2 + (4v)^2 = p^2
                cp = g ** 4 - 6 * g * g * h * h + h ** 4
                u, v4 = abs(g * g - h * h), 2 * g * h
                assert v4 % 4 == 0 and u * u + v4 * v4 == p * p and cp == u * u - v4 * v4
                val *= sum((-1) ** j * comb(ex - j, j) * (2 * cp) ** (ex - 2 * j) * p ** (4 * j) for j in range(ex // 2 + 1))
        if a[n] != val:
            bad.append(n)
    return _res(not bad, "n < 600", "(155)-(156) e_10(n)/e_10(1): Euler factor 1/(1+2^(2-s)) at 2, 1/(1-p^(4-2s)) for p = 3 (mod 4), 1/(1 - 2c_p p^-s + p^(4-2s)) for p = 1 (mod 4) "
                "with c_p = u^2 - (4v)^2, u^2 + (4v)^2 = p^2; closed form with sin 4(1+a)theta_p / sin 4theta_p (tan theta_p = v/u, u^2+v^2 = p); bad %s" % bad[:5])

def ck_157_158():
    N = 600
    a = norm_eseries(10, N)
    ok = all(a[n] ** 2 <= n ** 4 * ndiv(n) ** 2 for n in range(1, N))
    fam = all(abs(a[9 ** k]) == 81 ** k for k in range(3) if 9 ** k < N)
    return _res(ok and fam, "n < 600", "(157) |e_10(n)| <= e_10(1) n^2 d(n): %s; (158) |e_10(n)| >= e_10(1) n^2 infinitely often (n = 9^k): %s" % (ok, fam))

def ck_159_160():
    N = 600
    a = norm_eseries(12, N)
    ps = [p for p in primes_upto(N - 1) if p > 2]
    bad = hecke_ok(a, 6, ps, N)
    cp = all(a[p] ** 2 <= 4 * p ** 5 for p in ps)
    bd = all(a[n] ** 2 <= n ** 5 * ndiv(n) ** 2 for n in range(1, N))
    ev = all(a[n] == 0 for n in range(2, N, 2))
    return _res(not bad and cp and bd and ev, "n < 600", "(159) e_12(n)/e_12(1) = coefficient of f^12(q^2): Euler product prod_{p odd} 1/(1 - 2c_p p^-s + p^(5-2s)), c_p^2 <= p^5: %s %s; "
                "(160) |e_12(n)| <= e_12(1) n^(5/2) d(n): %s; e_12(even) = 0: %s" % (not bad, cp, bd, ev))

def ck_161_162():
    N = 600
    a = norm_eseries(16, N)
    ps = [p for p in primes_upto(N - 1) if p > 2]
    bad = hecke_ok(a, 8, ps, N)
    two = all(a[2 ** k] == -(-8) ** k for k in range(1, 9) if 2 ** k < N)   # factor (1+2^(4-s))/(1+2^(3-s))
    cp = all(a[p] ** 2 <= 4 * p ** 7 for p in ps)
    bd = all(a[n] ** 2 <= n ** 7 * ndiv(n) ** 2 for n in range(1, N))
    mult = not mult_check(a, N)
    return _res(not bad and two and cp and bd and mult, "n < 600", "(161) e_16(n)/e_16(1): factor (1+2^(4-s))/(1+2^(3-s)) at 2 (a(2^k) = -(-8)^k): %s; prod_{p odd} 1/(1 - 2c_p p^-s + p^(7-2s)), c_p^2 <= p^7: %s %s; "
                "(162) |e_16(n)| <= e_16(1) n^(7/2) d(n): %s" % (two, not bad and mult, cp, bd))

def ck_164():
    return ck_105()

def ck_none(reason):
    return lambda: _res(None, "no exact check", reason)

def ck_glaisher():
    return ck_omega()

# =============================================================== SEQUENCES
SEQUENCES = {
    "P18-tau": (lambda n: tau(n), NT),
    "P18-Omega (f^12(x^2))": (lambda n: psi_a(12, 600)[n], 600),
}
for _k in (1, 3, 5, 7, 9, 11, 13):
    SEQUENCES["P18-sigma_%d" % _k] = ((lambda k: (lambda n: sigma(k, n) if n else 0))(_k), 300)
for _a in (1, 2, 3, 4, 6, 8, 12):
    SEQUENCES["P18-psi_%d" % _a] = ((lambda a: (lambda n: psi_a(a, 2000)[n]))(_a), 2000)
for _w in (10, 14, 16, 18, 20, 24):
    SEQUENCES["P18-E_norm r+s=%d" % _w] = ((lambda w: (lambda n: normE(w)[n]))(_w), NE)
for _s in range(1, 13):
    SEQUENCES["P18-r_%d" % (2 * _s)] = ((lambda s: (lambda n: r2s(s, 80)[n]))(_s), 80)
SEQUENCES["P18-conv sigma1*sigma1"] = (lambda n: sum(sigma(1, k) * sigma(1, n - k) for k in range(1, n)), 300)
SEQUENCES["P18-sigma1(2n+1)"] = (lambda n: sigma(1, 2 * n + 1), 300)
SEQUENCES["P18-sigma5(2n+1)"] = (lambda n: sigma(5, 2 * n + 1), 300)
SEQUENCES["P18-e10_norm"] = (lambda n: norm_eseries(10, 600)[n], 600)
SEQUENCES["P18-e16_norm"] = (lambda n: norm_eseries(16, 600)[n], 600)
_DQR = []
def _dqr(n):
    if not _DQR:
        _DQR.append(sadd((1, spow(PQR("Q"), 3)), (-1, smul(PQR("R"), PQR("R")))))
    return _DQR[0][n]
SEQUENCES["P18-Q^3-R^2"] = (_dqr, NQ)

# ================================================================= CATALOG
OCR = "OCR garbled; reconstructed from the surrounding text and the paper's own derivation; confirmed by the exact check."
CAT = []
def E(page, where, stmt, kind, status, conv, core, check, reason="", tnote="", seq=None, mod=None):
    CAT.append(dict(page=page, where=where, stmt=stmt, kind=kind, status=status, conv=conv, core=core,
                    check=check, reason=reason, tnote=tnote, seq=seq, mod=mod or []))

ASYM = "an O-, o- or Omega-statement about growth; no finite computation proves it"
E("136", "section 1", "sigma_s(n) = sum of s-th powers of the divisors of n; sigma_s(0) = zeta(-s)/2",
  "definition", "definition", "full", "rational sigma_s(0) = -B_(s+1)/(2(s+1)) for odd s, matching the constants of P, Q, R and Table I", ck_sig0, seq="P18-sigma_1,P18-sigma_3,P18-sigma_5,P18-sigma_7,P18-sigma_9,P18-sigma_11,P18-sigma_13", tnote="OCR 'sigma_s(0) = i?(-s)' read as zeta(-s)/2; confirmed by the constants of Table I.")
E("136", "section 1, (1)", "Sigma_{r,s}(n) = sigma_r(0)sigma_s(n) + sigma_r(1)sigma_s(n-1) + ... + sigma_r(n)sigma_s(0)",
  "definition", "definition", "full", "exact rational convolution", ck_def_Sigma, seq="P18-conv sigma1*sigma1")
E("136", "section 1, (2)", "Sigma_{r,s}(n) = [Gamma(r+1)Gamma(s+1)zeta(r+1)zeta(s+1)/(Gamma(r+s+2)zeta(r+s+2))] sigma_{r+s+1}(n) + [(zeta(1-r)+zeta(1-s))/(r+s)] n sigma_{r+s-1}(n) + O{n^(2/3(r+s+1))}, r, s positive odd integers",
  "asymptotic", "proved in the paper", "partial", "exact E_{r,s}(n) = Sigma - A sigma - B n sigma with rational A, B; growth ratios computed exactly", ck_err_23, reason=ASYM, tnote=OCR)
E("136", "section 1", "no error term in (2) in the nine cases (r,s) = (1,1),(1,3),(1,5),(1,7),(1,11),(3,3),(3,5),(3,9),(5,7); for other r, s other arithmetical functions are involved",
  "identity", "proved in the paper", "full", "E_{r,s}(n) = 0 exactly for n < 300 in the nine cases; nonzero for every other odd pair with r+s <= 26", ck_nine)
E("136", "section 1, (3)-(4)", "it appears probable that the error is O{n^(1/2(r+s+1+eps))} and not O{n^(1/2(r+s+1))}",
  "conjecture", "conjectured", "partial", "certified exact inequality |E(n)/E(1)| <= n^((r+s+1)/2) d(n) and the Hecke relations, for r+s in {10,14,16,18,20,24}", ck_conj_family(bound_only=True), reason="growth conjecture for all r, s; the exact Deligne-type inequality is checked where E is a single eigen-sequence", tnote=OCR)
E("136", "section 1, (5)", "the error is O{n^(...)(r+s+1)} if r+s is of the form 6m (exponent illegible)",
  "asymptotic", "proved in the paper", "partial", "the stronger certified inequality of (109)", ck_order_family("(5)"), reason=ASYM, tnote="Exponent illegible in the OCR.")
E("136", "section 1, (6)", "the error is O{n^(...)(r+s+1)} if r+s is of the form 6m+4 (exponent illegible)",
  "asymptotic", "proved in the paper", "partial", "as (5)", ck_order_family("(6)"), reason=ASYM, tnote="Exponent illegible in the OCR.")
E("136", "section 1, (7)", "the error is not of the form o{n^(1/2(r+s))}",
  "asymptotic", "proved in the paper", "partial", "exact maxima of (E/E(1))^2 / n^(r+s)", ck_91, reason=ASYM, tnote=OCR)
E("137", "section 1, (8)", "if r and s are positive odd integers, Sigma_{r,s}(n) ~ [Gamma(r+1)Gamma(s+1)zeta(r+1)zeta(s+1)/(Gamma(r+s+2)zeta(r+s+2))] sigma_{r+s+1}(n); very likely true for all positive r and s",
  "asymptotic", "proved in the paper", "partial", "exact relative errors |Sigma/(A sigma) - 1|", ck_8, reason=ASYM + "; for non-odd r, s the constant involves irrational zeta values")
E("137", "section 2", "if Sigma_{r,s}(n)/sigma_{r+s+1}(n) tends to a limit, the limit must be Gamma(r+1)Gamma(s+1)zeta(r+1)zeta(s+1)/(Gamma(r+s+2)zeta(r+s+2)) (via sum sigma_r(n)x^n ~ Gamma(r+1)zeta(r+1)/(1-x)^(r+1) as x -> 1)",
  "asymptotic", "proved in the paper", "partial", "as (8)", ck_8, reason=ASYM)
E("137", "section 3, (9)", "sigma_r(1) + sigma_r(2) + ... + sigma_r(n) = u_n + u_[n/2] + u_[n/3] + ..., u_t = 1^r + 2^r + ... + t^r",
  "identity", "stated without proof", "full", "exact integers", ck_9, tnote=OCR)
E("137", "section 3, (10)", "sigma_r(1) + ... + sigma_r(n) = zeta(r+1) n^(r+1)/(r+1) + O(n^r)",
  "asymptotic", "proved in the paper", "partial", "explicit error bound 2(r+1)/r n^r with a certified rational enclosure of zeta(r+1), r = 2..4", ck_10, reason="O-statement with an irrational constant; an explicit certified bound is checked on a range", tnote=OCR)
E("137", "section 3, (11)", "sigma_r(1)(n-1)^s + sigma_r(2)(n-2)^s + ... + sigma_r(n-1)1^s = [Gamma(r+1)Gamma(s+1)/Gamma(r+s+2)] zeta(r+1) n^(r+s+1) + O(n^(r+s)), r > 0, s > 0",
  "asymptotic", "proved in the paper", "partial", "exact left side vs certified zeta enclosure", ck_11, reason=ASYM, tnote=OCR)
E("137", "section 3, (12)", "sigma_s(n) >= n^s and sigma_s(n) < n^s(1^-s + 2^-s + ...) = n^s zeta(s); hence bounds for Sigma_{r,s}(n)",
  "inequality", "proved in the paper", "full", "exact inequalities with a certified lower bound for zeta(s)", ck_12, tnote=OCR)
E("138", "section 3", "n^-(r+s+1) sigma_{r+s+1}(n) oscillates between 1 and zeta(r+s+1), assuming values as near as we please to either; the limits of indetermination of Sigma_{r,s}(n)/n^(r+s+1) are A and A zeta(r+s+1)",
  "asymptotic", "proved in the paper", "partial", "exact values 1 + p^-k at primes and the lower bound sum_{m<=30} m^-k at lcm(1..30)", ck_13, reason="limit statement")
E("138", "section 3", "zeta(r+1) < zeta(r+1)zeta(s+1)/zeta(r+s+2) < zeta(r+1)zeta(s+1)zeta(r+s+1)/zeta(r+s+2)",
  "inequality", "stated without proof", "partial", "termwise comparison of the Dirichlet series", ck_15, reason="irrational quantities; the exact termwise comparison is what is checked", tnote=OCR)
E("138-139", "section 4, (17)", "(1/4 cot 1/2 t + x/(1-x) sin t + x^2/(1-x^2) sin 2t + ...)^2 = (1/4 cot 1/2 t)^2 + x/(1-x)^2 cos t + x^2/(1-x^2)^2 cos 2t + ... + 1/2{x/(1-x)(1-cos t) + 2x^2/(1-x^2)(1-cos 2t) + ...}",
  "identity", "proved in the paper", "full", "coefficientwise in t (to t^12) and x (to x^39), exact Fractions", ck_17, tnote=OCR)
E("139", "section 4", "cot^2 1/2 t (1 - cos nt) = (2n-1) + 4(n-1)cos t + 4(n-2)cos 2t + ... + 4cos(n-1)t + cos nt",
  "identity", "stated without proof", "full", "polynomial identity in cos t via Chebyshev polynomials, n <= 29", ck_cot2, tnote=OCR)
E("139", "section 4, (18)", "a second squared trigonometric series identity (from the cot^2 equation)",
  "identity", "proved in the paper", "none", "", ck_none("equation body lost in the OCR"), reason="equation body illegible; not reconstructed")
E("140", "section 4, (19)", "an identity in which 1, 2, 4, 5, ... are the natural numbers without the multiples of 3",
  "identity", "proved in the paper", "none", "", ck_none("equation body lost in the OCR"), reason="equation body illegible; not reconstructed")
E("140", "section 4, (20)", "an identity in which 1, 2, 3, 5, ... are the natural numbers without the multiples of 4",
  "identity", "proved in the paper", "none", "", ck_none("equation body lost in the OCR"), reason="equation body illegible; not reconstructed")
E("140", "section 5, (21)-(22)", "equating coefficients of t^n in (21): a recurrence expressing S_(n+1) through products S_a S_(n-a) (n an even integer greater than 2), S_r = sigma_r(0) + 1^r x/(1-x) + 2^r x^2/(1-x^2) + ...",
  "recurrence", "proved in the paper", "full", "the recurrence in the reconstructed form (n+3)(n-4)S_(n+1) = 12 sum a(n-a) C(n,a) S_a S_(n-a), compared exactly including the constant term", ck_22,
  tnote="OCR of (22) garbled ('(n-1)(n+5)/12(n+1)(n+2) ...'); the displayed form is an equivalent exact recurrence derived from the paper's identities, not a transcription.")
E("140", "section 5, (23)-(24)", "Phi_{r,s}(x) = sum m^r n^s x^(mn), so that Phi_{r,s} = Phi_{s,r}; Phi_{0,s} = 1^s x/(1-x) + 2^s x^2/(1-x^2) + ...; Phi_{1,s} = 1^s x/(1-x)^2 + 2^s x^2/(1-x^2)^2 + ...",
  "definition", "definition", "full", "double sums vs divisor sums vs Lambert series", ck_24)
E("140", "section 5, (25)", "P = -24 S_1 = 1 - 24(x/(1-x) + 2x^2/(1-x^2) + ...), Q = 240 S_3 = 1 + 240(1^3 x/(1-x) + ...), R = -504 S_5 = 1 - 504(1^5 x/(1-x) + ...)",
  "definition", "definition", "full", "integer q-series", ck_25)
E("140", "section 5, footnote", "if x = q^2, then Q = (2K/pi)^4 (1 - k^2 + k^4), R = (2K/pi)^6 (1 + k^2)(1 - 2k^2)(1 - k^2/2)",
  "identity", "stated as known", "full", "with 2K/pi = phi(q)^2, k^2 phi^4 = 16q psi(q^2)^4, k'^2 phi^4 = phi(-q)^4 the identities become integer q-series identities", ck_footnote25, tnote=OCR)
for (s, const, cf, poly) in TABLE1:
    E("141", "section 5, Table I", "%d %s %d Phi_{0,%d}(x) = %s" % (const, "+" if cf > 0 else "-", abs(cf), s, polystr(poly)),
      "identity", "proved in the paper", "full", "exact integer q-series to x^%d" % (NQ - 1), ck_table1(TABLE1.index((s, const, cf, poly))), seq="P18-sigma_%d" % s if s <= 13 else None,
      tnote={19: "Coefficient of Q^5 illegible; read as 53361 (= 174611 - 121250); confirmed.",
             25: "OCR prints 392031 for the coefficient of Q^5R; the exact value is 392931 (the constant 657931 = 392931 + 265000 and the exact solve both force it) - OCR digit misreading."}.get(s, ""))
E("141", "section 5, (26)", "zeta(-s)/2 + Phi_{0,s}(x) = sum K_{m,n} Q^m R^n, 4m + 6n = s + 1",
  "identity", "proved in the paper", "full", "exact linear solve and verification of all coefficients, odd s = 3..43", ck_26)
E("141", "section 6, (27)-(28)", "(n+3)/(2(n+1)) S_(n+1) - Phi_{1,n}(x) = nC1 S_1 S_(n-1) + nC3 S_3 S_(n-3) + ... + nC(n-1) S_(n-1) S_1, n a positive even integer",
  "recurrence", "proved in the paper", "full", "exact rational q-series including constant terms", ck_28, tnote=OCR)
for (s, den, poly) in TABLE2:
    E("142", "section 6, Table II", "%d Phi_{1,%d}(x) = %s" % (den, s, polystr(poly)),
      "identity", "proved in the paper", "full", "exact integer q-series", ck_table2(TABLE2.index((s, den, poly))),
      tnote="" if s in (2, 4) else OCR)
E("142", "section 6, (29)", "Phi_{1,s}(x) = sum K_{l,m,n} P^l Q^m R^n, l <= 2, 2l + 4m + 6n = s + 2",
  "identity", "proved in the paper", "full", "exact solve + verification", ck_29, tnote=OCR)
E("142", "section 7, (30)", "x dP/dx = (P^2 - Q)/12, x dQ/dx = (PQ - R)/3, x dR/dx = (PR - Q^2)/2",
  "identity", "proved in the paper", "full", "exact integer q-series", ck_30, tnote=OCR)
E("142", "section 7, (31)", "Phi_{r,s}(x) = (x d/dx)^r Phi_{0,s-r}(x) (r <= s), a polynomial in P, Q, R when s - r is odd",
  "identity", "proved in the paper", "full", "exact", ck_31, tnote="OCR reads 'r + s is even'; the paper's own derivation (Phi_{0,s-r} a polynomial in Q and R) and every entry of Table III need r + s odd.")
for (r, s, den) in TABLE3:
    E("142", "section 7, Table III", "%d Phi_{%d,%d}(x) = %s" % (den, r, s, polystr(table3_poly(r, s, den))),
      "identity", "proved in the paper", "full", "polynomial obtained by applying (30) exactly; verified against the integer q-series", ck_table3(TABLE3.index((r, s, den))),
      tnote="OCR partly garbled; the polynomial is derived exactly with (30) and agrees with every legible term.")
E("143", "section 7, (32)", "Phi_{r,s}(x) = sum K P^l Q^m R^n, l not exceeding the smaller of r and s (plus one), 2l + 4m + 6n = r + s + 1 (r + s odd)",
  "identity", "proved in the paper", "full", "exact solve + verification", ck_32, tnote="OCR '... it exceed the smaller of r and s ... 2l + 4m + 6n =' partly lost; checked with l <= min(r,s)+1 and weight r+s+1 (Table III: Phi_{2,3} has P^3, weight 6).")
E("143", "section 8, (33)", "zeta(-s)/2 + Phi_{0,s}(x) = sum K_{m,n} Q^m R^n, s odd > 1, 4m + 6n = s + 1",
  "identity", "proved in the paper", "full", "as (26)", ck_26)
E("143", "section 8, (34)", "x d/dx (Q^m R^n) = (m/3 + n/2) P Q^m R^n - (m/3) Q^(m-1) R^(n+1) - (n/2) Q^(m+2) R^(n-1)",
  "identity", "proved in the paper", "full", "exact", ck_34, tnote=OCR)
E("143", "section 8, (35)", "Phi_{1,s+1}(x) = (s+1)/12 P {zeta(-s)/2 + Phi_{0,s}(x)} + sum K Q^m R^n, 4m + 6n = s + 3, s odd > 1",
  "identity", "proved in the paper", "full", "exact solve for the K's and verification", ck_35, tnote=OCR)
E("143", "section 8, (36)", "when s = 1: 288 Phi_{1,2}(x) = Q - P^2",
  "identity", "proved in the paper", "full", "as Table II.1", ck_table2(0))
E("143", "section 9, (37)-(38)", "F_{r,s}(x) = {zeta(-r)/2 + Phi_{0,r}}{zeta(-s)/2 + Phi_{0,s}} - [(zeta(1-r)+zeta(1-s))/(r+s)] Phi_{1,r+s} - A_{r,s}{zeta(-r-s-1)/2 + Phi_{0,r+s+1}} = sum K Q^m R^n, 4m + 6n = r + s + 2",
  "identity", "proved in the paper", "full", "exact solve + verification for all odd r <= s, r+s <= 30", ck_38, tnote=OCR)
E("143", "section 9, (39)", "(2 pi)^-s Gamma(s) zeta(s) cos(pi s/2) = zeta(1-s)/2",
  "identity", "stated as known", "partial", "the rational content at even s (Bernoulli numbers), exact", ck_39, reason="functional equation of zeta; only its values at even integers have an exact rational core")
E("143", "section 9, (40)", "F_{r,s}(0) = 0",
  "identity", "proved in the paper", "full", "zeta(-r)zeta(-s)/4 = A_{r,s} zeta(-r-s-1)/2 exactly for odd r, s", ck_40)
E("143", "section 9, (41)", "Q^3 - R^2 is a factor: F_{r,s}(x) = (Q^3 - R^2) sum K Q^m R^n, 4m + 6n = r + s - 10",
  "identity", "proved in the paper", "full", "exact solve + verification", ck_41, tnote=OCR)
E("144", "section 10, (42)", "x d/dx log(Q^3 - R^2) = P",
  "identity", "proved in the paper", "full", "x D' = P D exactly", ck_42)
E("144", "section 10, (43)", "P = x d/dx log[x{(1-x)(1-x^2)(1-x^3)...}^24]",
  "identity", "stated as known", "full", "exact", ck_43)
E("144", "section 10, (44)", "Q^3 - R^2 = 1728 x {(1-x)(1-x^2)(1-x^3)...}^24",
  "identity", "proved in the paper", "full", "exact", ck_44, seq="P18-Q^3-R^2")
E("144", "section 10, (45)-(46)", "{(1-x)(1-x^2)(1-x^3)...}^3 = 1 - 3x + 5x^3 - 7x^6 + 9x^10 - ...; hence Q^3 - R^2 = 1728x(1 - 3x + 5x^3 - 7x^6 + ...)^8",
  "identity", "stated as known", "full", "exact q-series", ck_45)
E("144", "section 10", "the coefficient of x^(nu-1) in 1 - 3x + 5x^3 - ... is numerically less than sqrt(8 nu)",
  "inequality", "proved in the paper", "full", "(2k+1)^2 = 8nu - 7 < 8nu exactly", ck_46b)
E("144", "section 10, (47)", "x(1 + x + x^3 + x^6 + ...)^8 = 1^3 x/(1-x^2) + 2^3 x^2/(1-x^4) + 3^3 x^3/(1-x^6) + ...; the coefficient of x^nu is positive and less than nu^3 zeta(3)",
  "identity", "stated as known", "full", "exact q-series and exact inequality with certified zeta(3) lower bound", ck_47, tnote=OCR)
E("144", "section 10, (48)", "Q^3 - R^2 = sum O(nu^7) x^nu",
  "inequality", "proved in the paper", "full", "his explicit majorant |tau(nu)| <= 4096 nu^4 [x^nu] x psi^8 <= 4096 nu^4 sigma_3(nu) < 8192 nu^7, checked exactly for nu < 2000", ck_48,
  tnote="Exponent illegible ('fo 0(O = 0(,/)'); his argument gives nu^4 x nu^3 = nu^7, consistent with (54).")
E("144", "section 10, (49)", "P(Q^3 - R^2) = sum O(nu^8) x^nu",
  "inequality", "proved in the paper", "full", "exact identity P(Q^3-R^2) = sum 1728 nu tau(nu) x^nu plus the (48) majorant", ck_49)
E("144", "section 10, (50)", "Q(Q^3 - R^2) = sum O(nu^10) x^nu (via (P^2 - Q)(Q^3 - R^2) = sum O(nu^10) x^nu)",
  "asymptotic", "proved in the paper", "partial", "exact coefficient ratios", ck_50_52, reason=ASYM, tnote=OCR)
E("144", "section 10, (51)", "R(Q^3 - R^2) = sum O(nu^12) x^nu",
  "asymptotic", "proved in the paper", "partial", "exact coefficient ratios", ck_50_52, reason=ASYM, tnote=OCR)
E("145", "section 10, (52)", "(Q^3 - R^2) Q^m R^n = sum O(nu^(4m+6n+6)) x^nu (m + n > 0)",
  "asymptotic", "proved in the paper", "partial", "exact coefficient ratios", ck_50_52, reason=ASYM, tnote=OCR)
E("145", "section 11, (53)", "F_{r,s}(x) = 0 when r + s = 2, 4, 6, 8 or 12",
  "identity", "proved in the paper", "full", "as the nine-case check", ck_nine)
E("145", "section 11, (54)", "F_{r,s}(x) = sum O(nu^7) x^nu when r + s = 10",
  "inequality", "proved in the paper", "full", "F = E(1) sum tau(n)x^n exactly and the certified (48) bound", ck_54)
E("145", "section 11, (55)", "F_{r,s}(x) = sum O(nu^(r+s-1)) x^nu when r + s >= 14",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_55, reason=ASYM)
E("145", "section 11, (56)", "Sigma_{r,s}(n) = A_{r,s} sigma_{r+s+1}(n) + [(zeta(1-r)+zeta(1-s))/(r+s)] n sigma_{r+s-1}(n) + E_{r,s}(n), E_{r,s}(n) the coefficient of x^n in F_{r,s}",
  "definition", "proved in the paper", "full", "rational constants and E(0) = 0", ck_56, tnote=OCR)
E("145", "section 11, (57)", "E_{r,s}(n) = 0 (r+s = 2,4,6,8,12); O(n^7) (r+s = 10); O(n^(r+s-1)) (r+s >= 14); since sigma_{r+s+1}(n) is of order n^(r+s+1), Sigma_{r,s}(n) ~ A sigma_{r+s+1}(n) in all cases",
  "asymptotic", "proved in the paper", "partial", "exact parts as (53), (54); growth parts as (55)", ck_55, reason=ASYM, tnote=OCR)
for i, (r, s) in enumerate(NINE):
    A, Bc, L = table4_entry(r, s)
    E("146", "section 11, Table IV", "Sigma_{%d,%d}(n) = (%d sigma_%d(n) %s %d n sigma_%d(n))/%d" % (r, s, A * L, r + s + 1, "-" if Bc * L < 0 else "+", abs(Bc * L), r + s - 1, L) if Bc else
      "Sigma_{%d,%d}(n) = %d sigma_%d(n)/%d" % (r, s, A * L, r + s + 1, L),
      "identity", "proved in the paper", "full", "exact rationals, n < %d" % NE, ck_table4(i), tnote="Table IV is partly garbled in the OCR; entries written from the exact constants of (2) and agree with all legible fragments (e.g. 7sigma_5 - 10n sigma_3, 10 sigma_7 - 21 n sigma_5 over 252, 11 sigma_9/5040).")
E("146", "section 12, (58)", "sigma_1(1)sigma_3(n) + sigma_1(3)sigma_3(n-1) + sigma_1(5)sigma_3(n-2) + ... + sigma_1(2n+1)sigma_3(0) = sigma_5(2n+1)/240",
  "identity", "proved in the paper", "full", "exact rationals, n < 300", ck_58, seq="P18-sigma5(2n+1)", tnote="OCR reads sigma_1 in the second factor and '<7 S (0)'; the second factor is sigma_3 (with sigma_3(0) = 1/240), confirmed by the exact check.")
E("146", "section 12, (59)", "1^5 x/(1-x^2) + 3^5 x^3/(1-x^6) + 5^5 x^5/(1-x^10) + ... = (x/(1-x^2) + 3x^3/(1-x^6) + 5x^5/(1-x^10) + ...)(1 + 240(1^3 x^2/(1-x^2) + 2^3 x^4/(1-x^4) + ...)), provable by elliptic functions or elementary methods",
  "identity", "proved in the paper", "full", "exact q-series", ck_59, tnote="Reconstructed from (58) (OCR illegible); confirmed.")
E("146", "section 13, (60)", "Q = phi^8(q){1 - (kk')^2}, R = phi^12(q)(k'^2 - k^2){1 + 1/2(kk')^2}, Q^3 - R^2 = (27/4) phi^24(q)(kk')^4 (x = q^2), phi(q) = 1 + 2q + 2q^4 + ...",
  "identity", "stated as known", "full", "integer q-series identities in phi(q), phi(-q), psi(q^2)", ck_footnote25, tnote="Third line illegible; read as Q^3 - R^2 = (27/4)phi^24(kk')^4, confirmed exactly.")
E("147", "section 13, (61)", "f(q) = q^(1/24)(1-q)(1-q^2)...: 2^(1/6) f(q) = k^(1/12) k'^(1/3) phi(q), 2^(1/3) f(q^2) = (kk')^(1/6) phi(q), 2^(2/3) f(q^4) = k^(1/3) k'^(1/12) phi(q)",
  "identity", "stated as known", "full", "12th powers as integer q-series identities", ck_61, tnote=OCR)
E("147", "section 13, (62)-(63)", "F_{r,s}(q^2) expressed through phi(q), k, k' and powers of 2 when r+s = 4m+2 (not 2, 6) and r+s = 4m (not 4, 8, 12)",
  "identity", "proved in the paper", "none", "", ck_none("OCR illegible"), reason="equation bodies illegible; their content (F in terms of modular forms) is checked via (41)")
E("147", "section 13, (64)", "f^3(q) = q^(1/8) - 3q^(9/8) + 5q^(25/8) - 7q^(49/8) + ...; f^5(q^2)/f^2(-q) = q^(1/3) - 2q^(4/3) + 4q^(16/3) - 5q^(25/3) + ... (1, 2, 4, 5, ... the natural numbers without multiples of 3); f^5(q)/f^2(q^2) = q^(1/24) - 5q^(25/24) + 7q^(49/24) - 11q^(121/24) + ... (1, 5, 7, 11, ... the odd numbers without multiples of 3)",
  "identity", "stated as known", "full", "exact q-series (second and third series reconstructed as f^5(q^2)/f^2(q) and f^5(q)/f^2(q^2))", ck_64, tnote="Second and third series reconstructed from the surviving descriptions and fragments ('-5q ... +7 ... -11'); the second must be f^5(q^2)/f^2(-q) (with f^2(q) the signs would be +,+,-,-); confirmed exactly.")
E("147-148", "section 13, (65)", "n^(-...)(r+s+2) E_{r,s}(n) is not of higher order than the coefficient of q^(...)n in a product of f's and phi's",
  "asymptotic", "proved in the paper", "none", "", ck_none("OCR illegible; growth statement"), reason="exponents illegible; growth statement")
E("148", "section 13, (66)", "phi(q) + phi(-q) = 2 phi(q^4)",
  "identity", "stated as known", "full", "exact", ck_66)
E("148", "section 13, (67)", "phi^6(q) = sum O(nu^2) q^nu",
  "inequality", "stated as known", "full", "r_6(n) <= 40 n^2 exactly (explicit constant)", ck_67, tnote="OCR '(67) ^(q) = 20(,’) ?’*'; read as phi^6(q) = sum O(nu^2) q^nu (as in section 27).")
E("148", "section 13, (68)", "f^A(q) phi^B(q^?) phi^C(q^?) = sum O{nu^((A+B+C)/4 - 1 + ...)} q^nu when one of A, B exceeds 5",
  "asymptotic", "proved in the paper", "none", "", ck_none("OCR illegible"), reason="exponents illegible")
E("148", "section 13, (69)", "E_{r,s}(n) = O{n^(r+s-1-...)} if r + s > 14 (agrees with E = O(n^7) for r + s = 10)",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_order_family("(69)"), reason=ASYM, tnote="Exponent illegible.")
E("148", "section 13, (70)-(73)", "in all cases E_{r,s}(n) = O{n^(2/3(r+s+1))}; for r+s of the form 6m and 6m+4 the sharper forms (5), (6)",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_order_family("(70)-(73)"), reason=ASYM)
E("148-149", "section 14, (74)-(76)", "theta-function transformation: q' = e^(2pi i (c+d tau)/(a+b tau)), product formula for theta_1 and its logarithmic expansion",
  "identity", "stated as known", "none", "", ck_none("modular transformation at complex tau"), reason="values at complex tau; the q-expansion content is checked in (30), (44)")
E("149", "section 14, (77)-(80)", "equating coefficients: (a + b tau)^(s+1){zeta(-s)/2 + Phi_{0,s}(q)} = zeta(-s)/2 + Phi_{0,s}(q'), s odd > 1; in particular the transformations of Q and R",
  "identity", "proved in the paper", "none", "", ck_none("modular transformation"), reason="transformation law at complex tau; its algebraic shadow (Phi_{0,s} polynomial in Q, R) is checked in (26)")
E("149", "section 14, (81)-(83)", "(a + b tau)^(r+s+2) F_{r,s}(q) = F_{r,s}(q'); F_{r,s}(q) = sum E_{r,s}(n) q^n",
  "identity", "proved in the paper", "none", "", ck_none("modular transformation"), reason="transformation law; F = sum E q^n is checked in (56)")
E("150", "section 14, (84)", "E_{r,s}(1) = (zeta(1-r)+zeta(1-s))/(r+s) ... != 0 if r + s is not 2, 4, 6, 8 or 12",
  "inequality", "proved in the paper", "full", "E(1) = sigma_r(0) + sigma_s(0) - B - A exactly, zero exactly in the five excluded cases", ck_84, tnote=OCR)
E("150-151", "section 15, (85)-(90)", "continued-fraction (Hardy-Littlewood) argument: |a + b tau| = 1/q'_(n+1), bounds (87)-(89), and |sum E_{r,s}(n) q^n| > K(1-t)^-(r+s+1)... for an infinity of t",
  "inequality", "proved in the paper", "none", "", ck_none("Diophantine-analytic proof steps"), reason="analytic proof machinery with irrational u")
E("151", "section 15, (91)", "the error term in Sigma_{r,s}(n) is not of the form o{n^(1/2(r+s))}",
  "asymptotic", "proved in the paper", "partial", "exact maxima of (E/E(1))^2/n^(r+s)", ck_91, reason=ASYM)
E("151", "section 16, (92)", "sum tau(n) x^n = x{(1-x)(1-x^2)(1-x^3)...}^24",
  "definition", "definition", "full", "integer q-series", ck_92, seq="P18-tau")
E("151-152", "section 16", "E_{r,s} = 0 for r+s = 2,4,6,8,12; the simplest other arithmetical function is tau(n); these cases arise when r + s is 10, 14, 16, 18, 20 or 24, where 1728 sum E x^n/E(1) is (Q^3-R^2) times 1, Q, R, Q^2, QR, Q^2R",
  "identity", "proved in the paper", "full", "exact", ck_93)
E("152", "section 16, (93)", "sum E_{r,s}(n) x^n = E_{r,s}(1) x prod(1-x^n)^24 {1, Q, R, Q^2, QR, Q^2R} for r+s = 10, 14, 16, 18, 20, 24",
  "identity", "proved in the paper", "full", "all odd pairs, exact", ck_93, tnote=OCR)
E("152", "section 16, (94)", "E_{r,s}(n) = E_{r,s}(1) tau(n) if r + s = 10",
  "identity", "proved in the paper", "full", "exact", ck_94)
E("152", "section 16, (95)", "sigma_{r+s-11}(0) E_{r,s}(n) = E_{r,s}(1){sigma_{r+s-11}(0) tau(n) + sigma_{r+s-11}(1) tau(n-1) + ... + sigma_{r+s-11}(n-1) tau(1)} if r + s = 14, 16, 18, 20 or 24",
  "identity", "proved in the paper", "full", "exact", ck_95)
E("152", "section 16, (96)-(97)", "if r + s = r' + s': E_{r,s}(n)E_{r',s'}(1) = E_{r,s}(1)E_{r',s'}(n), and in general E_{r,s}(m)E_{r',s'}(n) = E_{r,s}(n)E_{r',s'}(m)",
  "identity", "proved in the paper", "full", "exact", ck_96_97)
E("152", "section 17, (98)", "sum n tau(n) x^n = P sum tau(n) x^n",
  "identity", "proved in the paper", "full", "exact", ck_98)
E("152", "section 17, (99)", "tau(n) = -24/(n-1) {sigma_1(1) tau(n-1) + sigma_1(2) tau(n-2) + ... + sigma_1(n-1) tau(1)}",
  "recurrence", "proved in the paper", "full", "used to generate tau to n = 1999 (exact division asserted); equals the product", ck_99, seq="P18-tau", tnote=OCR)
E("152", "section 17, (100)", "(n-1)tau(n) - 3(n-10)tau(n-1) + 5(n-28)tau(n-3) - 7(n-55)tau(n-6) + ... to [1/2{1 + sqrt(8n-7)}] terms = 0; 0,1,3,6,... are r(r-1)/2 and 1,10,28,55,... are 1 + 9r(r-1)/2",
  "recurrence", "proved in the paper", "full", "exact, n < 2000", ck_100)
E("153", "section 17, Table V", "values of tau(n), n = 1..30 (e.g. tau(10) = -115920, tau(11) = 534612, ..., tau(30) = -29211840)",
  "table", "proved in the paper", "full", "the 16 legible entries compared exactly", ck_table5, tnote="Entries for n = 1-9, 12, 20-22, 25 are lost in the OCR; the 16 legible ones are compared.")
E("153", "section 18", "E_{r,s}(n) and therefore tau(n) is O(n^7) and not o(n^5) (proved); reason to suppose tau(n) = O(n^(11/2+eps)) and not o(n^(11/2))",
  "asymptotic", "proved in the paper", "partial", "certified |tau(n)| < 8192 n^7 on the range; evidence for the rest", ck_18order, reason=ASYM)
E("153", "section 18, (101)", "sum tau(n)/n^s = 1/(1 - tau(2)2^-s + 2^(11-2s)) . 1/(1 - tau(3)3^-s + 3^(11-2s)) ... (it appears)",
  "conjecture", "conjectured", "full", "equivalent exact statements: tau multiplicative and tau(p^(k+1)) = tau(p)tau(p^k) - p^11 tau(p^(k-1)), n < 2000", ck_101, mod=[])
E("153", "section 18, (102)", "if n = p_1^a_1 ... p_r^a_r then n^(-11/2) tau(n) = prod sin(1+a_i)theta_p / sin theta_p, cos theta_p = 1/2 p^(-11/2) tau(p)",
  "conjecture", "conjectured", "full", "exact Chebyshev (integer) form at prime powers + multiplicativity", ck_102)
E("153", "section 18, (103)", "tau(nn') = tau(n) tau(n') if n and n' are prime to each other",
  "conjecture", "conjectured", "full", "exact", ck_103)
E("153", "section 18, (104)", "{2 tau(p)}... |tau(p)| <= 2 p^(11/2), so that theta_p is real (appears highly probable)",
  "conjecture", "conjectured", "full", "tau(p)^2 < 4 p^11 exactly for p < 2000", ck_104, tnote="OCR '{2t(p)}² «p^{1!}'; read as |tau(p)| <= 2p^(11/2) (the condition for theta_p real).")
E("153", "section 18, (105)", "|tau(n)| <= n^(11/2) d(n)",
  "conjecture", "conjectured", "full", "tau(n)^2 <= n^11 d(n)^2 exactly for n < 2000", ck_105)
E("154", "section 18, (106)", "|tau(n)| > n^(11/2) for an infinity of values of n",
  "conjecture", "conjectured", "partial", "exact examples with tau(n)^2 > n^11", ck_106, reason="infinitude not finitely checkable")
E("154", "section 19, (107)", "precisely similar questions arise for psi(n) defined by sum psi(n) x^n = f^a1(x^c1) f^a2(x^c2) ... f^ar(x^cr) under the stated conditions; Glaisher's chi(n), P(n), chi_4(n), Omega(n), Theta(n) are of this type, e.g. sum Omega(n) x^n = f^12(x^2)",
  "conjecture", "stated without proof", "partial", "for the one legible example Omega (f^12(x^2)): exact multiplicativity and Hecke relation of weight 6", ck_omega, seq="P18-Omega (f^12(x^2))",
  reason="the general class and the other four eta-product exponents are illegible in the OCR", tnote="Only 'sum Omega(n) x^n = f^12(x^2)' is legible among Glaisher's examples.")
E("154", "section 20, (108)", "sum E_{r,s}(n)/n^s = E_{r,s}(1) prod 1/(1 - 2c_p p^-s + p^(r+s+1-2s)), c_p <= p^((r+s+1)/2), 2c_p E_{r,s}(1) = E_{r,s}(p) (r+s = 10)",
  "conjecture", "conjectured", "full", "exact Hecke relations and c_p^2 <= p^11 for E/E(1) = tau", ck_108)
E("155", "section 20", "it seems probable that (108) is true also when r + s is 14, 16, 18, 20 or 24",
  "conjecture", "conjectured", "full", "E/E(1) is multiplicative with the weight-(r+s+2) Hecke relation and c_p^2 <= p^(r+s+1), exactly, for every family", ck_conj_family())
E("155", "section 20, (109)", "|E_{r,s}(n)| <= |E_{r,s}(1)| n^((r+s+1)/2) d(n) for all values of n",
  "conjecture", "conjectured", "full", "(E/E(1))^2 <= n^(r+s+1) d(n)^2 exactly, r+s in {10,...,24}", ck_109)
E("155", "section 20, (110)", "|E_{r,s}(n)| > |E_{r,s}(1)| n^((r+s+1)/2) for an infinity of values of n",
  "conjecture", "conjectured", "partial", "exact examples", ck_110, reason="infinitude")
E("155", "section 20, (111)", "E_{r,s}(n) = O{n^((r+s+1)/2 + eps)}, E_{r,s}(n) != o{n^((r+s+1)/2)}; very likely whenever r, s are positive odd integers",
  "conjecture", "conjectured", "partial", "implied by the exact (109) inequality where checked", ck_order_family("(111)"), reason=ASYM)
E("155", "section 21", "psi_a(n): x{(1-x^(24/a))(1-x^(48/a))...}^a = sum psi_a(n) x^n, a a divisor of 24",
  "definition", "definition", "full", "integer q-series", ck_112, seq="P18-psi_1,P18-psi_2,P18-psi_3,P18-psi_4,P18-psi_6,P18-psi_8,P18-psi_12")
E("155", "section 21, (112)", "sum psi_1(n) x^n = x - x^25 - x^49 + x^121 + ..., 1, 5, 7, 11, ... the odd numbers without multiples of 3",
  "identity", "stated as known", "full", "exact", ck_112, mod=[12, 24], tnote=OCR)
E("155", "section 21, (113)", "sum psi_3(n) x^n = x - 3x^9 + 5x^25 - 7x^49 + ...",
  "identity", "stated as known", "full", "exact", ck_113, mod=[8])
E("155", "section 21, (114)", "sum psi_1(n)/n^s = 1/((1+5^-2s)(1+7^-2s)(1-11^-2s)(1-13^-2s)...), primes > 3: those of the forms 12n+5 (and 12n+7) with plus sign, 12n+1 (and 12n+11) minus",
  "identity", "stated as known", "full", "multiplicativity and prime-power values", ck_114, mod=[12])
E("155", "section 21, (115)", "sum psi_3(n)/n^s = 1/((1+3^(1-2s))(1-5^(1-2s))(1+7^(1-2s))(1+11^(1-2s))...), odd primes 4n-1 plus, 4n+1 minus",
  "identity", "stated as known", "full", "multiplicativity and prime-power values", ck_115, mod=[4], tnote="Exponent 1-2s illegible in the OCR; forced by (113) and confirmed.")
E("155", "section 21, (116)", "|psi_1(n)| <= 1, |psi_3(n)| <= sqrt n for all n",
  "inequality", "proved in the paper", "full", "exact (squares)", ck_116)
E("155", "section 21, (117)", "|psi_1(n)| = 1, |psi_3(n)| = sqrt n for an infinity of n",
  "inequality", "proved in the paper", "full", "explicit infinite families checked", ck_117)
E("156", "section 21, (118)", "sum psi_2(n)/n^s = Pi_1 Pi_2, Pi_1 over primes 12n-1, 12n+-5 (plus sign for 12n+5) with p^-2s; Pi_2 over primes 12n+1, p = m^2+(6n-3)^2 plus sign, p = m^2+(6n)^2 minus sign (squared factors)",
  "conjecture", "stated without proof", "full", "exact prime-power rule", ck_118_120, mod=[12], tnote="OCR lists the Pi_1 primes as '12m-1 and 12n+5' but includes 7 among them; the exact rule is: all p = 5, 7, 11 (mod 12), with the plus sign for p = 5 (mod 12).")
E("156", "section 21, (119)", "n = (5^a5 7^a7 11^a11 17^a17 ...)^2 13^a13 37^a37 61^a61 ... gives psi_2(n) = (-1)^(...) (1+a13)(1+a37)(1+a61)...",
  "conjecture", "stated without proof", "full", "exact", ck_118_120)
E("156", "section 21, (120)", "otherwise psi_2(n) = 0",
  "conjecture", "stated without proof", "full", "exact", ck_118_120)
E("156", "section 21, (121)-(122)", "|psi_2(n)| <= d(n) for all n and |psi_2(n)| >= 1 for an infinity of n; these results are easily proved to be actually true",
  "inequality", "proved in the paper", "full", "exact bound and an explicit infinite family", ck_121_122)
E("156", "section 22, (123)", "a = 6: sum psi_6(n)/n^s = Pi_1 Pi_2, Pi_1 = 1/((1-3^(2-2s))(1-7^(2-2s))(1-11^(2-2s))...), primes 4m-1; Pi_2 = 1/((1-2c_5 5^-s + 5^(2-2s))(1-2c_13 13^-s+13^(2-2s))...), c_p = u^2-(2v)^2, p = u^2+(2v)^2",
  "conjecture", "stated without proof", "full", "exact prime-power values", ck_123_124, mod=[4], tnote=OCR)
E("157", "section 22, (124)", "n = (3^a3 7^a7 11^a11 ...)^2 5^a5 13^a13 17^a17 ... gives psi_6(n)/n = prod sin(1+a_p)theta_p/sin theta_p, tan 1/2 theta_p = 2v/u; psi_6(n) = 0 otherwise",
  "conjecture", "stated without proof", "full", "exact Chebyshev form", ck_123_124, tnote=OCR)
E("157", "section 22, (125)-(126)", "|psi_6(n)| <= n d(n) for all n and |psi_6(n)| >= n for an infinity of n; what can be proved is |psi_6(n)| < 2n d(n) and |psi_6(n)| > n infinitely often",
  "conjecture", "conjectured", "full", "exact bound and explicit family", ck_125_126, tnote=OCR)
E("157", "section 23, (127)", "a = 4: n = (5^a5 11^a11 17^a17 ...)^2 7^a7 13^a13 19^a19 ... (primes 6m-1 squared, 6m+1) gives psi_4(n)/sqrt n = (-1)^(...) prod sin(1+a_p)theta_p/sin theta_p, p = 3u^2 + (1 +- 3v)^2; psi_4(n) = 0 otherwise",
  "conjecture", "stated without proof", "full", "exact prime-power rule with 2 sqrt(p) cos theta_p = 2x, x = 1 (mod 3)", ck_127, mod=[6])
E("157", "section 23, (128)", "a = 8: n = (2^a2 5^a5 11^a11 ...)^2 7^a7 13^a13 19^a19 ... gives psi_8(n)/n^(3/2) = (-1)^(...) prod sin 3(1+a_p)theta_p/sin 3theta_p; 0 otherwise",
  "conjecture", "stated without proof", "full", "exact prime-power rule", ck_128, mod=[3, 6])
E("157", "section 24, (129)", "phi^s(q) = 1 + sum r_s(n) q^n, phi(q) = 1 + 2q + 2q^4 + ..., r_s(n) the number of representations of n as a sum of s squares",
  "definition", "definition", "full", "integer q-series", ck_137, seq=",".join("P18-r_%d" % (2 * s) for s in range(1, 13)))
E("158", "section 24, (130)-(134)", "delta_2s(n) defined by Lambert series with Bernoulli numbers (s even) and Euler numbers (s odd); Bernoulli 1/6, 1/30, 1/42, 1/30, ...; Euler 1, 1, 5, 61, 1385, ...",
  "definition", "definition", "full", "the listed numbers and the divisor-sum forms of delta_2s (rational constants)", ck_bern_euler, tnote="The four Lambert-series formulas are largely illegible; delta_2s is implemented from the paper's own later formulas (P21 (11.1)-(11.4)) and confirmed by (137).")
E("158", "section 24, (135)", "when s + 2 is a multiple of 4: (2^s - 1) B_s delta_2s(n) = 2s{sigma_(s-1)(n) - 2^s sigma_(s-1)(n/4)} (sigma(x) = 0 if x is not an integer)",
  "identity", "stated without proof", "full", "exact", ck_135, tnote="OCR shows 's{...}'; the identity holds exactly with the factor 2s (with s it would fail by a factor 2).")
E("158", "section 24, (136)", "r_2s(n) = delta_2s(n) + e_2s(n)",
  "definition", "definition", "full", "exact", ck_137)
E("158", "section 24, (137)", "e_2s(n) = 0 if s = 1, 2, 3, 4",
  "identity", "proved in the paper", "full", "exact for n < 80", ck_137)
E("158", "section 24, (138)", "e_2s(n) = O(n^(s-1-...)) for all positive integral s (exponent partly illegible)",
  "asymptotic", "proved in the paper", "partial", "exact ratios e/delta", ck_140_order, reason=ASYM, tnote="Exponent illegible.")
E("158", "section 24, (139)", "H n^(s-1) < delta_2s(n) < K n^(s-1) if s >= 3, H and K positive constants",
  "inequality", "proved in the paper", "partial", "exact extrema of delta/n^(s-1)", ck_139, reason="existence of constants; checked on a range only")
E("158", "section 24, (140)", "r_2s(n) ~ delta_2s(n) for all positive integral values of s",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_140_order, reason=ASYM)
E("159", "section 24, (141)-(144)", "probably e_2s(n) = O(n^((s-1)/2+eps)) and != o(n^((s-1)/2)) if s >= 5; proved: e_2s(n) = O(n^(s/2...)) if s >= 9 and e_2s(n) != o(n^((s-1)/2)) if s >= 5",
  "conjecture", "conjectured", "partial", "exact ratios e^2/n^(s-1)", ck_141_144, reason=ASYM, tnote="Exponents partly illegible.")
E("159", "section 25, (145)-(147)", "f_2s(q) = sum e_2s(n) q^n = sum{r_2s(n) - delta_2s(n)} q^n can be expressed by phi(q) and f(q) (elliptic functions)",
  "identity", "proved in the paper", "full", "e_2s is an exact combination of the eta products of Table VI", ck_table6_shape, tnote="(146)-(147) bodies illegible; content checked through Table VI.")
E("159", "section 25, Table VI.1", "f_2(q) = 0, f_4(q) = 0, f_6(q) = 0, f_8(q) = 0",
  "identity", "proved in the paper", "full", "exact", ck_137)
for i, (w, den, terms, ocr) in enumerate(TABLE6):
    label = {10: "VI.2", 12: "VI.2", 14: "VI.3", 16: "VI.3", 18: "VI.4", 20: "VI.5", 22: "VI.6", 24: "VI.7"}[w]
    E("159", "section 25, Table %s" % label,
      "%d f_%d(q) = %s (as printed: coefficients %s)" % (den, w, " ".join(("%+d f^%d(-q) f^%d(q^2)" % (o, a, b)) for o, (cc, (a, b)) in zip(ocr, terms)), ocr),
      "identity", "proved in the paper", "full", "exact q-series to q^59 with Ramanujan's f(-q) (q-power taken sign-free)", ck_table6(i),
      tnote="Shape confirmed exactly. Every legible coefficient of the printed table is exactly 1/2 of the coefficient required by the definition (145) of f_2s(q) = sum e_2s(n)q^n; "
            "the eta products themselves are confirmed. Item 4's '286' reads as 256 (OCR 8/5); item 6's coefficients (1103272, 821888) do not match 1/2 of the exact values (1109416, 944768) and may be garbled.")
E("159", "section 25, (148)", "it follows from the last formula of Table VI that (691/?) e_24(n) = 259(-1)^(n-1) tau(n) - 512 tau(n/2), tau(x) = 0 if x is not an integer",
  "identity", "proved in the paper", "full", "exact with the constant 691/128", ck_148, mod=[2],
  tnote="Left constant illegible; the exact identity has 691/128 (with the halved Table VI it would read 691/64, which is false).")
E("159-160", "section 25", "results equivalent to 1-4 of Table VI given by Glaisher; his functions are coefficients of eta products; e_10, e_12, e_16 can be defined by complex divisors; very likely tau(n) is also capable of such a definition",
  "conjecture", "stated without proof", "none", "", ck_none("no exact formulation of 'definition by complex divisors' for tau"), reason="qualitative; the 'complex divisor' (CM) description has no exact finite test for tau")
E("160", "section 26, (149)-(151)", "f_2s(q) expressed as sum phi^a(q) ... with a + b + c = [s/?]; e_2s(n) = O(n^(...)) for all positive integral s",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_141_144, reason=ASYM, tnote="Exponents illegible.")
E("160", "section 27, (152)", "for s >= 9 a slightly more precise result e_2s(n) = O(n^(...)), using phi^6(q) = sum O(nu^2) q^nu",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_141_144, reason=ASYM, tnote="Exponent illegible.")
E("161", "section 27, (153)", "the argument of sections 14-15 gives e_2s(n) != o(n^((s-1)/2))",
  "asymptotic", "proved in the paper", "partial", "exact ratios", ck_141_144, reason=ASYM)
E("161", "section 28, (154)", "there is reason to suppose e_2s(n) = O(n^((s-1)/2+eps)), e_2s(n) != o(n^((s-1)/2)) if s >= 5",
  "conjecture", "conjectured", "partial", "exact ratios", ck_141_144, reason=ASYM)
E("161", "section 28, (155)-(156)", "sum e_10(n)/n^s = e_10(1) (1/(1+2^(2-s))) Pi_1 Pi_2, Pi_1 = prod_{p=3 mod 4} 1/(1-p^(4-2s)), Pi_2 = prod_{p=1 mod 4} 1/(1-2c_p p^-s + p^(4-2s)), c_p = u^2-(4v)^2, u^2+(4v)^2 = p^2; equivalently e_10(n)/(n^2 e_10(1)) = (-1)^a2 prod sin 4(1+a_p)theta_p/sin 4theta_p, tan theta_p = v/u",
  "conjecture", "stated without proof", "full", "exact prime-power values for e_10/e_10(1), n < 600", ck_155_156, mod=[4], seq="P18-e10_norm", tnote=OCR)
E("161", "section 28, (157)-(158)", "|e_10(n)| <= e_10(1) n^2 d(n) for all n and |e_10(n)| >= e_10(1) n^2 for an infinity of n",
  "conjecture", "conjectured", "full", "exact bound; explicit infinite family 9^k", ck_157_158)
E("162", "section 28, (159)-(160)", "sum e_12(n)/n^s = e_12(1) prod_{p odd} 1/(1 - 2c_p p^-s + p^(5-2s)), c_p <= p^(5/2); |e_12(n)| <= e_12(1) n^(5/2) d(n), and > ... infinitely often",
  "conjecture", "conjectured", "full", "exact Hecke relations, c_p^2 <= p^5, and the bound (squares)", ck_159_160, tnote=OCR)
E("162", "section 28, (161)-(162)", "sum e_16(n)/n^s = e_16(1) ((1+2^(4-s))/(1+2^(3-s))) prod_{p odd} 1/(1 - 2c_p p^-s + p^(7-2s)), c_p <= p^(7/2); |e_16(n)| <= e_16(1) n^(7/2) d(n)",
  "conjecture", "conjectured", "full", "exact", ck_161_162, seq="P18-e16_norm", tnote="The factor at 2 is partly illegible ('1 + 2*-''); the exact values e_16(2^k)/e_16(1) = 8, -64, 512, ... = -(-8)^k give (1+2^(4-s))/(1+2^(3-s)).")
E("162", "section 28, (163)-(164)", "2s = 24: (691/?) e_24(n) = (-1)^(n-1) 259 tau(n) - 512 tau(n/2); reasons for |tau(n)| <= n^(11/2) d(n) and |tau(n)| > n^(11/2) infinitely often",
  "conjecture", "conjectured", "full", "as (148) and (105)", ck_148)

def build():
    cat, checks = [], {}
    for i, e in enumerate(CAT, 1):
        rid = "%s-R%03d" % (PAPER, i)
        checks[rid] = e["check"]
        cat.append({
            "id": rid, "paper": PAPER, "paper_title": TITLE, "joint_with_hardy": False,
            "page_1927": e["page"], "where": e["where"], "statement_as_written": e["stmt"],
            "transcription_note": e["tnote"], "kind": e["kind"], "his_status": e["status"],
            "integer_convertible": e["conv"], "exact_core": e["core"], "reason_if_not_full": e["reason"],
            "algorithm": {"module": "algorithms/P18.py", "check": rid, "sequence": e["seq"]},
            "moduli_in_statement": e["mod"],
        })
    return cat, checks

CATALOG, CHECKS = build()

def run_all():
    out = []
    memo = {}
    for e in CATALOG:
        fn = CHECKS[e["id"]]
        if fn not in memo:
            memo[fn] = fn()
        r = memo[fn]
        out.append({"id": e["id"], "holds": r["holds"], "tested": r["tested"], "detail": r["detail"]})
    return out

if __name__ == "__main__":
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
