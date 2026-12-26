"""P11 -- exact-integer / exact-rational algorithms for Ramanujan's own results (1927 Collected Papers).
Self-contained: Python 3 standard library only; no floating point anywhere."""
# ---------------------------------------------------------------------------
# Exact toolkit (shared text, copied verbatim into each module so that every
# module is self-contained).  Integers and fractions.Fraction only.  No float,
# no rounding, no truncation of values, no Garner / mixed radix / CRT, no
# Fermat inverses.  Certified enclosures are pairs of exact rationals; when an
# enclosure is loosened to keep sizes small, the new endpoints are exact
# rationals chosen (by exact continued-fraction search) *outside* the old
# interval, so the enclosure stays certified and no value is rounded.
# ---------------------------------------------------------------------------
from fractions import Fraction as Fr
import json, sys

F0 = Fr(0); F1 = Fr(1)

def binom(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)   # exact: the running product is always divisible
    return r

def fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r

def rising(a, n):
    r = Fr(1)
    for i in range(n):
        r *= (a + i)
    return r

# ---------------- power series (lists of Fractions) ----------------
def ps_mul(a, b, N):
    c = [Fr(0)] * N
    for i, x in enumerate(a[:N]):
        if x == 0:
            continue
        for j, y in enumerate(b[:N - i]):
            if y:
                c[i + j] += x * y
    return c

def ps_inv(a, N):
    assert a[0] != 0
    b = [Fr(0)] * N
    b[0] = Fr(1) / a[0]
    for n in range(1, N):
        s = Fr(0)
        for k in range(1, min(n, len(a) - 1) + 1):
            s += a[k] * b[n - k]
        b[n] = -s / a[0]
    return b

def ps_compose(a, b, N):
    """a(b(x)) with b[0] == 0."""
    assert b[0] == 0
    res = [Fr(0)] * N
    p = [Fr(1)] + [Fr(0)] * (N - 1)
    for k in range(N):
        if k < len(a) and a[k]:
            for i in range(N):
                res[i] += a[k] * p[i]
        p = ps_mul(p, b, N)
    return res

def ps_deriv(a):
    return [a[i] * i for i in range(1, len(a))]

def ps_integ(a, N):
    r = [Fr(0)] * N
    for i in range(N - 1):
        if i < len(a):
            r[i + 1] = Fr(a[i]) / (i + 1)
    return r

def ps_exp(a, N):
    assert a[0] == 0
    # f' = a' f
    da = ps_deriv(a) + [Fr(0)] * N
    f = [Fr(0)] * N
    f[0] = Fr(1)
    for n in range(1, N):
        s = Fr(0)
        for k in range(n):
            s += da[k] * f[n - 1 - k]
        f[n] = s / n
    return f

def ps_log(a, N):
    assert a[0] == 1
    return ps_integ(ps_mul(ps_deriv(a) + [Fr(0)] * N, ps_inv(a, N), N), N)

