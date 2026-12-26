"""P10 -- exact-integer algorithms for Ramanujan's own results (1927 Collected Papers).
Self-contained module: shared certified-arithmetic toolkit + paper-specific checks.
Hard rules: no floating point, no rounding of values, no Garner/mixed-radix/CRT, no Fermat inverses."""
# ---------------------------------------------------------------------------
# Exact-integer / exact-rational toolkit (stdlib only; no floating point).
# Certified real enclosures: an interval [lo, hi] of Fractions that provably
# contains the real number.  "widen(P)" replaces the endpoints by the dyadic
# numbers floor(lo*2^P)/2^P and ceil(hi*2^P)/2^P: the enclosure only grows,
# so the containment statement stays exactly true (no value is approximated).
# ---------------------------------------------------------------------------
from fractions import Fraction as Fr
from math import isqrt, comb, factorial, gcd
import json, sys

def _floor(x):
    return x.numerator // x.denominator
def _ceil(x):
    return -((-x.numerator) // x.denominator)

class IV:
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi=None):
        lo = Fr(lo); hi = lo if hi is None else Fr(hi)
        if lo > hi:
            raise ValueError("bad interval")
        self.lo, self.hi = lo, hi
    def widen(self, P=256):
        s = 1 << P
        return IV(Fr(_floor(self.lo * s), s), Fr(_ceil(self.hi * s), s))
    def __add__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        return IV(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __neg__(a):
        return IV(-a.hi, -a.lo)
    def __sub__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        return IV(a.lo - b.hi, a.hi - b.lo)
    def __rsub__(a, b):
        return IV(b) - a
    def __mul__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        p = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
        return IV(min(p), max(p))
    __rmul__ = __mul__
    def inv(a):
        if a.lo <= 0 <= a.hi:
            raise ZeroDivisionError("interval contains 0")
        return IV(1 / a.hi, 1 / a.lo)
    def __truediv__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        return a * b.inv()
    def __rtruediv__(a, b):
        return IV(b) * a.inv()
    def __pow__(a, n):
        r = IV(1)
        for _ in range(n):
            r = r * a
        return r
    def width(self):
        return self.hi - self.lo
    def contains(self, x):
        return self.lo <= Fr(x) <= self.hi
    def overlaps(self, b):
        return not (self.hi < b.lo or b.hi < self.lo)
    def __repr__(self):
        return "IV[%s, %s]" % (dec(self.lo, 12), dec(self.hi, 12))

def dec(x, d=20):
    """Exact decimal string of floor(x*10^d) (a label for reports only)."""
    x = Fr(x); neg = x < 0; x = abs(x)
    n = _floor(x * 10 ** d)
    if d == 0:
        return ("-" if neg else "") + str(n)
    s = str(n).rjust(d + 1, "0")
    return ("-" if neg else "") + s[:-d] + "." + s[-d:]

def log2bits(x):
    """integer k with 2^k <= |x| roughly (for precision bookkeeping)."""
    x = abs(Fr(x))
    return x.numerator.bit_length() - x.denominator.bit_length()

# --- pi by Machin with explicit remainder (alternating series) -------------
def _atan_inv(m, terms):
    s = Fr(0); lo = hi = None
    for k in range(terms):
        t = Fr((-1) ** k, (2 * k + 1) * m ** (2 * k + 1))
        s += t
    nxt = Fr(1, (2 * terms + 1) * m ** (2 * terms + 1))
    # partial sum error < next term in absolute value, sign alternates
    return IV(min(s, s + (-1) ** terms * nxt), max(s, s + (-1) ** terms * nxt))
_PI = {}
def pi_iv(P=256):
    if P not in _PI:
        terms = P // 4 + 4
        _PI[P] = (16 * _atan_inv(5, terms) - 4 * _atan_inv(239, terms)).widen(P + 8)
    return _PI[P]

def sqrt_iv(x, P=256):
    x = x if isinstance(x, IV) else IV(x)
    if x.lo < 0:
        raise ValueError
    s = 1 << P
    lo = isqrt(_floor(x.lo * s * s))
    hi = isqrt(_ceil(x.hi * s * s))
    if hi * hi < x.hi * s * s:
        hi += 1
    return IV(Fr(lo, s), Fr(hi, s))

def exp_iv(x, P=256):
    """certified enclosure of e^x for an interval x (|x| moderate)."""
    x = x if isinstance(x, IV) else IV(x)
    def ex(v, upper):
        # e^v with v rational; reduce v = v/2^r with |v/2^r| <= 1/2
        r = 0
        while abs(v) > Fr(1, 2):
            v /= 2; r += 1
        v = Fr(_floor(v * (1 << (P + 40))), 1 << (P + 40)) if not upper else Fr(_ceil(v * (1 << (P + 40))), 1 << (P + 40))
        # Taylor sum, remainder bound |v|^(N+1)/(N+1)! * 2  (|v|<=1/2+tiny)
        N = 8
        while Fr(1, factorial(N + 1)) * Fr(1, 2) ** (N + 1) > Fr(1, 1 << (P + 20 + 2 * r)):
            N += 1
        s = Fr(0); t = Fr(1)
        for k in range(N + 1):
            s += t
            t = t * v / (k + 1)
        rem = 2 * abs(v) ** (N + 1) / factorial(N + 1)
        lo, hi = s - rem, s + rem
        I = IV(lo, hi).widen(P + 20 + 2 * r)
        for _ in range(r):
            I = (I * I).widen(P + 20 + 2 * r)
        return I
    return IV(ex(x.lo, False).lo, ex(x.hi, True).hi)

_LN2 = {}
def ln2_iv(P=256):
    if P not in _LN2:
        _LN2[P] = (2 * atanh_iv(Fr(1, 3), P)).widen(P + 8)
    return _LN2[P]

def atanh_iv(z, P=256):
    z = Fr(z); assert 0 <= z < 1
    s = Fr(0); k = 0; zp = z
    bound = Fr(1, 1 << (P + 16))
    while True:
        s += zp / (2 * k + 1)
        k += 1
        zp = zp * z * z
        rem = zp / ((2 * k + 1) * (1 - z * z))
        if rem < bound:
            break
    return IV(s, s + rem)

def log_iv(x, P=256):
    """certified log of an interval of positive rationals."""
    x = x if isinstance(x, IV) else IV(x)
    def lg(v):
        v = Fr(v); assert v > 0
        m = 0
        while v > Fr(4, 3):
            v /= 2; m += 1
        while v < Fr(2, 3):
            v *= 2; m -= 1
        z = (v - 1) / (v + 1)
        a = atanh_iv(abs(z), P)
        a = a if z >= 0 else -a
        return 2 * a + m * ln2_iv(P)
    return IV(lg(x.lo).lo, lg(x.hi).hi).widen(P + 4)

# --- Bernoulli numbers (B1 = -1/2), exact ----------------------------------
_B = [Fr(1)]
def bernoulli(n):
    while len(_B) <= n:
        m = len(_B)
        _B.append(-sum(comb(m + 1, k) * _B[k] for k in range(m)) / (m + 1))
    return _B[n]
def bernoulli_poly(n, x):
    x = Fr(x)
    return sum(comb(n, k) * bernoulli(k) * x ** (n - k) for k in range(n + 1))

# --- zeta(k), k>=2 integer, certified by Euler-Maclaurin ------------------
_ZC = {}
def zeta_iv(k, P=256, N=24, J=14):
    key = (k, P)
    if key in _ZC:
        return _ZC[key]
    s = sum(Fr(1, m ** k) for m in range(1, N))
    s += Fr(1, (k - 1) * N ** (k - 1)) + Fr(1, 2 * N ** k)
    # terms B_{2j}/(2j)! * (k)_{2j-1} * N^{-k-2j+1}
    last = None
    for j in range(1, J + 1):
        poch = 1
        for i in range(2 * j - 1):
            poch *= (k + i)
        t = bernoulli(2 * j) / factorial(2 * j) * poch / Fr(N) ** (k + 2 * j - 1)
        if j < J:
            s += t
        else:
            last = t
    # remainder after j=J-1 has the sign of, and is bounded by, the next term
    I = IV(min(s, s + last), max(s, s + last)).widen(P + 8)
    _ZC[key] = I
    return I

def euler_gamma_iv(P=256, N=40, J=14):
    """gamma = H_{N-1} - log N + 1/(2N) + sum B_{2j}/(2j N^{2j}) ... certified."""
    H = sum(Fr(1, m) for m in range(1, N))
    s = H + Fr(1, 2 * N)
    last = None
    for j in range(1, J + 1):
        t = bernoulli(2 * j) / (2 * j * Fr(N) ** (2 * j))
        if j < J:
            s += t
        else:
            last = t
    I = IV(min(s, s + last), max(s, s + last)) - log_iv(N, P)
    return I.widen(P + 4)

def digits_agree(I, J, P=256):
    """largest d such that the two enclosures provably agree to 10^-d
    (both contained in an interval of width < 10^-d)."""
    lo = min(I.lo, J.lo); hi = max(I.hi, J.hi)
    w = hi - lo
    if w == 0:
        return 10 ** 6
    d = 0
    while Fr(1, 10 ** (d + 1)) > w:
        d += 1
    return d

def correct_decimals(approx_iv, true_iv):
    """number of decimal places to which approx agrees with true value,
    in the sense |approx-true| < 10^-d/2 ... we report the certified d with
    |approx - true| < 10^-d (lower bound on d)."""
    diff = approx_iv - true_iv
    m = max(abs(diff.lo), abs(diff.hi))
    d = 0
    while m < Fr(1, 10 ** (d + 1)):
        d += 1
    return d

def poch(a, k):
    a = Fr(a); r = Fr(1)
    for i in range(k):
        r *= (a + i)
    return r

# --- power series helpers (exact, integer or Fraction coefficients) -------
def ps_mul(a, b, N):
    c = [0] * N
    for i, x in enumerate(a[:N]):
        if x:
            for j, y in enumerate(b[:N - i]):
                if y:
                    c[i + j] += x * y
    return c
def ps_pow(a, e, N):
    r = [1] + [0] * (N - 1)
    b = a[:N] + [0] * max(0, N - len(a))
    while e:
        if e & 1:
            r = ps_mul(r, b, N)
        b = ps_mul(b, b, N); e >>= 1
    return r
def ps_inv(a, N):
    assert a[0] in (1, -1)
    r = [0] * N; r[0] = a[0]
    for n in range(1, N):
        s = sum(a[k] * r[n - k] for k in range(1, min(n, len(a) - 1) + 1))
        r[n] = -s * a[0]
    return r
def prod_series(factors_exps, N):
    """prod over (k, sign) of (1 + sign*q^k), k listed, truncated at q^N."""
    r = [1] + [0] * (N - 1)
    for k, sg in factors_exps:
        if k >= N:
            continue
        nr = r[:]
        for i in range(N - k):
            nr[i + k] += sg * r[i]
        r = nr
    return r

def run_checks(CHECKS, out_path=None):
    res = []
    for rid, fn in CHECKS.items():
        try:
            d = fn()
        except Exception as e:  # report, never hide
            d = dict(holds=False, tested="exception", detail=repr(e))
        row = dict(id=rid, holds=bool(d.get("holds")), tested=d.get("tested", ""), detail=d.get("detail", ""))
        print(json.dumps(row))
        res.append(row)
    if out_path:
        with open(out_path, "w") as f:
            json.dump(res, f, indent=1)
    return res

def matching_decimals(approx_iv, true_iv, maxd=80):
    """certified count d of decimal places that agree digit-for-digit
    (floor(10^d*a) == floor(10^d*t) for every a in approx_iv, t in true_iv)."""
    d = 0
    while d < maxd:
        s = 10 ** (d + 1)
        vals = {_floor(approx_iv.lo * s), _floor(approx_iv.hi * s), _floor(true_iv.lo * s), _floor(true_iv.hi * s)}
        if len(vals) != 1:
            break
        d += 1
    return d
# ===========================================================================
# P10  On the product prod_{n>=0} [1 + (x/(a+nd))^3]   (J. Indian Math. Soc. 1915; 1927 pp. 50-52)
# phi(alpha,beta) = prod_{n>=1} [1 + ((alpha+beta)/(n+alpha))^3]
# ===========================================================================
P = 120
PI = pi_iv(P)
def ok(h, tested, detail):
    return dict(holds=bool(h), tested=tested, detail=detail)

def r01():
    # (1)-(4): (n+a)^3 + (a+b)^3 = (n+2a+b)(n^2 + (a-b)n + a^2+ab+b^2); a polynomial identity of
    # degree <= 3 in each variable, so agreement on a 4x4x4 grid proves it.
    pts = [Fr(0), Fr(1), Fr(-2), Fr(3, 7)]
    good = all((n + a) ** 3 + (a + b) ** 3 == (n + 2 * a + b) * (n * n + (a - b) * n + a * a + a * b + b * b)
               for n in pts for a in pts for b in pts)
    return ok(good, "4x4x4 exact grid (proves the degree-3 identity)", "factorisation behind the Gamma-product form of phi(alpha,beta)")

def phi_iv(a, b, N=6000):
    """certified enclosure of phi(a,b) for integers a,b >= 0 (product to N plus tail bound)."""
    s = a + b
    r = IV(1)
    for n in range(1, N + 1):
        r = (r * (1 + Fr(s ** 3, (n + a) ** 3))).widen(P)
    T = Fr(s ** 3, 2 * (N + a) ** 2)            # sum_{n>N} s^3/(n+a)^3 <= s^3/(2(N+a)^2)
    return r * IV(1, 1 + 2 * T)                  # 1 <= tail product <= e^T <= 1+2T
def cosh_iv(x):
    e = exp_iv(x, P)
    return (e + e.inv()) / 2
def sinh_iv(x):
    e = exp_iv(x, P)
    return (e - e.inv()) / 2
def r02():
    # (5): phi(a,b)phi(b,a) = [G(1+a)G(1+b)]^3/(G(1+a+2b)G(1+b+2a)) * (cosh pi(a+b)sqrt3 - cos pi(a-b))/(2 pi^2 (a^2+ab+b^2))
    out = []; good = True
    for a, b in ((1, 1), (1, 2), (0, 3)):
        lhs = phi_iv(a, b) * phi_iv(b, a)
        g = Fr((factorial(a) * factorial(b)) ** 3, factorial(a + 2 * b) * factorial(b + 2 * a))
        cosab = 1 if (a - b) % 2 == 0 else -1
        rhs = g * (cosh_iv(PI * sqrt_iv(3, P) * (a + b)) - cosab) / (2 * PI * PI * (a * a + a * b + b * b))
        rel = (lhs - rhs) / rhs
        m = max(abs(rel.lo), abs(rel.hi))
        out.append("(a,b)=(%d,%d): |rel diff| <= %s" % (a, b, dec(m, 9))); good &= m < Fr(1, 10 ** 5)
    return ok(good, "certified enclosures, integer (alpha,beta), product truncated at n=6000 with tail bound", "; ".join(out))
def r03():
    # (6): phi(a,a) = G(1+a)^3/G(1+3a) * sinh(pi a sqrt3)/(pi a sqrt3)
    out = []; good = True
    for a in (1, 2):
        lhs = phi_iv(a, a)
        x = PI * sqrt_iv(3, P) * a
        rhs = Fr(factorial(a) ** 3, factorial(3 * a)) * sinh_iv(x) / x
        rel = (lhs - rhs) / rhs; m = max(abs(rel.lo), abs(rel.hi))
        out.append("a=%d: |rel diff| <= %s" % (a, dec(m, 9))); good &= m < Fr(1, 10 ** 5)
    return ok(good, "certified enclosures", "; ".join(out))
def r04():
    # (7): phi(a,a+1) = G(1+a)^3 cosh(pi(a+1/2)sqrt3) / (pi G(2+3a))
    out = []; good = True
    for a in (0, 1, 2):
        lhs = phi_iv(a, a + 1)
        rhs = Fr(factorial(a) ** 3, factorial(1 + 3 * a)) * cosh_iv(PI * sqrt_iv(3, P) * (2 * a + 1) / 2) / PI
        rel = (lhs - rhs) / rhs; m = max(abs(rel.lo), abs(rel.hi))
        out.append("a=%d: |rel diff| <= %s" % (a, dec(m, 9))); good &= m < Fr(1, 10 ** 5)
    return ok(good, "certified enclosures (a=0 is prod(1+1/n^3) = cosh(pi sqrt3/2)/pi)", "; ".join(out))
def A_fac(a, b, n):
    return 1 + ((a + b) / (n + a)) ** 3
def r05():
    # if alpha - beta is an integer m, phi(alpha,beta)/phi(beta,alpha) is a finite product:
    # the n-th factor of phi(beta,alpha) equals the (n+m)-th factor of phi(alpha,beta)
    good = True; cnt = 0
    for a in (Fr(1, 3), Fr(2, 7), Fr(5, 2), Fr(11, 13)):
        for m in range(0, 6):
            b = a + m
            for n in range(1, 40):
                good &= A_fac(b, a, n) == A_fac(a, b, n + m); cnt += 1
    # hence phi(a,a+m)/phi(a+m,a) = prod_{n=1}^m A_n exactly; verify on partial products too
    a = Fr(1, 3); m = 3; b = a + m; N = 30
    num = Fr(1); den = Fr(1)
    for n in range(1, N + 1):
        num *= A_fac(a, b, n); den *= A_fac(b, a, n)
    fin = Fr(1)
    for n in range(1, m + 1):
        fin *= A_fac(a, b, n)
    tail = Fr(1)
    for n in range(N + 1, N + m + 1):
        tail *= A_fac(a, b, n)
    good &= num / den == fin / tail
    return ok(good, "%d exact factor identities + partial-product identity" % cnt, "phi(a,a+m)/phi(a+m,a) = prod_{n=1}^{m}[1+((2a+m)/(n+a))^3] (exact rational for rational a)")
def stirling_c(k):
    return bernoulli(2 * k) / (2 * k * (2 * k - 1))
def r06():
    # (9) Binet: log G(a) = (a-1/2)log a - a + (1/2)log 2pi + 2 int_0^inf arctan(x/a)/(e^{2 pi x}-1) dx.
    # exact core: expanding arctan termwise with int x^{2k-1}/(e^{2pi x}-1) = (-1)^{k+1}B_{2k}/(4k) gives
    # sum B_{2k}/(2k(2k-1)) a^{1-2k}; these coefficients satisfy the difference equation of log Gamma:
    # (1/x + 1/2) log(1+x) - 1 + sum c_k x^{2k-1}[(1+x)^{1-2k} - 1] = 0 as a formal series in x = 1/a.
    K = 14; N = 2 * K
    ser = [Fr(0)] * (N + 1)
    # (1/x + 1/2) log(1+x) - 1
    for j in range(1, N + 2):
        c = Fr((-1) ** (j + 1), j)
        if j - 1 <= N: ser[j - 1] += c
        if j <= N: ser[j] += c / 2
    ser[0] -= 1
    for k in range(1, K + 1):
        ck = stirling_c(k); e = 1 - 2 * k
        # (1+x)^e - 1 = sum_{i>=1} C(e,i) x^i
        bc = Fr(1)
        for i in range(1, N + 1):
            bc = bc * (e - i + 1) / i
            p = 2 * k - 1 + i
            if p <= N: ser[p] += ck * bc
    good = all(c == 0 for c in ser[:N - 1])
    return ok(good, "formal series in 1/a to order %d" % (N - 2), "Stirling coefficients B_2k/(2k(2k-1)) from the Binet integral satisfy logG(a+1)-logG(a)=log a exactly")
def stirling_num_seq(n):
    return stirling_c(n + 1).numerator
def stirling_den_seq(n):
    return stirling_c(n + 1).denominator

CHECKS = {"P10-R01": r01, "P10-R02": r02, "P10-R03": r03, "P10-R04": r04, "P10-R05": r05, "P10-R07": r06}
SEQUENCES = {"P10-R07-num": (stirling_num_seq, 20), "P10-R07-den": (stirling_den_seq, 20)}
if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    run_checks(CHECKS, os.path.join(here, "..", "outputs", "P10_checks.json"))
