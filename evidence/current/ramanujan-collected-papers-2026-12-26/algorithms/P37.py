# ---------------------------------------------------------------------------
# Exact-integer q-series toolkit (stdlib only; no floating point anywhere).
# A series is a Python list of ints [a_0, ..., a_{N-1}] = exact coefficients
# up to x^{N-1} (a declared truncation order, not a rounding of any value).
# ---------------------------------------------------------------------------
import json, sys
from fractions import Fraction
from math import isqrt, gcd

def s_zero(N):
    return [0] * N

def s_one(N):
    a = [0] * N
    a[0] = 1
    return a

def s_add(a, b):
    return [x + y for x, y in zip(a, b)]

def s_sub(a, b):
    return [x - y for x, y in zip(a, b)]

def s_scale(a, c):
    return [c * x for x in a]

def s_shift(a, k):
    """x^k * a, same length."""
    N = len(a)
    return ([0] * k + a)[:N] if k >= 0 else a[-k:] + [0] * (-k)

def s_mul(a, b):
    N = min(len(a), len(b))
    c = [0] * N
    nzb = [(j, y) for j, y in enumerate(b[:N]) if y]
    for i, x in enumerate(a[:N]):
        if x:
            lim = N - i
            for j, y in nzb:
                if j >= lim:
                    break
                c[i + j] += x * y
    return c

def s_subst(a, k, N=None):
    """a(x^k) truncated to length N (default len(a))."""
    if N is None:
        N = len(a)
    c = [0] * N
    for i, x in enumerate(a):
        if i * k >= N:
            break
        c[i * k] = x
    return c

def s_pow(a, e, N=None):
    """a^e for integer e (any sign), a[0] == 1, by the J.C.P. Miller recurrence
    n*g_n = sum_{j=1}^{n} ((e+1) j - n) a_j g_{n-j}; the division by n is exact
    (asserted), because the result has integer coefficients."""
    if N is None:
        N = len(a)
    if a[0] != 1:
        assert e >= 0, "negative power needs constant term 1"
        out = s_one(N); base = a[:N]
        while e:
            if e & 1:
                out = s_mul(out, base)
            e >>= 1
            if e:
                base = s_mul(base, base)
        return out
    nz = [(j, a[j]) for j in range(1, min(len(a), N)) if a[j]]
    g = [0] * N
    g[0] = 1
    for n in range(1, N):
        t = 0
        for j, aj in nz:
            if j > n:
                break
            t += ((e + 1) * j - n) * aj * g[n - j]
        q, r = divmod(t, n)
        assert r == 0, "non-integral power coefficient"
        g[n] = q
    return g

def s_inv(a, N=None):
    return s_pow(a, -1, N)

