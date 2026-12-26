"""P07 -- exact-integer / exact-rational algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P07  Ramanujan, "On the integral int_0^x tan^{-1} t / t dt", JIMS 7 (1915) 93-96
# phi(x) = int_0^x arctan(t)/t dt  (his phi).
# ===========================================================================
BITS = 110          # certified enclosures carry about 33 decimal digits

def phi_series(N):
    """Coefficients of phi(x) = sum (-1)^k x^(2k+1)/(2k+1)^2 up to x^(N-1)."""
    a = [Fr(0)] * N
    for k in range(N):
        if 2 * k + 1 < N:
            a[2 * k + 1] = Fr((-1) ** k, (2 * k + 1) ** 2)
    return a

def pyth_points(n=12):
    """Rational points (c, s) = (cos x, sin x) with 0 < x < pi/2 from t = tan(x/2) in (0,1)."""
    pts = []
    for p in range(1, n + 1):
        for q in range(p + 1, n + 2):
            t = Fr(p, q)
            pts.append(((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)))
    return pts

def gauss(c, s):
    """c + i s in Q(i) (Cyc with N = 4)."""
    return Cyc(4, [c, s])

I4 = Cyc.zeta(4, 1)

def beta_odd(m):
    """beta(2m-1) = sum_k (-1)^k/(2k+1)^(2m-1) as (rational r, power of pi e): r * pi^e  (m >= 1).
    beta(2n+1) = (-1)^n E_{2n} pi^(2n+1) / (4^(n+1) (2n)!)."""
    n = m - 1
    E = euler_numbers(2 * n + 2)[2 * n]
    return Fr((-1) ** n) * E / (4 ** (n + 1) * fact(2 * n)), 2 * n + 1

# ---------------------------------------------------------------- checks
def r02():
    a = ps_integ([x for x in ser_atan(80)[1:]] , 80)   # int_0^x arctan(t)/t
    odd = all(a[i] == 0 for i in range(0, 80, 2))
    return dict(holds=odd, tested="power series of phi to x^79",
                detail="every even-power coefficient of phi is 0, so phi(x)+phi(-x)=0")

def r03():
    N = 200
    a = ps_integ(ser_atan(N + 1)[1:], N)
    ok = a == phi_series(N)
    return dict(holds=ok, tested="coefficients x^0..x^199",
                detail="int_0^x (sum (-1)^k t^(2k)/(2k+1)) dt == sum (-1)^k x^(2k+1)/(2k+1)^2 exactly")

def r04():
    # phi(x)-phi(1/x) = (pi/2) log x  <=  d/dx: (arctan x + arctan(1/x))/x = (pi/2)/x.
    # exact core: arctan(p/q)+arctan(q/p) = pi/2 <=> (q+ip)(p+iq) is a positive multiple of i.
    n = 0; ok = True
    for p in range(1, 40):
        for q in range(1, 40):
            z = Cyc(4, [q, p]) * Cyc(4, [p, q])
            r = z.c
            ok &= (r[0] == 0 and r[1] == p * p + q * q)
            n += 1
    return dict(holds=ok, tested="%d rational points p/q, 1<=p,q<40" % n,
                detail="(q+ip)(p+iq) = i(p^2+q^2): args of x and 1/x sum to pi/2 exactly (derivative of (4))")

def r05():
    # (5): sum sin((4k+2)x)/(2k+1)^2 = phi(tan x) - x log tan x.
    # d/dx LHS = 2 sum cos((4k+2)x)/(2k+1) = Re 2 artanh(z), z = e^{2ix}; (1+z)/(1-z) = i cot x.
    # d/dx RHS = 2x/sin 2x - log tan x - x sec^2 x / tan x  and  2/sin 2x = 1/(sin x cos x).
    ok = True; n = 0
    for c, s in pyth_points():
        e = gauss(c, s); z = e * e
        lhs = (1 + z); rhs = (1 - z) * I4 * (Fr(c) / s)
        ok &= (lhs == rhs)
        ok &= (Fr(2) / (2 * s * c) == 1 / (s * c))
        n += 1
    return dict(holds=ok, tested="%d rational points on the unit circle" % n,
                detail="(1+e^{2ix})/(1-e^{2ix}) = i cot x exactly (so the derivative of the LHS is -log tan x) and the x-terms of d/dx RHS cancel; the Fourier step itself is analytic")

def r06():
    # x = pi/8 in (5): sin((2k+1) pi/4) = chi_{-8}(2k+1)/sqrt 2.  Exact in Q(zeta_8).
    z8 = Cyc.zeta(8, 1); s2 = z8 + z8.conj()                 # sqrt 2
    ok = True
    for k in range(64):
        n = 2 * k + 1
        sinv = (Cyc.zeta(8, n) - Cyc.zeta(8, -n)) * (-Cyc.zeta(8, 2) * Fr(1, 2))  # (z^n - z^-n)/(2i)
        chi = {1: 1, 3: 1, 5: -1, 7: -1}[n % 8]
        ok &= (sinv * s2 == chi)
    # x = pi/12: sin((2k+1) pi/6) = weights w_n (exact in Q(zeta_12)) and w = chi_{-4}/2 off 3|n, chi_{-4}(n/3) on 3|n
    for k in range(72):
        n = 2 * k + 1
        sinv = (Cyc.zeta(12, n) - Cyc.zeta(12, -n)) * (-Cyc.zeta(12, 3) * Fr(1, 2))
        chi = lambda m: 0 if m % 2 == 0 else (1 if m % 4 == 1 else -1)
        w = Fr(chi(n // 3)) if n % 3 == 0 else Fr(chi(n), 2)
        ok &= (sinv == w)
    # certified value of the pi/8 identity
    pi = pi_iv(BITS); r2 = sqrt_rat(2, BITS)
    L8 = euler_transform_alt(lambda k: Fr(1, (4 * k + 1) ** 2) + Fr(1, (4 * k + 3) ** 2), BITS + 4)
    rhs = r2 * ti2_iv(r2 - 1, BITS) + pi / (4 * r2) * log_iv(1 + r2, BITS)
    ok2 = iv_overlap(L8, rhs)
    return dict(holds=ok and ok2, tested="n < 145 (exact sines in Q(zeta_8), Q(zeta_12)); certified ~1e-30 value",
                detail="1+1/3^2-1/5^2-1/7^2+... in %r, sqrt2 phi(sqrt2-1)+(pi/(4 sqrt2))log(1+sqrt2) in %r" % (L8, rhs))

def r07():
    # (7) 2 phi(1) = 3 phi(2 - sqrt 3) + (pi/4) log(2 + sqrt 3)
    # exact core: sum_n w_n/n^2 = (1/2)(1+1/9) L + L/9 = (2/3) L, L = L(2, chi_{-4}) = phi(1).
    core = Fr(1, 2) * (1 + Fr(1, 9)) + Fr(1, 9) == Fr(2, 3)
    pi = pi_iv(BITS); r3 = sqrt_rat(3, BITS); G = catalan_iv(BITS + 6)
    lhs = 2 * G
    rhs = 3 * ti2_iv(2 - r3, BITS) + pi / 4 * log_iv(2 + r3, BITS)
    d = lhs - rhs
    return dict(holds=core and iv_overlap(lhs, rhs), tested="exact Dirichlet-character arithmetic; certified enclosures (~1e-30)",
                detail="weights of x=pi/12 give exactly (2/3) phi(1); 2phi(1)-3phi(2-sqrt3)-(pi/4)log(2+sqrt3) in [%s, %s]" % (dec_str(d.lo, 32), dec_str(d.hi, 32)))

def r08():
    N = 40
    # 2 phi(tan(x/2)) vs int_0^x t/sin t dt
    tan_half = ps_mul(ser_sin(N, Fr(1, 2)), ps_inv(ser_cos(N, Fr(1, 2)), N), N)
    lhs = [2 * v for v in ps_compose(phi_series(N), tan_half, N)]
    t_over_sin = ps_inv(ser_sin(N + 1)[1:], N)
    rhs = ps_integ(t_over_sin, N)
    first = [str(rhs[k]) for k in (1, 3, 5, 7)]
    return dict(holds=lhs == rhs, tested="coefficients x^0..x^39",
                detail="2 phi(tan x/2) = x + x^3/18 + 7x^5/1800 + ...; first odd coefficients %s" % first)

def r08_seq(n):
    N = 2 * n + 3
    t_over_sin = ps_inv(ser_sin(N + 1)[1:], N)
    return ps_integ(t_over_sin, N)[2 * n + 1].numerator

def r09():
    ok = True; n = 0
    for c, s in pyth_points():
        e = gauss(c, s)
        ok &= (1 - e * Fr(c) == -I4 * e * Fr(s))          # 1 - e^{ix} cos x = -i sin x e^{ix}
        ok &= (2 / (2 * s * c) - c / s == s / c)          # 2x/sin2x - x cot x = x tan x (x-coefficient)
        n += 1
    return dict(holds=ok, tested="%d rational points" % n,
                detail="1 - e^{ix}cos x = -i sin x e^{ix} and 2/sin2x - cot x = tan x exactly: the derivative of both sides of (9) is (x - pi/2) tan x - log sin x")

def r10():
    ok = True; n = 0
    for c, s in pyth_points():
        # d/dx [S(cos x)+S(sin x)] = -(pi/2 - x) tan x + x cot x ; d/dx RHS = 2x/sin 2x - (pi/2) tan x
        ok &= (s / c + c / s == 2 / (2 * s * c))
        n += 1
    return dict(holds=ok, tested="%d rational points" % n,
                detail="x-terms: tan x + cot x = 2/sin 2x exactly; pi-terms agree identically; the value at x=0, int_0^1 arcsin t/t dt = (pi/2) log 2, is not certified here")

def r11():
    M = 14; n = 0; ok = True
    for c, s in pyth_points(5):
        c = Fr(c); s = Fr(s)
        e = gauss(c, s); ec = e.conj()
        lhs = [Fr(0)] * M
        # (1-a)^k = (-eps)^k ; (1-1/a)^k = (eps/(1+eps))^k
        u = [Fr(0), Fr(1)] + [Fr(0)] * (M - 2)
        u = ps_mul(u, ps_inv([Fr(1), Fr(1)] + [Fr(0)] * (M - 2), M), M)   # eps/(1+eps)
        upow = [Fr(1)] + [Fr(0)] * (M - 1)
        ik = Cyc.const(4, 1); ek = Cyc.const(4, 1); eck = Cyc.const(4, 1)
        for k in range(1, M):
            upow = ps_mul(upow, u, M)
            ik = ik * I4; ek = ek * e; eck = eck * ec
            sin_kx = ek.c[1]                       # Im e^{ikx}
            sin_kpsi = (ik * eck).c[1]             # Im i^k e^{-ikx} = sin k(pi/2 - x)
            lhs[k] += Fr((-1) ** k) * s ** k * sin_kpsi / k ** 2
            for j in range(M):
                lhs[j] += upow[j] * c ** k * sin_kx / k ** 2
        # RHS: D(0)=0, D'(eps) = -arctan(w)/(1+eps), w = eps s c / (1 + eps s^2)
        w = ps_mul([F0, s * c] + [F0] * (M - 2), ps_inv([F1, s * s] + [F0] * (M - 2), M), M)
        at = ps_compose(ser_atan(M), w, M)
        dD = ps_mul([-v for v in at], ps_inv([F1, F1] + [F0] * (M - 2), M), M)
        rhs = ps_integ(dD, M)
        ok &= (lhs == rhs)
        n += 1
    return dict(holds=ok, tested="%d rational points x, power series in eps=a-1 to eps^13" % n,
                detail="sum [((1-a)sin x)^k sin k(pi/2-x) + ((1-1/a)cos x)^k sin kx]/k^2 == phi(tan x)-phi(a tan x)+x log a coefficientwise")

def r12():
    # identity reduces (y = pi x / 4) to  sum_m (-1)^m E_{2m-2} 4^m y^{2m}/(m (2m-2)!) = -8 H(tan y),
    # H(t) = int_0^t arctan(tau)/(1-tau^2) d tau.
    N = 40
    E = euler_numbers(N)
    lhs = [Fr(0)] * N
    for m in range(1, N // 2):
        lhs[2 * m] = Fr((-1) ** m) * E[2 * m - 2] * 4 ** m / (m * fact(2 * m - 2))
    g = ps_mul(ser_atan(N), ps_inv([F1, F0, Fr(-1)] + [F0] * (N - 3), N), N)
    H = ps_integ(g, N)
    tany = ps_mul(ser_sin(N), ps_inv(ser_cos(N), N), N)
    rhs = [-8 * v for v in ps_compose(H, tany, N)]
    return dict(holds=lhs == rhs, tested="power series in x to x^39 (pi kept as an indeterminate)",
                detail="LHS coefficient of x^{2m} is -beta(2m-1)/m; after y = pi x/4 both sides are (1/pi)*(rational series) and agree exactly")

def r12_seq(n):
    # numerators of -beta(2m-1)/m * (4/pi)^{2m} * pi  (rational coefficient of y^{2n} times pi), n>=1
    if n == 0:
        return 0
    E = euler_numbers(2 * n)
    return (Fr((-1) ** n) * E[2 * n - 2] * 4 ** n / (n * fact(2 * n - 2))).numerator

def r15():
    N = 40
    E = euler_numbers(N)
    lhs = [Fr(0)] * N
    for m in range(1, N // 2):
        lhs[2 * m] = E[2 * m - 2] / (m * fact(2 * m - 2))
    # A(eta) = arctan(tanh(eta/2))
    th = ps_mul(ser_sin(N, Fr(1, 2)), ps_inv(ser_cos(N, Fr(1, 2)), N), N)
    th = [v if i % 4 == 1 else -v if i % 4 == 3 else v for i, v in enumerate(th)]   # tan -> tanh
    A = ps_compose(ser_atan(N), th, N)
    yA = [F0] + A[:N - 1]
    intA = ps_integ(A, N)
    rhs = [4 * (yA[i] - intA[i]) for i in range(N)]
    return dict(holds=lhs == rhs, tested="power series in x to x^39 (pi kept as an indeterminate)",
                detail="sum (-1)^k(2k+1)log(1+x^2/(2k+1)^2) == (4/pi){phi(1)-phi(e^{pi x/2})} + 2x arctan e^{pi x/2} coefficientwise")

_BETA = {}
def beta_iv(m):
    """Certified enclosure of beta(2m-1).  Small m: exact Euler-number formula times pi^(2m-1);
    large m: the alternating series itself (terms fall like 3^-(2m-1))."""
    if m in _BETA:
        return _BETA[m]
    s = 2 * m - 1
    if s <= 21:
        r, e = beta_odd(m)
        v = (r * pi_iv(BITS + 40) ** e).loosen(Fr(1, 2 ** (BITS + 20)))
    else:
        tot = Fr(0); k = 0
        while True:
            t = Fr(1, (2 * k + 1) ** s)
            if t < Fr(1, 2 ** (BITS + 24)):
                break
            tot += (-1) ** k * t
            k += 1
        v = Iv(tot - t, tot + t).loosen(Fr(1, 2 ** (BITS + 20)))
    _BETA[m] = v
    return v

def _S_series(xsq_iv, sign, M):
    """sum_k (-1)^k (2k+1) log(1 + sign*X/(2k+1)^2) = -sum_m (-sign)^m X^m beta(2m-1)/m, certified.
    xsq_iv: interval for X = x^2 with |X| < 1 ... (geometric tail with ratio |X|)."""
    pi = pi_iv(BITS)
    tot = Iv(0); Xp = Iv(1)
    for m in range(1, M + 1):
        Xp = (Xp * xsq_iv).loosen(Fr(1, 2 ** (BITS + 20)))
        b = beta_iv(m)
        tot = tot - Fr((-sign) ** m, m) * Xp * b
        tot = tot.loosen(Fr(1, 2 ** (BITS + 16)))
    q = max(abs(xsq_iv.lo), abs(xsq_iv.hi))
    tail = q ** (M + 1) / (1 - q) * 2         # beta(s) <= 1 < 2
    return Iv(tot.lo - tail, tot.hi + tail)

def r13():
    pi = pi_iv(BITS); r3 = sqrt_rat(3, BITS); G = catalan_iv(BITS + 6)
    lhs = _S_series(Iv(Fr(4, 9)), -1, 140)
    rhs = 4 * G / (3 * pi) + Fr(2, 3) * log_iv(2 - r3, BITS)
    return dict(holds=iv_overlap(lhs, rhs), tested="certified enclosures (~1e-30)",
                detail="log prod (1-4/(9(2k+1)^2))^{(-1)^k(2k+1)} in %r ; log[(2-sqrt3)^{2/3} e^{4phi(1)/(3pi)}] in %r" % (lhs, rhs))

def r14():
    pi = pi_iv(BITS); G = catalan_iv(BITS + 6)
    # log of prod_{k>=1} (1-1/(2k+1)^2)^{(-1)^k(2k+1)} = -sum_m (beta(2m-1) - 1)/m
    tot = Iv(0); M = 75
    for m in range(1, M + 1):
        tot = (tot - Fr(1, m) * (beta_iv(m) - 1)).loosen(Fr(1, 2 ** (BITS + 16)))
    tail = Fr(9, 8) * Fr(1, 3) ** (2 * M + 1) / (M + 1)
    lhs = Iv(tot.lo - tail, tot.hi + tail)
    rhs = log_iv(pi / 8, BITS) + 4 * G / pi
    return dict(holds=iv_overlap(lhs, rhs), tested="certified enclosures (~1e-30)",
                detail="log prod_{k>=1} (1-1/(2k+1)^2)^{(-1)^k(2k+1)} in %r ; log(pi/8)+4phi(1)/pi in %r" % (lhs, rhs))

def r16():
    pi = pi_iv(BITS); r3 = sqrt_rat(3, BITS); G = catalan_iv(BITS + 6)
    L = log_iv(2 + r3, BITS)
    x = (2 * L / pi).loosen(Fr(1, 2 ** (BITS + 10)))
    lhs = _S_series((x * x).loosen(Fr(1, 2 ** (BITS + 10))), 1, 260)
    rhs = 4 * G / (3 * pi)
    return dict(holds=iv_overlap(lhs, rhs), tested="certified enclosures (~1e-30)",
                detail="x=(2/pi)log(2+sqrt3): sum (-1)^k(2k+1)log(1+x^2/(2k+1)^2) in %r ; 4phi(1)/(3pi) in %r" % (lhs, rhs))

def r17():
    pi = pi_iv(BITS)
    r2 = sqrt_rat(2, BITS)
    L = log_iv(1 + r2, BITS)
    alpha = (2 * L / pi).loosen(Fr(1, 2 ** (BITS + 10)))      # cosh(pi alpha/2) = sqrt 2 = sec(pi/4)
    S = _S_series(Iv(Fr(1, 4)), -1, 70)                      # beta = 1/2
    T = _S_series((alpha * alpha).loosen(Fr(1, 2 ** (BITS + 10))), 1, 300)
    lhs = S - T
    rhs = -Fr(1, 2) * L                                      # -pi alpha beta / 2
    return dict(holds=iv_overlap(lhs, rhs), tested="certified enclosures at beta=1/2, alpha=(2/pi)log(1+sqrt2)",
                detail="log of the quotient of products in %r ; -pi*alpha*beta/2 in %r" % (lhs, rhs))

def r19():
    # rational multipliers: sum (-1)^k/(2k+1) = pi/4 ; sum (-1)^k/(2k+1)^3 = pi^3/32 ; zeta(2) = pi^2/6
    r1, e1 = beta_odd(1); r3, e3 = beta_odd(2)
    ok = (r1, e1) == (Fr(1, 4), 1) and (r3, e3) == (Fr(1, 32), 3) and bernoulli(2) * 4 / (2 * fact(2)) == Fr(1, 6)
    # algebra: (4/pi)[pi^3/24 + (2 b^2/pi^2) pi^3/32] -> pi^2/6 + b^2/4 ; then * pi/(4b) with ab = pi^2:  a pi/24 + b pi/16
    ok &= Fr(4) * Fr(1, 24) == Fr(1, 6) and Fr(4) * 2 * Fr(1, 32) == Fr(1, 4)
    ok &= Fr(1, 6) * Fr(1, 4) == Fr(1, 24) and Fr(1, 4) * Fr(1, 4) == Fr(1, 16)
    # certified independent check of beta(3) = pi^3/32 and eta(2) = pi^2/12
    pi = pi_iv(BITS)
    b3 = euler_transform_alt(lambda k: Fr(1, (2 * k + 1) ** 3), BITS + 4)
    et2 = euler_transform_alt(lambda k: Fr(1, (k + 1) ** 2), BITS + 4)
    ok3 = iv_overlap(b3, pi ** 3 / 32) and iv_overlap(et2, pi ** 2 / 12)
    # certified check of (26) at alpha = 2 pi, beta = pi/2
    v = check26(2, Fr(1, 2))
    return dict(holds=ok and ok3 and v[0], tested="exact rational multipliers; certified beta(3), eta(2); (26) certified at (alpha,beta)=(2pi,pi/2)",
                detail="LHS-RHS of (26) at (2pi, pi/2) in %s" % v[1])

def check26(a_mult, b_mult, bits=90):
    """phi(1) + 2 sum_m phi(e^{-m a}) = pi a/24 + pi b/16 - (pi/(4b)) sum_n 1/(n^2 cosh(n b)), a = a_mult*pi, b = b_mult*pi."""
    pi = pi_iv(bits)
    G = catalan_iv(bits + 6)
    a = pi * a_mult; b = pi * b_mult
    tol = Fr(1, 2 ** (bits + 12))
    ea = Iv(exp_rat(-a.hi, bits).lo, exp_rat(-a.lo, bits).hi).loosen(tol)
    eb = Iv(exp_rat(-b.hi, bits).lo, exp_rat(-b.lo, bits).hi).loosen(tol)
    # sum_m phi(e^{-m a})
    s1 = Iv(0); p = Iv(1); m = 0
    while True:
        m += 1
        p = (p * ea).loosen(tol)
        if p.hi < Fr(1, 2 ** (bits + 4)):
            break
        s1 = (s1 + ti2_iv(p, bits)).loosen(tol)
    tail1 = p.hi * 2          # sum_{m'>=m} phi(e^{-m' a}) <= sum e^{-m' a} <= 2 e^{-m a}
    s1 = Iv(s1.lo, s1.hi + tail1)
    # sum_n 1/(n^2 cosh n b) = sum 2 e^{-nb}/(n^2 (1 + e^{-2nb}))
    s2 = Iv(0); q = Iv(1); n = 0
    while True:
        n += 1
        q = (q * eb).loosen(tol)
        if q.hi < Fr(1, 2 ** (bits + 4)):
            break
        s2 = (s2 + 2 * q / (Fr(n * n) * (1 + q * q))).loosen(tol)
    s2 = Iv(s2.lo, s2.hi + 4 * q.hi)
    lhs = G + 2 * s1
    rhs = pi * a / 24 + pi * b / 16 - pi / (4 * b) * s2
    d = lhs - rhs
    return d.contains(0), "[%s, %s]" % (dec_str(d.lo, 28), dec_str(d.hi, 28)), lhs, rhs

def r20():
    ok, dd, lhs, rhs = check26(1, 1)
    G = catalan_iv(140)
    # printed value is the 10-digit decimal nearest phi(1): |phi(1) - .9159655942| < 5e-11 (exact comparison)
    digits_ok = abs(G.lo - Fr(9159655942, 10 ** 10)) < Fr(5, 10 ** 11) and abs(G.hi - Fr(9159655942, 10 ** 10)) < Fr(5, 10 ** 11)
    ocr_ok = abs(G.lo - Fr(9139655942, 10 ** 10)) < Fr(5, 10 ** 11)
    return dict(holds=ok and digits_ok, tested="certified enclosure of phi(1) (Euler transform, ~1e-40) and of (27)",
                detail="phi(1) in %r; printed .9159655942 = phi(1) to 10 decimals (OCR reads .9139655942: %s) ; 5pi^2/48 - 2 sum phi(e^{-n pi}) - (1/2) sum 1/(n^2(e^{n pi}+e^{-n pi})) - phi(1) in %s" % (G, "matches" if ocr_ok else "digit 3 is an OCR misread of 5", dd))

def r03_seq(n):
    return (-1) ** n * (2 * n + 1) ** 2

def r15_seq(n):
    if n == 0:
        return 0
    E = euler_numbers(2 * n)
    return (E[2 * n - 2] / (n * fact(2 * n - 2))).numerator

def r11_seq(n):
    """sin(k x) numerators for the rational angle tan(x/2) = 1/2 (cos x = 3/5): 5^k sin(kx), k = n."""
    e = gauss(Fr(3, 5), Fr(4, 5))
    z = Cyc.const(4, 1)
    for _ in range(n):
        z = z * e
    v = z.c[1] * 5 ** n
    assert v.denominator == 1
    return v.numerator

CHECKS = {"P07-R02": r02, "P07-R03": r03, "P07-R04": r04, "P07-R05": r05, "P07-R06": r06,
          "P07-R07": r07, "P07-R08": r08, "P07-R09": r09, "P07-R10": r10, "P07-R11": r11,
          "P07-R12": r12, "P07-R13": r13, "P07-R14": r14, "P07-R15": r15, "P07-R16": r16,
          "P07-R17": r17, "P07-R19": r19, "P07-R20": r20}
SEQUENCES = {"P07-R03": (r03_seq, 60), "P07-R08": (r08_seq, 20), "P07-R12": (r12_seq, 20),
             "P07-R15": (r15_seq, 20), "P07-R11": (r11_seq, 20)}

if __name__ == "__main__":
    emit(CHECKS)
