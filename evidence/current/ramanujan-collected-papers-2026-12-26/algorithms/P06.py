"""P06 -- exact-integer algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P06  Modular equations and approximations to pi  (Quart. J. 1914; 1927 pp. 23-39)
# ===========================================================================
P = 240
PI = pi_iv(P)
def S(n): return sqrt_iv(n, P)

# ---- q-series helpers (integer coefficient lists, index = power of q) ----
NQ = 160
def chi(sign, step=1, N=NQ):
    """prod_{k>=1} (1 + sign*q^{step*(2k-1)}) as integer series to q^N."""
    return prod_series([(step * (2 * k - 1), sign) for k in range(1, N)], N)
def euler_plus_even(N=NQ):
    return prod_series([(2 * k, 1) for k in range(1, N)], N)
def shift(a, m, N=NQ):  # multiply by q^m
    return ([0] * m + a)[:N]

# ---- certified class invariants from the defining products (1),(2) ----
def q_of(n):
    """certified q = e^{-pi sqrt n} for a positive rational n."""
    return exp_iv(-(PI * sqrt_iv(Fr(n), P)), P)
def chi_iv(q, sign, K=None):
    """certified prod_{k>=1} (1 + sign q^{2k-1}) for 0<q<1/2."""
    if K is None:
        K = 12
        while (q.hi ** (2 * K + 1)) > Fr(1, 1 << (P + 8)):
            K += 4
    r = IV(1); qq = q; q2 = (q * q).widen(P + 16)
    for k in range(1, K + 1):
        r = (r * (1 + sign * qq)).widen(P + 16)
        qq = (qq * q2).widen(P + 16)
    t = 2 * qq.hi / (1 - q2.hi) if q.hi < Fr(1, 2) else None
    tail = IV(1, 1 + t) if sign > 0 else IV(1 - t, 1)
    return r * tail
def inv24(n, kind):
    """certified 64*G_n^24 (kind 'G') or 64*g_n^24 (kind 'g')  =  q^{-1} chi(+-q)^24."""
    q = q_of(n)
    c = chi_iv(q, 1 if kind == "G" else -1)
    return (c ** 24) / q
def claim24(V, e):
    """64 * V^(24/e) for a claimed value V of G^e or g^e."""
    return 64 * (V ** (24 // e))

def ok(h, tested, detail):
    return dict(holds=bool(h), tested=tested, detail=detail)

# ---------------------------------------------------------------- R01 ------
def r01():
    # (1),(2): chi(q)=prod(1+q^(2k-1)) counts partitions into distinct odd parts
    N = 80
    a = chi(1, N=N)
    cnt = [0] * N
    def rec(rem, start):
        if rem == 0:
            return 1
        t = 0; m = start
        while m <= rem:
            t += rec(rem - m, m + 2); m += 2
        return t
    good = all(a[n] == rec(n, 1) for n in range(N))
    return ok(good, "q^0..q^79", "coefficients of prod(1+q^(2k-1)) equal brute-force counts of partitions into distinct odd parts")
def r01_seq(n):
    return chi(1, N=n + 1)[n]
def r01b_seq(n):
    return chi(-1, N=n + 1)[n]

# ---------------------------------------------------------------- R02 ------
def r02():
    # k^2 = 16 q prod((1+q^2n)/(1+q^(2n-1)))^8, k'^2 = prod((1-q^(2n-1))/(1+q^(2n-1)))^8
    N = NQ
    X = chi(1); Xm = chi(-1); E = euler_plus_even()
    iX8 = ps_inv(ps_pow(X, 8, N), N)
    k2 = shift(ps_mul(ps_pow(E, 8, N), iX8, N), 1); k2 = [16 * c for c in k2]
    kp2 = ps_mul(ps_pow(Xm, 8, N), iX8, N)
    jac = [a + b for a, b in zip(k2, kp2)] == [1] + [0] * (N - 1)
    # (3)^24 : chi(q)^24 k^2 k'^2 = 16 q
    lhs3 = ps_mul(ps_pow(X, 24, N), ps_mul(k2, kp2, N), N)
    e3 = lhs3 == shift([16] + [0] * (N - 1), 1)
    # (4)^24 : chi(-q)^24 k^2 = 16 q k'^4
    lhs4 = ps_mul(ps_pow(Xm, 24, N), k2, N)
    rhs4 = shift([16 * c for c in ps_mul(kp2, kp2, N)], 1)
    e4 = lhs4 == rhs4
    return ok(jac and e3 and e4, "q-series to q^%d" % (N - 1),
              "Jacobi k^2+k'^2=1: %s; (3)^24 chi(q)^24 (kk')^2=16q: %s; (4)^24 chi(-q)^24 k^2=16q k'^4: %s" % (jac, e3, e4))

# ---------------------------------------------------------------- R03 ------
def r03():
    # (5) g_4n = 2^(1/4) g_n G_n  <=> chi(q)chi(-q) = chi(-q^2)
    N = NQ
    e5 = ps_mul(chi(1), chi(-1), N) == chi(-1, step=2)
    # (7) (g_n G_n)^8 (G_n^8 - g_n^8) = 1/4  <=> (chi chi-)^8 (chi^8 - chi-^8) = 16 q
    X8 = ps_pow(chi(1), 8, N); Y8 = ps_pow(chi(-1), 8, N)
    l = ps_mul(ps_mul(X8, Y8, N), [a - b for a, b in zip(X8, Y8)], N)
    e7 = l == shift([16] + [0] * (N - 1), 1)
    return ok(e5 and e7, "q-series to q^%d" % (N - 1), "(5): %s ; (7): %s" % (e5, e7))
def r03b():
    # (6) G_n = G_{1/n}, 1/g_n = g_{4/n}: modular transformation; certified numerics
    out = []; good = True
    for n in (3, 5, 7):
        a = inv24(n, "G"); b = inv24(Fr(1, n), "G")
        d = digits_agree(a, b); out.append("G_%d vs G_1/%d: %d digits" % (n, n, d)); good &= d >= 30
    for n in (2, 6, 10):
        a = inv24(n, "g"); b = inv24(Fr(4, n), "g")
        prod = (a * b) / 4096          # (64 g_n^24)(64 g_{4/n}^24)/4096 = (g_n g_{4/n})^24
        d = digits_agree(prod, IV(1)); out.append("g_%d g_4/%d: %d digits" % (n, n, d)); good &= d >= 30
    return ok(good, "certified enclosures, n in {3,5,7} and {2,6,10}", "; ".join(out))

# ---------------------------------------------------------------- R04 ------
def r04():
    # (8): (u/v)^3+(v/u)^3 = 2(u^2v^2 - 1/(u^2v^2)), u = 2^-1/4 q^-1/24 chi(q), v same at q^5
    # cleared of fractional powers:  q X^6 + Y^6 - X^5 Y^5 + 4 q X Y = 0
    N = NQ
    X = chi(1); Y = chi(1, step=5)
    t1 = shift(ps_pow(X, 6, N), 1); t2 = ps_pow(Y, 6, N)
    t3 = ps_mul(ps_pow(X, 5, N), ps_pow(Y, 5, N), N); t4 = shift([4 * c for c in ps_mul(X, Y, N)], 1)
    z = [a + b - c + d for a, b, c, d in zip(t1, t2, t3, t4)]
    return ok(all(c == 0 for c in z), "q-series to q^%d" % (N - 1), "q chi(q)^6 + chi(q^5)^6 - chi(q)^5 chi(q^5)^5 + 4q chi(q)chi(q^5) == 0")
def r04b():
    # q -> -q form: -q X^6 + Y^6 - X^5Y^5 - 4 q X Y = 0 with X=chi(-q), Y=chi(-q^5)
    N = NQ
    X = chi(-1); Y = chi(-1, step=5)
    t1 = shift(ps_pow(X, 6, N), 1); t2 = ps_pow(Y, 6, N)
    t3 = ps_mul(ps_pow(X, 5, N), ps_pow(Y, 5, N), N); t4 = shift([4 * c for c in ps_mul(X, Y, N)], 1)
    z = [-a + b - c - d for a, b, c, d in zip(t1, t2, t3, t4)]
    return ok(all(c == 0 for c in z), "q-series to q^%d" % (N - 1), "-q chi(-q)^6 + chi(-q^5)^6 - chi(-q)^5chi(-q^5)^5 - 4q chi(-q)chi(-q^5) == 0, i.e. (v/u)^3-(u/v)^3 = 2(u^2v^2+1/(u^2v^2)) for u,v built on prod(1-q^(2k-1))")

# ---------------------------------------------------------------- R05/R06 --
def r05():
    # G_5 = ((1+sqrt5)/2)^(1/4): x=G^4 solves x^2-x-1=0 (from (8) with u=v); certified vs product
    # exact algebra in Q(sqrt5): elements (a,b) = a + b sqrt5
    x = (Fr(1, 2), Fr(1, 2))
    sq = (x[0] ** 2 + 5 * x[1] ** 2, 2 * x[0] * x[1])
    alg = (sq[0] - x[0] - 1, sq[1] - x[1]) == (0, 0)
    d = digits_agree(inv24(5, "G"), claim24((1 + S(5)) / 2, 4))
    return ok(alg and d >= 40, "exact in Q(sqrt5) + certified enclosure", "x^2-x-1=0 exact: %s; 64G_5^24 vs 64((1+sqrt5)/2)^6 agree to %d digits" % (alg, d))
def r06():
    # g_10 = sqrt((1+sqrt5)/2):  v^6 - v^-6 = 4, v^6 = 2+sqrt5 exact
    x = (Fr(1, 2), Fr(1, 2))
    def mul(a, b): return (a[0] * b[0] + 5 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])
    x3 = mul(mul(x, x), x)
    alg = x3 == (2, 1) and mul((2, 1), (-2, 1)) == (1, 0) and (2 - (-2), 1 - 1) == (4, 0)
    d = digits_agree(inv24(10, "g"), claim24((1 + S(5)) / 2, 2))
    return ok(alg and d >= 40, "exact in Q(sqrt5) + certified enclosure", "((1+sqrt5)/2)^3 = 2+sqrt5, (2+sqrt5)-(sqrt5-2)=4 exact: %s; 64g_10^24 vs claim agree to %d digits" % (alg, d))

# ---------------------------------------------------------------- R07 ------
def r07_seq(n):
    # m*[q^m] log chi(q) = sum_{d|m, d odd} (-1)^(m/d+1) d   (integer)
    if n == 0:
        return 0
    return sum(((-1) ** (n // d + 1)) * d for d in range(1, n + 1, 2) if n % d == 0)
def r07():
    # (10): pi = 24/sqrt(n) log(2^(1/4) G_n)  approx, error about -(24/sqrt n) e^{-pi sqrt n}
    # exact core: log chi(q) = q + ... ; certified at n=37 with G_37^4 = 6+sqrt37 (value of R13)
    N = 40
    # independent check of the integer sequence: d/dq log chi = chi'/chi
    X = chi(1, N=N)
    dX = [(i + 1) * X[i + 1] for i in range(N - 1)] + [0]
    lhs = ps_mul(dX, [1] + [0] * (N - 1), N)
    rhs = ps_mul(X, [r07_seq(m + 1) for m in range(N)], N)
    seq_ok = lhs[:N - 1] == rhs[:N - 1]
    # certified error: approx = (24/sqrt37) * (1/24) log(64*G^24)/... -> pi_approx = log(64 G^24)/sqrt(37)
    n = 37
    G24 = claim24(6 + S(37), 4)        # 64 G^24 = 64 (6+sqrt37)^6
    approx = log_iv(G24, P) / S(n)    # = (24/sqrt n) log(2^(1/4) G_n)
    err = approx - PI
    q = q_of(n)
    pred = 24 * q / S(n)               # predicted |error| ~ 24 q/sqrt n  (approx too big)
    ratio = err / pred
    good = seq_ok and ratio.lo > Fr(99, 100) and ratio.hi < Fr(101, 100)
    return ok(good, "series identity to q^%d; certified at n=37" % (N - 2), "m*[q^m]log chi integer seq verified: %s; n=37 error/(24 e^{-pi sqrt37}/sqrt37) in [%s,%s]" % (seq_ok, dec(ratio.lo, 6), dec(ratio.hi, 6)))

# ---------------------------------------------------------------- R08 ------
def r08():
    # e^{pi sqrt18/4} = 10 sqrt2 + 8 sqrt3 (from (10)), and = 2^2*7 (from (12)) -- both approximate
    t = exp_iv(PI * S(18) / 4, P)
    a = 10 * S(2) + 8 * S(3)
    d1 = correct_decimals(a, t); d2 = correct_decimals(IV(28), t)
    # g_18^6 = 5 + 2 sqrt6 (implied); certified
    d3 = digits_agree(inv24(18, "g"), claim24(5 + 2 * S(6), 6))
    rel1 = max(abs(((a - t) / t).lo), abs(((a - t) / t).hi)); rel2 = max(abs(((28 - t) / t).lo), abs(((28 - t) / t).hi))
    return ok(d3 >= 40 and rel1 < Fr(1, 10 ** 4) and rel2 < Fr(1, 10 ** 4), "certified enclosures (claims are approximations; criterion relative error < 10^-4)",
              "e^{pi sqrt18/4}=%s ; |10r2+8r3 - it| < 10^-%d ; |28 - it| < 10^-%d ; g_18^6 = 5+2r6 agrees to %d digits" % (dec(t.lo, 10), d1, d2, d3))

# ---------------------------------------------------------------- R09 ------
def r09_seq(n):
    # coefficients of 64 g^24 = q^-1 chi(-q)^24 : index n -> coefficient of q^(n-1)
    return ps_pow(chi(-1, N=n + 1), 24, n + 1)[n]
def r09_G_seq(n):
    return ps_pow(chi(1, N=n + 1), 24, n + 1)[n]
def r09():
    N = 12
    a = ps_pow(chi(-1, N=N), 24, N); b = ps_pow(chi(1, N=N), 24, N)
    # 64 g^-24 = 4096 q / chi(-q)^24
    inv = ps_inv(a, N)
    c4372 = a[2] + 4096 * inv[0]
    good = a[:3] == [1, -24, 276] and b[:3] == [1, 24, 276] and c4372 == 4372
    return ok(good, "q-series", "64g^24 = q^-1 - 24 + 276q - ..., 64G^24 = q^-1 + 24 + 276q + ..., 64(g^24+g^-24): coefficient of q = %d" % c4372)

# ---------------------------------------------------------------- R10-12 ---
def lucas(a, b, D, e):
    """(a+b sqrtD)^e + (a-b sqrtD)^e  (exact integer or rational)."""
    x = (Fr(1), Fr(0)); y = (Fr(a), Fr(b))
    for _ in range(e):
        x = (x[0] * y[0] + D * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
    return 2 * x[0]
def near_int_check(n, Mint, sign24, claimed_str):
    # e^{pi sqrt n} = Mint - sign24*24 - 4372 e^{-pi sqrt n} + ...
    t = exp_iv(PI * S(n), P)
    intpart, frac = claimed_str.split(".")
    d = len(frac)
    lo = Fr(int(intpart + frac), 10 ** d); hi = lo + Fr(1, 10 ** d)
    inside = t.lo >= lo and t.hi < hi
    return inside, t
def r10():
    M = 64 * lucas(1, 1, 2, 12)            # 64((1+r2)^12+(1-r2)^12)
    inside, t = near_int_check(22, M, 1, "2508951.9982")
    return ok(inside and M + 24 == 2508952, "exact integer + certified enclosure", "64(g^24+g^-24) = 64((1+r2)^12+(1-r2)^12) = %d ; plus 24 = %d ; e^{pi r22} = %s (= that integer - 4372 e^{-pi r22} + ...)" % (M, M + 24, dec(t.lo, 8)))
def r11():
    M = 64 * lucas(6, 1, 37, 6)
    inside, t = near_int_check(37, M, -1, "199148647.999978")
    return ok(inside and M - 24 == 199148648, "exact integer + certified enclosure", "64((6+r37)^6+(6-r37)^6) = %d ; minus 24 = %d ; e^{pi r37} = %s" % (M, M - 24, dec(t.lo, 9)))
def r12():
    M = 64 * lucas(Fr(5, 2), Fr(1, 2), 29, 12)
    inside, t = near_int_check(58, M, 1, "24591257751.9999998")
    return ok(inside and M + 24 == 24591257752, "exact integer + certified enclosure", "64(((5+r29)/2)^12+((5-r29)/2)^12) = %s ; plus 24 = %s ; e^{pi r58} = %s" % (M, M + 24, dec(t.lo, 10)))

# ---------------------------------------------------------------- R13 ------
WEBER = [  # (n, kind, power e, value, label)
    (5, "G", 4, lambda: (1 + S(5)) / 2, "G_5^4 = (1+r5)/2"),
    (13, "G", 4, lambda: (3 + S(13)) / 2, "G_13^4 = (3+r13)/2"),
    (37, "G", 4, lambda: 6 + S(37), "G_37^4 = 6+r37"),
    (22, "g", 2, lambda: 1 + S(2), "g_22^2 = 1+r2"),
    (58, "g", 2, lambda: (5 + S(29)) / 2, "g_58^2 = (5+r29)/2"),
    (190, "g", 2, lambda: (2 + S(5)) * (3 + S(10)), "g_190^2 = (2+r5)(3+r10)"),
]
def r13():
    out = []; good = True
    for n, kind, e, V, lab in WEBER:
        d = digits_agree(inv24(n, kind), claim24(V(), e))
        out.append("%s: %d digits" % (lab, d)); good &= d >= 40
    return ok(good, "certified enclosures of the defining products", "; ".join(out))

# ---------------------------------------------------------------- R14 ------
TABLE2 = [  # (n, k, value, label) : e^{pi sqrt n / k} ~ value
    (18, 8, lambda: 2 * S(7), "e^{pi r18/8} = 2r7"),
    (22, 12, lambda: 2 + S(2), "e^{pi r22/12} = 2+r2"),
    (30, 4, lambda: 20 * S(3) + 16 * S(6), "e^{pi r30/4} = 20r3+16r6"),
    (34, 4, lambda: 12 * (4 + S(17)), "e^{pi r34/4} = 12(4+r17)"),
    (42, 4, lambda: 84 + 32 * S(6), "e^{pi r42/4} = 84+32r6"),
    (46, 2, lambda: 144 * (147 + 104 * S(2)), "e^{pi r46/2} = 144(147+104r2)"),
    (58, 12, lambda: (5 + S(29)) / S(2), "e^{pi r58/12} = (5+r29)/r2"),
    (70, 4, lambda: 60 * S(35) + 96 * S(14), "e^{pi r70/4} = 60r35+96r14"),
    (78, 4, lambda: 300 * S(3) + 208 * S(6), "e^{pi r78/4} = 300r3+208r6"),
    (102, 4, lambda: 800 * S(3) + 196 * S(51), "e^{pi r102/4} = 800r3+196r51"),
    (130, 4, lambda: 12 * (323 + 40 * S(65)), "e^{pi r130/4} = 12(323+40r65)"),
    (190, 12, lambda: (2 * S(2) + S(10)) * (3 + S(10)), "e^{pi r190/12} = (2r2+r10)(3+r10)"),
]
def table2_check(i):
    n, k, V, lab = TABLE2[i]
    t = exp_iv(PI * S(n) / k, P)
    v = V()
    rel = (v - t) / t
    m = max(abs(rel.lo), abs(rel.hi))
    d = 0
    while m < Fr(1, 10 ** (d + 1)):
        d += 1
    pi_appr = k * log_iv(v, P) / S(n)
    pd = correct_decimals(pi_appr, PI)
    return ok(d >= 3, "certified enclosure", "%s : relative error < 10^-%d ; as pi = (%d/sqrt%d) log(value): |error| < 10^-%d" % (lab, d, k, n, pd))
PIFORMS = [  # (n, k, value, claimed places)
    (142, 24, lambda: sqrt_iv((10 + 11 * S(2)) / 4, P) + sqrt_iv((10 + 7 * S(2)) / 4, P), 15, "pi = (24/r142) log{sqrt((10+11r2)/4)+sqrt((10+7r2)/4)}"),
    (190, 12, lambda: (2 * S(2) + S(10)) * (3 + S(10)), 18, "pi = (12/r190) log{(2r2+r10)(3+r10)}"),
    (310, 12, lambda: Fr(1, 4) * (3 + S(5)) * (2 + S(2)) * ((5 + 2 * S(10)) + sqrt_iv(61 + 20 * S(10), P)), 22, "pi = (12/r310) log[(1/4)(3+r5)(2+r2){(5+2r10)+sqrt(61+20r10)}]"),
    (522, 4, lambda: ((5 + S(29)) / S(2)) ** 3 * (5 * S(29) + 11 * S(6)) * (sqrt_iv((9 + 3 * S(6)) / 4, P) + sqrt_iv((5 + 3 * S(6)) / 4, P)) ** 6, 31,
     "pi = (4/r522) log[((5+r29)/r2)^3 (5r29+11r6) {sqrt((9+3r6)/4)+sqrt((5+3r6)/4)}^6]"),
]
def piform_check(i):
    n, k, V, places, lab = PIFORMS[i]
    appr = k * log_iv(V(), P) / S(n)
    d = correct_decimals(appr, PI); m = matching_decimals(appr, PI)
    return ok(d >= places, "certified enclosure of pi (Machin + remainder)", "%s : |approx-pi| < 10^-%d (digit-for-digit agreement %d places); claimed %d places" % (lab, d, m, places))

# ---------------------------------------------------------------- R15 ------
def r15():
    # Table III: f(n) = (n P(q^{2n}) - P(q^2)) / ((2K/pi)(2L/pi)), P(q)=1-24 sum k q^k/(1-q^k)
    # theta series in t with q = t^4; exact identities checked:
    N = 480
    def th3(m):
        a = [0] * N
        for j in range(-60, 61):
            e = 4 * m * j * j
            if e < N: a[e] += 1
        return a
    def th4(m):
        a = [0] * N
        for j in range(-60, 61):
            e = 4 * m * j * j
            if e < N: a[e] += (-1) ** abs(j)
        return a
    def th2(m):
        a = [0] * N
        for j in range(-60, 60):
            e = m * (2 * j + 1) ** 2
            if e < N: a[e] += 1
        return a
    def Pser(m):
        a = [0] * N; a[0] = 1
        for j in range(1, N):
            e = 4 * m * j
            if e >= N: break
            a[e] -= 24 * sum(d for d in range(1, j + 1) if j % d == 0)
        return a
    M = lambda a, b: ps_mul(a, b, N)
    res = {}
    def base(n):
        lhs = [n * x - y for x, y in zip(Pser(2 * n), Pser(2))]
        A = M(M(th3(1), th3(1)), M(th3(n), th3(n)))
        B = M(M(th2(1), th2(1)), M(th2(n), th2(n)))
        C = M(M(th4(1), th4(1)), M(th4(n), th4(n)))
        Uk = M(M(th3(1), th3(n)), M(th2(1), th2(n)))     # A*sqrt(kl)
        Uk2 = M(M(th3(1), th3(n)), M(th4(1), th4(n)))    # A*sqrt(k'l')
        V = M(M(th2(1), th4(1)), M(th2(n), th4(n)))      # A*sqrt(kk'll')
        return lhs, A, B, C, Uk, Uk2, V
    lhs, A, B, C, *_ = base(2)
    D = [x + y for x, y in zip(M(M(th4(1), th4(1)), M(th3(2), th3(2))), M(M(th3(1), th3(1)), M(th2(2), th2(2))))]
    res["f(2)=k'+l"] = lhs == D
    lhs, A, B, C, *_ = base(3)
    res["f(3)=1+kl+k'l'"] = lhs == [a + b + c for a, b, c in zip(A, B, C)]
    lhs, A, B, C, *_ = base(5)
    Sm = [a + b + c for a, b, c in zip(A, B, C)]; T = [3 * a + b + c for a, b, c in zip(A, B, C)]
    res["f(5)=(3+kl+k'l')sqrt((1+kl+k'l')/2)"] = [2 * x for x in M(M(lhs, lhs), A)] == M(M(T, T), Sm)
    lhs, A, B, C, *_ = base(7)
    res["f(7)=3(1+kl+k'l')"] = lhs == [3 * (a + b + c) for a, b, c in zip(A, B, C)]
    lhs, A, B, C, U1, U2, V = base(11)
    res["f(11)=2{2(1+kl+k'l')+sqrt(kl)+sqrt(k'l')-sqrt(kk'll')}"] = lhs == [2 * (2 * (a + b + c) + u + w - v) for a, b, c, u, w, v in zip(A, B, C, U1, U2, V)]
    lhs, A, B, C, U1, U2, V = base(19)
    res["f(19)=6{(1+kl+k'l')+sqrt(kl)+sqrt(k'l')-sqrt(kk'll')}"] = lhs == [6 * ((a + b + c) + u + w - v) for a, b, c, u, w, v in zip(A, B, C, U1, U2, V)]
    good = all(res.values())
    return ok(good, "q-series identities to q^%d" % (N // 4 - 1), "; ".join("%s: %s" % kv for kv in res.items()))

# ---------------------------------------------------------------- R16 ------
SEC11 = [  # (n, value, printed digits)
    (7, lambda: Fr(19, 16) * S(7), "3.1418", "(19/16) sqrt7"),
    (9, lambda: Fr(7, 3) * (1 + S(3) / 5), "3.14162", "(7/3)(1+sqrt3/5)"),
    (16, lambda: Fr(99, 80) * 7 / (7 - 3 * S(2)), "3.14159274", "(99/80)(7/(7-3sqrt2))"),
    (25, lambda: Fr(63, 25) * (17 + 15 * S(5)) / (7 + 15 * S(5)), "3.14159265380", "(63/25)(17+15sqrt5)/(7+15sqrt5)"),
]
def sec11_check(i):
    n, V, pr, lab = SEC11[i]
    v = V()
    a, b = pr.split(".")
    lo = Fr(int(a + b), 10 ** len(b)); hi = lo + Fr(1, 10 ** len(b))
    inside = v.lo >= lo and v.hi < hi
    return ok(inside, "certified enclosure", "n=%d: %s = %s... printed %s... ; agrees with pi to %d places" % (n, lab, dec(v.lo, 14), pr, matching_decimals(v, PI)))

# ---------------------------------------------------------------- R17 ------
def construction(AT):
    A = (IV(-1), IV(0)); B = (IV(1), IV(0)); C = (IV(0), IV(1))
    bx, by = B[0] - C[0], B[1] - C[1]; L = sqrt_iv(bx * bx + by * by, P)
    ux, uy = bx / L, by / L
    Mp = (C[0] + ux * AT, C[1] + uy * AT); Np = (Mp[0] + ux * AT, Mp[1] + uy * AT)
    def dist(X, Y): return sqrt_iv((X[0] - Y[0]) ** 2 + (X[1] - Y[1]) ** 2, P)
    AM = dist(A, Mp); AN = dist(A, Np)
    t = AM / AN                                   # AP = AM on AN; PQ || MN => AQ/AM = AP/AN
    Q = (A[0] + (Mp[0] - A[0]) * t, A[1] + (Mp[1] - A[1]) * t)
    R = (A[0] + (Q[0] - A[0]) * AT, A[1] + (Q[1] - A[1]) * AT)   # TR || OQ, AT/AO = AT
    AR = dist(A, R)
    OS = sqrt_iv(1 + AR * AR, P)
    return sqrt_iv(OS, P)       # mean proportional between OS and OB (OB = radius = 1)
def r17():
    mp = construction(Fr(1, 3))          # T trisects AO with AT = AO/3
    implied = 3 * mp                     # mean proportional = sixth of circumference = pi*r/3
    target = sqrt_iv(sqrt_iv(Fr(2143, 22), P), P)
    d = digits_agree(implied, target)
    # error for diameter 8000 miles, in inches
    err = (PI - implied) * (8000 * 63360) / 6
    under = err.hi < Fr(1, 12)
    return ok(d >= 50 and under, "exact construction with certified square roots",
              "construction gives pi ~ (9^2+19^2/22)^(1/4) (agreement %d digits); error of the mean proportional for diameter 8000 miles = %s inch (claim: less than 1/12 = %s inch): %s" % (d, dec(err.lo, 6), dec(Fr(1, 12), 6), under))
def r17b():
    # page 35 is absent from the OCR; construction (1) of section 12 (pi ~ 355/113) is
    # recorded from the known content of the paper; the exact core is the digit check.
    v = IV(Fr(355, 113))
    return ok(matching_decimals(v, PI) == 6, "certified pi", "355/113 = %s agrees with pi to %d places" % (dec(Fr(355, 113), 10), matching_decimals(v, PI)))

# ---------------------------------------------------------------- series ----
H = Fr(1, 2)
def fam(a, b, c):
    def coef(k):
        return poch(a, k) * poch(b, k) * poch(c, k) / factorial(k) ** 3
    return coef
F2 = fam(H, H, H); F3 = fam(H, Fr(1, 3), Fr(2, 3)); F4 = fam(H, Fr(1, 4), Fr(3, 4)); F6 = fam(H, Fr(1, 6), Fr(5, 6))
def series_iv(coef, A, B, z, pref, K=None):
    A = A if isinstance(A, IV) else IV(A); B = B if isinstance(B, IV) else IV(B); z = z if isinstance(z, IV) else IV(z)
    if K is None:
        K = 160 if max(abs(z.lo), abs(z.hi)) > Fr(1, 10) else 70
    tot = IV(0); zk = IV(1)
    for k in range(K):
        tot = (tot + (A * k + B) * coef(k) * zk).widen(P + 8)
        zk = (zk * z).widen(P + 8)
    r = max(abs(z.lo), abs(z.hi)); Am = max(abs(A.lo), abs(A.hi)); Bm = max(abs(B.lo), abs(B.hi))
    # 0 <= coef(k) <= 1 for these families; tail of sum (Am k + Bm) r^k, k >= K
    tail = Am * r ** K * (K - (K - 1) * r) / (1 - r) ** 2 + Bm * r ** K / (1 - r)
    return (tot + IV(-tail, tail)) * pref
SERIES = [  # (eq, coef, A, B, z, pref, constant c (as IV-producing lambda) with sum = c/pi, label)
    ("(28)", F2, 6, 1, Fr(1, 4), 1, lambda: IV(4), "4/pi = sum (6k+1) ((1/2)_k/k!)^3 / 4^k"),
    ("(29)", F2, 42, 5, Fr(1, 64), 1, lambda: IV(16), "16/pi = sum (42k+5) ((1/2)_k/k!)^3 / 64^k"),
    ("(30)", F2, lambda: 42 * S(5) + 30, lambda: 5 * S(5) - 1, lambda: ((S(5) - 1) / 2) ** 8 / 64, 1, lambda: IV(32),
     "32/pi = sum ((42r5+30)k + 5r5-1) ((1/2)_k/k!)^3 ((r5-1)/2)^(8k) / 64^k"),
    ("(31)", F3, 15, 2, Fr(2, 27), 1, lambda: IV(Fr(27, 4)), "27/(4pi) = sum (15k+2) (1/2)_k(1/3)_k(2/3)_k/k!^3 (2/27)^k"),
    ("(32)", F3, 33, 4, Fr(4, 125), 1, lambda: 15 * S(3) / 2, "15r3/(2pi) = sum (33k+4) (1/2)_k(1/3)_k(2/3)_k/k!^3 (4/125)^k"),
    ("(33)", F6, 11, 1, Fr(4, 125), 1, lambda: 5 * S(5) / (2 * S(3)), "5r5/(2pi r3) = sum (11k+1) (1/2)_k(1/6)_k(5/6)_k/k!^3 (4/125)^k"),
    ("(34)", F6, 133, 8, Fr(4, 85) ** 3, 1, lambda: 85 * S(85) / (18 * S(3)), "85r85/(18pi r3) = sum (133k+8) (1/2)_k(1/6)_k(5/6)_k/k!^3 (4/85)^(3k)"),
    ("(35)-(43)", F4, 20, 3, Fr(-1, 4), Fr(1, 2), lambda: IV(4), "4/pi = sum (-1)^k (20k+3) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 2^(2k+1)"),
    ("(35)-(43)", F4, 8, 1, Fr(1, 9), 1, lambda: 2 * S(3), "2r3/pi = sum (8k+1) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 9^k"),
    ("(35)-(43)", F4, 10, 1, Fr(1, 81), Fr(1, 9), lambda: 1 / (2 * S(2)), "1/(2pi r2) = sum (10k+1) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 9^(2k+1)"),
    ("(35)-(43)", F4, 40, 3, Fr(1, 49 ** 2), Fr(1, 49), lambda: 1 / (3 * S(3)), "1/(3pi r3) = sum (40k+3) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 49^(2k+1)"),
    ("(35)-(43)", F4, 280, 19, Fr(1, 99 ** 2), Fr(1, 99), lambda: 2 / S(11), "2/(pi r11) = sum (280k+19) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 99^(2k+1)"),
    ("(35)-(43)", F4, 28, 3, Fr(-1, 48), Fr(1, 4), lambda: 4 / S(3), "4/(pi r3) = sum (-1)^k (28k+3) (1/2)_k(1/4)_k(3/4)_k/k!^3 / (3^k 4^(k+1))"),
    ("(35)-(43)", F4, 260, 23, Fr(-1, 18 ** 2), Fr(1, 18), lambda: IV(4), "4/pi = sum (-1)^k (260k+23) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 18^(2k+1)"),
    ("(35)-(43)", F4, 644, 41, Fr(-1, 5 * 72 ** 2), Fr(1, 72), lambda: 4 / S(5), "4/(pi r5) = sum (-1)^k (644k+41) (1/2)_k(1/4)_k(3/4)_k/k!^3 / (5^k 72^(2k+1))"),
    ("(35)-(43)", F4, 21460, 1123, Fr(-1, 882 ** 2), Fr(1, 882), lambda: IV(4), "4/pi = sum (-1)^k (21460k+1123) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 882^(2k+1)"),
    ("(44)", F4, 26390, 1103, Fr(1, 99 ** 4), Fr(1, 99 ** 2), lambda: 1 / (2 * S(2)), "1/(2pi r2) = sum (26390k+1103) (1/2)_k(1/4)_k(3/4)_k/k!^3 / 99^(4k+2)"),
]
def series_check(i):
    eq, coef, A, B, z, pref, c, lab = SERIES[i]
    A = A() if callable(A) else A; B = B() if callable(B) else B; z = z() if callable(z) else z
    v = series_iv(coef, A, B, z, pref)
    lhs = v * PI
    d = digits_agree(lhs, c())
    # integer check of the arithmetic progression of the first factors
    return ok(d >= 60, "certified: 70 (or 160 when |z|>1/10) terms + explicit tail bound; pi by Machin", "%s : (sum)*pi and constant agree to %d digits; sum = %s" % (lab, d, dec(v.lo, 20)))
def r44_first_term():
    # first term of (44): 1/(2 pi r2) ~ 1103/99^2  =>  pi ~ 9801/(2206 r2)
    v = Fr(9801, 2206) / S(2)
    return ok(matching_decimals(v, PI) >= 6, "certified pi", "9801/(2206 sqrt2) = %s ; agrees with pi to %d places (|error| < 10^-%d)" % (dec(v.lo, 12), matching_decimals(v, PI), correct_decimals(v, PI)))
def binom3_seq(n): return comb(2 * n, n) ** 3                       # 64^n ((1/2)_n/n!)^3
def fam3_seq(n): return comb(2 * n, n) * factorial(3 * n) // factorial(n) ** 3   # 108^n (1/2)(1/3)(2/3)
def fam4_seq(n): return factorial(4 * n) // factorial(n) ** 4        # 256^n (1/2)(1/4)(3/4)
def fam6_seq(n): return factorial(6 * n) // (factorial(3 * n) * factorial(n) ** 3)  # 1728^n (1/2)(1/6)(5/6)
def r_fams():
    good = all(Fr(binom3_seq(n)) == F2(n) * 64 ** n and Fr(fam3_seq(n)) == F3(n) * 108 ** n and Fr(fam4_seq(n)) == F4(n) * 256 ** n and Fr(fam6_seq(n)) == F6(n) * 1728 ** n for n in range(60))
    return ok(good, "n < 60", "hypergeometric coefficient families equal C(2n,n)^3/64^n, C(2n,n)(3n)!/(n!^3 108^n), (4n)!/(n!^4 256^n), (6n)!/((3n)! n!^3 1728^n)")

# ---------------------------------------------------------------- ellipse --
def binom_half(n):  # C(1/2, n)
    r = Fr(1)
    for i in range(n):
        r = r * (H - i) / (i + 1)
    return r
def sqrt_series(c, N):
    """power series of sqrt(1 + sum c_i x^i) with c[0]=0, exact Fractions, to x^N."""
    # s^2 = 1+c  : s_0 = 1, s_n = (c_n - sum_{i=1}^{n-1} s_i s_{n-i}) / 2
    s = [Fr(1)] + [Fr(0)] * N
    for n in range(1, N + 1):
        s[n] = (c[n] - sum(s[i] * s[n - i] for i in range(1, n))) / 2
    return s
def r45():
    # (45) p = 2 pi a {1 - (1/2)^2 k^2/1 - (1.3/2.4)^2 k^4/3 - ...}  vs  Gauss-Kummer
    #      p = pi (a+b) sum C(1/2,n)^2 lam^(2n), lam = (a-b)/(a+b), b = a sqrt(1-k^2)  (a = 1)
    N = 14     # in powers of x = k^2
    left = [Fr(0)] * (N + 1)
    for n in range(N + 1):
        c = (poch(H, n) / factorial(n)) ** 2
        left[n] = 2 * (c if n == 0 else -c / (2 * n - 1))
    b = sqrt_series([Fr(0), Fr(-1)] + [Fr(0)] * N, N)     # sqrt(1-x)
    ab = [Fr(1) + b[0]] + b[1:]                            # a+b
    amb = [Fr(1) - b[0]] + [-c for c in b[1:]]             # a-b
    def mul(u, v): return [sum(u[i] * v[n - i] for i in range(n + 1)) for n in range(N + 1)]
    def inv(u):
        r = [Fr(0)] * (N + 1); r[0] = 1 / u[0]
        for n in range(1, N + 1):
            r[n] = -sum(u[i] * r[n - i] for i in range(1, n + 1)) / u[0]
        return r
    lam = mul(amb, inv(ab)); lam2 = mul(lam, lam)
    tot = [Fr(0)] * (N + 1); pw = [Fr(1)] + [Fr(0)] * N
    for n in range(N + 1):
        cf = binom_half(n) ** 2
        tot = [t + cf * p for t, p in zip(tot, pw)]
        pw = mul(pw, lam2)
    right = mul(ab, tot)
    return ok(left == right, "exact series in k^2 to k^%d" % (2 * N), "(45) coefficients equal pi(a+b) sum C(1/2,n)^2 lambda^(2n) coefficient by coefficient")
def lam_series_true(N):
    return [binom_half(n) ** 2 for n in range(N + 1)]       # in powers of y = lambda^2
def r49():
    # (49) p ~ pi[3(a+b) - sqrt((a+3b)(3a+b))] = pi(a+b)(3 - sqrt(4 - y)),  y = lambda^2
    N = 8
    s = sqrt_series([Fr(0), Fr(-1, 4)] + [Fr(0)] * N, N)    # sqrt(1-y/4)
    approx = [3 - 2 * s[0]] + [-2 * c for c in s[1:]]
    true = lam_series_true(N)
    diff = [t - a for t, a in zip(true, approx)]
    first = next(i for i, d in enumerate(diff) if d != 0)
    # error ~ pi(a+b) diff[first] y^first ; with lambda ~ k^2/4, a+b ~ 2a : pi a * 2 diff * k^(4 first)/4^(2 first)
    coeff_k = 2 * diff[first] / Fr(4) ** (2 * first)
    good = first == 3 and coeff_k == Fr(1, 1048576)
    return ok(good, "exact series", "first differing term y^%d coefficient %s ; leading error = pi a k^%d * %s (claim: e ~ a k^12/1048576 inside pi[...])" % (first, diff[first], 4 * first, coeff_k))
def r50():
    # (50) p ~ pi{(a+b) + 3(a-b)^2/(10(a+b)+sqrt(a^2+14ab+b^2))} = pi(a+b)(1 + 3y/(10+sqrt(4-3y)))
    N = 8
    s = sqrt_series([Fr(0), Fr(-3, 4)] + [Fr(0)] * N, N)    # sqrt(1-3y/4); sqrt(4-3y) = 2 s
    den = [10 + 2 * s[0]] + [2 * c for c in s[1:]]
    inv = [Fr(0)] * (N + 1); inv[0] = 1 / den[0]
    for n in range(1, N + 1):
        inv[n] = -sum(den[i] * inv[n - i] for i in range(1, n + 1)) / den[0]
    approx = [Fr(1)] + [3 * inv[n - 1] for n in range(1, N + 1)]
    true = lam_series_true(N)
    diff = [t - a for t, a in zip(true, approx)]
    first = next(i for i, d in enumerate(diff) if d != 0)
    coeff_k = 2 * diff[first] / Fr(4) ** (2 * first)
    good = first == 5 and coeff_k == Fr(3, 68719476736)
    return ok(good, "exact series", "first differing term y^%d coefficient %s ; leading error = pi a k^%d * %s (claim: e ~ 3a k^20/68719476736)" % (first, diff[first], 4 * first, coeff_k))

CHECKS = {
    "P06-R01": r01, "P06-R02": r02, "P06-R03": r03, "P06-R04": r03b, "P06-R05": r04, "P06-R06": r04b,
    "P06-R07": r05, "P06-R08": r06, "P06-R09": r07, "P06-R10": r08, "P06-R11": r09, "P06-R12": r10,
    "P06-R13": r11, "P06-R14": r12, "P06-R15": r13,
}
_i = 16
for j in range(len(TABLE2)):
    CHECKS["P06-R%02d" % _i] = (lambda j=j: table2_check(j)); _i += 1
for j in range(len(PIFORMS)):
    CHECKS["P06-R%02d" % _i] = (lambda j=j: piform_check(j)); _i += 1
CHECKS["P06-R%02d" % _i] = r15; _i += 1
for j in range(len(SEC11)):
    CHECKS["P06-R%02d" % _i] = (lambda j=j: sec11_check(j)); _i += 1
CHECKS["P06-R%02d" % _i] = r17b; _i += 1
CHECKS["P06-R%02d" % _i] = r17; _i += 1
for j in range(len(SERIES)):
    CHECKS["P06-R%02d" % _i] = (lambda j=j: series_check(j)); _i += 1
CHECKS["P06-R%02d" % _i] = r44_first_term; _i += 1
CHECKS["P06-R%02d" % _i] = r_fams; _i += 1
CHECKS["P06-R%02d" % _i] = r45; _i += 1
CHECKS["P06-R%02d" % _i] = r49; _i += 1
CHECKS["P06-R%02d" % _i] = r50; _i += 1
LAST_ID = _i - 1

SEQUENCES = {
    "P06-R01": (r01_seq, 60),
    "P06-R01-minus": (r01b_seq, 60),
    "P06-R09": (r07_seq, 60),
    "P06-R11": (r09_seq, 40),
    "P06-R11-G": (r09_G_seq, 40),
    "P06-series-F2": (binom3_seq, 30),
    "P06-series-F3": (fam3_seq, 30),
    "P06-series-F4": (fam4_seq, 30),
    "P06-series-F6": (fam6_seq, 30),
}

if __name__ == "__main__":
    import os, time
    t0 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    run_checks(CHECKS, os.path.join(here, "..", "outputs", "P06_checks.json"))
    sys.stderr.write("P06 done in %d s\n" % int(time.time() - t0))