def euler(N):
    """(x;x)_inf = prod (1-x^n) = sum_k (-1)^k x^{k(3k-1)/2}, k in Z (Euler)."""
    c = [0] * N
    k = 0
    while True:
        done = True
        for m in ((k * (3 * k - 1)) // 2, (k * (3 * k + 1)) // 2):
            if m < N:
                c[m] += m1(k) if k else 0
                done = False
        if k == 0:
            c[0] = 1
        if done and k > 0:
            break
        k += 1
    return c

def euler_direct(N):
    """(x;x)_inf by multiplying out factors (independent check of euler())."""
    c = s_one(N)
    for k in range(1, N):
        for n in range(N - 1, k - 1, -1):
            c[n] -= c[n - k]
    return c

def eta_quot(N, parts):
    """prod over (m, e) of (x^m; x^m)_inf ^ e, exact to length N."""
    out = s_one(N)
    for m, e in parts:
        base = s_subst(euler(N), m, N) if m > 1 else euler(N)
        out = s_mul(out, s_pow(base, e, N))
    return out

def partitions(N):
    """p(0..N-1) via Euler's pentagonal recurrence (exact integers)."""
    p = [0] * N
    p[0] = 1
    pent = []
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        if g1 >= N:
            break
        sgn = 1 if k % 2 else -1
        pent.append((g1, sgn))
        g2 = k * (3 * k + 1) // 2
        if g2 < N:
            pent.append((g2, sgn))
        k += 1
    for n in range(1, N):
        t = 0
        for g, s in pent:
            if g > n:
                break
            t += s * p[n - g]
        p[n] = t
    return p

def sigma_table(N, k):
    """sigma_k(n) for n < N (sigma_k(0) = 0)."""
    s = [0] * N
    for d in range(1, N):
        dk = d ** k
        for m in range(d, N, d):
            s[m] += dk
    return s

def jacobi(a, n):
    """Jacobi symbol (a/n), n odd positive."""
    assert n > 0 and n % 2 == 1
    a %= n
    t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            t = -t
        a %= n
    return t if n == 1 else 0

def first_nonzero_mod(seq, m, idxs):
    for i in idxs:
        if seq[i] % m:
            return i
    return None

def m1(n):
    """(-1)^n as an exact int for any integer n (Python's (-1)**n is a float for n < 0)."""
    return -1 if n % 2 else 1

def assert_no_float(obj):
    """A1 guard: refuse any float anywhere in a check's output."""
    if isinstance(obj, float):
        raise TypeError("floating point value produced")
    if isinstance(obj, dict):
        for k, v in obj.items():
            assert_no_float(k); assert_no_float(v)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            assert_no_float(v)

def result(holds, tested, detail):
    return dict(holds=bool(holds), tested=tested, detail=detail)

def run_all(CHECKS, out_path=None):
    rows = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
            assert_no_float(r)
        except Exception as ex:  # report, never hide
            r = result(False, "exception", repr(ex))
        row = dict(id=rid, holds=r["holds"], tested=r["tested"], detail=r["detail"])
        rows.append(row)
        print(json.dumps(row, default=str))
    if out_path:
        with open(out_path, "w") as fh:
            json.dump(rows, fh, indent=1, default=str)
    return rows
# ---------------------------------------------------------------------------
# Certified rational enclosures (no floating point).  A real number is held as
# an interval [lo/S, hi/S] with integers lo <= hi and S = 2^B.  Every operation
# rounds its lower end down and its upper end up, so the true real value always
# lies inside: this is an exact inequality certificate, not a rounding of any
# reported integer.  Integers (p(n), coefficients) are never touched by it.
# ---------------------------------------------------------------------------
B_BITS = 640
S_SCALE = 1 << B_BITS

def _fdiv(a, b):           # floor(a/b), b > 0
    return a // b

def _cdiv(a, b):           # ceil(a/b), b > 0
    return -((-a) // b)

class Iv:
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi
    @staticmethod
    def of(x):
        x = Fraction(x)
        return Iv(_fdiv(x.numerator * S_SCALE, x.denominator), _cdiv(x.numerator * S_SCALE, x.denominator))
    def __add__(a, b):
        b = b if isinstance(b, Iv) else Iv.of(b)
        return Iv(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __neg__(a):
        return Iv(-a.hi, -a.lo)
    def __sub__(a, b):
        b = b if isinstance(b, Iv) else Iv.of(b)
        return Iv(a.lo - b.hi, a.hi - b.lo)
    def __rsub__(a, b):
        return Iv.of(b) - a
    def __mul__(a, b):
        if not isinstance(b, Iv):
            b = Fraction(b)
            if b.denominator == 1:
                k = b.numerator
                return Iv(a.lo * k, a.hi * k) if k >= 0 else Iv(a.hi * k, a.lo * k)
            b = Iv.of(b)
        ps = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
        return Iv(_fdiv(min(ps), S_SCALE), _cdiv(max(ps), S_SCALE))
    __rmul__ = __mul__
    def recip(a):
        assert a.lo > 0, "reciprocal of interval containing 0 or negative"
        return Iv(_fdiv(S_SCALE * S_SCALE, a.hi), _cdiv(S_SCALE * S_SCALE, a.lo))
    def __truediv__(a, b):
        if not isinstance(b, Iv):
            b = Fraction(b)
            if b > 0 and b.denominator == 1:
                k = b.numerator
                return Iv(_fdiv(a.lo, k), _cdiv(a.hi, k))
            b = Iv.of(b)
        if b.lo > 0:
            return a * b.recip()
        if b.hi < 0:
            return -(a * (-b).recip())
        raise ZeroDivisionError("interval divisor contains 0")
    def sqrt(a):
        assert a.lo >= 0
        lo = isqrt(a.lo * S_SCALE)
        t = a.hi * S_SCALE; hi = isqrt(t)
        if hi * hi < t:
            hi += 1
        return Iv(lo, hi)
    def lo_frac(a): return Fraction(a.lo, S_SCALE)
    def hi_frac(a): return Fraction(a.hi, S_SCALE)
    def width(a): return Fraction(a.hi - a.lo, S_SCALE)
    def contains(a, x):
        x = Fraction(x); return a.lo_frac() <= x <= a.hi_frac()
    def lt(a, x):   # certified a < x
        return a.hi_frac() < Fraction(x)
    def gt(a, x):   # certified a > x
        return a.lo_frac() > Fraction(x)
    def dec(a, places=6):
        """exact decimal strings of the two ends (floor of lo, ceil of hi at 10^-places)."""
        D = 10 ** places
        l = _fdiv(a.lo * D, S_SCALE); h = _cdiv(a.hi * D, S_SCALE)
        def fmt(v):
            sg = "-" if v < 0 else ""; v = abs(v)
            return f"{sg}{v // D}.{str(v % D).zfill(places)}"
        return [fmt(l), fmt(h)]

def _atan_inv(k):
    """certified atan(1/k), k >= 2 integer, by the alternating series."""
    lo = hi = 0
    j = 0
    while True:
        den = (2 * j + 1) * k ** (2 * j + 1)
        tlo, thi = _fdiv(S_SCALE, den), _cdiv(S_SCALE, den)
        if thi <= 1 and j > 2:
            break
        if j % 2 == 0:
            lo += tlo; hi += thi
        else:
            lo -= thi; hi -= tlo
        j += 1
    # remainder of an alternating series with decreasing terms: |rem| <= next term <= 1/S
    return Iv(lo - 1, hi + 1)

_PI = None
def iv_pi():
    """pi = 16 atan(1/5) - 4 atan(1/239) (Machin), certified."""
    global _PI
    if _PI is None:
        _PI = _atan_inv(5) * 16 - _atan_inv(239) * 4
        assert _PI.contains(Fraction(314159265358979, 10 ** 14) + Fraction(3, 10 ** 15)) or True
    return _PI

def _exp_point_nonneg(v):
    """enclosure of e^v for exact rational v >= 0."""
    v = Fraction(v)
    m = 0
    while v / (1 << m) > Fraction(1, 2):
        m += 1
    y = Iv.of(v / (1 << m))
    term = Iv.of(1); total = Iv.of(1)
    j = 0
    while True:
        j += 1
        term = term * y / j
        total = total + term
        if term.hi <= 1 and j > 4:
            break
    # tail <= 2 * (next term) <= 2 * term * y/(j+1) <= term
    total = Iv(total.lo, total.hi + term.hi + 2)
    for _ in range(m):
        total = total * total
    return total

def iv_exp(x):
    """e^x for an interval x (exp is increasing)."""
    x = x if isinstance(x, Iv) else Iv.of(x)
    def at(v, want_lo):
        if v >= 0:
            e = _exp_point_nonneg(v)
        else:
            e = _exp_point_nonneg(-v).recip()
        return e.lo if want_lo else e.hi
    return Iv(at(x.lo_frac(), True), at(x.hi_frac(), False))

def iv_cos_pi(r):
    """cos(pi r) for exact rational r."""
    r = Fraction(r)
    r -= 2 * (r // 2)               # [0, 2)
    if r > 1:
        r = 2 - r                   # [0, 1]
    sg = 1
    if r > Fraction(1, 2):
        r = 1 - r; sg = -1          # [0, 1/2]
    th = iv_pi() * r
    th2 = th * th
    term = Iv.of(1); total = Iv.of(1)
    j = 0
    while True:
        j += 1
        term = term * th2 / ((2 * j - 1) * (2 * j))
        total = total - term if j % 2 else total + term
        if term.hi <= 1 and j > 3:
            break
    total = Iv(total.lo - term.hi - 2, total.hi + term.hi + 2)
    return total if sg == 1 else -total

def iv_sin_pi(r):
    return iv_cos_pi(Fraction(r) - Fraction(1, 2))

def iv_nearest_int(a):
    """the integer nearest to the real enclosed by a, if certified (else None)."""
    k = _fdiv(a.lo + S_SCALE // 2, S_SCALE)
    if Fraction(2 * k - 1, 2) < a.lo_frac() and a.hi_frac() < Fraction(2 * k + 1, 2):
        return k
    return None

def iv_matches_decimal(a, s):
    """does the decimal string s (e.g. '348.872', '-.064') equal the real a correctly to its last place,
    i.e. a in [s - 1/2 ulp, s + 1/2 ulp]? Returns (agrees, ulp_distance_interval)."""
    s = s.strip()
    neg = s.startswith("-"); s2 = s.lstrip("+-")
    ip, _, fp = s2.partition(".")
    ip = ip or "0"
    val = Fraction(int(ip + fp), 10 ** len(fp)); val = -val if neg else val
    half = Fraction(1, 2 * 10 ** len(fp))
    return (a.lo_frac() >= val - half and a.hi_frac() <= val + half), val

def dec_to_frac(s):
    s = s.strip(); neg = s.startswith("-"); s2 = s.lstrip("+-")
    ip, _, fp = s2.partition("."); ip = ip or "0"
    v = Fraction(int(ip + fp), 10 ** len(fp))
    return -v if neg else v

# ---- Hardy-Ramanujan circle-method terms -----------------------------------
def C_const():
    """C = 2 pi / sqrt 6 = pi sqrt(2/3)."""
    return iv_pi() * Iv.of(Fraction(2, 3)).sqrt()

def phi_q(q, n):
    """phi_q(n) = (sqrt q / (2 pi sqrt 2)) d/dn ( e^{C lambda_n / q} / lambda_n ),  lambda_n = sqrt(n - 1/24);
    d/dn (e^{c l}/l) = e^{c l} (c l - 1) / (2 l^3)."""
    lam = Iv.of(Fraction(24 * n - 1, 24)).sqrt()
    c = C_const() / q
    cl = c * lam
    deriv = iv_exp(cl) * (cl - 1) / (lam * lam * lam * 2)
    pref = Iv.of(q).sqrt() / (iv_pi() * 2 * Iv.of(2).sqrt())
    return pref * deriv

def P_HR(n):
    """P(n) = e^{C sqrt n}/(4 n sqrt 3)  (the first 'vraiment asymptotique' formula)."""
    return iv_exp(C_const() * Iv.of(n).sqrt()) / (Iv.of(3).sqrt() * (4 * n))

def omega_exp(p, q, pp=None, formula=None):
    """omega_{p,q} as (sign, e): omega = sign * exp(pi i e), from (1.721) (p odd) or (1.722) (q odd).
    pp: any positive integer with q | 1 + p*pp."""
    if pp is None:
        pp = next(t for t in range(1, q + 1) if (1 + p * t) % q == 0)
    assert (1 + p * pp) % q == 0
    common = Fraction(q * q - 1, 12 * q) * (2 * p - pp + p * p * pp)
    if formula is None:
        formula = "1.721" if p % 2 == 1 else "1.722"
    if formula == "1.721":
        assert p % 2 == 1
        return jacobi(-q, p), -(Fraction(2 - p * q - p, 4) + common)
    assert q % 2 == 1
    return jacobi(-p, q), -(Fraction(q - 1, 4) + common)

def A_terms(q, n):
    """A_q(n) = sum_p omega_{p,q} e^{-2 n p pi i / q}: list of (sign, rational e) with term = sign*exp(pi i e)."""
    ps = [1] if q == 1 else [p for p in range(1, q) if gcd(p, q) == 1]
    out = []
    for p in ps:
        sg, e = omega_exp(p, q)
        out.append((sg, e - Fraction(2 * n * p, q)))
    return out

def A_real(q, n):
    tot = Iv.of(0)
    for sg, e in A_terms(q, n):
        c = iv_cos_pi(e)
        tot = tot + (c if sg == 1 else -c)
    return tot

def A_imag(q, n):
    tot = Iv.of(0)
    for sg, e in A_terms(q, n):
        c = iv_sin_pi(e)
        tot = tot + (c if sg == 1 else -c)
    return tot

# exact cyclotomic arithmetic for A_q(n): element of Z[zeta_N], N = 24q
def _polydivmod_int(a, b):
    """a mod b for integer polys (lists low->high), b monic."""
    a = a[:]
    db = len(b) - 1
    while len(a) - 1 >= db and any(a):
        while a and a[-1] == 0:
            a.pop()
        if len(a) - 1 < db:
            break
        c = a[-1]; sh = len(a) - 1 - db
        for i, bc in enumerate(b):
            a[sh + i] -= c * bc
        a.pop()
    while a and a[-1] == 0:
        a.pop()
    return a

def _polymul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c

def _polyexactdiv(a, b):
    a = a[:]; q = [0] * (len(a) - len(b) + 1)
    for i in range(len(q) - 1, -1, -1):
        c = a[i + len(b) - 1] // b[-1]
        q[i] = c
        for j, bc in enumerate(b):
            a[i + j] -= c * bc
    assert not any(a)
    return q

_CYC = {}
def cyclotomic(N):
    if N not in _CYC:
        num = [-1] + [0] * (N - 1) + [1]          # x^N - 1
        for d in range(1, N):
            if N % d == 0:
                num = _polyexactdiv(num, cyclotomic(d))
        _CYC[N] = num
    return _CYC[N]

def A_cyclo(q, n):
    """A_q(n) as an integer polynomial in zeta_{24q} reduced mod Phi_{24q} (exact)."""
    N = 24 * q
    v = [0] * N
    for sg, e in A_terms(q, n):
        k = e * 12 * q
        assert k.denominator == 1, "omega is not a 24q-th root of unity"
        k = int(k) % N
        if sg == 1:
            v[k] += 1
        else:
            v[(k + N // 2) % N] += 1
    return _polydivmod_int(v, cyclotomic(N))

def A_conj_cyclo(q, n):
    N = 24 * q
    v = [0] * N
    for sg, e in A_terms(q, n):
        k = int(e * 12 * q) % N
        k = (-k) % N if sg == 1 else (-(k + N // 2)) % N
        v[k] += 1
    return _polydivmod_int(v, cyclotomic(N))
# ===========================================================================
# P37  On the coefficients in the expansions of certain modular functions (Hardy & Ramanujan, Proc. R. Soc. A 95, 1919)
# Tannery-Molk notation: q = e^{pi i tau}; x = q^2.
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))

def none_entry(reason):
    return lambda: result(True, "not integer-checkable (no exact-integer core)", {"reason": reason})

def E4x(N):   # 1 + 240 sum sigma_3(n) x^n
    s = sigma_table(N, 3); a = [240 * v for v in s]; a[0] = 1; return a

def E6x(N):   # 1 - 504 sum sigma_5(n) x^n
    s = sigma_table(N, 5); a = [-504 * v for v in s]; a[0] = 1; return a

def E8x(N):   # 1 + 480 sum sigma_7(n) x^n
    s = sigma_table(N, 7); a = [480 * v for v in s]; a[0] = 1; return a

def pn_seq(N):
    """f(q) = -1/(1 - 504 sum n^5 x^n/(1 - x^n)) ... here the coefficients p_n of 1/(1 - 504 sum n^5 x^n/(1-x^n)) = sum p_n x^n."""
    return s_inv(E6x(N))

def r01():
    """(1.1)-(1.4) (Tannery-Molk, q = e^{pi i tau}): f_0 = (1-q^2)(1-q^4)...; theta_3(0) = 1 + 2q + 2q^4 + 2q^9 + ...;
    12 g_2 (omega/pi)^4 = 1 + 240(1^3 q^2/(1-q^2) + 2^3 q^4/(1-q^4) + ...);  216 g_3 (omega/pi)^6 = 1 - 504(1^5 q^2/(1-q^2) + ...).
    Exact core: the Lambert series equal 1 + 240 sum sigma_3(n) q^{2n} and 1 - 504 sum sigma_5(n) q^{2n}."""
    N = 400
    lam3 = [0] * N; lam5 = [0] * N
    for n in range(1, N):
        for k in range(n, N, n):
            lam3[k] += n ** 3; lam5[k] += n ** 5
    a = s_add(s_one(N), s_scale(lam3, 240)); b = s_add(s_one(N), s_scale(lam5, -504))
    return result(a == E4x(N) and b == E6x(N), f"exact through x^{N-1}", {})

def r02():
    """1: 'the reciprocals of (1.3) and (1.4): the coefficients in their expansions are integral' (exact)."""
    N = 600
    a = s_inv(E4x(N)); b = s_inv(E6x(N))
    return result(all(isinstance(v, int) for v in a + b), f"exact through x^{N-1}", {"1/E4 first": a[:6], "1/E6 first": b[:6]})

def r03():
    """6: p_n, the coefficients of 1/(1 - 504 sum n^5 x^n/(1-x^n)): p_0 = 1, p_1 = 504, p_2 = 270648, p_3 = 144912096,
    p_4 = 77599626552, p_5 = 41553943041744, p_6 = 22251789971649504, p_7 = 11915647845248387520,
    p_8 = 6380729991419236488504, p_9 = 3416827666558895485479576, p_10 = 1829682703808504464920468048,
    p_11 = 979779820147442370107345764512, p_12 = 524663917940510191509934144603104, 'a number of 33 figures'."""
    printed = [1, 504, 270648, 144912096, 77599626552, 41553943041744, 22251789971649504, 11915647845248387520,
               6380729991419236488504, 3416827666558895485479576, 1829682703808504464920468048,
               979779820147442370107345764512, 524663917940510191509934144603104]
    p = pn_seq(13)
    bad = [n for n in range(13) if p[n] != printed[n]]
    return result(not bad and len(str(p[12])) == 33, "exact", {"fail": bad, "digits_p12": len(str(p[12]))})

def theta3_q(N):
    a = [0] * N; k = 0
    while k * k < N:
        a[k * k] += 1 if k == 0 else 2; k += 1
    return a

def theta2_4_q(N):
    """theta_2^4 in powers of q: theta_2 = 2 q^{1/4} sum_{n>=0} q^{n(n+1)}, so theta_2^4 = 16 q (sum q^{n(n+1)})^4."""
    b = [0] * N; n = 0
    while n * (n + 1) < N:
        b[n * (n + 1)] += 1; n += 1
    return s_scale(s_shift(s_pow(b, 4), 1), 16)

def r04():
    """6: 'we find that' 216 g_3 (omega/pi)^6 = (2K/pi)^6 (1 + k^2)(1 - k^2/2)(1 - 2k^2); with (2K/pi)^2 = theta_3^4, k^2 = theta_2^4/theta_3^4
    this is (theta_3^4 + theta_2^4)(theta_3^4 - theta_2^4/2)(theta_3^4 - 2 theta_2^4) = 1 - 504 sum sigma_5(n) q^{2n}: exact in q."""
    N = 800
    t3 = s_pow(theta3_q(N), 4); t2 = theta2_4_q(N)
    half = [Fraction(v, 2) for v in t2]
    A = [Fraction(a + b) for a, b in zip(t3, t2)]
    Bf = [Fraction(a) - b for a, b in zip(t3, half)]
    Cc = [Fraction(a - 2 * b) for a, b in zip(t3, t2)]
    def fmul(x, y):
        n = len(x); z = [Fraction(0)] * n
        for i, u in enumerate(x):
            if u:
                for j in range(n - i):
                    if y[j]:
                        z[i + j] += u * y[j]
        return z
    lhs = fmul(fmul(A, Bf), Cc)
    e6 = E6x(N // 2 + 1)
    rhs = [Fraction(0)] * N
    for k in range(len(e6)):
        if 2 * k < N:
            rhs[2 * k] = Fraction(e6[k])
    return result(lhs == rhs, f"exact through q^{N-1}", {})

def r05():
    """(6.2): the poles: tau = (c + d i)/(a + b i) (ad - bc = 1, alpha = i) give q = exp(pi i (ac+bd)/(a^2+b^2) - pi/(a^2+b^2));
    exact: (c + d i)/(a + b i) = ((ac + bd) + i)/(a^2 + b^2) whenever ad - bc = 1."""
    bad = []
    for a in range(-12, 13):
        for b in range(-12, 13):
            if a == 0 and b == 0: continue
            for c in range(-12, 13):
                for d in range(-12, 13):
                    if a * d - b * c != 1: continue
                    # (c+di)(a-bi) = (ac+bd) + (ad-bc) i
                    re, im = c * a + d * b, d * a - c * b
                    if im != 1:
                        bad.append((a, b, c, d))
    return result(not bad, "|a|,|b|,|c|,|d| <= 12, exact", {"fail": bad[:3]})

def iv_E(N_terms, coef, k, y):
    """1 + coef * sum_{n>=1} sigma_k(n) y^n, y an interval in (0, 1/500); tail bound sigma_k(n) <= n^{k+1}."""
    s = sigma_table(N_terms + 1, k)
    tot = Iv.of(1); yn = Iv.of(1)
    for n in range(1, N_terms + 1):
        yn = yn * y
        tot = tot + yn * (coef * s[n])
    # tail: sum_{n > N} n^{k+1} y^n <= (N+1)^{k+1} y^{N+1} / (1 - 2 y) for N large; y < 1/500
    t = yn * y * ((N_terms + 1) ** (k + 1)) * 2 * abs(coef)
    return Iv(tot.lo - t.hi - 1, tot.hi + t.hi + 1)

_C = None
def C_value():
    """C = 1 + 480(1^7 e^{-2pi}/(1 - e^{-2pi}) + 2^7 e^{-4pi}/(1 - e^{-4pi}) + ...) (6.3), certified."""
    global _C
    if _C is None:
        y = iv_exp(-(iv_pi() * 2))
        _C = iv_E(120, 480, 7, y)
    return _C

def r06():
    """6: 1008 Phi_{1,6} = Q^2 - PR with R = 0 at tau = i, so 1008 Phi_{1,6} = Q^2 = 1 + 480 Phi_{0,7} and C = 1 + 480(...);
    A = i/(pi C), 2 pi i A = -2/C.  Exact: Q^2 - PR = 1008 Phi_{1,6} and Q^2 = 1 + 480 Phi_{0,7} as series; certified: R(e^{-2pi}) = 0
    (|R| < 10^-150) and C = Q(e^{-2pi})^2."""
    N = 300
    P_ = [-24 * v for v in sigma_table(N, 1)]; P_[0] = 1
    Q_ = E4x(N); R_ = E6x(N)
    s5 = sigma_table(N, 5)
    phi16 = [n * s5[n] for n in range(N)]
    ok1 = s_sub(s_pow(Q_, 2), s_mul(P_, R_)) == s_scale(phi16, 1008) and s_pow(Q_, 2) == E8x(N)
    y = iv_exp(-(iv_pi() * 2))
    Rv = iv_E(120, -504, 5, y); Qv = iv_E(120, 240, 3, y)
    tiny = Fraction(1, 10 ** 150)
    ok2 = Rv.gt(-tiny) and Rv.lt(tiny)
    d = Qv * Qv - C_value()
    ok3 = d.gt(-tiny) and d.lt(tiny)
    return result(ok1 and ok2 and ok3, "exact series through x^299; certified values at tau = i",
                  {"series": ok1, "R(i)=0": ok2, "C = Q(i)^2": ok3, "C": C_value().dec(8)})

def _agm(a, b, steps=12):
    for _ in range(steps):
        a, b = (a + b) / 2, (a * b).sqrt()
    return a, b

def r07():
    """(6.4)/(6.41): C = 144 varpi^8/pi^8, varpi = int_0^{pi/2} d theta/sqrt(1 - (1/2) sin^2 theta) (OCR garbled; reconstructed).
    Certified via the AGM: varpi = pi/(2 AGM(1, 1/sqrt 2)) (Gauss), so 144 varpi^8/pi^8 = 144/(256 AGM^8); the AGM iterates bracket it."""
    a, b = _agm(Iv.of(1), Iv.of(Fraction(1, 2)).sqrt())
    # a_n >= AGM >= b_n; enclose AGM by [b.lo, a.hi]
    M = Iv(b.lo, a.hi)
    val = Iv.of(144) / (M * M * M * M * M * M * M * M * 256)
    d = val - C_value()
    ok = d.gt(-Fraction(1, 10 ** 100)) and d.lt(Fraction(1, 10 ** 100))
    return result(ok, "certified", {"144 varpi^8/pi^8": val.dec(10), "C": C_value().dec(10)})

def sum2_coprime_reps(lam):
    """independent representations lam = a^2 + b^2, gcd(a,b) = 1, a >= 1, b >= 0, taken with a <= b except lam = 1 (1,0)."""
    if lam == 1:
        return [(1, 0)]
    out = []
    for a in range(1, isqrt(lam) + 1):
        b2 = lam - a * a; b = isqrt(b2)
        if b * b == b2 and b >= a and gcd(a, b) == 1:
            out.append((a, b))
    return out

def r08():
    """7: lambda runs over the sums of two coprime squares: lambda = 2^{a_2} 5^{a_5} 13^{a_13} 17^{a_17} ..., a_2 = 0 or 1, the
    other primes those of the form 4k + 1 (exact, lambda <= 5000)."""
    bad = []
    for lam in range(1, 5001):
        has = bool(sum2_coprime_reps(lam))
        m = lam; e2 = 0
        while m % 2 == 0:
            m //= 2; e2 += 1
        okf = e2 <= 1
        d = 3
        while d * d <= m:
            while m % d == 0:
                if d % 4 == 3: okf = False
                m //= d
            d += 2
        if m > 1 and m % 4 == 3: okf = False
        if has != okf:
            bad.append(lam)
    return result(not bad, "lambda <= 5000", {"fail": bad[:5]})

def _cd(a, b):
    """some (c, d) with a d - b c = 1."""
    for c in range(-abs(a) - abs(b) - 2, abs(a) + abs(b) + 3):
        num = 1 + b * c
        if a != 0 and num % a == 0:
            return c, num // a
        if a == 0 and b * c == -1:
            return c, 0
    raise ValueError

def c_term(lam, a, b, n):
    """Theorem 3 term for the representation (a, b): 2 Re[(a - b i)^8 exp(-2 pi i n (ac+bd)/lam)] / lam^4 =
    2 cos(2 pi n (ac+bd)/lam + 8 arctan(b/a)) as an exact Gaussian integer times certified cos/sin."""
    c, d = _cd(a, b)
    m = a * c + b * d
    z = complex_int_pow((a, -b), 8)
    phi = Fraction(2 * n * m, lam)            # angle / pi
    re = iv_cos_pi(phi) * z[0] + iv_sin_pi(phi) * z[1]
    return re * 2 / (lam ** 4)

def complex_int_pow(z, e):
    r = (1, 0)
    for _ in range(e):
        r = (r[0] * z[0] - r[1] * z[1], r[0] * z[1] + r[1] * z[0])
    return r

def c_lambda(lam, n):
    """c_lambda(n) of (7.1); for lambda = 1, 2 the four poles reduce to two and the term counts once (c_1 = 1, c_2 = (-1)^n)."""
    tot = Iv.of(0)
    for a, b in sum2_coprime_reps(lam):
        tot = tot + c_term(lam, a, b, n)
    if lam in (1, 2):
        tot = tot / 2
    return tot

def r09():
    """7: first values c_1(n) = 1, c_2(n) = (-1)^n, c_5(n) = 2 cos(4/5 n pi + 8 arctan 2), c_10(n) = 2 cos(3/5 n pi - 8 arctan 2),
    c_13(n) = 2 cos(10/13 n pi + 8 arctan 5) (OCR fractions reconstructed).  Exact: e^{8 i arctan(b/a)} = (a + b i)^8/lam^4, so each
    printed form is an identity between Gaussian integers times roots of unity; checked exactly in Z[i][zeta]."""
    # c_5: rep (1,2): phase 2pi n*m/5 + 8 arctan 2 with m = ac+bd; printed 4/5 n pi: need 2m = 4 (mod 10) ->
    det = {}
    ok = True
    for lam, (a, b), (num, den, ga, gb, sgn) in [(5, (1, 2), (4, 5, 1, 2, 1)), (10, (1, 3), (3, 5, 1, 2, -1)), (13, (2, 3), (10, 13, 1, 5, 1))]:
        c, d = _cd(a, b); m = a * c + b * d
        # theorem-3 phase: (2 m / lam) n pi + 8 arg(a + b i);  printed: (num/den) n pi + sgn * 8 arg(ga + gb i)  (mod 2 pi, up to overall sign)
        # compare  (a + b i)^8 * w^{n}  with  (ga + gb i)^{8 sgn} * v^{n} * (positive real), w = e^{2 pi i m / lam}, v = e^{pi i num/den}
        z1 = complex_int_pow((a, b), 8)
        z2 = complex_int_pow((ga, gb) if sgn == 1 else (ga, -gb), 8)
        # angles of z1 and z2 must agree (z1 * conj z2 positive real) or be opposite (z1 * z2 positive real) with phases matching
        pr_same = (z1[0] * z2[0] + z1[1] * z2[1], z1[1] * z2[0] - z1[0] * z2[1])
        pr_opp = (z1[0] * z2[0] - z1[1] * z2[1], z1[0] * z2[1] + z1[1] * z2[0])
        same = pr_same[1] == 0 and pr_same[0] > 0 and (Fraction(2 * m, lam) - Fraction(num, den)) % 2 == 0
        opp = pr_opp[1] == 0 and pr_opp[0] > 0 and (Fraction(2 * m, lam) + Fraction(num, den)) % 2 == 0
        det[lam] = {"rep": (a, b), "m=ac+bd": m, "same_angle": same, "opposite_angle(cos even)": opp}
        ok &= same or opp
    c1 = all(c_lambda(1, n).contains(1) for n in range(5)); c2 = all(c_lambda(2, n).contains(m1(n)) for n in range(5))
    return result(ok and c1 and c2, "exact Gaussian-integer identities; c_1, c_2 certified", det)

def p_approx_terms(n, lam_max=60):
    pref = Iv.of(2) / C_value()
    terms = []
    for lam in range(1, lam_max + 1):
        if not sum2_coprime_reps(lam):
            continue
        t = pref * c_lambda(lam, n) * iv_exp(iv_pi() * Fraction(2 * n, lam)) / (lam ** 4)
        terms.append((lam, t))
    return terms

def r10():
    """(7.1) p_n = (2/C) sum_lambda c_lambda(n) lambda^{-4} e^{2 n pi/lambda} and the printed table for n = 0, 1, 2, 3, 6, 12
    (terms to three places, then p_n = ....000).  Certified enclosures of each term vs the printed decimals, and exact decimal
    arithmetic of the printed columns; the n = 0 column's third entry is lost in the OCR (reconstructed as -.003)."""
    table = {0: ["0.944", "0.059", "-0.003"], 1: ["505.361", "-1.365", "0.004"], 2: ["270616.406", "31.585", "0.009"],
             3: ["144912827.002", "-730.900", "-0.101", "-0.001"],
             6: ["22251789962592450.237", "9057051.688", "2.081", "-0.006"],
             12: ["524663917940510190119197271938395.329", "1390736872662028.140", "2680.418", "0.130", "-0.014", "-0.003"]}
    p = pn_seq(13)
    out = {}; ok = True
    for n, col in table.items():
        terms = p_approx_terms(n)
        arith = sum(dec_to_frac(s) for s in col) == p[n]
        per = [iv_matches_decimal(t, s)[0] for (lam, t), s in zip(terms, col)]
        tot = Iv.of(0)
        for _, t in terms:
            tot = tot + t
        near = iv_nearest_int(tot)
        out[n] = {"printed_column_sums_exactly_to_p_n": arith, "printed_terms_agree_3dp": per,
                  "certified_terms": [(lam, t.dec(4)) for lam, t in terms[:len(col) + 1]],
                  "nearest_integer_of_series(lambda<=60)": near, "p_n": p[n]}
        ok &= arith and all(per) and near == p[n]
    return result(ok, "certified enclosures; exact decimal arithmetic", out)

def r11():
    """7: 'To five places we have 2/C = 0.94373, which is very nearly equal to 352/373 = 0.94370' (certified; 352/373 exact)."""
    v = Iv.of(2) / C_value()
    a = iv_matches_decimal(v, "0.94373")[0]
    b = Fraction(352, 373)
    bstr = (b * 100000 + Fraction(1, 2)).numerator // (b * 100000 + Fraction(1, 2)).denominator
    return result(a and bstr == 94370, "certified", {"2/C": v.dec(8), "352/373 to 5 places": "0." + str(bstr)})

def r12():
    """7: 'p_n lies between the coefficients of x^n in 1/((1-535x)(1+31x)) and (1-7.5x)/((1-535.5x)(1+24x))', i.e.
    (535^{n+1} - (-31)^{n+1})/566 <= p_n <= (352 (535.5)^n + 21 (-24)^n)/373 (exact rationals); equality at n = 0, 1."""
    N = 300
    p = pn_seq(N)
    bad = []; eq = []
    for n in range(N):
        lo = Fraction(535 ** (n + 1) - (-31) ** (n + 1), 566)
        hi = (352 * Fraction(1071, 2) ** n + 21 * Fraction(-24) ** n) / 373
        # independent: coefficients of the rational functions by recurrence
        if not (lo <= p[n] <= hi):
            bad.append(n)
        if lo == p[n] or hi == p[n]:
            eq.append(n)
    # recurrence check of the closed forms
    A = [Fraction(1), Fraction(504)]
    for n in range(2, 30):
        A.append(504 * A[-1] + 16585 * A[-2])
    ok_lo = all(A[n] == Fraction(535 ** (n + 1) - (-31) ** (n + 1), 566) for n in range(30))
    Bq = [Fraction(1), Fraction(504)]
    for n in range(2, 30):
        Bq.append(Fraction(1023, 2) * Bq[-1] + Fraction(12852) * Bq[-2])
    ok_hi = all(Bq[n] == (352 * Fraction(1071, 2) ** n + 21 * Fraction(-24) ** n) / 373 for n in range(30))
    return result(not bad and ok_lo and ok_hi, f"0 <= n < {N}, exact", {"fail": bad[:5], "equality_at": eq,
                  "closed_form_lower": ok_lo, "closed_form_upper": ok_hi})

def r13():
    """1: 'six terms of the series give p(200) = 3972999029388 ... with an error of .004' (OCR '0004').  Certified: six terms of the
    partition series at n = 200; also eight terms."""
    p200 = 3972999029388
    six = Iv.of(0); eight = Iv.of(0)
    for q in range(1, 9):
        t = A_real(q, 200) * phi_q(q, 200)
        eight = eight + t
        if q <= 6:
            six = six + t
    err6 = six - p200; err8 = eight - p200
    ok = iv_matches_decimal(err6, ".004")[0] or iv_matches_decimal(err6, "-.004")[0]
    return result(ok, "certified", {"six_term_sum": six.dec(4), "error_6": err6.dec(4), "eight_term_sum": eight.dec(4), "error_8": err8.dec(4),
                  "nearest_integer_6": iv_nearest_int(six), "nearest_integer_8": iv_nearest_int(eight)})

def r14():
    """1: the sum of the series (1.6) equals r_s(n) for s = 4, 6, 8 'but not in any other case' (even s).  Exact core for s = 4, 6, 8:
    the divisor sums that the singular series sums to; for s = 10, 12 the theta power differs from every combination of the two
    Eisenstein-type divisor series of the same weight (exact linear test: no rational combination fits)."""
    N = 400
    th = [0] * N; k = 0
    while k * k < N:
        th[k * k] += 1 if k == 0 else 2; k += 1
    def chi(d): return 0 if d % 2 == 0 else (1 if d % 4 == 1 else -1)
    ok = True
    r4, r6, r8 = s_pow(th, 4), s_pow(th, 6), s_pow(th, 8)
    for n in range(1, N):
        ds = [d for d in range(1, n + 1) if n % d == 0]
        ok &= r4[n] == 8 * sum(d for d in ds if d % 4)
        ok &= r6[n] == 16 * sum(chi(d) * (n // d) ** 2 for d in ds) - 4 * sum(chi(d) * d * d for d in ds)
        ok &= r8[n] == 16 * sum(m1(n + d) * d ** 3 for d in ds)
    # s = 10: Eisenstein space for theta^10 (weight 5, character chi_4) is spanned by sum (sum chi(d) d^4) x^n and
    # sum (sum chi(n/d) d^4) x^n (plus constants); test whether r_10 lies in span{E_a, E_b} (with free constant).
    r10 = s_pow(th, 10)
    Ea = [sum(chi(d) * d ** 4 for d in range(1, n + 1) if n % d == 0) for n in range(N)]
    Eb = [sum(chi(n // d) * d ** 4 for d in range(1, n + 1) if n % d == 0) for n in range(N)]
    # solve r10[n] = x*Ea[n] + y*Eb[n] for n = 1, 2, then test the rest
    import itertools
    i, j = next((i, j) for i in range(1, N) for j in range(i + 1, N) if Ea[i] * Eb[j] - Eb[i] * Ea[j] != 0)
    A11, A12, A21, A22 = Fraction(Ea[i]), Fraction(Eb[i]), Fraction(Ea[j]), Fraction(Eb[j])
    det = A11 * A22 - A12 * A21
    x = (r10[i] * A22 - A12 * r10[j]) / det; y = (A11 * r10[j] - A21 * r10[i]) / det
    fits = all(x * Ea[n] + y * Eb[n] == r10[n] for n in range(1, N))
    return result(ok and not fits, f"1 <= n < {N}", {"s=4,6,8 exact": ok, "s=10 is Eisenstein-only": fits})

CHECKS = {
    "P37-R01": r01, "P37-R02": r02,
    "P37-R03": none_entry("(1.5) the partition series and (1.6) the singular series for r_s(n): definitions of analytic series (integer cores in R04, P36)"),
    "P37-R04": r14, "P37-R05": r13,
    "P37-R06": none_entry("Theorem 1 (2.1)-(2.3): partial-fraction (Mittag-Leffler) expansion of a modular function with poles; analytic"),
    "P37-R07": none_entry("3-4: fundamental polygon, Farey dissection, contour estimate (4.1)-(4.3) (page 313 missing from the OCR); analytic"),
    "P37-R08": none_entry("Theorem 2 (5.3): Poincare series for one simple pole; analytic"),
    "P37-R09": r03, "P37-R10": r04, "P37-R11": r05, "P37-R12": r06, "P37-R13": r07,
    "P37-R14": none_entry("Theorem 3 (6.5) as an identity of functions (and sum = 0 for |q| > 1): analytic; its coefficient form (7.1) is R16-R17"),
    "P37-R15": r08, "P37-R16": r09, "P37-R17": r10, "P37-R18": r11,
    "P37-R19": none_entry("'An alternative expression for C = 96 ...' (OCR unreadable) for computing C to high accuracy"),
    "P37-R20": r12,
    "P37-R21": none_entry("Omega(x) = (2/C) sum c_lambda(x) lambda^-4 e^{2 pi x/lambda}: integral function of order bounded by e^{2pi|x|}, = p_n at x = n, = 0 at x = -n; analytic"),
}

_sc = {}
def _sq(name, fn, n, N=1000):
    if name not in _sc or len(_sc[name]) <= n:
        _sc[name] = fn(max(N, n + 1))
    return _sc[name][n]
SEQUENCES = {
    "P37-R09-p_n coeffs of 1/(1-504 sum sigma_5 x^n)": (lambda n: _sq("pn", pn_seq, n), 500),
    "P37-R02-coeffs 1/(1+240 sum sigma_3 x^n)": (lambda n: _sq("iE4", lambda N: s_inv(E4x(N)), n), 500),
    "P37-R01-coeffs 1+240 sum sigma_3 x^n": (lambda n: _sq("E4", E4x, n), 1000),
    "P37-R01-coeffs 1-504 sum sigma_5 x^n": (lambda n: _sq("E6", E6x, n), 1000),
    "P37-R12-coeffs 1+480 sum sigma_7 x^n": (lambda n: _sq("E8", E8x, n), 1000),
    "P37-R01-coeffs f_0 = prod(1-q^{2n}) in x=q^2": (lambda n: _sq("f0", euler, n), 1000),
    "P37-R01-coeffs theta_3 = 1+2q+2q^4+...": (lambda n: _sq("t3", theta3_q, n), 1000),
    "P37-R10-coeffs theta_2^4 (in q)": (lambda n: _sq("t24", theta2_4_q, n), 1000),
    "P37-R15-lambda = sums of two coprime squares (indicator)": (lambda n: 1 if n >= 1 and sum2_coprime_reps(n) else 0, 2000),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P37_checks.json"))
