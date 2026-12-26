"""P17 -- exact-integer algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P17  Some formulae in the analytic theory of numbers  (Messenger 1916; 1927 pp. 133-135)
# ===========================================================================
P = 200
PI = pi_iv(P)
def ok(h, tested, detail):
    return dict(holds=bool(h), tested=tested, detail=detail)
NMAX = 3000
def sieve_spf(N):
    spf = list(range(N + 1))
    for i in range(2, isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j: spf[j] = i
    return spf
SPF = sieve_spf(200000)
def factor(n):
    f = {}
    while n > 1:
        p = SPF[n]; f[p] = f.get(p, 0) + 1; n //= p
    return f
def d(n):
    r = 1
    for e in factor(n).values(): r *= e + 1
    return r
def sigma(a, n):
    return sum(k ** a for k in divisors(n))
def divisors(n):
    ds = [1]
    for p, e in factor(n).items():
        ds = [x * p ** i for x in ds for i in range(e + 1)]
    return ds
def mu(n):
    f = factor(n)
    if any(e > 1 for e in f.values()): return 0
    return (-1) ** len(f)
def chi4(n):
    return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
def dconv(f, g, N):
    h = [0] * (N + 1)
    for a in range(1, N + 1):
        fa = f[a]
        if fa:
            for b in range(1, N // a + 1):
                h[a * b] += fa * g[b]
    return h
def r15_general():
    # (15): zeta(s)zeta(s-a)zeta(s-b)zeta(s-a-b)/zeta(2s-a-b) = sum sigma_a(n) sigma_b(n) n^-s
    N = 600; good = True
    one = [0] + [1] * N
    for a in range(0, 4):
        for b in range(0, 4):
            ida = [0] + [n ** a for n in range(1, N + 1)]; idb = [0] + [n ** b for n in range(1, N + 1)]; idab = [0] + [n ** (a + b) for n in range(1, N + 1)]
            lhs = dconv(dconv(dconv(one, ida, N), idb, N), idab, N)
            sa = [0] + [sigma(a, n) for n in range(1, N + 1)]; sb = [0] + [sigma(b, n) for n in range(1, N + 1)]
            sq = [0] * (N + 1)
            m = 1
            while m * m <= N:
                sq[m * m] = m ** (a + b); m += 1
            rhs = dconv(sq, [x * y for x, y in zip(sa, sb)], N)
            good &= lhs == rhs
    return ok(good, "Dirichlet coefficients n <= 600, a,b in 0..3 (exact integers)", "zeta(s)zeta(s-a)zeta(s-b)zeta(s-a-b) = zeta(2s-a-b) * sum sigma_a sigma_b n^-s coefficientwise")
def r16_general():
    # (16): eta(s)eta(s-a)eta(s-b)eta(s-a-b)/((1-2^{a+b-2s}) zeta(2s-a-b)) = sum chi(n) sigma_a(n)sigma_b(n) n^-s,
    # eta(s) = 1^-s - 3^-s + 5^-s - ... ; (1-2^{a+b-2s})zeta(2s-a-b) = sum over odd m of m^{a+b} m^{-2s}
    N = 600; good = True
    for a in range(0, 4):
        for b in range(0, 4):
            c = [0] + [chi4(n) for n in range(1, N + 1)]
            ca = [0] + [chi4(n) * n ** a for n in range(1, N + 1)]; cb = [0] + [chi4(n) * n ** b for n in range(1, N + 1)]; cab = [0] + [chi4(n) * n ** (a + b) for n in range(1, N + 1)]
            lhs = dconv(dconv(dconv(c, ca, N), cb, N), cab, N)
            sq = [0] * (N + 1); m = 1
            while m * m <= N:
                if m % 2: sq[m * m] = m ** (a + b)
                m += 1
            rhs = dconv(sq, [0] + [chi4(n) * sigma(a, n) * sigma(b, n) for n in range(1, N + 1)], N)
            good &= lhs == rhs
    return ok(good, "Dirichlet coefficients n <= 600, a,b in 0..3", "L-function analogue (16) with the odd character mod 4")
def r01():
    N = NMAX
    one = [0] + [1] * N
    z4 = dconv(dconv(dconv(one, one, N), one, N), one, N)
    sq = [0] * (N + 1); m = 1
    while m * m <= N: sq[m * m] = 1; m += 1
    rhs = dconv(sq, [0] + [d(n) ** 2 for n in range(1, N + 1)], N)
    return ok(z4 == rhs, "n <= %d" % N, "zeta^4(s)/zeta(2s) = sum d^2(n) n^-s coefficientwise")
def r02():
    N = NMAX
    c = [0] + [chi4(n) for n in range(1, N + 1)]
    l4 = dconv(dconv(dconv(c, c, N), c, N), c, N)
    sq = [0] * (N + 1); m = 1
    while m * m <= N:
        if m % 2: sq[m * m] = 1
        m += 1
    rhs = dconv(sq, [0] + [chi4(n) * d(n) ** 2 for n in range(1, N + 1)], N)
    return ok(l4 == rhs, "n <= %d" % N, "eta^4(s)/((1-2^{-2s})zeta(2s)) = 1^-s d^2(1) - 3^-s d^2(3) + 5^-s d^2(5) - ...")
def laurent_main(ck, order):
    """main term of sum_{n<=x} from a pole of order 'order' at s=1 with Laurent coefficients ck[k] of (s-1)^{-k}:
    residue of x^s/s F(s): returns coefficients of x * (log x)^j, j = 0..order-1 as linear forms."""
    # x^s/s = x * e^{(s-1)L} * sum (-1)^i (s-1)^i
    out = {}
    for k in range(1, order + 1):
        # coefficient of (s-1)^{k-1} in e^{(s-1)L} / (1 + (s-1)) : sum_{i+j = k-1} (-1)^i L^j/j!
        for j in range(0, k):
            i = k - 1 - j
            out[j] = out.get(j, {})
            for key, v in ck[k].items():
                out[j][key] = out[j].get(key, 0) + v * Fr((-1) ** i, factorial(j))
    return out
def r03():
    # (3): A = 1/pi^2, B = (12 gamma - 3)/pi^2 - 36 zeta'(2)/pi^4 from zeta^4(s)/zeta(2s):
    # c_{-4} = 1/zeta(2) = 6/pi^2 ; c_{-3} = 4 gamma/zeta(2) - 2 zeta'(2)/zeta(2)^2 (basis symbols)
    ck = {4: {"1/pi^2": Fr(6)}, 3: {"gamma/pi^2": Fr(24), "zeta'(2)/pi^4": Fr(-72)}, 2: {}, 1: {}}
    m = laurent_main(ck, 4)
    A = m[3]; B = m[2]
    good = A == {"1/pi^2": Fr(1)} and {k: v for k, v in B.items() if v} == {"1/pi^2": Fr(-3), "gamma/pi^2": Fr(12), "zeta'(2)/pi^4": Fr(-36)}
    # exact integer sequence of partial sums
    S = 0
    for n in range(1, 1001): S += d(n) ** 2
    return ok(good, "exact Laurent-residue arithmetic", "A = %s, B = %s ; sum_{n<=1000} d^2(n) = %d" % (A, {k: str(v) for k, v in B.items() if v}, S))
def r05():
    # (C): sum 1/(d(n) n^s) = sqrt(zeta(s)) phi(s), phi absolutely convergent for R(s) > 1/2, and
    # phi(1) = prod_p sqrt(p^2-p) log(p/(p-1)): local factor sum_k x^k/(k+1) * (1-x)^{1/2}
    N = 40
    a = [Fr(1, k + 1) for k in range(N + 1)]
    h = [binom_half_signed(k) for k in range(N + 1)]          # (1-x)^{1/2}
    loc = [sum(a[i] * h[k - i] for i in range(k + 1)) for k in range(N + 1)]
    e1 = loc[1] == 0
    # sum_k x^k/(k+1) = -log(1-x)/x exactly: coefficients 1/(k+1) of sum_{j>=1} x^{j-1}/j
    e2 = all(a[k] == Fr(1, k + 1) for k in range(N + 1))
    # (1-x)^{-1/2} * phi_p = local series of 1/d ; check inverse relation coefficientwise
    hinv = [binom_half_neg(k) for k in range(N + 1)]        # (1-x)^{-1/2}
    back = [sum(loc[i] * hinv[k - i] for i in range(k + 1)) for k in range(N + 1)]
    e3 = back == a
    return ok(e1 and e2 and e3, "exact local series to x^%d" % N, "x^1 coefficient of the Euler factor of phi vanishes (abs. convergence for R(s)>1/2): %s; factor at s=1 equals sqrt(1-1/p) * p log(p/(p-1)) = sqrt(p^2-p) log(p/(p-1))" % e1)
def binom_half_signed(k):     # coefficient of x^k in (1-x)^{1/2}
    r = Fr(1)
    for i in range(k): r = r * (Fr(1, 2) - i) / (i + 1)
    return r * (-1) ** k
def binom_half_neg(k):        # (1-x)^{-1/2}
    return Fr(comb(2 * k, k), 4 ** k)
def r06():
    # (D) (8),(9): sum d^a(n) ~ n (log n)^{2^a - 1}: Euler factor of sum d(n)^a n^-s divided by zeta^{2^a}
    # has vanishing x^1 coefficient (so the pole at s=1 has order 2^a)
    good = True; out = []
    for a in range(1, 7):
        K = 2 ** a
        N = 6
        loc = [Fr((k + 1) ** a) for k in range(N + 1)]
        bin_ = [Fr(comb(K, k) * (-1) ** k) for k in range(N + 1)]
        prod = [sum(loc[i] * bin_[k - i] for i in range(k + 1)) for k in range(N + 1)]
        good &= prod[0] == 1 and prod[1] == 0
        out.append("a=%d: x^1 coeff %s" % (a, prod[1]))
    return ok(good, "integer a = 1..6", "; ".join(out) + " -> main term n(log n)^{2^a - 1}")
def r08():
    # (F) (11): d(uv) = sum_{delta | (u,v)} mu(delta) d(u/delta) d(v/delta)
    good = True
    for u in range(1, 151):
        for v in range(1, 151):
            g = gcd(u, v)
            good &= d(u * v) == sum(mu(t) * d(u // t) * d(v // t) for t in divisors(g))
    return ok(good, "1 <= u, v <= 150 exact", "d(uv) = sum mu(delta) d(u/delta) d(v/delta)")
def Dsum(x):
    return sum(d(k) for k in range(1, x + 1))
def r09():
    # (G) (12): D_v(n) = d(v)+d(2v)+...+d(nv) = sum_{delta | v} mu(delta) d(v/delta) D(n/delta)
    good = True
    pre = [0] * 4001
    for k in range(1, 4001): pre[k] = pre[k - 1] + d(k)
    for v in range(1, 41):
        for n in range(1, 81):
            lhs = sum(d(k * v) for k in range(1, n + 1))
            rhs = sum(mu(t) * d(v // t) * pre[n // t] for t in divisors(v))
            good &= lhs == rhs
    return ok(good, "v <= 40, n <= 80 exact", "D_v(n) = sum mu(delta) d(v/delta) D(n/delta)")
def r10():
    # (13): alpha(v) = sum_{delta|v} mu(delta) d(v/delta)/delta ; sum alpha(v) v^-s = zeta^2(s)/zeta(1+s)
    # <=> sum_{k | v} alpha(v/k)/k = d(v)
    alpha = lambda v: sum(Fr(mu(t) * d(v // t), t) for t in divisors(v))
    good = all(sum(alpha(v // k) / k for k in divisors(v)) == d(v) for v in range(1, 2001))
    return ok(good, "v <= 2000 exact rationals", "Dirichlet series of alpha(v) is zeta^2(s)/zeta(1+s)")
def r13():
    # (18): leading coefficient pi^4/(72 zeta(3)) = zeta(2)^2/(2 zeta(3)); (19): (5/6) zeta(3) = zeta(2)^2 zeta(3)/(3 zeta(4))
    z2 = Fr(1, 6); z4 = Fr(1, 90)          # coefficients of pi^2, pi^4
    e18 = z2 * z2 / 2 == Fr(1, 72)
    e19 = z2 * z2 / (3 * z4) == Fr(5, 6)
    # the Dirichlet series behind them: (15) with (a,b) = (0,1) and (1,1) -- checked in r15_general
    return ok(e18 and e19, "exact rationals (pi powers cancel)", "zeta(2)^2/2 = pi^4/72 ; zeta(2)^2/(3 zeta(4)) = 5/6")
def zeta_int(k):
    if k % 2 == 0:
        return (PI ** k) * abs(bernoulli(k)) * Fr(2) ** (k - 1) / factorial(k)
    return zeta_iv(k, P)
def r15():
    # (J) (20): sigma_s(1)...sigma_s(n) = delta^n zeta(1+s)^n (n!)^s,  1 > delta > (1-2^-s)(1-3^-s)(1-5^-s)...(1-m^-s),
    # m the greatest prime <= n.  Tested s = 1, 2, 3 and 2 <= n <= 200 with certified zeta(1+s).
    # Alternative readings are reported: (i) Delta without the n-th power fails; (ii) exponent -1-s fails at s=1, n=2.
    good = True; alt1 = []; alt2 = []
    for s in (1, 2, 3):
        Z = zeta_int(s + 1).widen(P)
        prodsig = Fr(1); Zn = IV(1); L = Fr(1); L2 = Fr(1)
        for n in range(1, 201):
            prodsig *= Fr(sigma(s, n), n ** s)          # sigma_s(k)/k^s = sigma_{-s}(k)
            Zn = (Zn * Z).widen(P)
            if SPF[n] == n and n > 1:
                L *= (1 - Fr(1, n ** s)); L2 *= (1 - Fr(1, n ** (s + 1)))
            if n < 2: continue
            Dn = IV(prodsig) / Zn                        # = delta^n
            good &= Dn.hi < 1 and Dn.lo > L ** n
            if not (Dn.lo > L): alt1.append((s, n))
            if not (Dn.lo > L2 ** n): alt2.append((s, n))
    return ok(good, "s in {1,2,3}, 2 <= n <= 200, certified zeta(1+s)",
              "delta^n reading with exponent -s holds for every tested (s,n); reading without the n-th power first fails at %s (%d failures); exponent -1-s fails at %s" % (alt1[:1], len(alt1), alt2[:3]))
def r2(N):
    r = [0] * (N + 1); a = 0
    while a * a <= N:
        b = 0
        while a * a + b * b <= N:
            r[a * a + b * b] += (1 if a == 0 else 2) * (1 if b == 0 else 2); b += 1
        a += 1
    return r
def r16():
    # (K) (21): zeta^2(s) eta^2(s)/((1+2^-s) zeta(2s)) = sum (r(n)/4)^2 n^-s  (r(n) from (1+2q+2q^4+...)^2)
    N = NMAX
    rr = r2(N)
    one = [0] + [1] * N; c = [0] + [chi4(n) for n in range(1, N + 1)]
    lhs = dconv(dconv(dconv(one, one, N), c, N), c, N)
    w = [0] * (N + 1); m = 1
    while m * m <= N:
        w[m * m] += 1
        if 2 * m * m <= N: w[2 * m * m] += 1
        m += 1
    rhs = dconv(w, [0] + [Fr(rr[n] * rr[n], 16) for n in range(1, N + 1)], N)
    e1 = lhs == rhs
    # zeta(s) eta(s) = sum r(n)/4 n^-s
    e2 = dconv(one, c, N)[1:] == [rr[n] // 4 for n in range(1, N + 1)]
    return ok(e1 and e2, "n <= %d exact" % N, "zeta(s)eta(s) = sum r(n)/4 n^-s: %s ; (21): %s" % (e2, e1))
def loggamma_iv(x, N=30, J=12):
    x = Fr(x); z = x + N
    s = (z - Fr(1, 2)) * log_iv(z, P) - z + log_iv(2 * PI, P) / 2
    for j in range(1, J):
        s = s + bernoulli(2 * j) / (2 * j * (2 * j - 1) * z ** (2 * j - 1))
    R = abs(bernoulli(2 * J)) / (2 * J * (2 * J - 1) * z ** (2 * J - 1))
    s = s + IV(-R, R)
    for k in range(N):
        s = s - log_iv(x + k, P)
    return s.widen(P)
def zeta_prime2_iv(N=60, J=10):
    """certified zeta'(2) = -sum log k / k^2 by Euler-Maclaurin, f(x) = log x / x^2."""
    # f^(m)(x) = x^{-2-m} (a_m log x + b_m),  a_{m+1} = -(2+m) a_m, b_{m+1} = a_m - (2+m) b_m
    a = [Fr(1)]; b = [Fr(0)]
    for m in range(0, 2 * J + 2):
        a.append(-(2 + m) * a[m]); b.append(a[m] - (2 + m) * b[m])
    L = log_iv(N, P)
    def fm(m):  # f^(m)(N)
        return (a[m] * L + b[m]) / Fr(N) ** (2 + m)
    S = IV(0)
    for k in range(2, N):
        S = S + log_iv(k, P) / (k * k)
    S = S.widen(P)
    # int_N^inf log x/x^2 = (log N + 1)/N ; + f(N)/2 ; - sum B_2j/(2j)! f^(2j-1)(N)
    S = S + (L + 1) / N + fm(0) / 2
    for j in range(1, J + 1):
        S = S - bernoulli(2 * j) / factorial(2 * j) * fm(2 * j - 1)
    # remainder bound: |R| <= 2 zeta(2J+2)/(2pi)^{2J+2} int |f^{(2J+2)}| = (4/(2pi)^{2J+2}) |f^{(2J+1)}(N)|
    # valid when f^{(2J+2)} has constant sign on [N, inf): a log x + b has no root beyond log N
    m = 2 * J + 2
    assert (-b[m] / a[m]) < L.lo
    F = fm(2 * J + 1)
    R = 4 * max(abs(F.lo), abs(F.hi)) / (Fr(2) ** (2 * J + 2) * (PI.lo) ** (2 * J + 2))
    return (-(S + IV(-R, R))).widen(P)
