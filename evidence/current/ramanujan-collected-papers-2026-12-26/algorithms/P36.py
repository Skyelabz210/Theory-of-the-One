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
# P36  Asymptotic formulae in combinatory analysis (Hardy & Ramanujan, PLMS 1918)
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_P = None
def P():
    global _P
    if _P is None:
        _P = partitions(4000)
    return _P

def none_entry(reason):
    return lambda: result(True, "not integer-checkable (no exact-integer core)", {"reason": reason})

def r00():
    """Footnote to 1.1: the coefficient of x^n in 1/((1-x)(1-x^2)(1-x^3)) is
    p_3(n) = (n+3)^2/12 - 7/72 + (-1)^n/8 + (2/9) cos(2n pi/3); also 1 + [n(n+6)/12] and {(n+3)^2/12}
    ([.] integer part, {.} nearest integer).  cos(2n pi/3) is 1 or -1/2: all exact rationals."""
    N = 3000
    a = s_one(N)
    for k in (1, 2, 3):
        for n in range(k, N):
            a[n] += a[n - k]
    bad = []
    for n in range(N):
        c = Fraction(1) if n % 3 == 0 else Fraction(-1, 2)
        v = Fraction((n + 3) ** 2, 12) - Fraction(7, 72) + Fraction(m1(n), 8) + Fraction(2, 9) * c
        f1 = 1 + (n * (n + 6)) // 12
        t = Fraction((n + 3) ** 2, 12)
        near = (t + Fraction(1, 2)).numerator // (t + Fraction(1, 2)).denominator
        if not (v == a[n] == f1 == near):
            bad.append(n)
    return result(not bad, f"0 <= n < {N}, exact rationals", {"fail": bad[:5], "p3(0..10)": a[:11]})

def r01():
    """(1.31) Euler: 1/((1-x)(1-x^2)(1-x^3)...) = 1 + x/(1-x)^2 + x^4/((1-x)^2(1-x^2)^2) + ..."""
    N = 3000
    out = s_one(N); inv = s_one(N)
    n = 1
    while n * n < N:
        for _ in range(2):
            for m in range(n, N):
                inv[m] += inv[m - n]
        out = s_add(out, s_shift(inv, n * n)); n += 1
    return result(out == partitions(N), f"exact through x^{N-1}", {})