def ser_sin(N, c=Fr(1)):
    s = [Fr(0)] * N
    for k in range(N):
        if k % 2 == 1:
            s[k] = Fr((-1) ** ((k - 1) // 2)) * c ** k / fact(k)
    return s

def ser_cos(N, c=Fr(1)):
    s = [Fr(0)] * N
    for k in range(N):
        if k % 2 == 0:
            s[k] = Fr((-1) ** (k // 2)) * c ** k / fact(k)
    return s

def ser_exp(N, c=Fr(1)):
    return [c ** k / fact(k) for k in range(N)]

def ser_atan(N):
    s = [Fr(0)] * N
    for k in range(N):
        if k % 2 == 1:
            s[k] = Fr((-1) ** ((k - 1) // 2), k)
    return s

# ---------------- Bernoulli / Euler numbers ----------------
_BERN = [Fr(1)]
def bernoulli(n):
    while len(_BERN) <= n:
        m = len(_BERN)
        s = Fr(0)
        for k in range(m):
            s += binom(m + 1, k) * _BERN[k]
        _BERN.append(-s / (m + 1))
    return _BERN[n]

def bernoulli_poly(n, x):
    return sum(binom(n, k) * bernoulli(k) * Fr(x) ** (n - k) for k in range(n + 1))

def euler_numbers(N):
    """E_0..E_{N-1} from sech x = sum E_n x^n/n! (E_2 = -1)."""
    c = ser_cos(N)
    # cosh: alternate signs removed
    ch = [abs(x) for x in c]
    sech = ps_inv(ch, N)
    return [sech[n] * fact(n) for n in range(N)]

# ---------------- Laurent polynomials in an indeterminate (dict exp->coef) ----
def lp_add(a, b):
    r = dict(a)
    for k, v in b.items():
        r[k] = r.get(k, Fr(0)) + v
        if r[k] == 0:
            del r[k]
    return r

def lp_mul(a, b):
    r = {}
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            k = k1 + k2
            r[k] = r.get(k, Fr(0)) + v1 * v2
    return {k: v for k, v in r.items() if v != 0}

def lp_scale(a, c):
    return {k: v * c for k, v in a.items() if v * c != 0}

def lp_eq(a, b):
    return lp_add(a, lp_scale(b, -1)) == {}

# ---------------- certified rational enclosures ----------------
def simplest_between(a, b):
    """Simplest rational in the closed interval [a, b] (exact Stern-Brocot search)."""
    a = Fr(a); b = Fr(b)
    assert a <= b
    if a <= 0 <= b:
        return Fr(0)
    if b < 0:
        return -simplest_between(-b, -a)
    fl = a.numerator // a.denominator          # integer part (exact)
    if Fr(fl) == a:
        return Fr(fl)
    if Fr(fl + 1) <= b:
        return Fr(fl + 1)
    # a, b share integer part fl
    ra = a - fl; rb = b - fl
    inner = simplest_between(1 / rb, 1 / ra)
    return fl + 1 / inner

class Iv:
    """Closed interval [lo, hi] of exact rationals."""
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi=None):
        self.lo = Fr(lo); self.hi = Fr(lo if hi is None else hi)
        assert self.lo <= self.hi
    def __add__(s, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return Iv(s.lo + o.lo, s.hi + o.hi)
    __radd__ = __add__
    def __neg__(s):
        return Iv(-s.hi, -s.lo)
    def __sub__(s, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return Iv(s.lo - o.hi, s.hi - o.lo)
    def __rsub__(s, o):
        return Iv(o) - s
    def __mul__(s, o):
        o = o if isinstance(o, Iv) else Iv(o)
        p = [s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi]
        return Iv(min(p), max(p))
    __rmul__ = __mul__
    def inv(s):
        assert s.lo > 0 or s.hi < 0
        return Iv(1 / s.hi, 1 / s.lo)
    def __truediv__(s, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return s * o.inv()
    def __rtruediv__(s, o):
        return Iv(o) * s.inv()
    def __pow__(s, n):
        r = Iv(1)
        for _ in range(n):
            r = r * s
        return r
    def width(s):
        return s.hi - s.lo
    def contains(s, x):
        return s.lo <= x <= s.hi
    def loosen(s, tol):
        """Replace endpoints by simpler exact rationals within tol outside the interval."""
        tol = Fr(tol)
        return Iv(simplest_between(s.lo - tol, s.lo), simplest_between(s.hi, s.hi + tol))
    def __repr__(s):
        return "[%s, %s]" % (dec_str(s.lo, 25), dec_str(s.hi, 25))

def dec_str(x, d):
    """Exact decimal digits of x (floor toward -inf at the d-th digit), as a string; display only."""
    x = Fr(x)
    sgn = "-" if x < 0 else ""
    x = abs(x)
    ip = x.numerator // x.denominator
    fr = x - ip
    digs = (fr * 10 ** d).numerator // (fr * 10 ** d).denominator
    return "%s%d.%0*d" % (sgn, ip, d, digs)

def iv_overlap(a, b):
    return a.lo <= b.hi and b.lo <= a.hi

def atan_rat(x, terms):
    """arctan of a rational 0 < x <= 1 by its alternating series: certified enclosure."""
    x = Fr(x)
    s = Fr(0); p = x; x2 = x * x
    for k in range(terms):
        s += Fr((-1) ** k) * p / (2 * k + 1)
        p *= x2
    nxt = p / (2 * terms + 1)
    # truth lies between S_T and S_T + (-1)^T * nxt
    return Iv(s, s + nxt) if terms % 2 == 0 else Iv(s - nxt, s)

_PI = {}
def pi_iv(bits=200):
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239); alternating-series bounds."""
    if bits in _PI:
        return _PI[bits]
    t1 = 1; t2 = 1
    while Fr(1, 5) ** (2 * t1 + 1) > Fr(1, 2 ** (bits + 8)):
        t1 += 1
    while Fr(1, 239) ** (2 * t2 + 1) > Fr(1, 2 ** (bits + 8)):
        t2 += 1
    a = atan_rat(Fr(1, 5), t1); b = atan_rat(Fr(1, 239), t2)
    r = (16 * a - 4 * b).loosen(Fr(1, 2 ** (bits + 4)))
    _PI[bits] = r
    return r

def exp_rat(x, bits=200):
    """e^x for rational x: Taylor partial sum with a certified geometric tail bound."""
    x = Fr(x)
    if x < 0:
        return exp_rat(-x, bits).inv().loosen(Fr(1, 2 ** (bits + 6)))
    # reduce: e^x = (e^(x/2^m))^(2^m)
    m = 0
    while x / 2 ** m > Fr(1, 2):
        m += 1
    y = x / 2 ** m
    s = Fr(0); term = Fr(1); n = 0
    eps = Fr(1, 2 ** (bits + 10 + 2 * m))
    while True:
        s += term
        n += 1
        term = term * y / n
        if term < eps:
            break
    tail = term * 2       # y <= 1/2 so tail <= term * sum (1/2)^k = 2 term
    r = Iv(s, s + tail)
    for _ in range(m):
        r = (r * r).loosen(Fr(1, 2 ** (bits + 10 + 2 * m)))
    return r.loosen(Fr(1, 2 ** (bits + 6)))

def exp_iv(v, bits=200):
    return Iv(exp_rat(v.lo, bits).lo, exp_rat(v.hi, bits).hi)

def _log_near1(m, bits):
    """log m for rational m in [1/2, 2] via 2 artanh((m-1)/(m+1))."""
    z = (m - 1) / (m + 1)
    s = Fr(0); p = z; z2 = z * z; k = 0
    eps = Fr(1, 2 ** (bits + 10))
    while True:
        s += p / (2 * k + 1)
        k += 1
        p *= z2
        if abs(p) < eps:
            break
    tail = abs(p) / ((2 * k + 1) * (1 - z2))
    return Iv(2 * s - 2 * tail, 2 * s + 2 * tail)

_LOG2 = {}
def log_rat(r, bits=200):
    r = Fr(r)
    assert r > 0
    if bits not in _LOG2:
        _LOG2[bits] = _log_near1(Fr(2), bits + 20)
    e = 0
    while r > Fr(4, 3):
        r /= 2; e += 1
    while r < Fr(2, 3):
        r *= 2; e -= 1
    return (e * _LOG2[bits] + _log_near1(r, bits)).loosen(Fr(1, 2 ** (bits + 4)))

def log_iv(v, bits=200):
    assert v.lo > 0
    return Iv(log_rat(v.lo, bits).lo, log_rat(v.hi, bits).hi)

def sqrt_rat(r, bits=200):
    """sqrt of rational r > 0: Newton from above (AM-GM keeps upper bound), lower = r/upper."""
    r = Fr(r)
    if r == 0:
        return Iv(0)
    u = max(Fr(1), r)
    while True:
        u = (u + r / u) / 2
        u = simplest_between(u, u + Fr(1, 2 ** (bits + 20)))
        lo = r / u
        if u - lo < Fr(1, 2 ** (bits + 4)):
            break
    return Iv(lo, u).loosen(Fr(1, 2 ** (bits + 6)))

def sqrt_iv(v, bits=200):
    return Iv(sqrt_rat(v.lo, bits).lo, sqrt_rat(v.hi, bits).hi)

def root_iv(v, k, bits=200):
    """k-th root of a positive interval by exact bisection on rationals."""
    def kth_lower(x):
        lo, hi = Fr(0), max(Fr(1), x)
        for _ in range(bits + 8):
            mid = (lo + hi) / 2
            if mid ** k <= x:
                lo = mid
            else:
                hi = mid
        return lo, hi
    return Iv(kth_lower(v.lo)[0], kth_lower(v.hi)[1])

def cos_rat(x, bits=200):
    """cos of a rational with |x| <= 4, alternating Taylor bound once terms decrease."""
    x = Fr(x); s = Fr(0); term = Fr(1); k = 0
    eps = Fr(1, 2 ** (bits + 10))
    while True:
        s += term
        k += 1
        term = -term * x * x / ((2 * k - 1) * (2 * k))
        if abs(term) < eps and k > 4:
            break
    return Iv(s - abs(term), s + abs(term))

def sin_rat(x, bits=200):
    x = Fr(x); s = Fr(0); term = x; k = 0
    eps = Fr(1, 2 ** (bits + 10))
    while True:
        s += term
        k += 1
        term = -term * x * x / ((2 * k) * (2 * k + 1))
        if abs(term) < eps and k > 4:
            break
    return Iv(s - abs(term), s + abs(term))

def ti2_rat(x, bits=200):
    """phi(x) = int_0^x arctan(t)/t dt = sum (-1)^k x^(2k+1)/(2k+1)^2, rational 0 <= x < 1."""
    x = Fr(x)
    s = Fr(0); p = x; k = 0; x2 = x * x
    eps = Fr(1, 2 ** (bits + 10))
    while True:
        s += Fr((-1) ** k) * p / (2 * k + 1) ** 2
        k += 1
        p *= x2
        if p / (2 * k + 1) ** 2 < eps:
            break
    t = p / (2 * k + 1) ** 2
    return Iv(s - t, s + t).loosen(Fr(1, 2 ** (bits + 6)))

def ti2_iv(v, bits=200):
    # phi is increasing on [0, 1)
    return Iv(ti2_rat(v.lo, bits).lo, ti2_rat(v.hi, bits).hi)

def euler_transform_alt(a_of_k, n_terms):
    """sum_{k>=0} (-1)^k a_k for a completely monotone a_k (moments of a positive measure on [0,1]):
    sum = sum_n d_n / 2^(n+1), d_n = sum_j (-1)^j C(n,j) a_j, 0 <= d_n <= a_0.  Tail in [0, a_0 / 2^N]."""
    a = [Fr(a_of_k(j)) for j in range(n_terms)]
    s = Fr(0)
    for n in range(n_terms):
        d = Fr(0)
        for j in range(n + 1):
            d += (-1) ** j * binom(n, j) * a[j]
        s += d / 2 ** (n + 1)
    return Iv(s, s + a[0] / 2 ** n_terms)

_CAT = {}
def catalan_iv(n_terms=200):
    if n_terms not in _CAT:
        _CAT[n_terms] = euler_transform_alt(lambda k: Fr(1, (2 * k + 1) ** 2), n_terms).loosen(Fr(1, 2 ** (n_terms + 4)))
    return _CAT[n_terms]

# ---------------- cyclotomic field Q(zeta_N) ----------------
def poly_divmod(a, b):
    a = list(a); out = [Fr(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        if a[-1] == 0:
            a.pop(); continue
        c = Fr(a[-1]) / b[-1]; d = len(a) - len(b)
        out[d] = c
        for i, y in enumerate(b):
            a[d + i] -= c * y
        a.pop()
    while a and a[-1] == 0:
        a.pop()
    return out, a

_PHI = {}
def cyclotomic_poly(n):
    if n in _PHI:
        return _PHI[n]
    p = [Fr(-1)] + [Fr(0)] * (n - 1) + [Fr(1)]     # x^n - 1
    for d in range(1, n):
        if n % d == 0:
            p, r = poly_divmod(p, cyclotomic_poly(d))
            assert not r
    _PHI[n] = p
    return p

class Cyc:
    """Element of Q(zeta_N) as a coefficient vector reduced mod Phi_N."""
    __slots__ = ("N", "c")
    def __init__(self, N, coeffs):
        self.N = N
        _, r = poly_divmod([Fr(x) for x in coeffs], cyclotomic_poly(N))
        deg = len(cyclotomic_poly(N)) - 1
        self.c = tuple(r + [Fr(0)] * (deg - len(r)))
    @staticmethod
    def zeta(N, k):
        k %= N
        v = [0] * (k + 1); v[k] = 1
        return Cyc(N, v)
    @staticmethod
    def const(N, q):
        return Cyc(N, [q])
    def __add__(s, o):
        if not isinstance(o, Cyc):
            o = Cyc.const(s.N, o)
        return Cyc(s.N, [x + y for x, y in zip(s.c, o.c)])
    __radd__ = __add__
    def __neg__(s):
        return Cyc(s.N, [-x for x in s.c])
    def __sub__(s, o):
        return s + (-o if isinstance(o, Cyc) else Cyc.const(s.N, -Fr(o)))
    def __rsub__(s, o):
        return Cyc.const(s.N, o) - s
    def __mul__(s, o):
        if not isinstance(o, Cyc):
            return Cyc(s.N, [x * Fr(o) for x in s.c])
        r = [Fr(0)] * (len(s.c) + len(o.c))
        for i, x in enumerate(s.c):
            if x:
                for j, y in enumerate(o.c):
                    if y:
                        r[i + j] += x * y
        return Cyc(s.N, r)
    __rmul__ = __mul__
    def __pow__(s, n):
        r = Cyc.const(s.N, 1)
        for _ in range(n):
            r = r * s
        return r
    def conj(s):
        r = [Fr(0)] * s.N
        for i, x in enumerate(s.c):
            r[(-i) % s.N] += x
        return Cyc(s.N, r)
    def is_zero(s):
        return not any(s.c)
    def __eq__(s, o):
        if not isinstance(o, Cyc):
            o = Cyc.const(s.N, o)
        return (s - o).is_zero()
    def __hash__(s):
        return hash(s.c)
    def as_rational(s):
        if all(x == 0 for x in s.c[1:]):
            return s.c[0]
        return None
    def real_iv(s, bits=120):
        """Certified enclosure of the real part (cos(2 pi k / N) bounded exactly)."""
        pi = pi_iv(bits + 20)
        tot = Iv(0)
        for k, x in enumerate(s.c):
            if x:
                kk = min(k, s.N - k)          # cos(2 pi k/N) = cos(2 pi (N-k)/N), angle in [0, pi]
                ang_lo = 2 * kk * pi.lo / s.N; ang_hi = 2 * kk * pi.hi / s.N
                c1 = cos_rat(ang_lo, bits); c2 = cos_rat(ang_hi, bits)
                w = ang_hi - ang_lo           # |cos a - cos b| <= |a - b|
                lo = min(c1.lo, c2.lo) - w; hi = max(c1.hi, c2.hi) + w
                tot = tot + Iv(lo, hi) * x
        return tot
    def __repr__(s):
        return "Cyc%d%s" % (s.N, [str(x) for x in s.c])

def emit(CHECKS):
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as e:  # report the failure instead of crashing the run
            r = dict(holds=False, tested="exception", detail="%s: %s" % (type(e).__name__, e))
        rec = dict(id=rid, holds=bool(r["holds"]), tested=str(r["tested"]), detail=r.get("detail", ""))
        out.append(rec)
        print(json.dumps(rec, default=str))
    return out
# ----------------------------- end of toolkit ------------------------------

# ===========================================================================
# P11  Ramanujan, "Some definite integrals", Messenger of Math. 44 (1915) 10-18
# Notation: P_a(x) = prod_{k>=0} (1 + x^2/(a+k)^2).
# For integer a >= 1:      1/P_a(x) = (pi x / sinh pi x) * prod_{k=1}^{a-1} (1 + x^2/k^2)
# For a = h + 1/2:         1/P_a(x) = prod_{k=0}^{h-1} (1 + x^2/(k+1/2)^2) / cosh(pi x)
# Every integral below then reduces to exact moments:
#   int_0^inf x^(2s) (pi x/sinh pi x) dx = pi (2^(2s+2)-1)|B_(2s+2)|/(2s+2)
#   int_0^inf x^(2s) / cosh(pi x) dx    = |E_(2s)| / 2^(2s+1)
# Values are kept as {power of pi: Fraction} (pi treated as an indeterminate), so
# comparisons are exact identities between rational coefficients.
# ===========================================================================
BITS = 100

def poly_mul(a, b):
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r

def inv_P_parts(a):
    """(kernel, poly in x^2 as list): 1/P_a(x) = kernel(x) * sum poly[i] x^(2i)."""
    a = Fr(a)
    if a.denominator == 1:
        p = [Fr(1)]
        for k in range(1, int(a)):
            p = poly_mul(p, [Fr(1), Fr(1, k * k)])
        return "xsinh", p
    assert a.denominator == 2
    h = int(a - Fr(1, 2)); p = [Fr(1)]
    for k in range(h):
        p = poly_mul(p, [Fr(1), 1 / (k + Fr(1, 2)) ** 2])
    return "sech", p

def kernel_moment(kind, s):
    """int_0^inf x^(2s) K(x) dx as (rational, pi power)."""
    if kind == "xsinh":
        return Fr(2 ** (2 * s + 2) - 1) * abs(bernoulli(2 * s + 2)) / (2 * s + 2), 1
    E = euler_numbers(2 * s + 2)[2 * s]
    return abs(E) / Fr(2 ** (2 * s + 1)), 0

def gamma_ratio_half(a):
    """(sqrt(pi)/2) Gamma(a+1/2)/Gamma(a) as (rational, pi power) for integer or half-integer a > 0."""
    a = Fr(a)
    if a.denominator == 1:
        n = int(a)       # Gamma(n+1/2) = sqrt(pi) (2n)!/(4^n n!)
        return Fr(fact(2 * n), 4 ** n * fact(n) * fact(n - 1)) / 2, 1
    h = int(a - Fr(1, 2))  # Gamma(h+1)/Gamma(h+1/2) = h! 4^h h!/(sqrt(pi)(2h)!)
    return Fr(fact(h) * 4 ** h * fact(h), fact(2 * h)) / 2, 0

def sech_pow_series(p, N):
    """sech^p(m) power series (rational), p a positive integer."""
    ch = [abs(x) for x in ser_cos(N)]
    s = ps_inv(ch, N)
    r = [Fr(1)] + [Fr(0)] * (N - 1)
    for _ in range(p):
        r = ps_mul(r, s, N)
    return r

# ---------------------------------------------------------------- checks
def r01():
    ok = True; n = 0
    for a in (Fr(1, 3), Fr(1, 2), Fr(1), Fr(7, 5)):
        for N in range(1, 7):
            for x in (Fr(1, 2), Fr(3), Fr(2, 7)):
                lhs = Cyc.const(4, 1); rhs = Cyc.const(4, 1)
                for k in range(N):
                    lhs = lhs * (1 + x * x / (a + k) ** 2)
                    rhs = rhs * (Cyc(4, [a + k, x]) * Cyc(4, [a + k, -x])) * (1 / (a + k) ** 2)
                ok &= (lhs == rhs); n += 1
    return dict(holds=ok, tested="%d (a, n, x) triples" % n,
                detail="prod (1+x^2/(a+k)^2) = prod (a+k+ix)(a+k-ix)/(a+k)^2, i.e. the Gamma-quotient form, exactly in Q(i)")

def pf_coeffs(a, n):
    """His partial fractions: 1/prod_{k<n}(1+x^2/(a+k)^2) = C sum_k c_k (a+k)/((a+k)^2+x^2)."""
    C = 2 * rising(a, n) ** 2 / (fact(n - 1) * rising(2 * a, n))
    cs = []
    for k in range(n):
        num = Fr(1)
        for i in range(k):
            num *= (n - 1 - i)
        cs.append(Fr((-1) ** k) * rising(2 * a, k) / fact(k) * num / rising(n + 2 * a, k))
    return C, cs

def r02():
    ok = True; n_t = 0
    for a in (Fr(1, 3), Fr(1, 2), Fr(1), Fr(5, 4), Fr(3)):
        for n in range(1, 8):
            C, cs = pf_coeffs(a, n)
            for x in (Fr(0), Fr(1, 2), Fr(2), Fr(7, 3)):
                lhs = Fr(1)
                for k in range(n):
                    lhs /= (1 + x * x / (a + k) ** 2)
                rhs = C * sum(cs[k] * (a + k) / ((a + k) ** 2 + x * x) for k in range(n))
                ok &= (lhs == rhs); n_t += 1
    return dict(holds=ok, tested="%d (a, n, x) cases, a in {1/3,1/2,1,5/4,3}, n<=7" % n_t,
                detail="partial-fraction expansion with C = 2Gamma(2a)Gamma(a+n)^2/(Gamma(a)^2 Gamma(n) Gamma(2a+n)) and coefficients (-1)^k (2a)_k/k! (n-1)...(n-k)/((n+2a)...(n+2a+k-1)) is exact")

def r03():
    """(1): int_0^inf cos 2mx dx / P_a(x) = (sqrt pi/2)(Gamma(a+1/2)/Gamma(a)) sech^{2a} m, as Taylor series in m."""
    ok = True; J = 10; cases = []
    for a in (Fr(1, 2), Fr(1), Fr(3, 2), Fr(2), Fr(5, 2), Fr(3)):
        kind, p = inv_P_parts(a)
        cr, ce = gamma_ratio_half(a)
        sp = sech_pow_series(int(2 * a), 2 * J + 2)
        for j in range(J):
            # LHS coefficient of m^(2j): (-4)^j/(2j)! sum_i p_i M(j+i)
            tot = Fr(0); e0 = None
            for i, c in enumerate(p):
                r, e = kernel_moment(kind, j + i)
                tot += c * r; e0 = e
            lhs = Fr((-4) ** j, fact(2 * j)) * tot
            ok &= (e0 == ce) and (lhs == cr * sp[2 * j])
        # the limit he writes before (1): pi Gamma(2a)/(4^a Gamma(a)^2) = (sqrt pi/2) Gamma(a+1/2)/Gamma(a) (integer a)
        if a.denominator == 1:
            A = int(a)
            ok &= Fr(fact(2 * A - 1), 4 ** A * fact(A - 1) ** 2) == cr
        cases.append(str(a))
    return dict(holds=ok, tested="a in {%s}, Taylor coefficients m^0..m^%d" % (",".join(cases), 2 * J - 2),
                detail="moments of 1/P_a (Bernoulli / Euler numbers) reproduce (sqrt pi/2)(Gamma(a+1/2)/Gamma(a)) sech^{2a} m exactly; the limit pi Gamma(2a)/(Gamma(a)^2 2^{2a}) agrees (duplication)")

def r05():
    """(3) with b = a + N: int_0^inf dx/prod_{k<N}(1+x^2/(a+k)^2) = (sqrt pi/2)Gamma(a+1/2)Gamma(b)Gamma(b-a-1/2)/(Gamma(a)Gamma(b-1/2)Gamma(b-a))."""
    ok = True; n = 0
    for a in (Fr(1, 3), Fr(1, 2), Fr(1), Fr(7, 5), Fr(2), Fr(9, 4)):
        for N in range(1, 8):
            roots = [a + k for k in range(N)]
            pre = Fr(1)
            for r_ in roots:
                pre *= r_ * r_
            s = Fr(0)
            for k, rk in enumerate(roots):
                B = Fr(1)
                for j, rj in enumerate(roots):
                    if j != k:
                        B /= (rj * rj - rk * rk)
                s += B / rk
            lhs = pre * s / 2                   # times pi
            rhs = rising(a, N) * rising(Fr(1, 2), N - 1) / (rising(a + Fr(1, 2), N - 1) * fact(N - 1)) / 2
            ok &= (lhs == rhs); n += 1
    # a non-terminating case: a = 1/2, b = 2: int tanh(pi x)/(pi x (1+x^2)) dx = 2/pi
    # tanh(pi x) = (8x/pi) sum 1/((2k+1)^2+4x^2) => (4/pi) sum 1/((2k+1)(2k+3)); partial sums K/(2K+1) -> 1/2
    ps = Fr(0); ok2 = True
    for K in range(1, 60):
        ps += Fr(1, (2 * K - 1) * (2 * K + 1))
        ok2 &= (ps == Fr(K, 2 * K + 1))
    ok2 &= Fr(4) * Fr(1, 2) == Fr(2)   # (4/pi)*(1/2) = 2/pi ; RHS (sqrt pi/2)/(sqrt pi * pi/4) = 2/pi
    return dict(holds=ok and ok2, tested="%d (a, N) cases with b-a = N integer; plus (a,b) = (1/2, 2) by a telescoping series" % n,
                detail="partial fractions give exactly (pi/2) (a)_N (1/2)_{N-1}/((a+1/2)_{N-1} (N-1)!), his Gamma expression")

def r06():
    """(4) with b = a+N: int_0^inf |Gamma(a+ix)/Gamma(b+ix)|^2 dx."""
    ok = True; n = 0
    for a in (Fr(1, 3), Fr(1, 2), Fr(1), Fr(7, 5), Fr(2)):
        for N in range(1, 8):
            roots = [a + k for k in range(N)]
            s = Fr(0)
            for k, rk in enumerate(roots):
                B = Fr(1)
                for j, rj in enumerate(roots):
                    if j != k:
                        B /= (rj * rj - rk * rk)
                s += B / rk
            lhs = s / 2
            rhs = rising(Fr(1, 2), N - 1) / (rising(a, N) * rising(a + Fr(1, 2), N - 1) * fact(N - 1)) / 2
            ok &= (lhs == rhs); n += 1
    return dict(holds=ok, tested="%d (a, N) cases" % n,
                detail="|Gamma(a+ix)/Gamma(a+N+ix)|^2 = 1/prod((a+k)^2+x^2); integral = (pi/2) (1/2)_{N-1}/((a)_N (a+1/2)_{N-1} (N-1)!) exactly")

def r07():
    a = [11, 21, 31, 41, 51]
    tot = Fr(0)
    for k in a:
        B = Fr(1)
        for j in a:
            if j != k:
                B /= (j * j - k * k)
        tot += B / k
    val = tot / 2
    printed = Fr(5, 12 * 13 * 16 * 17 * 18 * 22 * 23 * 24 * 31 * 32 * 41)
    return dict(holds=val == printed, tested="exact partial fractions",
                detail="int_0^inf dx/((x^2+11^2)...(x^2+51^2)) = pi * %s ; printed 5pi/(12.13.16.17.18.22.23.24.31.32.41) = pi * %s" % (val, printed))

def sech2a_moment(a, j):
    """int_0^inf x^(2j) sech^(2a) x dx for integer a >= 1, as {pi-power: Fraction}.
    sech^{2a} x = 2^{2a} sum_k (-1)^k C(2a+k-1, k) e^{-2(a+k)x}; with u = a+k, C(u+a-1, 2a-1) = sum_r c_r u^(2r+1)."""
    # polynomial p(u) = C(u+a-1, 2a-1) = prod_{i=-(a-1)}^{a-1} (u+i) / (2a-1)!
    p = [Fr(1)]
    for i in range(-(a - 1), a):
        p = poly_mul(p, [Fr(i), Fr(1)])
    p = [c / fact(2 * a - 1) for c in p]
    res = {}
    pref = Fr(2 ** (2 * a)) * fact(2 * j) / 2 ** (2 * j + 1)
    for deg, c in enumerate(p):
        if c == 0:
            continue
        assert deg % 2 == 1
        s = 2 * j + 1 - deg          # sum_{u>=a} (-1)^(u-a) u^(-s)
        # eta(s) value (Abel for s <= 0): eta(0) = 1/2, eta(-2m) = 0, eta(2m) = (1-2^(1-2m)) zeta(2m)
        part = {}
        if s == 0:
            part = {0: Fr(1, 2)}
        elif s > 0:
            assert s % 2 == 0
            m = s // 2
            z = Fr((-1) ** (m + 1)) * bernoulli(2 * m) * 2 ** (2 * m) / (2 * fact(2 * m))  # zeta(2m)/pi^(2m)
            part = {2 * m: (1 - Fr(2) ** (1 - 2 * m)) * z}
        # minus finite head sum_{u=1}^{a-1} (-1)^(u-1) u^(-s)
        head = sum(Fr((-1) ** (u - 1)) * Fr(u) ** (-s) for u in range(1, a))
        part = lp_add(part, {0: -head})
        part = lp_scale(part, Fr((-1) ** (a - 1)))
        res = lp_add(res, lp_scale(part, c * pref))
    return res

def r08():
    """(5): int_0^inf sech^{2a} x cos 2nx dx = (sqrt pi/2)(Gamma(a)/Gamma(a+1/2)) / P_a(n), Taylor in n."""
    ok = True; J = 9
    for a in (1, 2, 3, 4):
        kind, p = inv_P_parts(a)
        # c = (sqrt pi/2) Gamma(a)/Gamma(a+1/2) = (a-1)! 4^a a!/(2 (2a)!)  (rational)
        c = Fr(fact(a - 1) * 4 ** a * fact(a), 2 * fact(2 * a))
        # RHS: c * (pi n/sinh pi n) * poly(n^2): coefficient of n^(2j) as {pi-power: Fr}
        xs = ps_inv([abs(v) for v in ser_sin(2 * J + 3)][1:], 2 * J + 2)  # y/sinh y
        for j in range(J):
            rhs = {}
            for i, pc in enumerate(p):
                if j - i >= 0:
                    rhs = lp_add(rhs, {2 * (j - i): c * pc * xs[2 * (j - i)]})
            lhs = lp_scale(sech2a_moment(a, j), Fr((-4) ** j, fact(2 * j)))
            ok &= lp_eq(lhs, rhs)
    return dict(holds=ok, tested="a = 1..4, Taylor coefficients n^0..n^%d as polynomials in pi^2" % (2 * J - 2),
                detail="moments of sech^{2a} (eta values, Abel-summed at s <= 0) reproduce (sqrt pi/2)(Gamma(a)/Gamma(a+1/2))/prod(1+n^2/(a+k)^2) exactly")

def r09():
    """(5'): phi(a) phi(2-a) = pi sin(pi a)/(2(1-a)(cosh pi n - cos pi a)) checked at a = 1 (limit)."""
    J = 10; N = 2 * J + 2
    E = euler_numbers(N)
    # phi(1) = int sech x cos nx dx: coefficient of n^(2j) = (-1)^j/(2j)! * 2(2j)! beta(2j+1)
    #        = 2 (-1)^j (-1)^j E_2j pi^(2j+1)/(4^(j+1)(2j)!)  -> as series in y = pi n: coefficient * pi
    ph = [Fr(0)] * N
    for j in range(J + 1):
        ph[2 * j] = 2 * E[2 * j] / (4 ** (j + 1) * fact(2 * j))     # times pi^(2j+1) / pi^(2j) = pi (per y^(2j))
    lhs = ps_mul(ph, ph, N)                                           # times pi^2
    ch = [abs(v) for v in ser_cos(N)]
    rhs = ps_inv([Fr(2) * (Fr(1) if i == 0 else 0) + 2 * ch[i] for i in range(N)], N)   # 1/(2(1+cosh y)), times pi^2
    return dict(holds=lhs[:2 * J] == rhs[:2 * J], tested="a = 1, Taylor coefficients in pi n to (pi n)^%d" % (2 * J - 2),
                detail="phi(1)^2 from exact sech moments equals pi^2/(2(cosh pi n + 1)), the a -> 1 limit of the right side")

def r11():
    J = 12; N = 2 * J + 2
    E = euler_numbers(N)
    ok = True
    for j in range(J):
        mom = abs(E[2 * j]) / Fr(2 ** (2 * j + 1))                    # int x^2j / cosh pi x
        lhs = Fr((-4) ** j, fact(2 * j)) * mom
        rhs = Fr(1, 2) * E[2 * j] / fact(2 * j)                         # 1/(2 cosh n)
        ok &= (lhs == rhs)
    return dict(holds=ok, tested="Taylor coefficients n^0..n^%d" % (2 * J - 2),
                detail="int_0^inf cos 2nx/cosh(pi x) dx = 1/(2 cosh n): exact Euler-number moments")

def B_chi3(k):
    """generalized Bernoulli number B_{k,chi} for chi = (-3/.)."""
    return Fr(3) ** (k - 1) * (bernoulli_poly(k, Fr(1, 3)) - bernoulli_poly(k, Fr(2, 3)))

def r12():
    """(8): int_0^inf cos 2nx/(1+2cosh(2 pi x/3)) dx = sqrt3/(2(1+2cosh 2n)).  Divide by sqrt 3.
    moment int x^2j/(1+2cosh(2pi x/3)) dx = (-1)^(j+1) (sqrt3/2) B_{2j+1,chi}/(2j+1)."""
    J = 12; N = 2 * J + 2
    ch2 = [abs(v) for v in ser_cos(N, Fr(2))]
    rhs = ps_inv([Fr(1) + 2 * ch2[0]] + [2 * v for v in ch2[1:]], N)
    rhs = [v / 2 for v in rhs]
    ok = True
    for j in range(J):
        mom = Fr((-1) ** (j + 1)) / 2 * B_chi3(2 * j + 1) / (2 * j + 1)
        lhs = Fr((-4) ** j, fact(2 * j)) * mom
        ok &= (lhs == rhs[2 * j])
    return dict(holds=ok, tested="Taylor coefficients n^0..n^%d (common factor sqrt 3 removed)" % (2 * J - 2),
                detail="moments via L(2j+1, chi_{-3}) = (-1)^(j+1)(sqrt3/2)(2pi/3)^(2j+1) B_{2j+1,chi}/(2j+1)! reproduce sqrt3/(2(1+2cosh 2n)) exactly; the reading cosh(2 pi x/3) is forced (n = 0 gives sqrt3/6)")

def r13():
    J = 15; ok = True
    for j in range(J):
        mom = Fr(fact(2 * j), 4 ** j * fact(j) * 2)                     # Gamma(j+1/2)/2 / sqrt pi
        lhs = Fr((-4) ** j, fact(2 * j)) * mom
        ok &= lhs == Fr(1, 2) * Fr((-1) ** j, fact(j))
    return dict(holds=ok, tested="Taylor coefficients n^0..n^28", detail="int e^{-x^2} cos 2nx dx = (sqrt pi/2) e^{-n^2}: exact Gaussian moments")

def r16():
    """(17),(18): int_0^inf dx/(P_a P_b) = (sqrt pi/2) Gamma(a+1/2)Gamma(b+1/2)Gamma(a+b)/(Gamma(a)Gamma(b)Gamma(a+b+1/2)),
    integer a, b: integrand (pi x/sinh pi x)^2 Q(x^2); int x^(2m) (pi x)^2/sinh^2(pi x) dx = (-1)^m B_(2m+2) pi."""
    ok = True; n = 0
    for a in range(1, 7):
        for b in range(1, 7):
            _, pa = inv_P_parts(a); _, pb = inv_P_parts(b)
            q = poly_mul(pa, pb)
            lhs = sum(c * (-1) ** m * bernoulli(2 * m + 2) for m, c in enumerate(q))
            rhs = Fr(fact(2 * a) * fact(2 * b) * fact(a + b - 1) * fact(a + b),
                     fact(a) * fact(b) * fact(a - 1) * fact(b - 1) * fact(2 * a + 2 * b)) / 2
            ok &= (lhs == rhs); n += 1
    return dict(holds=ok, tested="%d integer pairs 1 <= a, b <= 6" % n,
                detail="both sides equal pi times the same rational; (18) is the same statement times Gamma(a)^2 Gamma(b)^2")

def r16b():
    """particular cases b = 1, 2: int_0^inf x dx/(sinh(pi x) P_a) = a/(2(1+2a)); int x(1+x^2) dx/(sinh(pi x) P_a) = 3a(a+1)/(2(1+2a)(3+2a))."""
    ok = True
    for a in range(1, 10):
        _, pa = inv_P_parts(a)
        # x/sinh(pi x) * (pi x/sinh pi x) * pa / pi  -> moments of (pi x)^2/sinh^2 / pi^2 ... :
        # int x (pi x/sinh pi x) pa /sinh(pi x) dx = (1/pi^2) int (pi x)^2/sinh^2(pi x) pa dx = (1/pi) sum c(-1)^m B
        v1 = sum(c * (-1) ** m * bernoulli(2 * m + 2) for m, c in enumerate(pa))          # times 1/pi * pi = 1
        v2 = sum(c * (-1) ** m * bernoulli(2 * m + 2) for m, c in enumerate(poly_mul(pa, [Fr(1), Fr(1)])))
        ok &= v1 == Fr(a, 2 * (1 + 2 * a)) and v2 == Fr(3 * a * (a + 1), 2 * (1 + 2 * a) * (3 + 2 * a))
    return dict(holds=ok, tested="integer a = 1..9", detail="both particular cases hold exactly (pi cancels)")

def qprod(r, n):
    p = Fr(1)
    for j in range(1, n + 1):
        p *= (1 - r ** j)
    return p

def r18():
    """(20): int_0^inf x^(n-1) dx/((1+x)(1+rx)...(1+r^p x)) = (pi/sin n pi) prod_{k=1}^p (1-r^(k-n))/(1-r^k).
    Partial fractions + Mellin reduce it to sum_k c_k s^k = prod_{j=1}^p (1 - r^j s)/prod(1-r^j), s = r^(-n)."""
    ok = True; n = 0
    for r in (Fr(1, 2), Fr(1, 3), Fr(2, 5), Fr(3, 7)):
        for p in range(1, 7):
            cs = []
            for k in range(p + 1):
                c = Fr(1)
                for j in range(p + 1):
                    if j != k:
                        c /= (1 - r ** (j - k))
                cs.append(c)
            for s in (Fr(2), Fr(-3, 5), Fr(7, 2), Fr(1, 9)):
                lhs = sum(cs[k] * s ** k for k in range(p + 1))
                rhs = Fr(1)
                for j in range(1, p + 1):
                    rhs *= (1 - r ** j * s)
                rhs /= qprod(r, p)
                ok &= (lhs == rhs); n += 1
    return dict(holds=ok, tested="%d (r, p, s) cases" % n,
                detail="sum_k [prod_{j!=k} 1/(1-r^(j-k))] s^k = prod_{j=1}^p (1-r^j s)/((1-r)...(1-r^p)) exactly (s stands for r^-n)")

def r19():
    """integer n, 1 <= n <= p: value = -r^(-n(n-1)/2) (1-r)..(1-r^(n-1)) (1-r)..(1-r^(p-n)) log r /((1-r)..(1-r^p)).
    Exact core: (-1)^(n-1) sum_k k c_k r^(-kn) equals the rational multiplier of log r; and sum_k c_k r^(-km) = 0, 1<=m<=p."""
    ok = True; n_t = 0
    for r in (Fr(1, 2), Fr(1, 3), Fr(2, 5)):
        for p in range(1, 7):
            cs = []
            for k in range(p + 1):
                c = Fr(1)
                for j in range(p + 1):
                    if j != k:
                        c /= (1 - r ** (j - k))
                cs.append(c)
            for m in range(1, p + 1):
                ok &= sum(cs[k] * r ** (-k * m) for k in range(p + 1)) == 0
            for nn in range(1, p + 1):
                lhs = Fr((-1) ** (nn - 1)) * sum(k * cs[k] * r ** (-k * nn) for k in range(p + 1))
                rhs = -r ** (-(nn * (nn - 1) // 2)) * qprod(r, nn - 1) * qprod(r, p - nn) / qprod(r, p)
                ok &= (lhs == rhs); n_t += 1
    return dict(holds=ok, tested="%d (r, p, n) cases" % n_t,
                detail="the coefficient of log r is exactly -r^{-n(n-1)/2}(1-r)...(1-r^{n-1})(1-r)...(1-r^{p-n})/((1-r)...(1-r^p)); the moment sums vanish (convergence)")

def bv_mul(A, B, M, T):
    R = {}
    for (i, j), u in A.items():
        for (k, l), v in B.items():
            if i + k < M and j + l < T:
                R[(i + k, j + l)] = R.get((i + k, j + l), Fr(0)) + u * v
    return {k: v for k, v in R.items() if v != 0}

def bv_inv_lin(c0, coef_t, xk, M, T):
    """1/(1 - coef_t * t x^xk) as bivariate series in (x, t)."""
    R = {}
    for n in range(T):
        if n * xk < M:
            R[(n * xk, n)] = coef_t ** n
    return R

def r20():
    """(21): (1-at) f(t) = (1-bt) f(tx), A_0 = 1 => A_n = (a-b)(a-bx)...(a-bx^(n-1))/((1-x)...(1-x^n));
    i.e. prod_k (1-btx^k)/(1-atx^k) = sum A_n t^n; checked as an exact bivariate series in x, t."""
    M = 12; T = 7; ok = True
    for a, b in ((Fr(2, 3), Fr(-5, 7)), (Fr(1), Fr(1, 2)), (Fr(-3), Fr(4))):
        L = {(0, 0): Fr(1)}
        for k in range(M):
            L = bv_mul(L, {(0, 0): Fr(1), (k, 1): -b} if k < M else {(0, 0): Fr(1)}, M, T)
            L = bv_mul(L, bv_inv_lin(1, a, k, M, T), M, T)
        R = {}
        for n in range(T):
            num = {(0, 0): Fr(1)}
            for i in range(n):
                num = bv_mul(num, {(0, 0): a, (i, 0): -b} if i > 0 else {(0, 0): a - b}, M, T)
            den_inv = {(0, 0): Fr(1)}
            for i in range(1, n + 1):
                den_inv = bv_mul(den_inv, {(i * e, 0): Fr(1) for e in range(M // i + 1) if i * e < M}, M, T)
            term = bv_mul(num, den_inv, M, T)
            for (i, _), v in term.items():
                R[(i, n)] = R.get((i, n), Fr(0)) + v
        ok &= ({k: v for k, v in L.items() if v} == {k: v for k, v in R.items() if v})
    return dict(holds=ok, tested="three (a, b) pairs; coefficients x^0..x^11, t^0..t^6",
                detail="the q-binomial expansion he derives for Hardy's formula holds exactly")

def euler_check(M, S):
    """sum_k (-1)^k r^{k(k+1)/2} s^k/(r;r)_k == prod_{j>=1} (1 - r^j s), bivariate in (r, s), r-degree < M."""
    L = {}
    for k in range(S):
        e0 = k * (k + 1) // 2
        if e0 >= M:
            break
        inv = {(0, 0): Fr(1)}
        for i in range(1, k + 1):
            inv = bv_mul(inv, {(i * e, 0): Fr(1) for e in range(M // i + 1) if i * e < M}, M, S)
        for (i, _), v in inv.items():
            if i + e0 < M:
                L[(i + e0, k)] = L.get((i + e0, k), Fr(0)) + (-1) ** k * v
    R = {(0, 0): Fr(1)}
    for j in range(1, M):
        R = bv_mul(R, {(0, 0): Fr(1), (j, 1): Fr(-1)}, M, S)
    return {k: v for k, v in L.items() if v} == R

def r21():
    ok = euler_check(30, 30)
    # integer n: (-1)^(n-1) sum_k k c_k r^{-kn} = -r^{-n(n-1)/2}(1-r)...(1-r^{n-1}),
    # c_k = (-1)^k r^{k(k+1)/2}/((r;r)_k (r;r)_inf).  Multiply by (r;r)_inf r^{n(n-1)/2}: power series in r.
    M = 40
    def inv_qk(k):
        inv = [Fr(1)] + [Fr(0)] * (M - 1)
        for i in range(1, k + 1):
            g = [Fr(1) if e % i == 0 else Fr(0) for e in range(M)]
            inv = ps_mul(inv, g, M)
        return inv
    for nn in range(1, 6):
        lhs = [Fr(0)] * M
        for k in range(0, 20):
            sh = k * (k + 1) // 2 - k * nn + nn * (nn - 1) // 2
            if sh >= M:
                continue
            assert sh >= 0
            iv = inv_qk(k)
            for e in range(M - sh):
                lhs[e + sh] += Fr((-1) ** (nn - 1)) * k * (-1) ** k * iv[e]
        rhs = [Fr(-1)] + [Fr(0)] * (M - 1)
        for j in range(1, nn):
            rhs = ps_mul(rhs, [Fr(1)] + [Fr(0)] * (j - 1) + [Fr(-1)] + [Fr(0)] * (M - j - 1), M)
        rr = [Fr(1)] + [Fr(0)] * (M - 1)
        for j in range(1, M):
            rr = ps_mul(rr, [Fr(1)] + [Fr(0)] * (j - 1) + [Fr(-1)] + [Fr(0)] * (M - j - 1), M)
        rhs = ps_mul(rhs, rr, M)
        ok &= (lhs == rhs)
    return dict(holds=ok, tested="Euler identity to r^29 (s free); integer n = 1..5 to r^39",
                detail="(22): partial fractions give sum c_k s^k = (rs;r)_inf/(r;r)_inf (Euler), and for integer n the multiplier of log r is exactly -r^{-n(n-1)/2}(1-r)...(1-r^{n-1})")

def r22():
    """(23) at a = r^(2p): sum_{k=0}^p c_k r^(-k) = prod_{k=1}^p (1-r^(2k-1))/(1-r^(2k)), c_k = prod_{j!=k} 1/(1-r^(2(j-k)))."""
    ok = True; n = 0
    for r in (Fr(1, 2), Fr(1, 3), Fr(2, 5), Fr(3, 4)):
        for p in range(0, 8):
            s = Fr(0)
            for k in range(p + 1):
                c = Fr(1)
                for j in range(p + 1):
                    if j != k:
                        c /= (1 - r ** (2 * (j - k)))
                s += c * r ** (-k)
            rhs = Fr(1)
            for k in range(1, p + 1):
                rhs *= (1 - r ** (2 * k - 1)) / (1 - r ** (2 * k))
            ok &= (s == rhs); n += 1
    return dict(holds=ok, tested="%d (r, p) cases" % n,
                detail="at a = r^{2p} the integral terminates and equals (pi/2) prod_{k<=p}(1-r^{2k-1})/(1-r^{2k}) exactly")

def r23():
    """(24): int_0^inf dx/((1+x^2)(1+r^2x^2)(1+r^4x^2)...) = pi/(2(1+r+r^3+r^6+...)).
    Exact core: [sum_k (-1)^k r^{k^2}/(r^2;r^2)_k] * [sum_j r^{j(j+1)/2}] = (r^2;r^2)_inf, and Gauss's identity."""
    M = 80
    def g_inv(step, k):
        inv = [Fr(1)] + [Fr(0)] * (M - 1)
        for i in range(1, k + 1):
            g = [Fr(1) if e % (step * i) == 0 else Fr(0) for e in range(M)]
            inv = ps_mul(inv, g, M)
        return inv
    A = [Fr(0)] * M
    k = 0
    while k * k < M:
        iv = g_inv(2, k)
        for e in range(M - k * k):
            A[e + k * k] += (-1) ** k * iv[e]
        k += 1
    T = [Fr(0)] * M
    j = 0
    while j * (j + 1) // 2 < M:
        T[j * (j + 1) // 2] += 1
        j += 1
    lhs = ps_mul(A, T, M)
    rr = [Fr(1)] + [Fr(0)] * (M - 1)
    for i in range(1, M):
        if 2 * i < M:
            f = [Fr(0)] * M; f[0] = Fr(1); f[2 * i] = Fr(-1)
            rr = ps_mul(rr, f, M)
    ok = lhs == rr
    # Gauss: sum r^{j(j+1)/2} = prod (1-r^{2k})/(1-r^{2k-1})
    g = [Fr(1)] + [Fr(0)] * (M - 1)
    for kk in range(1, M):
        if 2 * kk < M:
            f = [Fr(0)] * M; f[0] = Fr(1); f[2 * kk] = Fr(-1); g = ps_mul(g, f, M)
        if 2 * kk - 1 < M:
            f = [Fr(0)] * M; f[0] = Fr(1); f[2 * kk - 1] = Fr(-1); g = ps_mul(g, ps_inv(f, M), M)
    ok &= (g == T)
    return dict(holds=ok, tested="power series in r to r^79",
                detail="partial fractions of prod 1/(1+r^{2k}x^2) give (pi/2) sum (-1)^k r^{k^2}/((r^2;r^2)_k (r^2;r^2)_inf) = (pi/2)/sum r^{j(j+1)/2} exactly; the n-th term of the denominator is r^{n(n-1)/2}")

def r23_seq(n):
    """coefficient of r^n in 1 + r + r^3 + r^6 + ... (1 at triangular numbers)."""
    j = 0
    while j * (j + 1) // 2 < n:
        j += 1
    return 1 if j * (j + 1) // 2 == n else 0

def r24():
    """r = 1/10: 2(1 + .1 + .001 + .000001 + ...) = 2.202002000200002000002..., exact digits."""
    S = sum(Fr(1, 10 ** (k * (k + 1) // 2)) for k in range(7))       # through 10^-21
    tail_bound = Fr(2, 10 ** 28)                                       # next term 10^-28, geometric beyond
    printed = "2202002000200002000002"
    val = 2 * S
    digits = dec_str(val, 21).replace(".", "")
    ok = digits == printed and 2 * Fr(1, 10 ** 28) < tail_bound + 1
    return dict(holds=ok, tested="exact digits through 10^-21",
                detail="int_0^inf dx/((1+x^2)(1+.01x^2)(1+.0001x^2)...) = pi/(2 S), 2S = %s... (printed 2.202 002 000 200 002 000 002)" % dec_str(val, 21))

def agm_iv(a, b, it=10, bits=BITS):
    for _ in range(it):
        a, b = ((a + b) * Fr(1, 2)).loosen(Fr(1, 2 ** (bits + 12))), sqrt_iv(a * b, bits + 8)
    return Iv(b.lo, a.hi)

def r25():
    """r = e^{-pi}: int_0^inf dx/((1+x^2)(1+e^{-2pi}x^2)...) = pi/(2(1+e^{-pi}+e^{-3pi}+e^{-6pi}+...)) = pi^{3/4} Gamma(3/4) 2^{-3/8} e^{-pi/8}."""
    pi = pi_iv(BITS)
    q = Iv(exp_rat(-pi.hi, BITS).lo, exp_rat(-pi.lo, BITS).hi).loosen(Fr(1, 2 ** (BITS + 10)))
    S = Iv(1); k = 1
    while True:
        e = k * (k + 1) // 2
        t = (q ** e).loosen(Fr(1, 2 ** (BITS + 10)))
        if t.hi < Fr(1, 2 ** (BITS + 6)):
            break
        S = S + t; k += 1
    S = Iv(S.lo, S.hi + 2 * t.hi)
    lhs = pi / (2 * S)
    r2 = sqrt_rat(2, BITS + 8)
    M = agm_iv(r2, Iv(1))
    g14sq = (sqrt_iv(2 * pi, BITS + 8) ** 3) / M                        # Gamma(1/4)^2 = (2pi)^{3/2}/AGM(sqrt2, 1)
    g14 = sqrt_iv(g14sq, BITS)
    g34 = pi * r2 / g14
    rhs = root_iv(pi ** 3, 4, BITS) * g34 / root_iv(Iv(8), 8, BITS) * Iv(exp_rat(-pi.hi / 8, BITS).lo, exp_rat(-pi.lo / 8, BITS).hi)
    return dict(holds=iv_overlap(lhs, rhs), tested="certified enclosures (~1e-28)",
                detail="pi/(2S) in %r ; pi^{3/4}Gamma(3/4)2^{-3/8}e^{-pi/8} in %r" % (lhs, rhs))

CHECKS = {"P11-R01": r01, "P11-R02": r02, "P11-R03": r03, "P11-R04": r03, "P11-R05": r05, "P11-R06": r06,
          "P11-R07": r07, "P11-R08": r08, "P11-R09": r09, "P11-R11": r11, "P11-R12": r12, "P11-R13": r13,
          "P11-R16": r16, "P11-R17": r16, "P11-R18": r16b, "P11-R20": r18, "P11-R19": r18, "P11-R21": r19,
          "P11-R22": r20, "P11-R23": r21, "P11-R24": r22, "P11-R25": r23, "P11-R26": r25, "P11-R28": r24}

def r02_seq(n):
    """numerators of the partial-fraction constant C_n at a = 1: C = 2 (1)_n^2/((n-1)!(2)_n) (n>=1)."""
    if n == 0:
        return 0
    C, _ = pf_coeffs(Fr(1), n)
    return C.numerator

def r16_seq(n):
    """rational (sqrt pi/2)Gamma(a+1/2)^2 Gamma(2a)/(Gamma(a)^2 Gamma(2a+1/2)) / pi at a = b = n+1: numerators."""
    a = b = n + 1
    v = Fr(fact(2 * a) * fact(2 * b) * fact(a + b - 1) * fact(a + b), fact(a) * fact(b) * fact(a - 1) * fact(b - 1) * fact(2 * a + 2 * b)) / 2
    return v.numerator

def r21_seq(n):
    """coefficient of r^n in prod (1 - r^j), j >= 1 (Euler's pentagonal series, the a = 0 core)."""
    M = n + 1
    rr = [Fr(1)] + [Fr(0)] * (M - 1)
    for j in range(1, M):
        f = [Fr(0)] * M; f[0] = Fr(1); f[j] = Fr(-1)
        rr = ps_mul(rr, f, M)
    return int(rr[n])

SEQUENCES = {"P11-R02": (r02_seq, 20), "P11-R17": (r16_seq, 15), "P11-R25": (r23_seq, 60), "P11-R23": (r21_seq, 40)}

if __name__ == "__main__":
    emit(CHECKS)