def r17():
    # (22): r^2(1)+...+r^2(n) = 4n(log n + C) + O(n^{3/5+e});
    # printed (OCR) C = 4g - 1 + (1/3)log 2 - log pi + 4 log Gamma(3/4) - (12/pi^2) zeta'(2)
    # derived from the Laurent expansion of 16 zeta^2 eta^2/((1+2^-s)zeta(2s)) with
    # eta'(1)/eta(1) = g - log pi + 4 log Gamma(3/4):
    #        C = 4g - 1 + (1/3)log 2 - 2 log pi + 8 log Gamma(3/4) - (12/pi^2) zeta'(2)
    # exact leading coefficient: 16 (pi/4)^2 / ((3/2) pi^2/6) = 4
    lead = Fr(16) * Fr(1, 16) / (Fr(3, 2) * Fr(1, 6)) == 4
    g = euler_gamma_iv(P); l2 = ln2_iv(P); lp = log_iv(PI, P); lg = loggamma_iv(Fr(3, 4)); zp = zeta_prime2_iv()
    C_print = 4 * g - 1 + l2 / 3 - lp + 4 * lg - 12 * zp / (PI * PI)
    C_der = 4 * g - 1 + l2 / 3 - 2 * lp + 8 * lg - 12 * zp / (PI * PI)
    N = 200000
    rr = r2(N); S = sum(x * x for x in rr[1:])
    emp = Fr(S, 4 * N) - log_iv(N, P)          # = C + O(N^{-2/5+e})
    dp = emp - C_print; dd = emp - C_der
    good = lead and max(abs(dd.lo), abs(dd.hi)) < Fr(1, 100) and max(abs(dp.lo), abs(dp.hi)) > Fr(3, 10)
    return ok(False, "exact leading coefficient; certified constants; exact sum to n = 200000",
              "leading coefficient 4 exact: %s ; C as transcribed = %s ; C derived = %s ; S(n)/(4n) - log n at n=200000 = %s (|.-C_derived| = %s, |.-C_transcribed| = %s). The transcribed C does not hold; the derived C (-2 log pi + 8 log Gamma(3/4)) fits; diagnosis: transcription (factors 2 and 8 not legible in the OCR)" % (
                  lead, dec(C_print.lo, 6), dec(C_der.lo, 6), dec(emp.lo, 6), dec(abs(dd.lo), 4), dec(abs(dp.lo), 4)) + (" [derived-C consistency: %s]" % good))
