"""P19 -- exact-integer algorithms for Ramanujan's own results (1927 Collected Papers).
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
# P19  A series for Euler's constant gamma  (Messenger of Math. 1917; 1927 pp. 163-168)
# S_n = 1^-n + 2^-n + 3^-n + ... (= zeta(n))
# ===========================================================================
P = 160
PI = pi_iv(P)
GAMMA = euler_gamma_iv(P)
def ok(h, tested, detail):
    return dict(holds=bool(h), tested=tested, detail=detail)
_ZK = {}
def S(k):
    """certified zeta(k), k >= 2."""
    if k not in _ZK:
        if k < 40:
            _ZK[k] = zeta_iv(k, P)
        else:
            base = Fr(1) + Fr(1, 2 ** k) + Fr(1, 3 ** k)
            _ZK[k] = IV(base, base + Fr(1, (k - 1) * 3 ** (k - 1)))
    return _ZK[k]
def H(n, p=1):
    return sum(Fr(1, j ** p) for j in range(1, n + 1))
def csum(term, K, tail):
    """certified sum_{k in index list} term(k) + [-tail, tail]."""
    tot = IV(0)
    for k in K:
        tot = (tot + term(k)).widen(P)
    return tot + IV(-tail, tail)
def overlap_digits(I, J):
    return (I.overlaps(J), digits_agree(I, J))
def r01():
    # (7) with r integer = Glaisher's formula: gamma = X_r - sum_{k odd>=3} (r+1)...(r+k-1)/(k(2r+1)...(2r+k-1)) S_k,
    # X_r = 1/r + 1/(r+1) + ... + 1/(2r-1); Glaisher's form (r+1)...(2r) S_k/(k (r+k)...(2r+k-1)) has the same coefficients
    same = True
    for r in range(1, 21):
        for k in range(3, 41, 2):
            a = poch(r + 1, k - 1) / (k * poch(2 * r + 1, k - 1))
            b = poch(r + 1, r) / (k * poch(r + k, r))
            same &= a == b
    out = []; good = same
    K = 3001
    for r in range(3, 7):
        # coefficient a_k = (r+1)_{k-1}/(2r+1)_{k-1} = 2(r)_k/(2r)_k <= 2(r)_r/k^r ; tail <= 2 * sum_{k>K} 2(r)_r/k^{r+1} <= 4(r)_r/(r K^r)
        ak = poch(r + 1, 2) / poch(2 * r + 1, 2); tot = IV(0); k = 3
        while k <= K:
            tot = (tot + (ak / k) * S(k)).widen(P)
            ak = ak * (r + k) * (r + k + 1) / ((2 * r + k) * (2 * r + k + 1)); k += 2
        tail = 4 * poch(r, r) / (r * Fr(K) ** r)
        lhs = GAMMA + tot + IV(0, tail)
        rhs = IV(H(2 * r - 1) - H(r - 1))
        ov, dg = overlap_digits(lhs, rhs); out.append("r=%d: consistent %s, %d digits" % (r, ov, dg)); good &= ov and dg >= 8
    return ok(good, "coefficient identity exact (r<=20, k<=39); certified sums r = 3..6 (r = 1, 2 converge too slowly for a certified tail at this size)",
              "Glaisher form = (7): %s; gamma + sum = X_r: %s" % (same, "; ".join(out)))
def gen_rt(r, t, ks, f, K):
    """certified sum over k in ks (<= K) of S_k/k * f(A_k, B_k), A_k = (t)_k/(r+t)_k, B_k = (r)_k/(r+t)_k, with tail bound."""
    A = Fr(1); B = Fr(1); tot = IV(0); want = set(ks)
    for k in range(1, K + 1):
        A = A * (t + k - 1) / (r + t + k - 1); B = B * (r + k - 1) / (r + t + k - 1)
        if k in want:
            tot = (tot + S(k) * f(k, A, B) / k).widen(P)
    # |f| <= A + B ; A <= (t)_r/k^r, B <= (r)_t/k^t ; S_k <= 2 ; tail <= 2 [ (t)_r/(r K^r) + (r)_t/(t K^t) ]
    tail = 2 * (poch(t, r) / (r * Fr(K) ** r) + poch(r, t) / (t * Fr(K) ** t))
    return tot + IV(-tail, tail)
def r02():
    # (4): gamma + sum_{k>=2} (S_k/k)[(t)_k - (-1)^k (r)_k]/(r+t)_k = psi(r+t) - psi(r) + ... ; integers: = H_{r+t-1} - H_{r-1}
    out = []; good = True
    for r, t in ((4, 5), (5, 4), (6, 6)):
        val = gen_rt(r, t, range(2, 1501), lambda k, A, B: A - (-1) ** k * B, 1500)
        ov, dg = overlap_digits(GAMMA + val, IV(H(r + t - 1) - H(r - 1))); out.append("(r,t)=(%d,%d): consistent %s, %d digits" % (r, t, ov, dg)); good &= ov and dg >= 8
    return ok(good, "certified sums (1500 terms + polynomial tail bound)", "; ".join(out))
def r03():
    # (5): gamma + sum_{k odd>=3} (S_k/k)[(r)_k + (t)_k]/(r+t)_k = H_{r+t-1} - (H_{r-1}+H_{t-1})/2 for integers
    out = []; good = True
    for r, t in ((4, 5), (6, 4)):
        val = gen_rt(r, t, range(3, 1501, 2), lambda k, A, B: A + B, 1500)
        ov, dg = overlap_digits(GAMMA + val, IV(H(r + t - 1) - (H(r - 1) + H(t - 1)) / 2)); out.append("(r,t)=(%d,%d): consistent %s, %d digits" % (r, t, ov, dg)); good &= ov and dg >= 8
    return ok(good, "certified sums", "; ".join(out))
def r04():
    # (6): sum_{k even} (S_k/k)[(r)_k - (t)_k]/(r+t)_k = (H_{r-1} - H_{t-1})/2 for integers
    out = []; good = True
    for r, t in ((4, 6), (5, 7)):
        val = gen_rt(r, t, range(2, 1501, 2), lambda k, A, B: B - A, 1500)
        ov, dg = overlap_digits(val, IV((H(r - 1) - H(t - 1)) / 2)); out.append("(r,t)=(%d,%d): consistent %s, %d digits" % (r, t, ov, dg)); good &= ov and dg >= 8
    return ok(good, "certified sums", "; ".join(out))
def r05():
    # (8): sum_{k even} (r+1)...(r+k-1)/(k (2r+1)...(2r+k-1)) (1/r + ... + 1/(r+k-1)) S_k = 1/r^2 + 1/(r+1)^2 + ...
    # example r = 1: pi^2/6 = (1+1/2) S_2/3 + (1+...+1/4) S_4/10 + (1+...+1/6) S_6/21 + ...
    ex = all(poch(2, k - 1) / (k * poch(3, k - 1)) == Fr(2, k * (k + 1)) for k in range(2, 40, 2))
    ex &= [Fr(2, k * (k + 1)) for k in (2, 4, 6)] == [Fr(1, 3), Fr(1, 10), Fr(1, 21)]
    out = []; good = ex
    K = 3000
    for r in range(4, 7):
        ak = Fr(r + 1, 2 * r + 1); h = Fr(1, r) + Fr(1, r + 1); tot = IV(0); k = 2
        while k <= K:
            tot = (tot + ak / k * h * S(k)).widen(P)
            ak = ak * (r + k) * (r + k + 1) / ((2 * r + k) * (2 * r + k + 1)); h += Fr(1, r + k) + Fr(1, r + k + 1); k += 2
        # term <= (2(r)_r/k^{r+1}) * k * 2 ; tail <= 4(r)_r/((r-1) K^{r-1})
        tail = 4 * poch(r, r) / ((r - 1) * Fr(K) ** (r - 1))
        ov, dg = overlap_digits(tot + IV(0, tail), S(2) - H(r - 1, 2)); out.append("r=%d: consistent %s, %d digits" % (r, ov, dg)); good &= ov and dg >= 6
    return ok(good, "certified sums r = 4..6; example coefficients exact", "example coefficients 1/3, 1/10, 1/21 (= 2/(k(k+1))): %s; %s" % (ex, "; ".join(out)))
def r06():
    # example in section 4: gamma = log 2 - 2 (S_3/(2^3 3) + S_5/(2^5 5) + S_7/(2^7 7) + ...)
    K = list(range(3, 400, 2))
    val = csum(lambda k: S(k) / (k * Fr(2) ** k), K, Fr(4, 2 ** 398))
    rhs = ln2_iv(P) - 2 * val
    ov, dg = overlap_digits(GAMMA, rhs)
    return ok(ov and dg >= 30, "certified sum", "gamma and log 2 - 2 sum S_k/(k 2^k): consistent %s, agree to %d digits" % (ov, dg))
def r07():
    # section 2, (1)-(3) exact cores for integer r, t: int_0^1 x^{t-1}(1-x)^{r-1} x^k dx = B(r,t) (t)_k/(r+t)_k,
    # and int_0^1 x^{r-1}(1-x)^{t-1} log x dx = B(r,t)(psi(r) - psi(r+t))  (integers: = -B(r,t)(H_{r+t-1}-H_{r-1}))
    def beta_int(a, b):     # int x^{a-1}(1-x)^{b-1} dx, integers a,b >= 1, by expanding (1-x)^{b-1}
        return sum(Fr(comb(b - 1, j) * (-1) ** j, a + j) for j in range(b))
    def logint(a, b):       # int x^{a-1}(1-x)^{b-1} log x dx = -sum C(b-1,j)(-1)^j/(a+j)^2
        return -sum(Fr(comb(b - 1, j) * (-1) ** j, (a + j) ** 2) for j in range(b))
    good = True
    for r in range(1, 9):
        for t in range(1, 9):
            B = beta_int(r, t)
            for k in range(0, 8):
                good &= beta_int(t + k, r) == B * poch(t, k) / poch(r + t, k)
            good &= logint(r, t) == -B * (H(r + t - 1) - H(r - 1))
    return ok(good, "integer r,t <= 8, k <= 7, exact rationals", "Beta-integral steps of (1)-(3) exact")
# ---- sections 5, 6: Hurwitz zeta / alternating zeta at s = -m (exact rational identities) ----
def zneg(n):          # zeta(-n), n >= 0 (B_1 = -1/2 convention gives zeta(0) = -1/2)
    return ((-1) ** n) * bernoulli(n + 1) / (n + 1)
def eta_neg(n):       # zeta_1(-n) = (1 - 2^{n+1}) zeta(-n)
    return (1 - 2 ** (n + 1)) * zneg(n)
def zeta_shift_term(m, k):
    """(s)_k/k! zeta(s+k) at s = -m (with the pole limit at k = m+1)."""
    if k <= m:
        return poch(-m, k) / factorial(k) * zneg(m - k)
    if k == m + 1:
        return Fr((-1) ** m, m + 1)
    return Fr(0)
def r08():
    # (17): {zeta(s) + s r/(r+t) zeta(s+1)/1! + s(s+1) r(r+1)/((r+t)(r+t+1)) zeta(s+2)/2! + ...}
    #      - {zeta(s) - s t/(r+t) zeta(s+1)/1! + s(s+1) t(t+1)/(...) zeta(s+2)/2! - ...} = G(r+t)G(t-s)/(G(t)G(r+t-s))
    # at s = -m the series terminate (pole term at k = m+1 is a limit) and the identity is exact rational
    good = True; cnt = 0
    for m in range(0, 12):
        for r in (Fr(1), Fr(1, 2), Fr(7, 3), Fr(5)):
            for t in (Fr(1), Fr(3, 4), Fr(2), Fr(9, 2)):
                lhs = sum(zeta_shift_term(m, k) * (poch(r, k) - (-1) ** k * poch(t, k)) / poch(r + t, k) for k in range(0, m + 2))
                rhs = poch(t, m) / poch(r + t, m)
                good &= lhs == rhs; cnt += 1
    # (15) Taylor expansion zeta(s,1-x) = sum (s)_k zeta(s+k) x^k/k! at s = -m: polynomial identity
    for m in range(0, 10):
        for x in (Fr(1, 3), Fr(-2, 5), Fr(1, 7)):
            good &= sum(zeta_shift_term(m, k) * x ** k for k in range(0, m + 2)) == -bernoulli_poly(m + 1, 1 - x) / (m + 1)
    return ok(good, "s = 0,-1,...,-11; %d rational (r,t) pairs; (15) checked as polynomials" % cnt, "(17) exact at s = -m: sum = (t)_m/(r+t)_m")
def r09():
    # (20),(21): t = r: sum_{k odd} (s)_k/k! zeta(s+k) (r)_k/(2r)_k = (1/2) G(2r)G(r-s)/(G(r)G(2r-s)) -> (1/2)(r)_m/(2r)_m
    good = True
    for m in range(0, 14):
        for r in (Fr(1), Fr(1, 2), Fr(3), Fr(11, 4)):
            lhs = sum(zeta_shift_term(m, k) * poch(r, k) / poch(2 * r, k) for k in range(1, m + 2, 2))
            good &= lhs == poch(r, m) / (2 * poch(2 * r, m))
    return ok(good, "s = 0..-13, several r", "(20) exact at s = -m")
def r10():
    # (22): {zeta_1(s) + s r/(r+t) zeta_1(s+1) + ...} + {zeta_1(s) - s t/(r+t) zeta_1(s+1) + ...} = G(r+t)G(t-s)/(G(t)G(r-s+t)),
    # zeta_1(s) = 1^-s - 2^-s + 3^-s - ... ; exact at s = -m (finite, no pole)
    good = True
    for m in range(0, 12):
        for r in (Fr(1), Fr(1, 2), Fr(7, 3)):
            for t in (Fr(1), Fr(3, 4), Fr(9, 2)):
                lhs = sum(poch(-m, k) / factorial(k) * eta_neg(m - k) * (poch(r, k) + (-1) ** k * poch(t, k)) / poch(r + t, k) for k in range(0, m + 1))
                good &= lhs == poch(t, m) / poch(r + t, m)
    return ok(good, "s = 0..-11, rational r, t", "(22) exact at s = -m: sum = (t)_m/(r+t)_m")
def r11():
    # (25): zeta_1(s) + s(s+1)/2! r(r+1)/(2r(2r+1)) zeta_1(s+2) + ... = (1/2) G(2r)G(r-s)/(G(r)G(2r-s))
    good = True
    for m in range(0, 14):
        for r in (Fr(1), Fr(1, 2), Fr(5, 3)):
            lhs = sum(poch(-m, k) / factorial(k) * eta_neg(m - k) * poch(r, k) / poch(2 * r, k) for k in range(0, m + 1, 2))
            good &= lhs == poch(r, m) / (2 * poch(2 * r, m))
    return ok(good, "s = 0..-13", "(25) exact at s = -m")
def glaisher_num(n):
    r = n + 1
    return (H(2 * r - 1) - H(r - 1)).numerator
def glaisher_den(n):
    r = n + 1
    return (H(2 * r - 1) - H(r - 1)).denominator
CHECKS = {"P19-R01": r01, "P19-R02": r02, "P19-R03": r03, "P19-R04": r04, "P19-R05": r05, "P19-R06": r06, "P19-R08": r07,
          "P19-R10": r08, "P19-R11": r09, "P19-R12": r10, "P19-R13": r11}
SEQUENCES = {"P19-R01-num": (glaisher_num, 25), "P19-R01-den": (glaisher_den, 25)}
if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    run_checks(CHECKS, os.path.join(here, "..", "outputs", "P19_checks.json"))
