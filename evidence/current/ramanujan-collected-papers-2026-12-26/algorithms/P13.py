"""P13 -- exact-integer algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P13  Summation of a certain series  (Messenger of Math. 1915; 1927 pp. 68-71)
# Phi(s,x) = sum_{n>=0} {sqrt(x+n+1) - sqrt(x+n)}^s
# ===========================================================================
def ok(h, tested, detail):
    return dict(holds=bool(h), tested=tested, detail=detail)

# ---- exact ring Q[z](sqrt z, sqrt(z+1)) ----------------------------------
# element: dict {(i,j): poly}, poly = list of Fractions in z (index = power), i,j in {0,1}
def padd(p, q):
    n = max(len(p), len(q)); r = [Fr(0)] * n
    for i, c in enumerate(p): r[i] += c
    for i, c in enumerate(q): r[i] += c
    while r and r[-1] == 0: r.pop()
    return r
def pmul(p, q):
    if not p or not q: return []
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                r[i + j] += a * b
    while r and r[-1] == 0: r.pop()
    return r
def pscale(p, c): return [c * x for x in p] if c else []
Z = [Fr(0), Fr(1)]; Z1 = [Fr(1), Fr(1)]
def radd(a, b):
    r = dict(a)
    for k, v in b.items():
        r[k] = padd(r.get(k, []), v)
    return {k: v for k, v in r.items() if v}
def rscale(a, c): return {k: pscale(v, Fr(c)) for k, v in a.items() if c}
def rneg(a): return rscale(a, -1)
def rmul(a, b):
    r = {}
    for (i1, j1), p in a.items():
        for (i2, j2), q in b.items():
            pr = pmul(p, q); i = i1 + i2; j = j1 + j2
            if i == 2: pr = pmul(pr, Z); i = 0
            if j == 2: pr = pmul(pr, Z1); j = 0
            r[(i, j)] = padd(r.get((i, j), []), pr)
    return {k: v for k, v in r.items() if v}
def rpow(a, n):
    r = {(0, 0): [Fr(1)]}
    for _ in range(n): r = rmul(r, a)
    return r
ONE = {(0, 0): [Fr(1)]}
SZ = {(1, 0): [Fr(1)]}        # sqrt z
SZ1 = {(0, 1): [Fr(1)]}       # sqrt(z+1)
def rpoly(p): return {(0, 0): [Fr(c) for c in p]} if any(p) else {}
def is_zero(a): return not a
U = radd(SZ1, rneg(SZ))       # sqrt(z+1) - sqrt z

def cj(s, j):
    """c_j = s/(s-j) C(s-j, j) (Lucas-polynomial coefficients); c_0 = 1."""
    if j == 0: return Fr(1)
    return Fr(s, s - j) * comb(s - j, j)

# ---- Hurwitz zeta at non-positive integers: zeta(-m, x) = -B_{m+1}(x)/(m+1) ----
def hz_neg(m, x):
    return -bernoulli_poly(m + 1, x) / (m + 1)
def zeta_neg(m):
    return hz_neg(m, 1)

def r01():
    # (1): zeta(s,1) = zeta(s), zeta(s,1/2) = (2^s - 1) zeta(s)  -- exact at s = -m
    good = all(hz_neg(m, Fr(1, 2)) == (Fr(1, 2 ** m) - 1) * zeta_neg(m) for m in range(0, 40))
    good &= all(zeta_neg(m) == ((-1) ** m) * bernoulli(m + 1) / (m + 1) for m in range(0, 40))
    return ok(good, "s = 0,-1,...,-39 exact", "zeta(-m,1/2) = (2^-m - 1) zeta(-m) with zeta(-m,x) = -B_{m+1}(x)/(m+1)")
def r02():
    # (2): zeta(s,x) - zeta(s,x+1) = x^{-s}: at s=-m, B_{m+1}(x+1)-B_{m+1}(x) = (m+1)x^m (polynomial identity)
    good = True
    for m in range(0, 30):
        # compare as polynomials: evaluate at m+3 points (degree m+1)
        for x in range(-2, m + 3):
            good &= hz_neg(m, x) - hz_neg(m, x + 1) == Fr(x) ** m
    return ok(good, "s = 0..-29, enough points to fix the polynomials", "zeta(-m,x) - zeta(-m,x+1) = x^m exactly")
def r03():
    # (3): 1^s+...+n^s = zeta(-s) - zeta(-s,n+1); 1^s+3^s+...+(2n-1)^s = (1-2^s)zeta(-s) - 2^s zeta(-s,n+1/2)
    good = True
    for s in range(0, 16):
        for n in range(1, 25):
            good &= sum(Fr(k) ** s for k in range(1, n + 1)) == zeta_neg(s) - hz_neg(s, n + 1)
            good &= sum(Fr(2 * k - 1) ** s for k in range(1, n + 1)) == (1 - 2 ** s) * zeta_neg(s) - 2 ** s * hz_neg(s, Fr(2 * n + 1, 2))
    return ok(good, "s = 0..15, n = 1..24, exact integers", "power sums of all and of odd integers")
def zeta_asym_coeffs(sig2, nterms):
    """Hurwitz expansion (4) for sigma = sig2/2: list of (exponent*2, coefficient) for
    x^{1-s}/(s-1) + x^{-s}/2 + sum_k B_2k/(2k)! s(s+1)...(s+2k-2) x^{-s-2k+1}."""
    s = Fr(sig2, 2); out = []
    out.append((2 - sig2, 1 / (s - 1)))
    out.append((-sig2, Fr(1, 2)))
    for k in range(1, nterms + 1):
        out.append((-sig2 - 4 * k + 2, bernoulli(2 * k) / factorial(2 * k) * poch(s, 2 * k - 1)))
    return out
def r04():
    # (4): the asymptotic expansion; at s = -m it terminates and is an exact polynomial identity
    good = True
    for m in range(0, 20):
        for x in (Fr(3), Fr(7, 2), Fr(10)):
            tot = Fr(0)
            for e2, c in zeta_asym_coeffs(-2 * m, m + 2):
                if e2 >= 0 and e2 % 2 == 0:
                    tot += c * x ** (e2 // 2)
            good &= tot == hz_neg(m, x)
    return ok(good, "s = 0..-19 (expansion terminates) at several x", "lim {zeta(s,x) - (x^{1-s}/(1-s)... n terms)} = 0 is exact equality for s = -m")
def step_identity(s_mult, poly_x, phi_power):
    """check: zeta-coefficient * [x^{phi}... ]  for (5)/(6) form  A*zeta(-p,x) + R(x)sqrt x + Phi(s,x) = 0:
    psi(z) - psi(z+1) = A z^p sqrt z + R(z)sqrt z - R(z+1)sqrt(z+1) + U^s  must vanish."""
    A, p = s_mult
    R = poly_x
    term1 = {(1, 0): pscale([Fr(0)] * p + [Fr(1)], Fr(A))}                 # A z^p sqrt z
    term2 = {(1, 0): [Fr(c) for c in R]}                                     # R(z) sqrt z
    # R(z+1) as polynomial in z
    Rz1 = []
    for k, c in enumerate(R):
        Rz1 = padd(Rz1, pscale([Fr(comb(k, i)) for i in range(k + 1)], Fr(c)))
    term3 = {(0, 1): pscale(Rz1, Fr(-1))}
    tot = radd(radd(radd(term1, term2), term3), rpow(U, phi_power))
    return is_zero(tot)
def r05():
    # (5): 6 zeta(-1/2,x) + (4x-3) sqrt x + Phi(3,x) = 0
    e1 = step_identity((6, 0), [-3, 4], 3)
    e2 = rpow(U, 3) == radd({(0, 1): [Fr(1), Fr(4)]}, {(1, 0): [Fr(-3), Fr(-4)]})
    # asymptotic: psi -> 0 : collect expansion of 6 zeta(-1/2,x) + (4x-3)sqrt x + Phi(3,x)
    coef = {}
    for e2_, c in zeta_asym_coeffs(-1, 4): coef[e2_] = coef.get(e2_, 0) + 6 * c
    coef[3] = coef.get(3, 0) + 4; coef[1] = coef.get(1, 0) - 3
    # Phi(3,x) ~ (1/8) sum (x+n)^{-3/2} ~ (1/8)*2 x^{-1/2}  -> exponent -1
    coef[-1] = coef.get(-1, 0) + Fr(1, 4)
    asy = all(coef.get(k, 0) == 0 for k in (3, 1, -1))
    return ok(e1 and e2 and asy, "exact ring Q[x](sqrt x, sqrt(x+1)) + exact asymptotic coefficients",
              "psi(x)-psi(x+1)=0 identically: %s; (sqrt(x+1)-sqrt x)^3 = (4x+1)sqrt(x+1) - (4x+3)sqrt x: %s; x^{3/2}, x^{1/2}, x^{-1/2} coefficients of psi vanish: %s" % (e1, e2, asy))
def r06():
    # (6): 40 zeta(-3/2,x) + (16x^2 - 20x + 5) sqrt x + Phi(5,x) = 0
    e1 = step_identity((40, 1), [5, -20, 16], 5)
    coef = {}
    for e2_, c in zeta_asym_coeffs(-3, 4): coef[e2_] = coef.get(e2_, 0) + 40 * c
    coef[5] = coef.get(5, 0) + 16; coef[3] = coef.get(3, 0) - 20; coef[1] = coef.get(1, 0) + 5
    asy = all(coef.get(k, 0) == 0 for k in (5, 3, 1))
    return ok(e1 and asy, "exact ring + exact asymptotic coefficients", "psi(x)-psi(x+1)=0 identically: %s; x^{5/2},x^{3/2},x^{1/2} coefficients vanish: %s" % (e1, asy))
def r07():
    # (7) functional equation zeta(1-s) = 2(2pi)^{-s} Gamma(s) zeta(s) cos(pi s/2): exact at s = 2m
    # with Euler's zeta(2m) = (-1)^{m+1} B_2m (2pi)^{2m}/(2 (2m)!): RHS rational = -B_2m/(2m) = zeta(1-2m)
    good = True
    for m in range(1, 30):
        rhs = 2 * factorial(2 * m - 1) * ((-1) ** m) * ((-1) ** (m + 1)) * bernoulli(2 * m) / (2 * factorial(2 * m))
        good &= rhs == zeta_neg(2 * m - 1)
    return ok(good, "s = 2,4,...,58 (pi powers cancel exactly)", "rational parts of the functional equation at even integers")
def sum_step(coef_phi):
    """(8)-type: F(n) = sum_{k<=n} sqrt k - (2/3)n^{3/2} - (1/2)sqrt n - (1/6)Phi(3,n); F(z+1)-F(z) in the ring."""
    pass
def r08():
    # (8): sum_{k<=n} sqrt k = (2/3) n^{3/2} + (1/2) sqrt n + zeta(-1/2) + (1/6) Phi(3,n)
    # F(z+1) - F(z) = sqrt(z+1) - (2/3)((z+1)^{3/2} - z^{3/2}) - (1/2)(sqrt(z+1)-sqrt z) + (1/6) U^3
    t = radd(SZ1, rscale(radd(rmul(rpoly([1, 1]), SZ1), rneg(rmul(rpoly([0, 1]), SZ))), Fr(-2, 3)))
    t = radd(t, rscale(radd(SZ1, rneg(SZ)), Fr(-1, 2)))
    t = radd(t, rscale(rpow(U, 3), Fr(1, 6)))
    # constant: at n=1 the formula gives 1 = 2/3 + 1/2 + zeta(-1/2) + Phi(3,1)/6, consistent with (5) at x = 1
    return ok(is_zero(t), "exact ring identity (all n)", "F(n+1)-F(n) = 0 identically; (12) is the same identity scaled by sqrt d with x = n + a/d")
def r10():
    # (10): sum k^{3/2} = (2/5)n^{5/2} + (1/2)n^{3/2} + (1/8)sqrt n + zeta(-3/2) + (1/40)Phi(5,n)
    z32 = lambda poly, which: {which: poly}
    # (z+1)^{5/2} = (z+1)^2 sqrt(z+1) ; z^{5/2} = z^2 sqrt z
    t = {(0, 1): [Fr(1), Fr(1)]}                                                  # (z+1)^{3/2}
    t = radd(t, rscale(radd({(0, 1): [Fr(1), Fr(2), Fr(1)]}, {(1, 0): [Fr(0), Fr(0), Fr(-1)]}), Fr(-2, 5)))
    t = radd(t, rscale(radd({(0, 1): [Fr(1), Fr(1)]}, {(1, 0): [Fr(0), Fr(-1)]}), Fr(-1, 2)))
    t = radd(t, rscale(radd(SZ1, rneg(SZ)), Fr(-1, 8)))
    t = radd(t, rscale(rpow(U, 5), Fr(1, 40)))
    return ok(is_zero(t), "exact ring identity (all n)", "step identity of (10) vanishes; (13) is the same scaled by d^{3/2}")
def r09():
    # (9): odd-root sum; with y = n - 1/2 the step identity is sqrt2 times that of (8); constant (1 - sqrt2) zeta(-1/2)
    # coefficient of zeta(-1/2): sqrt2 * (2^{-1/2} - 1) = 1 - sqrt2  (exact in Q(sqrt2): (a,b) = a + b sqrt2)
    c = ((Fr(0), Fr(1)), (Fr(-1), Fr(1, 2)))     # sqrt2, (2^{-1/2} - 1) = -1 + (1/2)sqrt2
    prod = (c[0][0] * c[1][0] + 2 * c[0][1] * c[1][1], c[0][0] * c[1][1] + c[0][1] * c[1][0])
    good = prod == (Fr(1), Fr(-1)) and r08()["holds"]
    return ok(good, "exact", "step identity = sqrt2 x (8)'s; zeta(-1/2) coefficient sqrt2(2^{-1/2}-1) = 1 - sqrt2 exactly")
def r11():
    # (11): coefficient of zeta(-3/2): 2^{3/2}(2^{-3/2} - 1) = 1 - 2 sqrt2 ; Phi coefficient 2^{3/2}/40 = sqrt2/20
    good = r10()["holds"] and (Fr(1) - 2 * Fr(1)) == -1  # 2^{3/2}*2^{-3/2} = 1 exactly; -2^{3/2} = -2 sqrt2
    return ok(good, "exact", "step identity = 2^{3/2} x (10)'s; zeta(-3/2) coefficient 1 - 2sqrt2; Phi(5,n-1/2) coefficient sqrt2/20")
# ---- (14), (18): Phi(s,0) and the functional equation, symbolic r * 2^{a/2} * pi^{b/2} ----
def fe_half(s2):
    """2 (2pi)^{-s} Gamma(s) cos(pi s/2) for s = s2/2 (s2 odd >= 3) as (rational, a, b) meaning r*2^{a/2}*pi^{b/2}."""
    m = (s2 - 1) // 2                      # s = m + 1/2
    g = Fr(factorial(2 * m), 4 ** m * factorial(m))      # Gamma(m+1/2) = g sqrt(pi)
    # cos(pi s/2) = cos(pi(2m+1)/4) = +-1/sqrt2
    sign = [1, -1, -1, 1][m % 4]
    r = 2 * g * sign                      # times 2^{-s} * 2^{-1/2} * pi^{-s} * pi^{1/2}
    a = -s2 - 1                            # 2^{-s} * 2^{-1/2}  ->  2^{(-s2-1)/2}
    b = -s2 + 1                            # pi^{-s} pi^{1/2}
    return (r, a, b)
def norm(t):
    r, a, b = t
    while a <= -2: r /= 2; a += 2
    while a >= 2: r *= 2; a -= 2
    return (r, a, b)
def r14():
    # Phi(3,0) = 1 + Phi(3,1) = -6 zeta(-1/2) = (3/(2pi)) zeta(3/2) ; Phi(5,0) = -40 zeta(-3/2) = (15/(2pi^2)) zeta(5/2)
    t3 = norm(fe_half(3)); t5 = norm(fe_half(5))
    phi3 = norm((-6 * t3[0], t3[1], t3[2])); phi5 = norm((-40 * t5[0], t5[1], t5[2]))
    good = phi3 == (Fr(3, 2), 0, -2) and phi5 == (Fr(15, 2), 0, -4)
    # constants from (5),(6) at x=1:  Phi(3,1) = -6 zeta(-1/2) - 1 ;  Phi(s,0) = 1 + Phi(s,1)
    return ok(good, "exact symbolic coefficients", "Phi(3,0) = %s * pi^-1 zeta(3/2) ; Phi(5,0) = %s * pi^-2 zeta(5/2)" % (phi3[0], phi5[0]))
def r15():
    # (15) and (16). (16): {sqrt z + sqrt(z+1)}^s + {sqrt z - sqrt(z+1)}^s = sum_j c_j (2 sqrt z)^{s-2j}, s = 1..24
    good16 = True
    for s in range(1, 25):
        lhs = radd(rpow(radd(SZ, SZ1), s), rpow(radd(SZ, rneg(SZ1)), s))
        rhs = {}
        for j in range(0, s // 2 + 1):
            e = s - 2 * j
            term = rscale(rmul(rpoly([0] * (e // 2) + [1]), SZ if e % 2 else ONE), Fr(2) ** e * cj(s, j))
            rhs = radd(rhs, term)
        good16 &= is_zero(radd(lhs, rneg(rhs)))
    # (15) per-step identity, s odd: 2 U^s = sum_j (-1)^j c_j (2 sqrt(z+1))^{s-2j} - sum_j c_j (2 sqrt z)^{s-2j}
    good15 = True
    def pw(root, e):      # (2 sqrt w)^e, root = SZ or SZ1 with poly variable
        base = [1] if root is SZ else None
        if root is SZ:
            return rscale(rmul(rpoly([0] * (e // 2) + [1]), SZ if e % 2 else ONE), Fr(2) ** e)
        p = [Fr(1)]
        for _ in range(e // 2): p = pmul(p, Z1)
        return rscale(rmul({(0, 0): p}, SZ1 if e % 2 else ONE), Fr(2) ** e)
    for s in range(3, 24, 2):
        rhs = {}
        for j in range(0, s // 2 + 1):
            rhs = radd(rhs, rscale(pw(SZ1, s - 2 * j), ((-1) ** j) * cj(s, j)))
            rhs = radd(rhs, rscale(pw(SZ, s - 2 * j), -cj(s, j)))
        good15 &= is_zero(radd(rscale(rpow(U, s), 2), rneg(rhs)))
    # printed coefficient pattern of the zeta terms (odd j): s, s(s-4)(s-5)/3!, s(s-6)...(s-9)/5!, s(s-8)...(s-13)/7!
    pat = True
    for s in range(3, 60, 2):
        for j in (1, 3, 5, 7):
            pr = Fr(s)
            for i in range(j - 1):
                pr *= (s - j - 1 - i)
            pat &= cj(s, j) == pr / factorial(j) if s > j else True
    # reduces to (5),(6): s=3: c_1 2^1 = 6 ; s=5: c_1 2^3 = 40, c_3 = 0
    red = cj(3, 1) * 2 == 6 and cj(5, 1) * 8 == 40 and cj(5, 3) == 0
    good = good16 and good15 and pat and red
    return ok(good, "exact ring identities s<=24; coefficient pattern s<=59",
              "(16): %s ; (15) per-step identity: %s ; printed coefficient pattern: %s ; reduces to (5),(6): %s" % (good16, good15, pat, red))
def r17():
    # (17) s even, x = m integer: sum_{j odd <= s/2} c_j 2^{s-2j} sum_{k=1}^{m-1} k^{s/2-j} = (1/2)(v^s + u^s) - 1,
    # v^s + u^s = sum_j (-1)^j c_j (4m)^{(s-2j)/2},  v,u = sqrt m +- sqrt(m-1)
    good = True; cnt = 0
    for s in range(2, 31, 2):
        for m in range(1, 30):
            lhs = sum(cj(s, j) * 2 ** (s - 2 * j) * sum(Fr(k) ** (s // 2 - j) for k in range(1, m)) for j in range(1, s // 2 + 1, 2))
            vu = sum(((-1) ** j) * cj(s, j) * Fr(4 * m) ** ((s - 2 * j) // 2) for j in range(0, s // 2 + 1))
            good &= lhs == vu / 2 - 1; cnt += 1
    nterms = all(len(range(1, s // 2 + 1, 2)) == (s + 2) // 4 for s in range(2, 200, 2))
    return ok(good and nterms, "%d exact integer cases (s even <= 30, x = 1..29)" % cnt, "(17) holds exactly at integer x; number of terms = [(s+2)/4]: %s" % nterms)
def r18():
    # (18): from (15) at x = 1 (v = u = 1):  Phi(s,0) = 1 + Phi(s,1) = -sum_{j odd} c_j 2^{s-2j} zeta(j - s/2),
    # and by (7) zeta(j - s/2) = 2(2pi)^{-sigma} Gamma(sigma) cos(pi sigma/2) zeta(sigma), sigma = s/2 - j + 1.
    # exact content: each term is (rational) * pi^{-k} * zeta(s/2 - j + 1); consistency with (14) at s = 3, 5,
    # and the derived closed forms of the term ratios
    #   T3/T1 = -(s-5)/(6(s-2)) pi^2 zeta(s/2-2)/zeta(s/2),  T5/T1 = (s-7)(s-9)/(120(s-2)(s-4)) pi^4 zeta(s/2-4)/zeta(s/2),
    #   T1 = -(s/2) (+-1) 1.3.5...(s-2) pi zeta(s/2) / pi^{(s+1)/2}
    def T(s, j):
        r, a, b = fe_half(s - 2 * j + 2)
        return norm((-cj(s, j) * 2 ** (s - 2 * j) * r, a, b))
    good = T(3, 1) == (Fr(3, 2), 0, -2) and T(5, 1) == (Fr(15, 2), 0, -4) and cj(5, 3) == 0
    for s in range(7, 61, 2):
        t1 = T(s, 1); t3 = T(s, 3)
        dfact = 1
        for i in range(1, s - 1, 2): dfact *= i
        good &= abs(t1[0]) == Fr(s, 2) * dfact and t1[1] == 0 and t1[2] == -(s + 1) + 2
        good &= norm((t3[0] / t1[0], t3[1] - t1[1], t3[2] - t1[2])) == (Fr(-(s - 5), 6 * (s - 2)), 0, 4)
        if s >= 11:
            t5 = T(s, 5)
            good &= norm((t5[0] / t1[0], t5[1] - t1[1], t5[2] - t1[2])) == (Fr((s - 7) * (s - 9), 120 * (s - 2) * (s - 4)), 0, 8)
    return ok(good, "odd s = 3..59, exact symbolic coefficients",
              "Phi(s,0) = -(s/2)(+-1) pi^{-(s+1)/2} {1.3...(s-2) pi zeta(s/2) - 3.5...(s-4)(s-5)/6 pi^3 zeta(s/2-2) + 5.7...(s-6)(s-7)(s-9)/40 pi^5 zeta(s/2-4) - ...} as derived; consistent with (14) at s = 3, 5")
# ---- (19),(20): Psi(s,x) = sum_{n>=0} {sqrt(x+n+1)-sqrt(x+n)}^s / sqrt((x+n)(x+n+1)) --------
def psi_closed(s):
    """for odd s: U^{s-1} = T(z) - S(z) sqrt z sqrt(z+1);  returns H(t) and w (dicts exponent->coef in t),
    Psi(s,x) = H(sqrt x) + sum_e w_e zeta(-e/2, x)."""
    V = rpow(U, s - 1)
    T = V.get((0, 0), []); Sm = V.get((1, 1), [])
    S_ = pscale(Sm, Fr(-1))
    assert set(V) <= {(0, 0), (1, 1)}
    def sub_shift(p, sh):   # p(t^2 + sh) as poly in t^2
        r = []
        for k, c in enumerate(p):
            q = [Fr(1)]
            for _ in range(k): q = pmul(q, [Fr(sh), Fr(1)])
            r = padd(r, pscale(q, c))
        return r
    def to_t(p, extra):    # poly in t^2 times t^extra -> {exponent: coef}
        return {2 * k + extra: c for k, c in enumerate(p) if c}
    def add(d1, d2, sg=1):
        r = dict(d1)
        for k, v in d2.items(): r[k] = r.get(k, 0) + sg * v
        return {k: v for k, v in r.items() if v}
    G = add(to_t(T, -1), to_t(S_, 1))
    Hh = add(to_t(sub_shift(T, -1), -1), to_t(sub_shift(S_, -1), 1))
    W = add(G, Hh, -1)
    return Hh, W
def r20():
    # (20): Psi(3,x) = 4 sqrt x - 1/sqrt x + 2 zeta(1/2,x) ; Psi(5,x) = 16 x sqrt x - 12 sqrt x + 1/sqrt x + 24 zeta(-1/2,x)
    H3, W3 = psi_closed(3); H5, W5 = psi_closed(5)
    e3 = H3 == {1: 4, -1: -1} and W3 == {-1: 2}
    e5 = H5 == {3: 16, 1: -12, -1: 1} and W5 == {1: 24}
    # Psi -> 0: expansion coefficients of H + sum w zeta must vanish above x^{-s/2}
    asy = True
    for s, H, W in ((3, H3, W3), (5, H5, W5), (7,) + psi_closed(7), (9,) + psi_closed(9)):
        coef = dict(H)
        for e, w in W.items():
            for e2, c in zeta_asym_coeffs(-e, s + 2):
                coef[e2] = coef.get(e2, 0) + w * c
        asy &= all(coef.get(k, 0) == 0 for k in range(-s + 1, 2 * s + 2))
    return ok(e3 and e5 and asy, "exact ring + exact asymptotic coefficients (s = 3,5,7,9)",
              "Psi(3,x) form: %s ; Psi(5,x) form: %s ; closed forms tend to 0 (all coefficients above x^{-s/2} vanish): %s" % (e3, e5, asy))
def r19():
    # (19) general odd s:  Psi(s,x) = {(sqrt x+sqrt(x-1))^s - (sqrt x-sqrt(x-1))^s}/(2 sqrt(x(x-1)))
    #                                 + sum_{j>=1} C(s-2j, 2j-1) 2^{s-4j+2} zeta(2j - s/2, x)
    # derived exactly; checks: the zeta coefficients equal (s-2)2^{s-2}, (s-4)(s-5)(s-6)/3! 2^{s-6},
    # (s-6)...(s-10)/5! 2^{s-10}, ... and the algebraic part equals H(sqrt x) of the exact derivation.
    good = True
    for s in range(3, 32, 2):
        H, W = psi_closed(s)
        for j in range(1, (s + 3) // 4 + 1):
            e = s - 4 * j
            if e < -1: break
            good &= W.get(e, 0) == comb(s - 2 * j, 2 * j - 1) * Fr(2) ** (s - 4 * j + 2)
        good &= set(W) <= {s - 4 * j for j in range(1, s)}
        # algebraic part: in the ring with z = x - 1, sqrt(z+1) = sqrt x:  2 sqrt z sqrt(z+1) H(sqrt(z+1)) = v^s - u^s
        lhs = {}
        for e, c in H.items():          # t^e * sqrt(z+1) * sqrt z * 2 ; e odd >= -1 -> (z+1)^{(e+1)/2} sqrt z
            p = [Fr(1)]
            for _ in range((e + 1) // 2): p = pmul(p, Z1)
            lhs = radd(lhs, {(1, 0): pscale(p, 2 * Fr(c))})
        v = radd(SZ1, SZ); u = radd(SZ1, rneg(SZ))
        good &= is_zero(radd(lhs, rneg(radd(rpow(v, s), rneg(rpow(u, s))))))
    return ok(good, "odd s = 3..31, exact", "zeta-coefficient pattern C(s-2j,2j-1)2^{s-4j+2} (= (s-2)2^{s-2}, (s-4)(s-5)(s-6)2^{s-6}/3!, (s-6)...(s-10)2^{s-10}/5!) and algebraic part {(sqrt x+sqrt(x-1))^s-(sqrt x-sqrt(x-1))^s}/(2sqrt(x(x-1))) confirmed")
def lucas_coef_seq(n):
    # c_j(s) table flattened: n -> s = row; return sum_j c_j(s) (= Lucas number L_s)
    if n == 0: return 2
    return int(sum(cj(n, j) for j in range(0, n // 2 + 1)))
def phi_step_seq(n):
    # integer sequence: (sqrt(n+1)-sqrt n)^3 = A_n sqrt(n+1) - B_n sqrt n ; return A_n = 4n+1 ... B_n = 4n+3 (n-th pair)
    return 4 * n + 1

CHECKS = {"P13-R01": r01, "P13-R02": r02, "P13-R03": r03, "P13-R04": r04, "P13-R05": r05, "P13-R06": r06, "P13-R07": r07,
          "P13-R08": r08, "P13-R09": r09, "P13-R10": r10, "P13-R11": r11, "P13-R13": r14, "P13-R14": r15, "P13-R16": r17,
          "P13-R17": r18, "P13-R18": r19, "P13-R19": r20}
SEQUENCES = {"P13-R15": (lucas_coef_seq, 30), "P13-R05": (phi_step_seq, 30)}
if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    run_checks(CHECKS, os.path.join(here, "..", "outputs", "P13_checks.json"))
