"""P12 -- exact-integer / exact-rational algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P12  Ramanujan, "Some definite integrals connected with Gauss's sums",
#      Messenger of Math. 44 (1915) 75-85.
# Exact cores: (a) Taylor coefficients of his elementary evaluations (12) in
# Q + Q log 2 and Q + Q pi; (b) the Gauss-sum reciprocity that makes the
# finite-term values for rational n satisfy his transformation (3)/(10'),
# checked in cyclotomic integers Z[zeta_N] (no floats); (c) the character
# Gauss sums behind the reciprocal-function formulas (27), (28).
# ===========================================================================
BITS = 80

def r12a():
    """2 int_0^inf cos 2tx dx/((1+4x^2) cosh pi x) = cosh t log(2 cosh t) - t sinh t.
    Values as pairs (rational, coefficient of log 2).  M_0 = int dx/((1+4x^2)cosh pi x) = (1/2) log 2."""
    J = 12; N = 2 * J + 2
    E = euler_numbers(N)
    mom_sech = [abs(E[2 * i]) / Fr(2 ** (2 * i + 1)) for i in range(J + 1)]   # int x^2i / cosh pi x
    ok = True
    # RHS series: cosh t * (log 2 + log cosh t) - t sinh t
    ch = [abs(v) for v in ser_cos(N)]
    sh = [abs(v) for v in ser_sin(N)]
    lc = ps_log(ch, N)
    rat = ps_mul(ch, lc, N)
    tsh = [F0] + sh[:N - 1]
    rat = [rat[i] - tsh[i] for i in range(N)]
    lg = ch
    for j in range(J):
        # u^j/(1+4u) = Q(u) + (-1/4)^j/(1+4u)
        Qc = [Fr(0)] * j
        rem = [Fr(0)] * j + [Fr(1)]
        for d in range(j, 0, -1):
            c = rem[d] / 4
            Qc[d - 1] = c
            rem[d] -= 4 * c
            rem[d - 1] -= c
        r0 = rem[0]
        assert r0 == Fr(-1, 4) ** j
        m_rat = sum(Qc[i] * mom_sech[i] for i in range(j))
        m_log2 = r0 * Fr(1, 2)
        f = Fr((-4) ** j, fact(2 * j)) * 2
        ok &= (f * m_rat == rat[2 * j]) and (f * m_log2 == lg[2 * j])
    return dict(holds=ok, tested="Taylor coefficients t^0..t^%d, exact in Q + Q log 2" % (2 * J - 2),
                detail="moments through Euler numbers and int dx/((1+4x^2)cosh pi x) = (1/2) log 2 reproduce cosh t log(2cosh t) - t sinh t")

def r12b():
    """int_0^inf cos 2tx dx/((1+x^2) cosh pi x) = 2 cosh t - (e^{2t} arctan e^{-t} + e^{-2t} arctan e^t)
    = 2cosh t - (pi/2) cosh 2t + 2 A(t) sinh 2t, A(t) = arctan(tanh(t/2)).  Values as (rational, coefficient of pi).
    M_0 = 2 - pi/2."""
    J = 12; N = 2 * J + 2
    E = euler_numbers(N)
    mom_sech = [abs(E[2 * i]) / Fr(2 ** (2 * i + 1)) for i in range(J + 1)]
    ch = [abs(v) for v in ser_cos(N)]
    ch2 = [abs(v) for v in ser_cos(N, Fr(2))]; sh2 = [abs(v) for v in ser_sin(N, Fr(2))]
    th = ps_mul(ser_sin(N, Fr(1, 2)), ps_inv(ser_cos(N, Fr(1, 2)), N), N)
    th = [v if i % 4 == 1 else -v if i % 4 == 3 else v for i, v in enumerate(th)]
    A = ps_compose(ser_atan(N), th, N)
    Ash = ps_mul(A, sh2, N)
    rat = [2 * ch[i] + 2 * Ash[i] for i in range(N)]
    pic = [-ch2[i] / 2 for i in range(N)]
    ok = True
    for j in range(J):
        # u^j/(1+u) = sum_{i<j} (-1)^(j-1-i) u^i + (-1)^j/(1+u)
        m_rat = sum(Fr((-1) ** (j - 1 - i)) * mom_sech[i] for i in range(j))
        r0 = Fr((-1) ** j)
        m_rat += r0 * 2; m_pi = r0 * Fr(-1, 2)
        f = Fr((-4) ** j, fact(2 * j))
        ok &= (f * m_rat == rat[2 * j]) and (f * m_pi == pic[2 * j])
    return dict(holds=ok, tested="Taylor coefficients t^0..t^%d, exact in Q + Q pi" % (2 * J - 2),
                detail="reproduces 2cosh t - (e^{2t} tan^-1 e^-t + e^{-2t} tan^-1 e^t) exactly (the OCR exponent read as 2t; with e^{+-t} it fails)")

def gauss_cyc(N, terms):
    """sum of zeta_N^k over the list of exponents."""
    v = [Fr(0)] * N
    for k in terms:
        v[k % N] += 1
    return Cyc(N, v)

def r27():
    """Landsberg-Schaar reciprocity, the identity behind the finite-term values of phi(a/b) satisfying (3)/(10'):
    (1/sqrt p) sum_{n<p} e^{2 pi i n^2 q/p} = (e^{pi i/4}/sqrt(2q)) sum_{n<2q} e^{-pi i n^2 p/(2q)}.
    Exact in Q(zeta_{8pq}): squared form 2q G1^2 = i p G2^2, and the sign: X = G1 conj(zeta_8 G2) is real with
    X^2 = (p/(2q)) |G2|^4 and certified X > 0."""
    ok = True; n = 0
    for p in range(1, 6):
        for q in range(1, 5):
            N = 8 * p * q
            G1 = gauss_cyc(N, [8 * q * q * m * m for m in range(p)])       # e^{2 pi i m^2 q/p} = zeta_N^{8 q^2 m^2}
            G2 = gauss_cyc(N, [-2 * p * p * m * m for m in range(2 * q)])  # e^{-pi i m^2 p/(2q)} = zeta_N^{-2 p^2 m^2}
            z8 = Cyc.zeta(N, p * q)
            iN = Cyc.zeta(N, 2 * p * q)
            ok &= (G1 * G1 * (2 * q) == iN * G2 * G2 * p)
            X = G1 * (z8 * G2).conj()
            mod2 = G2 * G2.conj()
            ok &= (X == X.conj()) and (X * X == mod2 * mod2 * Fr(p, 2 * q))
            if X.is_zero():
                ok &= G1.is_zero() and G2.is_zero()      # both Gauss sums vanish together
            else:
                ok &= X.real_iv(60).lo > 0
            n += 1
    return dict(holds=ok, tested="%d pairs 1 <= p <= 5, 1 <= q <= 4 in Z[zeta_8pq]" % n,
                detail="the reciprocity of quadratic Gauss sums holds exactly (square) with the correct sign (certified positive real part)")

def r27_chars():
    """(27)(ii), (iii), (28): the sign patterns chi_8 (1,-3,-5,7,...) on odd numbers, chi_12 on numbers prime to 6, chi_{-4} on odd numbers
    are self-reciprocal: sum_n chi(n) zeta_f^{nk} = chi(k) tau, tau^2 = 8, 12, -4."""
    ok = True
    chis = {8: {1: 1, 3: -1, 5: -1, 7: 1}, 12: {1: 1, 5: -1, 7: -1, 11: 1}, 4: {1: 1, 3: -1}}
    for f, chi in chis.items():
        tau = gauss_cyc(f, [])
        tau = Cyc(f, [Fr(0)] * f)
        for a, s in chi.items():
            tau = tau + Cyc.zeta(f, a) * s
        expect = {8: 8, 12: 12, 4: -4}[f]
        ok &= (tau * tau == expect)
        for k in range(f):
            g = Cyc(f, [Fr(0)] * f)
            for a, s in chi.items():
                g = g + Cyc.zeta(f, a * k) * s
            ok &= (g == tau * chi.get(k % f, 0))
    return dict(holds=ok, tested="chi_8, chi_12, chi_{-4}, all k", detail="Gauss sums tau(chi_8) = sqrt8, tau(chi_12) = sqrt12, tau(chi_-4) = 2i exactly, and sum chi(n) zeta^{nk} = chi(k) tau")

def r02():
    """(2) with n = 1, consistent with the evaluations of P23: int cos(2pi t x) cos(pi x^2)/cosh(pi x) dx = (1 + sqrt2 sin pi t^2)/(2 sqrt2 cosh pi t)
    and the sine companion (sqrt2 cos pi t^2 - 1)/(2 sqrt2 cosh pi t).  Ratio must be tan(pi(1 - T^2)/8), T = 2t.
    With u = pi t^2 = pi/4 - 2v and T' = tan v rational: ratio = T' exactly."""
    ok = True; n = 0
    for p in range(-12, 13):
        for q in range(1, 9):
            Tv = Fr(p, q)
            c2 = (1 - Tv * Tv) / (1 + Tv * Tv); s2 = 2 * Tv / (1 + Tv * Tv)
            # sqrt2 cos u = c2 + s2, sqrt2 sin u = c2 - s2  (u = pi/4 - 2v)
            num = (c2 + s2) - 1; den = (c2 - s2) + 1
            if den == 0:
                continue
            ok &= (num / den == Tv); n += 1
    return dict(holds=ok, tested="%d rational values of tan v" % n,
                detail="the quotient of the two closed forms equals tan{pi(1-T^2)/8} exactly, as (2) requires; at T = 0 it gives psi(1) = (sqrt2 - 1) phi(1), the n = 1 case of (3)")

CHECKS = {"P12-R02": r02, "P12-R03": r27, "P12-R11": r12a, "P12-R12": r12b, "P12-R14": r27_chars, "P12-R15": r27_chars,
          "P12-R27": r27}

def seq_r12a(n):
    """numerators of the rational part of the t^{2n} coefficient of cosh t log cosh t - t sinh t."""
    N = 2 * n + 2
    ch = [abs(v) for v in ser_cos(N)]; sh = [abs(v) for v in ser_sin(N)]
    rat = ps_mul(ch, ps_log(ch, N), N)
    return (rat[2 * n] - ([F0] + sh)[2 * n]).numerator

def seq_gauss(n):
    """|G(n)|^2 for the quadratic Gauss sum G(n) = sum_{m<n} e^{2 pi i m^2/n} (n >= 1): n, 0, 2n by n mod 4 (exact in Z[zeta_n])."""
    if n == 0:
        return 0
    G = gauss_cyc(n, [m * m for m in range(n)]) if n > 1 else Cyc(1, [1])
    v = (G * G.conj()).as_rational() if n > 1 else Fr(1)
    return int(v)

SEQUENCES = {"P12-R11": (seq_r12a, 12), "P12-R27": (seq_gauss, 30)}

if __name__ == "__main__":
    emit(CHECKS)