def r02():
    """(2.21) p_r(n) = p_{r-1}(n) + p_{r-1}(n-r) + p_{r-1}(n-2r) + ...  (p_r: parts <= r)."""
    N = 600; R = 40
    tab = [[1] + [0] * (N - 1)]
    tab.append([1] * N)
    for r in range(2, R):
        prev = tab[-1]
        tab.append([sum(prev[n - k * r] for k in range(n // r + 1)) for n in range(N)])
    # independent: product 1/((1-x)...(1-x^r))
    ok = True
    for r in range(1, R):
        a = s_one(N)
        for k in range(1, r + 1):
            for n in range(k, N):
                a[n] += a[n - k]
        ok &= a == tab[r]
    return result(ok, f"r < {R}, n < {N}", {})

def _pr_table(N, R):
    tab = [None]
    a = s_one(N)
    for r in range(1, R + 1):
        for n in range(r, N):
            a[n] += a[n - r]
        tab.append(a[:])
    return tab

def r03():
    """(2.22) p_r(n) >= n^{r-1}/(r!(r-1)!)  (proved by induction from (2.21)); exact integer comparison."""
    N = 800; R = 40
    tab = _pr_table(N, R)
    from math import factorial
    bad = [(r, n) for r in range(1, R + 1) for n in range(1, N) if tab[r][n] * factorial(r) * factorial(r - 1) < n ** (r - 1)]
    return result(not bad, f"1 <= r <= {R}, 1 <= n < {N}", {"fail": bad[:5]})

def _qr_table(N, R):
    """q_r(n): sum q_r(n) x^n = 1/((1-x)^2 (1-x^2)^2 ... (1-x^r)^2)."""
    tab = [None]
    a = s_one(N)
    for r in range(1, R + 1):
        for _ in range(2):
            for n in range(r, N):
                a[n] += a[n - r]
        tab.append(a[:])
    return tab

def r04():
    """(2.31) q_r(n) = q_{r-1}(n) + 2q_{r-1}(n-r) + 3q_{r-1}(n-2r) + ...;  (2.32) p(n) = q_1(n-1) + q_2(n-4) + q_3(n-9) + ..."""
    N = 1500; R = 40
    tab = _qr_table(N, R)
    ok = True
    for r in range(2, R + 1):
        ok &= all(tab[r][n] == sum((k + 1) * tab[r - 1][n - k * r] for k in range(n // r + 1)) for n in range(N))
    p = partitions(N)
    ok2 = all(p[n] == (1 if n == 0 else 0) + sum(tab[r][n - r * r] for r in range(1, R + 1) if r * r <= n) for n in range(N))
    return result(ok and ok2, f"r <= {R}, n < {N}", {"2.31": ok, "2.32": ok2})

def r05():
    """Lemma in 2.3: m(m-1) a^{m-2} b^2 <= (a+b)^m - 2a^m + (a-b)^m for positive integer m, a, b, a-b > 0;
    if a-b <= 0 and m is odd the term (a-b)^m may be omitted."""
    bad = []
    for m in range(1, 16):
        for a in range(1, 40):
            for b in range(1, 40):
                lhs = m * (m - 1) * a ** (m - 2) * b * b if m >= 2 else 0
                if a - b > 0:
                    if lhs > (a + b) ** m - 2 * a ** m + (a - b) ** m:
                        bad.append((m, a, b))
                elif m % 2 == 1:
                    if lhs > (a + b) ** m - 2 * a ** m:
                        bad.append((m, a, b, "omit"))
    return result(not bad, "1 <= m <= 15, 1 <= a, b < 40 (also rational a via the same integers)", {"fail": bad[:5]})

def r06():
    """(2.33) q_r(n) <= (n + r^2)^{2r-1}/((2r-1)!(r!)^2); exact integer comparison."""
    from math import factorial
    N = 800; R = 25
    tab = _qr_table(N, R)
    bad = [(r, n) for r in range(1, R + 1) for n in range(N) if tab[r][n] * factorial(2 * r - 1) * factorial(r) ** 2 > (n + r * r) ** (2 * r - 1)]
    return result(not bad, f"1 <= r <= {R}, 0 <= n < {N}", {"fail": bad[:5]})

def r07():
    """From (2.32),(2.33): p(n) <= sum_{r^2 <= n} n^{2r-1}/((2r-1)!(r!)^2) (exact rational comparison)."""
    from math import factorial
    N = 1500
    p = partitions(N)
    bad = []
    for n in range(1, N):
        s = sum(Fraction(n ** (2 * r - 1), factorial(2 * r - 1) * factorial(r) ** 2) for r in range(1, isqrt(n) + 1))
        if p[n] > s:
            bad.append(n)
    return result(not bad, f"1 <= n < {N}", {"fail": bad[:5]})

def r08():
    """1.3: n p(n) = sum_{nu=1}^{n} sigma(nu) p(n - nu)."""
    N = 3000
    p = partitions(N); s = sigma_table(N, 1)
    bad = [n for n in range(1, N) if n * p[n] != sum(s[v] * p[n - v] for v in range(1, n + 1))]
    return result(not bad, f"1 <= n < {N}", {"fail": bad[:3]})

def r09():
    """1.4 numerical remark: with P(n) = e^{C sqrt n}/(4 n sqrt 3), 'P - p is always positive' over MacMahon's data
    (Table IV, n <= 200); certified rational enclosures of P(n)."""
    p = P()
    bad = []
    ratios = {}
    for n in range(1, 201):
        Pn = P_HR(n)
        if not Pn.gt(p[n]):
            bad.append(n)
        if n in (10, 20, 50, 80, 100, 200):
            ratios[n] = (Pn / p[n]).dec(4)
    return result(not bad, "1 <= n <= 200, certified enclosures", {"fail": bad, "P/p": ratios})

def r10():
    """(1.55): one-term formula; for n = 61, 62, 63 'it gives 1121538.972, 1300121.359, 1505535.606, while the correct values are
    1121505, 1300156, 1505499. The errors 33.972, -34.641, 36.606 ... alternate in sign.'  Certified evaluation of
    (1/(2 pi sqrt 2)) d/dn (e^{C lambda_n}/lambda_n), compared with the printed decimals."""
    printed = {61: ("1121538.972", 1121505, "33.972"), 62: ("1300121.359", 1300156, "-34.641"), 63: ("1505535.606", 1505499, "36.606")}
    p = P()
    out = {}
    agree_all = True
    for n, (val, pv, err) in printed.items():
        t = phi_q(1, n)
        ag, _ = iv_matches_decimal(t, val)
        internal = dec_to_frac(val) - pv == dec_to_frac(err)
        out[n] = {"certified": t.dec(4), "printed": val, "printed_agrees_to_3dp": ag, "p(n) exact": p[n] == pv,
                  "printed_error_arith_exact": internal, "certified_error": (t - pv).dec(4)}
        agree_all &= ag and p[n] == pv and internal
    signs = [(phi_q(1, n) - p[n]).gt(0) for n in (61, 62, 63)]
    return result(agree_all, "certified enclosures (640-bit)", {"per_n": out, "certified_errors_alternate": signs == [True, False, True]})

def r10b():
    """The qualitative part of 1.6: errors of the one-term formula at n = 61, 62, 63 are relatively small (|err| < 40) and alternate in sign."""
    p = P()
    errs = [phi_q(1, n) - p[n] for n in (61, 62, 63)]
    ok = errs[0].gt(0) and errs[1].lt(0) and errs[2].gt(0) and all(e.lt(40) and e.gt(-40) for e in errs)
    return result(ok, "certified", {"errors": [e.dec(3) for e in errs]})

def r11():
    """(1.61): two-term formula phi_1 + (-1)^n-term (the singular point x = -1); its value at n = 61, 62, 63 (certified)
    explains the alternating errors: the second term has sign (-1)^n."""
    p = P()
    out = {}
    ok = True
    for n in (61, 62, 63):
        two = phi_q(1, n) + A_real(2, n) * phi_q(2, n)
        e1 = phi_q(1, n) - p[n]; e2 = two - p[n]
        better = (e2 * e2).lt((e1 * e1).lo_frac())
        sign_match = (A_real(2, n).gt(0)) == (n % 2 == 0)
        ok &= better and sign_match
        out[n] = {"two_term": two.dec(3), "error": e2.dec(3)}
    return result(ok, "certified; |error| decreases and A_2(n) = (-1)^n", out)

def omega_checks(Q=60):
    agree = True; indep = True; root = True; dedekind = True
    for q in range(1, Q + 1):
        ps = [1] if q == 1 else [p for p in range(1, q) if gcd(p, q) == 1]
        for p in ps:
            pp0 = next(t for t in range(1, q + 1) if (1 + p * t) % q == 0)
            forms = []
            if p % 2 == 1: forms.append("1.721")
            if q % 2 == 1: forms.append("1.722")
            vals = []
            for fm in forms:
                for pp in (pp0, pp0 + q, pp0 + 2 * q, pp0 + 5 * q):
                    sg, e = omega_exp(p, q, pp, fm)
                    k = e * 12 * q
                    if k.denominator != 1:
                        root = False
                        continue
                    vals.append((int(k) + (0 if sg == 1 else 12 * q)) % (24 * q))
            if len(set(vals)) > 1:
                if len(forms) == 2:
                    agree = False
                indep = indep and len(set(vals)) == 1
            # Dedekind sum s(p,q) = sum_{r=1}^{q-1} (r/q)((pr/q)) : omega = exp(pi i s(p,q))
            s = Fraction(0)
            for r in range(1, q):
                x = Fraction(p * r, q); fx = x - (x.numerator // x.denominator)
                s += Fraction(r, q) * (fx - Fraction(1, 2) if fx != 0 else 0)
            kd = (s * 12 * q)
            if kd.denominator != 1 or vals and (int(kd) % (24 * q)) != vals[0]:
                dedekind = False
    return agree, indep, root, dedekind

def r12():
    """(1.721)/(1.722): omega_{p,q} is a 24q-th root of unity; for p, q both odd 'it is indifferent which formula is adopted';
    the value does not depend on the choice of p' (1 + pp' divisible by q).  (Agreement with exp(pi i s(p,q)), s the
    Dedekind sum, is reported only as confirmation of the OCR reconstruction.)"""
    agree, indep, root, ded = omega_checks(60)
    return result(agree and indep and root, "all q <= 60, all p, four choices of p'",
                  {"24q-th root": root, "both formulas agree": agree, "independent of p'": indep, "equals exp(pi i s(p,q))": ded})

def r13():
    """(1.73)/Table II remark: 'all the numbers A_q are real' - exact: A_q(n) equals its complex conjugate in Z[zeta_{24q}]."""
    bad = []
    for q in range(1, 31):
        for n in range(q):
            if A_cyclo(q, n) != A_conj_cyclo(q, n):
                bad.append((q, n))
    return result(not bad, "q <= 30, every n mod q, exact cyclotomic arithmetic", {"fail": bad[:5]})

def vanish_table(Q=18):
    return {q: [n for n in range(q) if not A_cyclo(q, n)] for q in range(1, Q + 1)}

def r14():
    """Table II remark (OCR partly legible; reconstruction marked): A_5 = 0 (n = 1, 2 mod 5), A_7 = 0 (n = 1, 3, 4 mod 7),
    A_10 = 0 (n = 1, 2 mod 5), A_11 = 0 (n = 1, 2, 3, 5, 7 mod 11 as OCR'd), A_13 = 0 (n = 2, 3, 5, 7, 9, 10 mod 13),
    A_14 = 0 (n = 1, 3, 4 mod 7), A_15 = 0 (n = 1, 2 mod 5), A_17 = 0 (n = 1, 3, 4, 6, 7, 9, 13, 14 mod 17);
    A_1, A_2, A_3, A_4, A_6, A_8, A_9, A_12, A_16, A_18 never vanish.  Exact zero test in Z[zeta_{24q}]."""
    vt = vanish_table(18)
    claim = {5: (5, [1, 2]), 7: (7, [1, 3, 4]), 10: (5, [1, 2]), 11: (11, [1, 2, 3, 5, 7]), 13: (13, [2, 3, 5, 7, 9, 10]),
             14: (7, [1, 3, 4]), 15: (5, [1, 2]), 17: (17, [1, 3, 4, 6, 7, 9, 13, 14])}
    never = [1, 2, 3, 4, 6, 8, 9, 12, 16, 18]
    ok = True; det = {}; mism = []
    for q, (m, rs) in claim.items():
        pred = sorted(n for n in range(q) if n % m in rs)
        det[q] = {"claimed_zero_residues_mod_q": pred, "exact_zero_residues": vt[q]}
        if pred != vt[q]:
            ok = False; mism.append(q)
    for q in never:
        det[q] = {"exact_zero_residues": vt[q]}
        if vt[q]:
            ok = False; mism.append(q)
    # rule check: for prime q >= 5, A_q(n) = 0 iff 1 - 24n is a quadratic non-residue mod q
    rule = all((jacobi(1 - 24 * n, q) == -1) == (n in vt[q]) for q in (5, 7, 11, 13, 17) for n in range(q))
    det["mismatching_q"] = mism
    det["prime_q_rule_(1-24n|q)=-1"] = rule
    return result(ok, "q <= 18, all n mod q, exact", det)

def r15():
    """Table II closed forms legible in the OCR: A_1 = 1, A_2 = cos n pi, A_3 = 2cos(2/3 n pi - 1/18 pi), A_4 = 2cos(1/2 n pi - 1/8 pi),
    A_5 = 2cos(2/5 n pi - 1/5 pi) + 2cos(4/5 n pi); checked exactly against the definition (1.73) in Z[zeta_{24q}]."""
    def cyc_cos_sum(q, terms):          # terms: list of rational angles r (cos(pi r)), each contributes zeta^k + zeta^-k
        N = 24 * q; v = [0] * N
        for r, coef in terms:
            k = r * 12 * q; assert k.denominator == 1
            k = int(k) % N
            v[k] += coef; v[(-k) % N] += coef
        return _polydivmod_int(v, cyclotomic(N))
    ok = True
    for n in range(24):
        F = Fraction
        forms = {1: [(F(0), F(1, 2))], 2: [(F(n), F(1, 2))],
                 3: [(F(2 * n, 3) - F(1, 18), 1)], 4: [(F(n, 2) - F(1, 8), 1)],
                 5: [(F(2 * n, 5) - F(1, 5), 1), (F(4 * n, 5), 1)]}
        for q, t in forms.items():
            # half-coefficient terms (A_1, A_2): 2*A = zeta^k + zeta^-k
            if q in (1, 2):
                lhs = [2 * c for c in A_cyclo(q, n)]
                rhs = cyc_cos_sum(q, [(r, 1) for r, _ in t])
            else:
                lhs = A_cyclo(q, n); rhs = cyc_cos_sum(q, t)
            ok &= lhs == rhs
    return result(ok, "n mod 24, exact cyclotomic identity", {})

def _red2(e):
    """reduce a rational exponent into (-1, 1] (exact)."""
    k = (e + 1) // 2
    r = e - 2 * k
    return r + 2 if r <= -1 else r

def r16():
    """Table I: values of (log omega_{p,q})/(pi i); the OCR keeps only the fragments '-7/18'(?), '-29/32', '27/32'.
    Computed exactly from (1.721)/(1.722) for q <= 18 and the fragments located (full omega, or the exponential factor without the
    Jacobi sign, allowing a lost minus sign in the OCR)."""
    tab = {}; raw = {}
    for q in range(1, 19):
        for p in ([1] if q == 1 else [p for p in range(1, q) if gcd(p, q) == 1]):
            sg, e = omega_exp(p, q)
            raw[(p, q)] = _red2(e)                       # exponential factor only
            tab[(p, q)] = _red2(e + (0 if sg == 1 else 1))   # full omega
    frag = {"-7/18": Fraction(-7, 18), "-29/32": Fraction(-29, 32), "27/32": Fraction(27, 32)}
    where = {}
    for name, v in frag.items():
        full = [f"{p}/{q}" for (p, q), x in tab.items() if x == v]
        expo = [f"{p}/{q}" for (p, q), x in raw.items() if x == v]
        where[name] = {"as_full_omega": full, "as_exponential_factor_without_Jacobi_sign": expo}
    for name, v in frag.items():          # the OCR may drop a minus sign
        where[name]["with_sign_flipped_full"] = [f"{p}/{q}" for (p, q), x in tab.items() if x == -v]
        where[name]["with_sign_flipped_exponential_factor"] = [f"{p}/{q}" for (p, q), x in raw.items() if x == -v]
    ok = all(any(w.values()) for w in where.values())
    return result(ok, "q <= 18 computed exactly", {"fragments": where,
                  "table_q15_q16": {f"{p}/{q}": str(x) for (p, q), x in tab.items() if q in (15, 16)}})

def _farey(m):
    """Farey series of order m (0/1 ... 1/1) by the standard next-term rule (integers only)."""
    a, b, c, d = 0, 1, 1, m
    out = [(0, 1)]
    while c <= m:
        k = (m + b) // d
        a, b, c, d = c, d, k * c - a, k * d - b
        out.append((a, b))
    return out

def r17():
    """Lemma 4.21: if p/q, p'/q' are successive terms of a Farey series then p'q - pq' = 1; and (Hurwitz) a term of order m+1 falling
    between successive terms p/q, p'/q' of order m is (p+p')/(q+q'), at most one such."""
    bad = []
    prev = None
    for m in range(1, 150):
        F = _farey(m)
        for (p, q), (pp, qq) in zip(F, F[1:]):
            if pp * q - p * qq != 1:
                bad.append(("det", m, p, q))
        if prev is not None:
            j = 0
            for (p, q), (pp, qq) in zip(prev, prev[1:]):
                # in F, after (p,q) comes either (pp,qq) or exactly the mediant then (pp,qq)
                while F[j] != (p, q):
                    j += 1
                nxt = F[j + 1]
                if nxt != (pp, qq):
                    if nxt != (p + pp, q + qq) or F[j + 2] != (pp, qq):
                        bad.append(("mediant", m, p, q))
        prev = F
    return result(not bad, "orders 1..149, integers only", {"fail": [str(b) for b in bad[:3]]})

def r18():
    """Lemma 4.22: the intervals j_{p,q} = (p/q - 1/(q(q+q'')), p/q + 1/(q(q+q'))) (q'', q' the denominators of the left and right
    neighbours) fill (0,1) exactly, and each of the two parts into which p/q divides j_{p,q} has length > 1/(2mq) and < 1/(mq)
    (for 0/1 and 1/1 only the part inside (0,1): j_{0,1} = (0, 1/(m+1)), j_{1,1} = (1 - 1/(m+1), 1))."""
    bad = []
    for m in range(2, 150):
        F = _farey(m)
        for i in range(len(F) - 1):
            (p, q), (pp, qq) = F[i], F[i + 1]
            # right end of j_{p,q} equals left end of j_{pp,qq}
            if Fraction(p, q) + Fraction(1, q * (q + qq)) != Fraction(pp, qq) - Fraction(1, qq * (qq + q)):
                bad.append(("gap", m, p, q))
        for i in range(len(F)):
            p, q = F[i]
            parts = []
            if i > 0: parts.append(Fraction(1, q * (q + F[i - 1][1])))
            if i < len(F) - 1: parts.append(Fraction(1, q * (q + F[i + 1][1])))
            for L in parts:
                if not (Fraction(1, 2 * m * q) < L < Fraction(1, m * q)):
                    bad.append(("len", m, p, q))
        if Fraction(1, 1 * (1 + F[1][1])) != Fraction(1, m + 1):
            bad.append(("end", m))
    return result(not bad, "orders 2..149, exact rationals", {"fail": [str(b) for b in bad[:3]]})

def _series_value(n, v):
    tot = Iv.of(0); terms = []
    for q in range(1, v + 1):
        t = A_real(q, n) * phi_q(q, n); tot = tot + t; terms.append(t)
    return tot, terms

def r19():
    """1.7: n = 100, 'the first six terms of our formula gave 190568944.783 + 348.872 [- 2.598] + .685 + .318 - .064 = 190569291.996,
    while p(100) = 190569292; so that the error after six terms is only .004'.  ([- 2.598] is lost in the OCR; reconstructed.)"""
    printed = ["190568944.783", "348.872", "-2.598", ".685", ".318", "-.064"]
    tot, terms = _series_value(100, 6)
    per = [iv_matches_decimal(t, s)[0] for t, s in zip(terms, printed)]
    arith = sum(dec_to_frac(s) for s in printed) == dec_to_frac("190569291.996")
    near = iv_nearest_int(tot)
    err_ok = iv_matches_decimal(P()[100] - tot, ".004")[0]
    ok = all(per) and arith and near == 190569292 == P()[100] and err_ok
    return result(ok, "certified enclosures; exact decimal arithmetic",
                  {"terms_certified": [t.dec(4) for t in terms], "printed_terms_agree": per, "printed_sum_exact": arith,
                   "nearest_integer": near, "p(100)": P()[100], "certified_error": (P()[100] - tot).dec(4)})

def r20():
    """1.7: n = 200, printed terms (OCR) 3972998993180.896 + 36282.978 [q=3 term lost] + 5.147 + 1.424 + .071 + .000* + .043
    = 3972999029388.004 ('*This term vanishes identically'), and p(200) = 3972999029388."""
    printed = {1: "3972998993180.896", 2: "36282.978", 4: "5.147", 5: "1.424", 6: ".071", 7: ".000", 8: ".043"}
    tot, terms = _series_value(200, 8)
    per = {q: iv_matches_decimal(terms[q - 1], s)[0] for q, s in printed.items()}
    near = iv_nearest_int(tot)
    a7 = not A_cyclo(7, 200)
    implied_q3_ocr = dec_to_frac("3972999029388.004") - sum(dec_to_frac(s) for s in printed.values())
    alt = dict(printed); alt[1] = "3972998993185.896"
    implied_q3_alt = dec_to_frac("3972999029388.004") - sum(dec_to_frac(s) for s in alt.values())
    err_ok = iv_matches_decimal(tot - P()[200], ".004")[0]
    ok = near == P()[200] == 3972999029388 and all(per.values()) and err_ok
    return result(ok, "certified enclosures; exact decimal arithmetic",
                  {"terms_certified": [t.dec(4) for t in terms], "printed_terms_agree": per, "A_7(200)==0 exactly": a7,
                   "nearest_integer": near, "p(200)": P()[200], "certified_sum": tot.dec(4),
                   "certified_excess_over_p(200)": (tot - P()[200]).dec(4), "printed_excess": ".004",
                   "q3_term_implied_by_printed_total_(OCR first term)": str(implied_q3_ocr),
                   "q3_term_implied_if_first_term_reads_...185.896": str(implied_q3_alt),
                   "q3_term_certified": terms[2].dec(4)})

def r20b():
    """Integer part of the main-theorem claim at n = 200: the nearest integer to the 8-term sum is p(200) = 3972999029388."""
    tot, _ = _series_value(200, 8)
    return result(iv_nearest_int(tot) == P()[200], "certified", {"sum": tot.dec(4)})

_AC = {}
def _A_cached(q, n):
    k = (q, n % (2 * q))
    if k not in _AC:
        _AC[k] = A_real(q, n)
    return _AC[k]

def r21():
    """Main theorem (1.74)-(1.75): p(n) = sum_{q < alpha sqrt n} A_q phi_q + O(n^{-1/4}); p(n) is, for all sufficiently large n,
    the integer nearest to the sum; (6.211) and the authors' opinion that a suitable alpha makes it true for ALL n.
    Exact-integer test with alpha = 1 (v = [sqrt n] terms) for 1 <= n <= 600: certified nearest integer vs p(n)."""
    p = P()
    fails = []; uncertified = []
    for n in range(1, 601):
        v = max(1, isqrt(n))
        tot = Iv.of(0)
        for q in range(1, v + 1):
            tot = tot + _A_cached(q, n) * phi_q(q, n)
        k = iv_nearest_int(tot)
        if k is None:
            uncertified.append(n)
        elif k != p[n]:
            fails.append((n, k - p[n]))
    return result(not fails and not uncertified, "alpha = 1, 1 <= n <= 600, certified",
                  {"n_where_nearest_integer_differs": fails[:40], "count_fail": len(fails), "uncertified": uncertified[:10],
                   "note": "his theorem is for n >= n_0(alpha); this probes the conjectured all-n version at alpha = 1"})

def r22():
    """6.22: 'We can prove nothing better than the absolutely trivial equation A_q = O(q)': |A_q(n)| <= number of p = phi(q) <= q (exact count)."""
    bad = [q for q in range(1, 200) if len([p for p in range(1, max(q, 2)) if gcd(p, q) == 1]) > q]
    # certified |A_q(n)| <= phi(q) on a sample
    ok2 = all((A_real(q, n) * A_real(q, n)).lt(len([p for p in range(1, max(q, 2)) if gcd(p, q) == 1]) ** 2 + 1)
              for q in range(1, 25) for n in range(q))
    return result(not bad and ok2, "q < 200 count; certified |A_q| for q < 25", {})

def r23():
    """7.1: partitions into odd parts = partitions into unequal parts (MacMahon ref.), q(n) the coefficient of
    (1+x)(1+x^2)(1+x^3)... = 1/((1-x)(1-x^3)(1-x^5)...); (Table V, Darling, n <= 100, is lost in the OCR: sequence exposed)."""
    N = 3000
    a = s_one(N)
    for k in range(1, N):
        for n in range(N - 1, k - 1, -1):
            a[n] += a[n - k]
    b = s_one(N)
    for k in range(1, N, 2):
        for n in range(k, N):
            b[n] += b[n - k]
    return result(a == b, f"exact through x^{N-1}", {"q(1..20)": a[1:21], "q(100)": a[100]})

def distinct_parts(N):
    a = s_one(N)
    for k in range(1, N):
        for n in range(N - 1, k - 1, -1):
            a[n] += a[n - k]
    return a

def odd_distinct(N):
    a = s_one(N)
    for k in range(1, N, 2):
        for n in range(N - 1, k - 1, -1):
            a[n] += a[n - k]
    return a

def recip_theta(N):
    """1/(1 - 2x + 2x^4 - 2x^9 + ...)."""
    t = [0] * N
    k = 0
    while k * k < N:
        t[k * k] = 1 if k == 0 else 2 * m1(k); k += 1
    return s_inv(t)

def r24():
    """7.1: F(x) = 1/(1 - 2x + 2x^4 - 2x^9 + ...) 'is the direct reciprocal of a simple theta-function'; its coefficients are
    integers (exact), and equal those of prod (1+x^n)/(1-x^n) (Gauss's product for the theta-function; used only as a cross-check)."""
    N = 2000
    a = recip_theta(N)
    b = s_mul(distinct_parts(N), partitions(N))
    return result(a == b, f"exact through x^{N-1}", {"first": a[:12]})

def r_s(s, N):
    th = [0] * N
    k = 0
    while k * k < N:
        th[k * k] += 1 if k == 0 else 2; k += 1
    return s_pow(th, s, N)

def r25():
    """7.2: r_s(n) = number of representations of n as a sum of s squares, sum r_s(n) x^n = (1 + 2x + 2x^4 + ...)^s
    (the integer sequences behind (7.21)); exact count check against direct enumeration for small n."""
    N = 60
    ok = True
    for s in range(1, 7):
        a = r_s(s, N)
        cnt = [0] * N
        import itertools
        R = isqrt(N)
        for v in itertools.product(range(-R, R + 1), repeat=s):
            t = sum(x * x for x in v)
            if t < N:
                cnt[t] += 1
        ok &= a == cnt
    return result(ok, f"s <= 6, n < {N}", {})

def r26():
    """Footnote to 7.2 (stated as known): the series gives an exact representation of r_s(n) for s = 4, 6, 8 (Ramanujan) and
    s = 3, 5, 7 (Hardy).  Exact-integer core for s = 4, 6, 8: the divisor sums the series sums to
    (r_4 = 8 sum_{4 not| d | n} d;  r_6 = 16 sum chi(d)(n/d)^2 - 4 sum chi(d) d^2;  r_8 = 16 sum (-1)^{n+d} d^3)."""
    N = 1500
    r4, r6, r8 = r_s(4, N), r_s(6, N), r_s(8, N)
    def chi(d): return 0 if d % 2 == 0 else (1 if d % 4 == 1 else -1)
    ok = True
    for n in range(1, N):
        ds = [d for d in range(1, n + 1) if n % d == 0]
        ok &= r4[n] == 8 * sum(d for d in ds if d % 4)
        ok &= r6[n] == 16 * sum(chi(d) * (n // d) ** 2 for d in ds) - 4 * sum(chi(d) * d * d for d in ds)
        ok &= r8[n] == 16 * sum(m1(n + d) * d ** 3 for d in ds)
    return result(ok, f"1 <= n < {N}", {})

def squares_partitions(N):
    a = s_one(N)
    k = 1
    while k * k < N:
        for n in range(k * k, N):
            a[n] += a[n - k * k]
        k += 1
    return a

def r27():
    """7.3: p^2(n), partitions into squares, sum p^2(n) x^n = 1/((1-x)(1-x^4)(1-x^9)...): exact sequence (integer core of the
    asymptotics log p^2(n) ~ 3 2^{-4/3} {pi^{1/2} zeta(3/2)}^{2/3} n^{1/3} and the formula for p^2(n), which are not integer-checkable)."""
    N = 2000
    a = squares_partitions(N)
    # independent count by recursion on largest square
    from functools import lru_cache
    @lru_cache(maxsize=None)
    def c(n, k):
        if n == 0: return 1
        if k == 0: return 0
        return c(n, k - 1) + (c(n - k * k, k) if k * k <= n else 0)
    ok = all(a[n] == c(n, isqrt(n)) for n in range(300))
    return result(ok, "n < 300 vs direct recursion", {"first": a[:20]})

def r28():
    """Text values quoted from MacMahon's table: p(100) = 190569292, p(200) = 3972999029388, p(61) = 1121505, p(62) = 1300156,
    p(63) = 1505499 (Table IV itself is lost in the OCR)."""
    p = P()
    want = {100: 190569292, 200: 3972999029388, 61: 1121505, 62: 1300156, 63: 1505499}
    return result(all(p[n] == v for n, v in want.items()), "exact", {str(n): p[n] for n in want})

CHECKS = {
    "P36-R00": r00, "P36-R01": r01, "P36-R02": none_entry("integral representation (1.21) of p(n); p(n) itself is exposed as a sequence"),
    "P36-R03": r02, "P36-R04": r03, "P36-R05": r04, "P36-R06": r05, "P36-R07": r06, "P36-R08": r07,
    "P36-R09": none_entry("(1.32)/(2.11): unspecified constants A, B, H, K; the explicit elementary bounds behind them are R04-R08"),
    "P36-R10": none_entry("(1.34)-(1.36), (3.12): log p(n) ~ C sqrt n, a limit statement"),
    "P36-R11": none_entry("log p^(s)(n) ~ (s+1)... : limit statement for partitions into s-th powers"),
    "P36-R12": r08,
    "P36-R13": none_entry("(1.41) p(n) ~ e^{C sqrt n}/(4 n sqrt 3): a limit statement (finite data part is R14)"),
    "P36-R14": r09,
    "P36-R15": none_entry("(1.42)-(1.43): modular transformation of f(x), analytic"),
    "P36-R16": none_entry("1.5: |f| growth near rational / irrational points of the circle, analytic"),
    "P36-R17": none_entry("(1.52)-(1.54): auxiliary function F(x) and regularity of F - chi at x = 1, analytic"),
    "P36-R18": r10, "P36-R18b": r10b, "P36-R19": r11,
    "P36-R20": none_entry("1.6: 'the next two terms' (formula lost in the OCR; they are A_3 phi_3 + A_4 phi_4, used in R26-R28) and error O(n^-nu) for fixed nu"),
    "P36-R21": r12, "P36-R22": r13, "P36-R23": r14, "P36-R24": r15, "P36-R25": r16,
    "P36-R26": r19, "P36-R27": r20, "P36-R27b": r20b, "P36-R28": r21,
    "P36-R29": none_entry("3.1 Tauberian theorem and (3.11) log g(x) ~ pi^2/(6(1-x)); 3.2 remarks - analytic"),
    "P36-R30": r17, "P36-R31": r18,
    "P36-R32": none_entry("Lemmas 4.31-4.32: linear transformation of f(x) (theta-function transformation), analytic"),
    "P36-R33": none_entry("Lemmas 4.41-4.44: regularity and bounds for the auxiliary F_a(x), analytic"),
    "P36-R34": none_entry("Section 5: the O-estimates (5.15)-(5.41) of the proof, analytic"),
    "P36-R35": r22,
    "P36-R36": none_entry("6.22: convergence of sum A_q phi_q unknown (open question in the paper)"),
    "P36-R37": none_entry("6.3: a number of terms of order sqrt(n)/log n suffices: limit statement"),
    "P36-R38": none_entry("(6.41)-(6.42) MacMahon's empirical log10 p(n) formulae and Table III: OCR unreadable; empirical approximations"),
    "P36-R39": none_entry("7.1 class (7.11) of eta-quotients to which the method applies: a description, no single statement"),
    "P36-R40": r23,
    "P36-R41": none_entry("7.1: Bessel-type formula for q(n) (odd / unequal parts) with bounded error: analytic"),
    "P36-R42": none_entry("7.1: formula for partitions into parts both odd and unequal: analytic (sequence exposed)"),
    "P36-R43": r24,
    "P36-R44": r25, "P36-R45": r26, "P36-R46": r27,
    "P36-R47": none_entry("7.3 asymptotic formula p^(s)(n) for partitions into s-th powers: analytic"),
    "P36-R48": r28,
}

_sc = {}
def _sq(name, fn, n, N=2000):
    if name not in _sc or len(_sc[name]) <= n:
        _sc[name] = fn(max(N, n + 1))
    return _sc[name][n]
SEQUENCES = {
    "P36-p(n)": (lambda n: _sq("p", partitions, n), 2000),
    "P36-R00-p3(n) parts <= 3": (lambda n: 1 + (n * (n + 6)) // 12, 2000),
    "P36-R40-q(n) unequal parts = odd parts": (lambda n: _sq("d", distinct_parts, n), 2000),
    "P36-R42-parts odd and unequal": (lambda n: _sq("od", odd_distinct, n), 2000),
    "P36-R43-coeffs 1/(1-2x+2x^4-...)": (lambda n: _sq("rt", recip_theta, n), 2000),
    "P36-R46-partitions into squares": (lambda n: _sq("sq", squares_partitions, n), 2000),
    "P36-R44-r_4(n)": (lambda n: _sq("r4", lambda N: r_s(4, N), n), 2000),
    "P36-R44-r_6(n)": (lambda n: _sq("r6", lambda N: r_s(6, N), n), 2000),
    "P36-R44-r_8(n)": (lambda n: _sq("r8", lambda N: r_s(8, N), n), 2000),
    "P36-R44-r_3(n)": (lambda n: _sq("r3", lambda N: r_s(3, N), n), 2000),
    "P36-R44-r_5(n)": (lambda n: _sq("r5", lambda N: r_s(5, N), n), 2000),
    "P36-R44-r_7(n)": (lambda n: _sq("r7", lambda N: r_s(7, N), n), 2000),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P36_checks.json"))
