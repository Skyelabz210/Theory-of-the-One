"""P22 -- exact-integer / exact-rational algorithms for Ramanujan's own results (1927 Collected Papers).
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

# ---------------------------------------------------------------------------
# Exact evaluator for integrals over the real line of products of reciprocal
# Gamma pairs  1/(Gamma(a + l x) Gamma(b - l x))  times a trigonometric
# polynomial in e^{i pi x} (and optionally a polynomial in x).
# For a, b both integers or both half-integers with a + b >= 1 an integer:
#   1/(Gamma(a+y)Gamma(b-y)) = s * T(y) / (pi * prod_{j=1-a}^{b-1} (j - y)),
#   T = sin(pi y) (s = (-1)^a) or cos(pi y) (s = (-1)^(a-1/2)),
# because 1/Gamma(a+y) = Gamma(1-a-y) sin(pi(a+y))/pi.  The integrand is then
# (trig polynomial) x (rational function) and is entire; its integral is the
# finite sum over the real poles r of the rational part:
#   sum_r sum_s A_{r,s} sum_k t_k e^{i pi k r} FP_s(k),
#   FP_s(k) = finite part of int e^{i pi k u} u^{-s} du = pi i^s (pi k)^{s-1} sgn(k)/(s-1)!.
# Coefficients live in Q(zeta_12) (enough for poles at multiples of 1/6);
# results are {power of sqrt(pi): Cyc12}.  Everything is exact.
# ---------------------------------------------------------------------------
ZN = 12

def _z(k):
    return Cyc.zeta(ZN, k)

I12 = Cyc.zeta(ZN, 3)

def trig_sin(l):
    """sin(pi l x) as {freq k: coeff}, freq in units of pi."""
    h = I12 * Fr(-1, 2)          # 1/(2i) = -i/2
    return {l: h, -l: -h}

def trig_cos(l):
    return {l: Cyc.const(ZN, Fr(1, 2)), -l: Cyc.const(ZN, Fr(1, 2))}

def trig_exp(k):
    return {k: Cyc.const(ZN, 1)}

def trig_mul(A, B):
    R = {}
    for k1, v1 in A.items():
        for k2, v2 in B.items():
            k = k1 + k2
            R[k] = R.get(k, Cyc.const(ZN, 0)) + v1 * v2
    return {k: v for k, v in R.items() if not v.is_zero()}

def is_half(a):
    return Fr(a).denominator == 2

def recip_gamma_pair(a, b, l=1):
    """1/(Gamma(a+lx)Gamma(b-lx)) -> (scalar Fr, pi power, trig dict, list of real roots in x)."""
    a = Fr(a); b = Fr(b)
    assert (a + b).denominator == 1
    assert a.denominator in (1, 2) and b.denominator == a.denominator
    if a.denominator == 1:
        sgn = (-1) ** (int(a) % 2); T = trig_sin(l)
    else:
        sgn = (-1) ** (int(a - Fr(1, 2)) % 2); T = trig_cos(l)
    if a + b < 1:
        # Gamma(1-a-y)/Gamma(b-y) = prod_{j=b}^{-a} (j - y): a polynomial numerator, no poles
        p = [Fr(1)]
        j = b
        while j <= -a:
            p = poly_mul_(p, [Fr(j), Fr(-l)]); j += 1
        return Fr(sgn), -1, T, [], p
    js = []
    j = 1 - a
    while j <= b - 1:
        js.append(j); j += 1
    # prod (j - l x) = prod (-l)(x - j/l)
    scal = Fr(sgn) * Fr(-1, l) ** len(js)
    return scal, -1, T, [j / l for j in js], [Fr(1)]

def poly_mul_(a, b):
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r

def laurent_at(r, roots, mult, poly, order):
    """Coefficients A_{r,s}, s = 1..m, of poly(x)/prod (x-rho)^mult at the pole r."""
    m = mult[r]
    # g(x) = poly(x) / prod_{rho != r} (x - rho)^mult ; Taylor at r to order m-1
    N = m
    # poly shifted: poly(r + u)
    g = [Fr(0)] * N
    for d, c in enumerate(poly):
        # (r+u)^d
        for i in range(min(d, N - 1) + 1):
            g[i] += c * binom(d, i) * Fr(r) ** (d - i)
    for rho in roots:
        if rho == r:
            continue
        # 1/(u + (r - rho))^mult
        dlt = Fr(r - rho)
        inv = [Fr((-1) ** i) / dlt ** (i + 1) for i in range(N)]
        p = [Fr(1)] + [Fr(0)] * (N - 1)
        for _ in range(mult[rho]):
            p = ps_mul(p, inv, N)
        g = ps_mul(g, p, N)
    # poly/prod = g(u)/u^m : A_{r,s} = g[m-s]
    return {s: g[m - s] for s in range(1, m + 1)}

def eiprk(k, r):
    """e^{i pi k r} in Q(zeta_12) for r with denominator dividing 6."""
    r = Fr(r)
    q = r.denominator
    assert 12 % (2 * q) == 0, r
    return _z(k * r.numerator * (12 // (2 * q)))

def real_line_integral(factors, extra_trig=None, poly=None, check_entire=True):
    """factors: list of (a, b, l).  Returns {power of sqrt(pi): Cyc12}."""
    scal = Fr(1); pip = 0
    T = {0: Cyc.const(ZN, 1)}
    roots_all = []
    pp = list(poly) if poly else [Fr(1)]
    for (a, b, l) in factors:
        s, e, t, rts, pf = recip_gamma_pair(a, b, l)
        scal *= s; pip += e
        T = trig_mul(T, t)
        roots_all += rts
        pp = poly_mul_(pp, pf)
    if extra_trig:
        T = trig_mul(T, extra_trig)
    return trig_rational_integral(T, roots_all, scal, pip, pp, check_entire)

def trig_rational_integral(T, roots_all, scal=Fr(1), pip=0, poly=None, check_entire=True):
    """int_R T(x) * scal * pi^pip * poly(x)/prod_{r in roots_all}(x - r) dx (roots with repetition)."""
    poly = poly or [Fr(1)]
    mult = {}
    for r in roots_all:
        mult[r] = mult.get(r, 0) + 1
    roots = list(mult)
    # decay check: degree of denominator > degree of polynomial
    assert len(roots_all) > len(poly) - 1
    tot = {}
    for r in roots:
        m = mult[r]
        if check_entire:
            for d in range(m):
                v = Cyc.const(ZN, 0)
                for k, c in T.items():
                    v = v + c * eiprk(k, r) * Fr(k) ** d
                assert v.is_zero(), ("integrand not entire at", r, d)
        A = laurent_at(r, roots, mult, poly, m)
        for s, Ars in A.items():
            if Ars == 0:
                continue
            for k, c in T.items():
                if k == 0:
                    continue
                sg = 1 if k > 0 else -1
                # pi i^s (pi k)^(s-1) sgn(k)/(s-1)!  -> pi^s
                coef = c * eiprk(k, r) * (I12 ** s) * (Fr(k) ** (s - 1) * sg / fact(s - 1)) * Ars
                key = 2 * (s + pip)
                tot[key] = tot.get(key, Cyc.const(ZN, 0)) + coef * scal
    return {k: v for k, v in tot.items() if not v.is_zero()}

def gamma_val(z):
    """Gamma(z) for z a positive integer or a half-integer (any sign) -> (Fr, power of sqrt(pi)); None at poles."""
    z = Fr(z)
    if z.denominator == 1:
        if z <= 0:
            return None
        return Fr(fact(int(z) - 1)), 0
    assert z.denominator == 2
    n = z - Fr(1, 2)            # Gamma(n + 1/2)
    if n >= 0:
        n = int(n)
        return Fr(fact(2 * n), 4 ** n * fact(n)), 1
    n = int(-n)                 # Gamma(1/2 - n) = (-4)^n n! sqrt(pi)/(2n)!
    return Fr((-4) ** n * fact(n), fact(2 * n)), 1

def gamma_expr(num, den, scalar=Fr(1), phase=None):
    """scalar * prod Gamma(num) / prod Gamma(den) as {sqrt-pi power: Cyc12}; 1/Gamma(pole) = 0."""
    v = Fr(scalar); h = 0
    for z in num:
        g = gamma_val(z)
        assert g is not None, ("Gamma pole in numerator", z)
        v *= g[0]; h += g[1]
    for z in den:
        g = gamma_val(z)
        if g is None:
            return {}
        v /= g[0]; h -= g[1]
    c = Cyc.const(ZN, v)
    if phase is not None:
        c = c * phase
    return {} if v == 0 else {h: c}

def val_eq(A, B):
    keys = set(A) | set(B)
    for k in keys:
        a = A.get(k, Cyc.const(ZN, 0)); b = B.get(k, Cyc.const(ZN, 0))
        if not (a - b).is_zero():
            return False
    return True

def val_scale(A, c):
    return {k: v * c for k, v in A.items()}

def val_str(A):
    parts = []
    for k, v in sorted(A.items()):
        q = v.as_rational()
        parts.append("%s*pi^(%s)" % (q if q is not None else v, Fr(k, 2)))
    return " + ".join(parts) if parts else "0"
# ----------------------------- end of Gamma engine -------------------------

# ---------------------------------------------------------------------------
# Checks for Ramanujan's reciprocal-Gamma integrals (shared by P22 and P27).
# ---------------------------------------------------------------------------
HALF = Fr(1, 2)

def int_pairs(lo, hi):
    return [(Fr(a), Fr(b)) for a in range(lo, hi) for b in range(lo, hi) if a + b >= 1]

def half_pairs(lo, hi):
    return [(Fr(a) + HALF, Fr(b) + HALF) for a in range(lo, hi) for b in range(lo, hi) if a + b + 1 >= 1]

def chk_121():
    """(1.21): int_R dx/(Gamma(a+x)Gamma(b-x)) = 2^(a+b-2)/Gamma(a+b-1), R(a+b) > 1."""
    ok = True; n = 0
    for a, b in int_pairs(-2, 6) + half_pairs(-2, 6):
        if a + b <= 1:
            continue
        L = real_line_integral([(a, b, 1)])
        R = gamma_expr([], [a + b - 1], Fr(2) ** int(a + b - 2))
        ok &= val_eq(L, R); n += 1
    return dict(holds=ok, tested="%d integer and half-integer pairs (a, b), a+b in 2..10" % n,
                detail="exact residue evaluation of the trig x rational integrand equals 2^(a+b-2)/Gamma(a+b-1)")

def chk_12_fourier():
    """(1.2): int_R e^{inx}/(Gamma(a+x)Gamma(b-x)) dx = (2cos(n/2))^(a+b-2) e^{in(b-a)/2}/Gamma(a+b-1), |n| < pi; 0 for |n| > pi.
    For integer a, b both sides are Laurent polynomials in w = e^{in/2}; compared exactly."""
    ok = True; n_t = 0
    for a in range(-3, 6):
        for b in range(-3, 6):
            if a + b < 2:
                continue
            js = list(range(1 - a, b))          # roots of prod (j - x)
            sgn = (-1) ** (a % 2)
            L = {}
            for j in js:
                A = Fr(-1)
                for i in js:
                    if i != j:
                        A /= (i - j)
                # int e^{inx} sin(pi x) A/(x - j) dx = A pi (-1)^j e^{inj}   (|n| < pi);   times sgn/pi
                L = lp_add(L, {2 * j: Fr(sgn) * A * (-1) ** (j % 2)})
            N = a + b - 2
            R = {}
            for k in range(N + 1):
                R = lp_add(R, {2 * k - N + (b - a): Fr(binom(N, k))})
            R = lp_scale(R, Fr(1, fact(a + b - 2)))
            ok &= lp_eq(L, R); n_t += 1
    return dict(holds=ok, tested="%d integer pairs, as Laurent polynomials in e^{in/2}" % n_t,
                detail="for |n| < pi each pole contributes pi(-1)^j e^{inj}; the sum is (2cos n/2)^(a+b-2) e^{in(b-a)/2}/Gamma(a+b-1) exactly; for |n| > pi every term vanishes")

def chk_71():
    """(7.1): int_R dx/(Gamma(a+x)Gamma(b-x)Gamma(c+x)Gamma(d-x)) = Gamma(a+b+c+d-3)/(Gamma(a+b-1)Gamma(b+c-1)Gamma(c+d-1)Gamma(d+a-1))."""
    ok = True; n = 0
    vals = [Fr(v) for v in range(-1, 4)]
    for a in vals:
        for b in vals:
            for c in vals:
                for d in vals:
                    if a + b < 1 or c + d < 1 or a + b + c + d <= 3:
                        continue
                    L = real_line_integral([(a, b, 1), (c, d, 1)])
                    R = gamma_expr([a + b + c + d - 3], [a + b - 1, b + c - 1, c + d - 1, d + a - 1])
                    ok &= val_eq(L, R); n += 1
    # all half-integers
    for a in vals:
        for b in vals:
            for c in vals:
                for d in vals:
                    A, B, C, D = a + HALF, b + HALF, c + HALF, d + HALF
                    if A + B < 1 or C + D < 1 or A + B + C + D <= 3:
                        continue
                    L = real_line_integral([(A, B, 1), (C, D, 1)])
                    R = gamma_expr([A + B + C + D - 3], [A + B - 1, B + C - 1, C + D - 1, D + A - 1])
                    ok &= val_eq(L, R); n += 1
    # mixed: (a, b) integers, (c, d) half-integers, 2(a-c), 2(b-d) odd, sum > 2 (case (ii))
    m = 0
    for a in vals:
        for b in vals:
            for c in vals:
                for d in vals:
                    C, D = c + HALF, d + HALF
                    S = a + b + C + D
                    if a + b < 1 or C + D < 1 or S <= 3:
                        continue
                    L = real_line_integral([(a, b, 1), (C, D, 1)])
                    R = gamma_expr([S - 3], [a + b - 1, b + C - 1, C + D - 1, D + a - 1])
                    ok &= val_eq(L, R); m += 1
    return dict(holds=ok, tested="%d same-type and %d mixed-type parameter quadruples" % (n, m),
                detail="exact: every value equals Gamma(a+b+c+d-3)/(Gamma(a+b-1)Gamma(b+c-1)Gamma(c+d-1)Gamma(d+a-1))")

def chk_71_exceptional():
    """a+b+c+d = 3, 2(a-c), 2(b-d) odd: value +-1/(2pi).  Exact computation fixes the sign rule:
    if a+b-1 or b+c-1 is the integer <= 0: value = +1/(2pi) when 2(b-d) = -1 (mod 4), -1/(2pi) when = +1;
    if c+d-1 or d+a-1 is it:              value = +1/(2pi) when 2(b-d) = +1 (mod 4), -1/(2pi) when = -1."""
    ok = True; n = 0
    for a in range(-3, 5):
        for b in range(-3, 5):
            for c2 in range(-7, 10, 2):
                C = Fr(c2, 2)
                # pairing (a,b) integers with (c,d) halves, then (a,d)/(c,b) pairing for the other type assignment
                for pairing in (0, 1):
                    if pairing == 0:
                        A, B = Fr(a), Fr(b); D = 3 - A - B - C
                        pairs = [(A, B, 1), (C, D, 1)]
                    else:
                        A, D = Fr(a), Fr(b); B = 3 - A - D - C
                        pairs = [(A, D, 1), (C, B, 1)]
                    if any(p[0] + p[1] < 1 for p in pairs):
                        continue
                    try:
                        L = real_line_integral(pairs)
                    except AssertionError:
                        continue
                    which = [nm for nm, v in (("ab", A + B - 1), ("bc", B + C - 1), ("cd", C + D - 1), ("da", D + A - 1))
                             if v.denominator == 1 and v <= 0]
                    if len(which) != 1:
                        ok = False; continue
                    r = (2 * (B - D)) % 4
                    if which[0] in ("ab", "bc"):
                        expect = Fr(1, 2) if r == 3 else Fr(-1, 2)
                    else:
                        expect = Fr(1, 2) if r == 1 else Fr(-1, 2)
                    ok &= val_eq(L, {-2: Cyc.const(ZN, expect)}); n += 1
    return dict(holds=ok, tested="%d exceptional quadruples (a+b+c+d = 3, 2(a-c), 2(b-d) odd)" % n,
                detail="value is exactly +-1/(2pi); exactly one of a+b-1, b+c-1, c+d-1, d+a-1 is an integer <= 0; the two groups {a+b-1, b+c-1} and {c+d-1, d+a-1} carry opposite sign correspondences with 2(b-d) mod 4, as he says (the OCR does not show which of +-/-+ goes with which group; the computed assignment is the one stated here)")

def bessel_conv_check(Mmax=8):
    """int_R J_{a+x}(t) J_{b-x}(t) dx = J_{a+b}(2t).  Coefficient of t^{a+b+2M} after termwise use of (1.21):
    sum_{m1+m2=M} (-1)^M 2^{-(a+b+2M)}/(m1! m2!) * 2^{a+b+M}/Gamma(a+b+M+1)  vs  (-1)^M/(M! Gamma(a+b+M+1)).
    The factor 1/Gamma(a+b+M+1) is common; the rational parts are compared exactly."""
    ok = True
    for M in range(Mmax):
        lhs = Fr(1, 2 ** M) * sum(Fr(1, fact(m1) * fact(M - m1)) for m1 in range(M + 1))
        ok &= lhs == Fr(1, fact(M))
    return ok

def chk_bessel():
    ok = bessel_conv_check(14)
    return dict(holds=ok, tested="coefficients of t^{a+b+2M}, M < 14, all a, b (Gamma factor common)",
                detail="termwise use of (1.21) and the binomial sum sum 1/(m1! m2!) = 2^M/M! give exactly the series of J_{a+b}(2t)")
# ----------------------------- end of shared Gamma checks ------------------

# ===========================================================================
# P22  Ramanujan, "Some definite integrals", Proc. London Math. Soc. (2) 17 (1918), Records for 17 Jan. 1918
# (an abstract of the formulas proved in P27).  Same exact Gamma engine.
# ===========================================================================
def p22_residue():
    """(4.12): int Gamma(a+x) e^{inx}/Gamma(a+r+1+x) dx = 2 pi i e^{-ina}(1 - e^{-in})^r/r! (n >= 0, I(a) < 0), 0 (same signs).
    Residues at x = -a-k: e^{-ina} z^k (-1)^k/(k!(r-k)!), z = e^{-in}; sum = e^{-ina}(1-z)^r/r!."""
    ok = True
    for r in range(0, 20):
        L = {}
        for k in range(r + 1):
            L = lp_add(L, {k: Fr((-1) ** k, fact(k) * fact(r - k))})
        R = {}
        for k in range(r + 1):
            R = lp_add(R, {k: Fr((-1) ** k * binom(r, k), fact(r))})
        ok &= lp_eq(L, R)
    return dict(holds=ok, tested="r = 0..19 (Laurent polynomials in z = e^{-in})",
                detail="the residue sum equals e^{-ina}(1 - e^{-in})^r/r! = e^{-in(a + r/2)}(2i sin n/2)^r/r! exactly")

def p22_bessel_cos():
    """(5.4): int J_{a+xi}(x) J_{b-xi}(y) e^{in xi} dxi = e^{in(b-a)/2} (...) J_{a+b}(sqrt(x^2+y^2+2xy cos n)):
    core identity Z^M * inner = (x^2+y^2+2xy cos n)^M/M!, x = s^2, y = t^2, w = e^{in/2}."""
    ok = True
    for s in (1, 2, 3):
        for t in (1, 2, 5):
            for M in range(0, 6):
                # Z = (s^2 w + t^2/w)/(s t); inner = sum s^{4j} t^{4k} (w s/t)^{k-j}/(j!k!)
                Z = {1: Fr(s, t), -1: Fr(t, s)}
                ZM = {0: Fr(1)}
                for _ in range(M):
                    ZM = lp_mul(ZM, Z)
                inner = {}
                for j in range(M + 1):
                    k = M - j
                    inner = lp_add(inner, {k - j: Fr(s ** (4 * j) * t ** (4 * k)) * Fr(s, t) ** (k - j) / (fact(j) * fact(k))})
                L = lp_mul(ZM, inner)
                base = {0: Fr(s ** 4 + t ** 4), 2: Fr(s * s * t * t), -2: Fr(s * s * t * t)}
                R = {0: Fr(1)}
                for _ in range(M):
                    R = lp_mul(R, base)
                R = lp_scale(R, Fr(1, fact(M)))
                ok &= lp_eq(L, R)
    return dict(holds=ok, tested="x, y in {1,4,9}x{1,4,25}, M < 6 (Laurent polynomials in e^{in/2})",
                detail="termwise (1.2) turns the double series into the series of J_{a+b} at sqrt(x^2+y^2+2xy cos n), exactly")

def p22_sinc():
    """int_0^inf sin(pi x) dx/(x(x^2-1^2)(x^2-2^2)...(x^2-k^2)) = (-1)^k pi 2^{2k-1}/(2k)!."""
    ok = True
    for k in range(0, 9):
        roots = [Fr(0)] + [Fr(j) for j in range(1, k + 1)] + [Fr(-j) for j in range(1, k + 1)]
        L = val_scale(trig_rational_integral(trig_sin(1), roots, Fr(1), 0), HALF)
        R = {2: Cyc.const(ZN, Fr((-1) ** k * 2 ** (2 * k), 2 * fact(2 * k)))}
        ok &= val_eq(L, R)
    return dict(holds=ok, tested="k = 0..8", detail="exact residue sum: (-1)^k pi 2^(2k-1)/(2k)!")

def p22_sinc_seq(n):
    """numerators of (-1)^n 2^{2n-1}/(2n)! (multiple of pi)."""
    return Fr((-1) ** n * 2 ** (2 * n), 2 * fact(2 * n)).numerator

CHECKS = {"P22-R01": chk_12_fourier, "P22-R02": p22_residue, "P22-R04": p22_bessel_cos, "P22-R05": chk_121,
          "P22-R06": p22_sinc, "P22-R07": chk_bessel, "P22-R08": p22_residue, "P22-R09": chk_71}
SEQUENCES = {"P22-R06": (p22_sinc_seq, 20)}

if __name__ == "__main__":
    emit(CHECKS)