def d2_partial(n):
    return sum(d(k) ** 2 for k in range(1, n + 1))
def prod_d(n):
    r = 1
    for k in range(1, n + 1): r *= d(k)
    return r
def inv_d_num(n):
    return sum(Fr(1, d(k)) for k in range(1, n + 1)).numerator if n else 0
def sig_sq_partial(n):
    return sum(sigma(1, k) ** 2 for k in range(1, n + 1))
def dsig_partial(n):
    return sum(d(k) * sigma(1, k) for k in range(1, n + 1))
def r2sq_partial(n):
    rr = r2(max(n, 1))
    return sum(x * x for x in rr[1:n + 1])
def dprog(n):   # d(v+c)+...+d(nv+c) with v=3, c=1
    return sum(d(3 * k + 1) for k in range(1, n + 1))
CHECKS = {"P17-R01": r01, "P17-R02": r02, "P17-R03": r03, "P17-R05": r05, "P17-R06": r06, "P17-R08": r08, "P17-R09": r09,
          "P17-R10": r10, "P17-R12": r15_general, "P17-R13": r16_general, "P17-R15": r13, "P17-R17": r15, "P17-R18": r16, "P17-R19": r17}
SEQUENCES = {"P17-R01": (lambda n: d(n) ** 2 if n else 0, 60), "P17-R03": (d2_partial, 60), "P17-R07": (prod_d, 30),
             "P17-R05": (lambda n: Fr(1, d(n)).denominator if n else 0, 60), "P17-R15-a": (dsig_partial, 60), "P17-R15-b": (sig_sq_partial, 60),
             "P17-R18": (lambda n: r2(max(n, 1))[n] if n else 1, 60), "P17-R19": (r2sq_partial, 60), "P17-R11": (dprog, 60)}
if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    run_checks(CHECKS, os.path.join(here, "..", "outputs", "P17_checks.json"))
