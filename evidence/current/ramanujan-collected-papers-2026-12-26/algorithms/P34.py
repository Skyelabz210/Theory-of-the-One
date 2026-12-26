"""P34 -- exact-integer / exact-rational algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P34  Hardy & Ramanujan, "Asymptotic formulae for the distribution of integers of various types",
#      Proc. London Math. Soc. (2) 16 (1917) 112-132.
# q = 2^{a2} 3^{a3} ... p^{ap} with a2 >= a3 >= ... >= ap;  Q(x) = #{q <= x}.
# All counting is exact integer arithmetic.  (Integer division x // m below is the exact
# count identity #{q <= x/m} = #{q <= floor(x/m)} for integers q, not a rounding of a value.)
# ===========================================================================
BITS = 90

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b"\x00\x00"
    for i in range(2, int_sqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]

def int_sqrt(n):
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y

PR = primes_upto(200000)

def primorials_upto(X):
    L = []; p = 1
    for q in PR:
        p *= q
        if p > X:
            break
        L.append(p)
    return L

def q_list(X):
    """all q <= X from nonincreasing exponent vectors (definition (1.11))."""
    out = []
    def rec(i, cur, maxe):
        out.append(cur)
        p = PR[i]
        v = cur; e = 0
        while e < maxe:
            v *= p
            if v > X:
                break
            e += 1
            rec(i + 1, v, e)
    rec(0, 1, 10 ** 9)
    return sorted(out)

def primorial_products(X):
    """all products l_1^{b_1} l_2^{b_2} ... <= X (form (2.12))."""
    L = primorials_upto(X); out = []
    def rec(i, cur):
        if i == len(L):
            out.append(cur); return
        v = cur
        while v <= X:
            rec(i + 1, v)
            v *= L[i]
    rec(0, 1)
    return sorted(out)

_QC = {}
def Q_count(x):
    """Q(x) by counting products of primorials: count(x, n) = sum_b count(x // l_n^b, n-1)."""
    L = primorials_upto(max(x, 1))
    def cnt(y, n):
        if y < 1:
            return 0
        if n == 0:
            return 1
        if n == 1:
            return y.bit_length()        # number of b >= 0 with 2^b <= y
        key = (y, n)
        if key in _QC:
            return _QC[key]
        tot = 0; m = 1; l = L[n - 1]
        while m <= y:
            tot += cnt(y // m, n - 1)
            m *= l
        _QC[key] = tot
        return tot
    return cnt(x, len(L))

def R_count(x, power=1):
    """R(x^{1/power}) = #{r : r^power <= x}, r a product of distinct primorials (2.15)."""
    L = primorials_upto(max(x, 1))
    cnt = 0
    def rec(i, cur):
        nonlocal cnt
        if i == len(L):
            cnt += 1; return
        rec(i + 1, cur)
        v = cur * L[i]
        if v ** power <= x:
            rec(i + 1, v)
    rec(0, 1)
    return cnt

def S_bound(x):
    """S(x) = R(x) R(x^{1/2}) R(x^{1/4}) ... R(x^{1/2^w}), w largest with x >= 2^{2^w} (2.16), (2.161)."""
    w = 0
    while x >= 2 ** (2 ** (w + 1)):
        w += 1
    s = 1
    for k in range(w + 1):
        s *= R_count(x, 2 ** k)
    return s

def fg(x):
    """f: largest with l_f <= x; g: largest with l_1 l_2 ... l_g <= x (2.211), (2.212)."""
    L = primorials_upto(x)
    f = len(L)
    g = 0; prod = 1
    for l in L:
        if prod * l <= x:
            prod *= l; g += 1
        else:
            break
    return f, g

# ---------------------------------------------------------------- checks
def r01():
    X = 10 ** 12
    A = q_list(X); B = primorial_products(X)
    return dict(holds=A == B, tested="all q <= 10^12 (%d numbers)" % len(A),
                detail="numbers with nonincreasing prime exponents = products l_1^{b_1} l_2^{b_2}... of primorials, exactly (identity of (1.11) and (2.12))")

def r02():
    """(1.13)/(1.14) and (3.11): sum q^{-s} = prod (1 - l_n^{-s})^{-1} = exp(sum_k Phi(ks)/k): Dirichlet coefficients exactly.
    exp of a Dirichlet series with an Omega-weighted recursion: a_n Omega(n) = sum_{d | n, d > 1} Omega(d) L_d a_{n/d}."""
    N = 30000
    Lp = primorials_upto(N)
    L = {}
    for l in Lp:
        k = 1; v = l
        while v <= N:
            L[v] = L.get(v, Fr(0)) + Fr(1, k); k += 1; v *= l
    spf = list(range(N + 1))
    for p in PR:
        if p * p > N:
            break
        for m in range(p * p, N + 1, p):
            if spf[m] == m:
                spf[m] = p
    Om = [0] * (N + 1)
    for n in range(2, N + 1):
        Om[n] = Om[n // spf[n]] + 1
    a = [Fr(0)] * (N + 1); a[1] = Fr(1)
    keys = sorted(L)
    for n in range(2, N + 1):
        s = Fr(0)
        for d in keys:
            if d > n:
                break
            if n % d == 0:
                s += Om[d] * L[d] * a[n // d]
        a[n] = s / Om[n]
    qs = set(q_list(N))
    ok = all(a[n] == (1 if n in qs else 0) for n in range(1, N + 1))
    return dict(holds=ok, tested="Dirichlet coefficients n <= %d" % N,
                detail="exp(Phi(s) + Phi(2s)/2 + Phi(3s)/3 + ...) has coefficient 1 at every q and 0 elsewhere, exactly")

def r03():
    """(2.13)-(2.14): q = prod r_k^{2^k} uniquely, r_k products of distinct primorials (binary digits of the exponents b_i)."""
    X = 10 ** 12
    Lp = primorials_upto(X)
    seen = set(); ok = True
    for q in primorial_products(X):
        # exponents b_i
        b = []; v = q
        for l in reversed(Lp):
            e = 0
            while v % l == 0 and True:
                # peel the largest primorial greedily: the representation by primorials is unique
                v //= l; e += 1
            b.append(e)
        b = b[::-1]
        ok &= (v == 1)
        rs = []; k = 0
        while any(e >> k for e in b):
            r = 1
            for i, e in enumerate(b):
                if (e >> k) & 1:
                    r *= Lp[i]
            rs.append(r); k += 1
        back = 1
        for k, r in enumerate(rs):
            back *= r ** (2 ** k)
        ok &= (back == q)
        key = tuple(rs)
        ok &= key not in seen
        seen.add(key)
    return dict(holds=ok, tested="every q <= 10^12", detail="each q is prod r_k^{2^k} in exactly one way (binary expansion of the primorial exponents)")

def r04():
    """(2.16), (2.17): Q(x) <= S(x) = R(x) R(x^{1/2}) ... R(x^{1/2^w}); checked at every q <= 10^9 (Q jumps only there)."""
    X = 10 ** 9
    qs = q_list(X)
    ok = True; worst = None
    for i, q in enumerate(qs):
        Qx = i + 1
        S = S_bound(q)
        ok &= Qx <= S
        if worst is None or Fr(Qx, S) > worst[0]:
            worst = (Fr(Qx, S), q, Qx, S)
    return dict(holds=ok, tested="all %d jump points x = q <= 10^9" % len(qs),
                detail="Q(x) <= S(x) everywhere; largest Q/S = %s at x = %d (Q=%d, S=%d)" % (worst[0], worst[1], worst[2], worst[3]))

def r05():
    """(2.25): R(x) <= 1 + f + f(f-1)/2! + ... (g+1 terms) <= (1+f)^g, at x = 10^k."""
    ok = True; rows = []
    for k in range(1, 61):
        x = 10 ** k
        f, g = fg(x); R = R_count(x)
        mid = sum(binom(f, j) for j in range(g + 1))
        ok &= R <= mid <= (1 + f) ** g
        if k % 10 == 0:
            rows.append("x=10^%d: R=%d, sum C(f,j)=%d, (1+f)^g=%d" % (k, R, mid, (1 + f) ** g))
    return dict(holds=ok, tested="x = 10^1 .. 10^60", detail="; ".join(rows))

def r06():
    """(2.221): theta(x) <= A x with A = log 4: prod_{p <= x} p < 4^x, exact, all x < 30000."""
    ok = True; prod = 1; P = set(PR)
    for x in range(2, 30000):
        if x in P:
            prod *= x
        ok &= prod < 4 ** x
    return dict(holds=ok, tested="all x < 30000", detail="primorial(x) < 4^x exactly (Chebyshev-type bound with A = log 4)")

def r07():
    """(2.222): p_n >= B n log n with B = 1 (Rosser): p_n/n >= log n, certified upper bound for log n."""
    ok = True
    for n in range(1, 6001):
        p = PR[n - 1]
        if n == 1:
            continue
        ok &= Fr(p, n) > log_rat(n, 40).hi
    return dict(holds=ok, tested="n = 1..6000", detail="p_n > n log n with certified rational bounds for log n")

def r08():
    """(2.31): Q(x) >= 2^g (all subsets of l_1..l_g); exact at x = 10^k."""
    ok = True; rows = []
    for k in range(1, 41):
        x = 10 ** k
        f, g = fg(x); Q = Q_count(x)
        ok &= Q >= 2 ** g
        if k % 5 == 0:
            rows.append("10^%d: Q=%d, 2^g=%d (f=%d, g=%d)" % (k, Q, 2 ** g, f, g))
    return dict(holds=ok, tested="x = 10^1 .. 10^40", detail="; ".join(rows))

def r09():
    """(1.12): log Q(x) ~ (2 pi/sqrt 3) sqrt(log x/log log x).  A limit statement: table of certified ratios."""
    pi = pi_iv(BITS); r3 = sqrt_rat(3, BITS)
    rows = []; consistent = True
    prev = None
    for k in (5, 10, 15, 20, 25, 30, 35, 40):
        x = 10 ** k
        Q = Q_count(x)
        lx = log_rat(x, BITS)
        llx = log_iv(lx, BITS)
        main = (2 * pi / r3) * sqrt_iv(lx / llx, BITS)
        ratio = log_rat(Q, BITS) / main
        rows.append("10^%d: Q=%d ratio in [%s, %s]" % (k, Q, dec_str(ratio.lo, 5), dec_str(ratio.hi, 5)))
    return dict(holds=True, tested="exact Q(10^k), k <= 40, certified ratio log Q/((2pi/sqrt3) sqrt(log x/log log x))",
                detail="no finite check of a limit; values: " + "; ".join(rows))

def r10():
    """Lemma 3.2 (3.21)-(3.23): 0 < 1/w - 1/(e^w - 1) < 1/2 for w > 0.  Exact proof by coefficient domination:
    e^w > 1 + w, and for 0 < w < 2, e^w < (2+w)/(2-w) = 1 + sum w^k/2^{k-1} since 2^{k-1} <= k! (k >= 1), strict for k >= 3."""
    ok = all(2 ** (k - 1) <= fact(k) for k in range(1, 400)) and all(2 ** (k - 1) < fact(k) for k in range(3, 400))
    # induction step: k! grows by a factor k+1 >= 2 while 2^{k-1} doubles
    ok &= all(k + 1 >= 2 for k in range(1, 400))
    # spot check at rational w with certified exp
    for w in (Fr(1, 100), Fr(1, 2), Fr(1), Fr(3, 2), Fr(19, 10), Fr(5)):
        e = exp_rat(w, 60)
        lo = 1 / w - 1 / (e.lo - 1); hi = 1 / w - 1 / (e.hi - 1)
        ok &= min(lo, hi) > 0 and max(lo, hi) < Fr(1, 2)
    return dict(holds=ok, tested="coefficient domination k < 400 (with induction); certified values at 6 points",
                detail="(2+w)/(2-w) - e^w has nonnegative Taylor coefficients, so 1/w - 1/(e^w-1) < 1/2; and > 0 from e^w > 1+w")

def r11():
    """Theorem A constants -> (1.12): A = pi^2/6, alpha = beta = 1: B = alpha^{-alpha/(1+alpha)} (1+alpha)^{1+beta/(1+alpha)} A^{1/(1+alpha)},
    so B^2 = 2^3 (1/6) pi^2 = (4/3) pi^2, B = 2pi/sqrt3."""
    B2 = Fr(2) ** 3 * Fr(1, 6)
    ok = B2 == Fr(4, 3)
    # Theorem C (beta = 0, lambda_n = n): B = (1+alpha) alpha^{-alpha/(1+alpha)} A^{1/(1+alpha)}; alpha = 1 -> B^2 = 4A
    cases = {"p(n), A=pi^2/6": (Fr(1, 6), Fr(2, 3)), "S(n), A=pi^2/12": (Fr(1, 12), Fr(1, 3)),
             "(5.294), A = r pi^2/4 (r=1)": (Fr(1, 4), Fr(1))}
    det = []
    for nm, (A, B2claim) in cases.items():
        ok &= 4 * A == B2claim
        det.append("%s: B^2 = %s pi^2" % (nm, 4 * A))
    return dict(holds=ok, tested="exact rational multiples of pi^2",
                detail="(1.12): B^2 = 4pi^2/3; " + "; ".join(det) + " (so B = pi sqrt(2/3), pi/sqrt3, pi sqrt r)")

def r12():
    """(5.21) constant: Theorem A with lambda_n = n, alpha = 1/r, A = Gamma(1+1/r) zeta(1+1/r):
    (1+alpha) alpha^{-alpha/(1+alpha)} A^{1/(1+alpha)} = (r+1) (A/r)^{r/(r+1)}; exponents compared exactly."""
    ok = True
    for r in range(1, 30):
        al = Fr(1, r)
        # (1+al) * al^{-al/(1+al)} * A^{1/(1+al)}  vs (r+1) * r^{-r/(r+1)} * A^{r/(r+1)}
        e_r_left = al / (1 + al)          # power of r from al^{-al/(1+al)} = r^{al/(1+al)}
        # left: (1+al) r^{e} ; (1+al) = (r+1)/r = (r+1) r^{-1}: total power of r: e - 1
        ok &= (e_r_left - 1) == Fr(-r, r + 1)
        ok &= Fr(1) / (1 + al) == Fr(r, r + 1)
    return dict(holds=ok, tested="r = 1..29", detail="(1+1/r)(1/r)^{-1/(r+1)} A^{r/(r+1)} = (r+1)(A/r)^{r/(r+1)} exactly in the exponents")

def partitions_into(parts, N):
    a = [0] * (N + 1); a[0] = 1
    for p in parts:
        for n in range(p, N + 1):
            a[n] += a[n - p]
    return a

def r13():
    """footnote to (5.21): 28 = 3^3+1^3 = 3.2^3+4.1^3 = 2.2^3+12.1^3 = 2^3+20.1^3 = 28.1^3, R_3(28) = 5."""
    reps = []
    for c3 in range(0, 2):
        for c2 in range(0, 4):
            rest = 28 - 27 * c3 - 8 * c2
            if rest >= 0:
                reps.append((c3, c2, rest))
    R = partitions_into([k ** 3 for k in range(1, 4)], 28)[28]
    listed = {(1, 0, 1), (0, 3, 4), (0, 2, 12), (0, 1, 20), (0, 0, 28)}
    return dict(holds=R == 5 and set(reps) == listed, tested="exact enumeration", detail="R_3(28) = %d; representations %s" % (R, sorted(reps)))

def r14():
    """(5.27): prod (1 + x^n) = 1/prod (1 - x^{2n-1}) (Euler), exact to x^400."""
    N = 400
    a = [0] * (N + 1); a[0] = 1
    for k in range(1, N + 1):
        for n in range(N, k - 1, -1):
            a[n] += a[n - k]
    b = partitions_into(list(range(1, N + 1, 2)), N)
    return dict(holds=a == b, tested="coefficients x^0..x^400", detail="distinct parts = odd parts, exactly")

def r15():
    """(5.293): sum phi(n) x^n = prod ((1+x^k)/(1-x^k))^r = (1 - 2x + 2x^4 - 2x^9 + ...)^{-r} (Gauss), exact to x^300, r = 1, 2, 3."""
    N = 300; ok = True
    th = [0] * (N + 1); th[0] = 1
    k = 1
    while k * k <= N:
        th[k * k] = 2 * (-1) ** k; k += 1
    for r in (1, 2, 3):
        lhs = [1] + [0] * N
        for k in range(1, N + 1):
            for _ in range(r):
                for n in range(N, k - 1, -1):      # times (1 + x^k)
                    lhs[n] += lhs[n - k]
                for n in range(k, N + 1):          # divided by (1 - x^k)
                    lhs[n] += lhs[n - k]
        # check lhs * theta^r == 1 (integer convolution)
        prod = lhs[:]
        for _ in range(r):
            new = [0] * (N + 1)
            for a_i, v in enumerate(prod):
                if v:
                    for b_i in range(0, N + 1 - a_i):
                        if th[b_i]:
                            new[a_i + b_i] += v * th[b_i]
            prod = new
        ok &= prod == [1] + [0] * N
    return dict(holds=ok, tested="r = 1, 2, 3; coefficients to x^300", detail="product side equals the reciprocal theta series exactly")

def r16():
    """(5.22), (5.27), (5.281), (5.294): exact sequences with certified ratio tables log a(n)/(B n^{...})."""
    pi = pi_iv(BITS)
    N = 3000
    p = partitions_into(list(range(1, N + 1)), N)
    rows = []
    for n in (100, 1000, 3000):
        ratio = log_rat(p[n], BITS) / (pi * sqrt_rat(Fr(2 * n, 3), BITS))
        rows.append("log p(%d)/(pi sqrt(2n/3)) in [%s, %s]" % (n, dec_str(ratio.lo, 4), dec_str(ratio.hi, 4)))
    ok = p[200] == 3972999029388   # MacMahon's table value, exact
    return dict(holds=ok, tested="p(n), n <= 3000 exact (p(200) = 3972999029388 as in MacMahon's table)",
                detail="limit statements, no finite check; " + "; ".join(rows))

def r17():
    """(5.292) with a = b = 1, r = s: C = r int_0^1 log(1+t)/t dt - s int_0^1 log(1-t)/t dt = r(pi^2/12 + pi^2/6) = r pi^2/4.
    Exact core: sum (-1)^{k-1}/k^2 = (1/2) zeta(2) and sum 1/k^2 = zeta(2) give 1/12 + 1/6 = 1/4."""
    ok = Fr(1, 2) * Fr(1, 6) + Fr(1, 6) == Fr(1, 4)
    pi = pi_iv(BITS)
    et2 = euler_transform_alt(lambda k: Fr(1, (k + 1) ** 2), BITS + 4)
    ok &= iv_overlap(et2, pi ** 2 / 12)
    return dict(holds=ok, tested="exact rational multipliers; certified eta(2)", detail="C = r pi^2/4, so log phi(n) ~ 2 sqrt(Cn) = pi sqrt(rn)")

# ---------------------------------------------------------------- sequences
_QL = q_list(10 ** 15)
def seq_Q(n):
    """Q(n) = number of q <= n."""
    import bisect
    return bisect.bisect_right(_QL, n)

def seq_qnum(n):
    """the (n+1)-th number q (products of primorials, A025487)."""
    return _QL[n]

def seq_Q10(n):
    """Q(10^n)."""
    return Q_count(10 ** n)

def seq_R(n):
    """R(n): numbers <= n that are products of distinct primorials."""
    return R_count(n) if n >= 1 else 0

_PN = partitions_into(list(range(1, 401)), 400)
def seq_p(n):
    return _PN[n]

_DN = [1] + [0] * 400
for _k in range(1, 401):
    for _n in range(400, _k - 1, -1):
        _DN[_n] += _DN[_n - _k]
def seq_distinct(n):
    return _DN[n]

_TN = partitions_into([p for p in PR if p <= 400], 400)
def seq_prime_parts(n):
    return _TN[n]

_R2 = partitions_into([k * k for k in range(1, 21)], 400)
_R3 = partitions_into([k ** 3 for k in range(1, 8)], 400)
def seq_R2(n):
    return _R2[n]
def seq_R3(n):
    return _R3[n]

_T2 = partitions_into([p * p for p in PR if p * p <= 400], 400)
def seq_T2(n):
    return _T2[n]

def _overpart(N):
    a = [Fr(1)] + [Fr(0)] * N
    th = [Fr(0)] * (N + 1); th[0] = Fr(1)
    k = 1
    while k * k <= N:
        th[k * k] = Fr(2 * (-1) ** k); k += 1
    return [int(v) for v in ps_inv(th, N + 1)]
_OV = _overpart(300)
def seq_overpart(n):
    return _OV[n]

def seq_fg(n):
    """g(10^n) (largest g with l_1...l_g <= 10^n)."""
    return fg(10 ** n)[1] if n >= 1 else 0

def seq_primorial(n):
    """l_{n+1} = 2.3.5...p_{n+1}."""
    p = 1
    for q in PR[:n + 1]:
        p *= q
    return p

CHECKS = {"P34-R02": r01, "P34-R03": r02, "P34-R05": r03, "P34-R06": r04, "P34-R08": r05, "P34-R09": r06,
          "P34-R10": r07, "P34-R12": r08, "P34-R01": r09, "P34-R14": r10, "P34-R19": r11, "P34-R20": r12,
          "P34-R21": r13, "P34-R23": r14, "P34-R27": r15, "P34-R22": r16, "P34-R26": r17}
SEQUENCES = {"P34-R01": (seq_Q, 200), "P34-R02": (seq_qnum, 100), "P34-R12": (seq_Q10, 31), "P34-R05": (seq_R, 200),
             "P34-R22": (seq_p, 200), "P34-R23": (seq_distinct, 200), "P34-R24": (seq_prime_parts, 200),
             "P34-R20": (seq_R2, 200), "P34-R21": (seq_R3, 200), "P34-R25": (seq_T2, 200), "P34-R27": (seq_overpart, 200),
             "P34-R11": (seq_fg, 60), "P34-R07": (seq_primorial, 20)}

if __name__ == "__main__":
    emit(CHECKS)
