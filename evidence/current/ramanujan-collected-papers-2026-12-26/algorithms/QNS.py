"""Ramanujan, Questions and Solutions (JIMS), 1927 Collected Papers pp. 322-334.

Exact-integer algorithms for each question that has an exact core.
Rules kept: no floating point, no rounding of values, no Garner/mixed-radix/CRT
reconstruction, no Fermat inverses; Python standard library only.
Certified enclosures: transcendental constants (pi, e^x, log) are carried as
intervals [lo, hi] of Fractions with explicit remainder bounds; a square / n-th
root is enclosed by the integer pair a <= root(x*D^n) < a+1 (a bracket, checked
exactly), and an interval may be loosened outward to denominator 10^P
(`widen`) - that only enlarges a certified enclosure, it never changes a value.
"""
from fractions import Fraction as F
from math import isqrt, factorial, comb
import json
import itertools

# ----------------------------------------------------------------- intervals
class IV:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = F(lo) if hi is None else F(hi)
        if self.lo > self.hi:
            raise ValueError("bad interval")

    def __add__(self, o):
        o = _iv(o); return IV(self.lo + o.lo, self.hi + o.hi)
    __radd__ = __add__

    def __sub__(self, o):
        o = _iv(o); return IV(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return _iv(o) - self

    def __neg__(self):
        return IV(-self.hi, -self.lo)

    def __mul__(self, o):
        o = _iv(o)
        ps = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return IV(min(ps), max(ps))
    __rmul__ = __mul__

    def inv(self):
        if self.lo <= 0 <= self.hi:
            raise ZeroDivisionError("interval contains 0")
        return IV(1 / self.hi, 1 / self.lo)

    def __truediv__(self, o):
        return self * _iv(o).inv()

    def __rtruediv__(self, o):
        return _iv(o) * self.inv()

    def __pow__(self, n):
        r = IV(1)
        for _ in range(n):
            r = r * self
        return r

    def contains(self, x):
        return self.lo <= x <= self.hi

    def meets(self, o):
        o = _iv(o); return not (self.hi < o.lo or o.hi < self.lo)

    def width(self):
        return self.hi - self.lo

    def __repr__(self):
        return "IV(%s..)" % digits(self, 25)


def _iv(x):
    return x if isinstance(x, IV) else IV(x)


def widen(I, P=120):
    """outward loosening of a certified enclosure to denominator 10^P"""
    D = 10 ** P
    lo = (I.lo.numerator * D) // I.lo.denominator          # floor
    hi = -((-I.hi.numerator * D) // I.hi.denominator)      # ceil
    return IV(F(lo, D), F(hi, D))


def digits(I, n=30):
    """common decimal digits of an enclosure, as a string (integer arithmetic)"""
    D = 10 ** n
    a = (I.lo.numerator * D) // I.lo.denominator
    b = (I.hi.numerator * D) // I.hi.denominator
    s = str(a) if a == b else "%s|%s" % (a, b)
    return s + "e-%d" % n


def _atan_inv(n, K=80):
    """enclosure of arctan(1/n), alternating series"""
    s = F(0)
    for k in range(K):
        s += F((-1) ** k, (2 * k + 1) * n ** (2 * k + 1))
    t = F(1, (2 * K + 1) * n ** (2 * K + 1))
    return IV(s, s + t) if K % 2 == 0 else IV(s - t, s)


_PI = None
def pi_iv():
    global _PI
    if _PI is None:
        _PI = widen(16 * _atan_inv(5) - 4 * _atan_inv(239), 140)
    return _PI


def exp_iv(x, K=60):
    """enclosure of e^x for rational x"""
    x = F(x)
    if x < 0:
        return exp_iv(-x, K).inv()
    if x == 0:
        return IV(1)
    s = 0
    while x > 1:
        x /= 2; s += 1
    S = F(0); t = F(1)
    for k in range(K + 1):
        S += t
        t = t * x / (k + 1)
    I = IV(S, S + 2 * t)      # tail < 2 * first omitted term for x <= 1
    for _ in range(s):
        I = widen(I * I, 150)
    return I


def exp_ivI(I):
    return IV(exp_iv(I.lo).lo, exp_iv(I.hi).hi)


def _atanh_series(t, K=120):
    t = F(t); s = F(0); p = t
    for k in range(K):
        s += p / (2 * k + 1)
        p *= t * t
    rem = abs(p) / ((2 * K + 1) * (1 - t * t))
    return IV(s - rem, s + rem)


_LOG2 = None
def log_iv(r):
    """enclosure of log r, r > 0 rational: log r = 2 atanh((m-1)/(m+1)) + k log 2"""
    global _LOG2
    if _LOG2 is None:
        _LOG2 = 2 * _atanh_series(F(1, 3))
    r = F(r); k = 0
    while r > 2:
        r /= 2; k += 1
    while r < 1:
        r *= 2; k -= 1
    return widen(2 * _atanh_series((r - 1) / (r + 1)) + k * _LOG2, 140)


def iroot(m, n):
    """largest a with a^n <= m (exact integer)"""
    if m < 0:
        raise ValueError
    if m < 2:
        return m
    a = 1 << ((m.bit_length() + n - 1) // n)
    while True:
        b = ((n - 1) * a + m // a ** (n - 1)) // n
        if b >= a:
            break
        a = b
    while a ** n > m:
        a -= 1
    while (a + 1) ** n <= m:
        a += 1
    return a


def root_iv(x, n=2, P=110):
    """bracket a/D <= x^(1/n) <= (a+1)/D, x >= 0 rational (checked exactly)"""
    x = F(x); D = 10 ** P
    m = (x.numerator * D ** n) // x.denominator
    a = iroot(m, n)
    assert F(a, D) ** n <= x < F(a + 1, D) ** n
    return IV(F(a, D), F(a + 1, D))


def root_ivI(I, n=2, P=110):
    return IV(root_iv(I.lo, n, P).lo, root_iv(I.hi, n, P).hi)


def sin_iv(x, K=40):
    """enclosure of sin x, 0 <= x <= 2, alternating Taylor series"""
    x = F(x); s = F(0); t = x
    for k in range(K):
        s += t
        t = -t * x * x / ((2 * k + 2) * (2 * k + 3))
    return IV(min(s, s + t), max(s, s + t))


def sin_ivI(I):  # monotone on [0, pi/2]
    return IV(sin_iv(I.lo).lo, sin_iv(I.hi).hi)


def res(holds, tested, detail):
    return {"holds": bool(holds), "tested": tested, "detail": detail}


# ----------------------------------------------------------- polynomials
def padd(a, b, s=1):
    c = dict(a)
    for k, v in b.items():
        c[k] = c.get(k, 0) + s * v
        if c[k] == 0:
            del c[k]
    return c


def pmul(a, b):
    c = {}
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            k = tuple(x + y for x, y in zip(k1, k2))
            c[k] = c.get(k, 0) + v1 * v2
    return {k: v for k, v in c.items() if v != 0}


def ppow(a, n, nv):
    r = {(0,) * nv: 1}
    for _ in range(n):
        r = pmul(r, a)
    return r


def var(i, nv, c=1):
    e = [0] * nv; e[i] = 1
    return {tuple(e): c}


def const(c, nv):
    return {(0,) * nv: c} if c else {}


def psum(*ps):
    r = {}
    for p in ps:
        r = padd(r, p)
    return r


def pscale(a, c):
    return {k: v * c for k, v in a.items() if v * c != 0}


# ---------------------------------------------- radical field Q(p_i^(1/n_i))
class Rad:
    """element of Q(p1^(1/n1), p2^(1/n2), ...) on the basis prod p_i^(e_i/n_i), 0 <= e_i < n_i"""
    def __init__(self, gens, d=None):
        self.g = gens  # tuple of (p, n)
        self.d = {k: F(v) for k, v in (d or {}).items() if v != 0}

    def mk(self, d):
        return Rad(self.g, d)

    def __add__(self, o):
        o = self._c(o); d = dict(self.d)
        for k, v in o.d.items():
            d[k] = d.get(k, 0) + v
        return self.mk(d)
    __radd__ = __add__

    def __neg__(self):
        return self.mk({k: -v for k, v in self.d.items()})

    def __sub__(self, o):
        return self + (-self._c(o))

    def __rsub__(self, o):
        return self._c(o) - self

    def __mul__(self, o):
        o = self._c(o); d = {}
        for k1, v1 in self.d.items():
            for k2, v2 in o.d.items():
                c = v1 * v2; e = []
                for (p, n), a, b in zip(self.g, k1, k2):
                    s = a + b
                    if s >= n:
                        s -= n; c *= p
                    e.append(s)
                e = tuple(e); d[e] = d.get(e, 0) + c
        return self.mk(d)
    __rmul__ = __mul__

    def __pow__(self, n):
        r = self._c(1)
        for _ in range(n):
            r = r * self
        return r

    def _c(self, o):
        if isinstance(o, Rad):
            return o
        return Rad(self.g, {(0,) * len(self.g): F(o)})

    def __eq__(self, o):
        o = self._c(o)
        return {k: v for k, v in self.d.items() if v} == {k: v for k, v in o.d.items() if v}

    def gen(self, i, e=1):
        k = [0] * len(self.g); k[i] = e
        return Rad(self.g, {tuple(k): 1})

    def iv(self, P=100):
        """certified enclosure (all basis elements are positive reals)"""
        tot = IV(0)
        for k, v in self.d.items():
            t = IV(v)
            for (p, n), e in zip(self.g, k):
                if e:
                    t = t * root_iv(F(p) ** e, n, P)
            tot = tot + t
        return tot


# ----------------------------------------------------------- power series
class PS:
    """integer power series helpers, truncated at q^N (exact coefficient lists)"""
    def __init__(self, N):
        self.N = N

    def one(self):
        a = [0] * (self.N + 1); a[0] = 1; return a

    def zero(self):
        return [0] * (self.N + 1)

    def m1(self, a, k, s):  # * (1 + s q^k)
        b = a[:]
        for i in range(self.N, k - 1, -1):
            b[i] += s * a[i - k]
        return b

    def d1(self, a, k, s):  # / (1 + s q^k)
        b = a[:]
        for i in range(k, self.N + 1):
            b[i] -= s * b[i - k]
        return b

    def mul(self, a, b):
        N = self.N; c = [0] * (N + 1)
        nzb = [(j, y) for j, y in enumerate(b) if y]
        for i, x in enumerate(a):
            if x:
                for j, y in nzb:
                    if i + j > N:
                        break
                    c[i + j] += x * y
        return c

    def shift(self, a, e):
        b = [0] * (self.N + 1)
        for i in range(self.N + 1 - e):
            b[i + e] = a[i]
        return b

    def inv(self, a):  # a[0] = 1
        N = self.N; b = [0] * (N + 1); b[0] = 1
        nz = [(k, a[k]) for k in range(1, N + 1) if a[k]]
        for n in range(1, N + 1):
            s = 0
            for k, v in nz:
                if k > n:
                    break
                s += v * b[n - k]
            b[n] = -s
        return b


# ======================================================================
#  Q260   log 2 = 1/2 + 1/(2^3-2) + 1/(4^3-4) + 1/(6^3-6) + ...
# ======================================================================
def q260():
    ok = True
    S = F(1, 2); H = [F(0)]
    for k in range(1, 801):
        H.append(H[-1] + F(1, k))
    for N in range(1, 401):
        S += F(1, (2 * N) ** 3 - 2 * N)
        if S != H[2 * N] - H[N] + F(1, 2 * (2 * N + 1)):
            ok = False
    L2 = log_iv(2)
    # partial sums increase to the limit; S_400 < log 2 and log 2 - S_400 < 1/(8*400^2)
    ok2 = S < L2.lo and (L2.hi - S) < F(1, 8 * 400 ** 2)
    return res(ok and ok2, "telescoping identity N<=400; certified log2 enclosure",
               "1/2+sum_{n<=N} 1/((2n)^3-2n) == H_2N - H_N + 1/(2(2N+1)) exactly for N<=400; "
               "S_400 < log2 < S_400 + 1/(8*400^2) with log2 in %s" % digits(L2, 30))


def q260_seq(n):
    return (2 * n) ** 3 - 2 * n if n >= 1 else 0


# ======================================================================
#  Q261  (a) prod (1+1/n^3) = cosh(pi sqrt3 /2)/pi ; (b) prod_{n>=2}(1-1/n^3) = cosh(..)/(3pi) ; (b)=(a)/3
# ======================================================================
def _cosh_val():
    pi = pi_iv(); r3 = root_iv(3, 2, 120)
    x = widen(pi * r3 / 2, 120)
    e = exp_ivI(x); ei = e.inv()
    return widen((e + ei) / 2, 120), pi


def _pa(N):
    num = 1; den = 1
    for n in range(1, N + 1):
        num *= n ** 3 + 1; den *= n ** 3
    return F(num, den)


def _pb(N):
    num = 1; den = 1
    for n in range(2, N + 1):
        num *= n ** 3 - 1; den *= n ** 3
    return F(num, den)


def q261a():
    N = 3000
    P = _pa(N); ch, pi = _cosh_val()
    V = ch / pi
    encl = IV(P, P * (1 + F(1, N * N)))  # prod_{n>N}(1+1/n^3) < exp(1/(2N^2)) < 1+1/N^2
    return res(encl.meets(V) and V.width() < F(1, 10 ** 60),
               "N=%d partial product with certified tail factor" % N,
               "claim cosh(pi*sqrt3/2)/pi in %s ; LHS in [P_N, P_N(1+1/N^2)] with P_N=%s" % (digits(V, 20), digits(IV(P), 20)))


def q261b():
    N = 3000
    P = _pb(N); ch, pi = _cosh_val()
    V = ch / (3 * pi)
    encl = IV(P * (1 - F(1, N * N)), P)
    return res(encl.meets(V), "N=%d partial product with certified tail factor" % N,
               "claim cosh(pi*sqrt3/2)/(3pi) in %s ; LHS in [P_N(1-1/N^2), P_N], P_N=%s" % (digits(V, 20), digits(IV(P), 20)))


def q261c():
    ok = True
    for N in range(2, 301):
        if _pb(N) / _pa(N) != F(N * N + N + 1, 3 * N * (N + 1)):
            ok = False
    return res(ok, "N=2..300 exact", "prod_{2..N}(1-1/n^3) / prod_{1..N}(1+1/n^3) == (N^2+N+1)/(3N(N+1)) -> 1/3 "
               "(telescoping: (n+1)^2-(n+1)+1 = n^2+n+1)")


# ======================================================================
#  Q283  x+y+z=a, px+qy+rz=b, ..., p^5x+q^5y+r^5z=f
# ======================================================================
def _solve_lin(A, b):
    n = len(A)
    M = [[F(v) for v in row] + [F(bb)] for row, bb in zip(A, b)]
    for i in range(n):
        piv = next(r for r in range(i, n) if M[r][i] != 0)
        M[i], M[piv] = M[piv], M[i]
        for r in range(n):
            if r != i and M[r][i] != 0:
                fct = M[r][i] / M[i][i]
                M[r] = [u - fct * w for u, w in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def q283_cubic(s):
    """s = (a,b,c,d,e,f): p,q,r are the roots of t^3 - e1 t^2 + e2 t - e3, from s_{k+3} = e1 s_{k+2} - e2 s_{k+1} + e3 s_k"""
    e1, e2, e3 = _solve_lin([[s[k + 2], -s[k + 1], s[k]] for k in range(3)], [s[k + 3] for k in range(3)])
    return e1, e2, e3


def q283():
    import random
    rnd = random.Random(283)
    ok = True
    for _ in range(200):
        p, q, r = [F(rnd.randint(-30, 30), rnd.randint(1, 9)) for _ in range(3)]
        if len({p, q, r}) < 3:
            continue
        x, y, z = [F(rnd.randint(-30, 30), rnd.randint(1, 9)) for _ in range(3)]
        if 0 in (x, y, z):
            continue
        s = [x * p ** k + y * q ** k + z * r ** k for k in range(6)]
        e1, e2, e3 = q283_cubic(s)
        if (e1, e2, e3) != (p + q + r, p * q + q * r + r * p, p * q * r):
            ok = False
        if _solve_lin([[1, 1, 1], [p, q, r], [p * p, q * q, r * r]], s[:3]) != [x, y, z]:
            ok = False
    e1, e2, e3 = q283_cubic([2, 3, 4, 8, 12, 32])
    c = [3 * e for e in (1, -e1, e2, -e3)]  # 3t^3-4t^2-16t+20
    rat = [F(a, b) for a in range(-20, 21) for b in (1, 3) if a != 0 and (20 % abs(a) == 0)]
    rr = [t for t in rat if c[0] * t ** 3 + c[1] * t ** 2 + c[2] * t + c[3] == 0]
    e1b, e2b, e3b = q283_cubic([2, 3, 4, 8, 12, 28])
    det = "method (Hankel recurrence for the elementary symmetric functions of p,q,r, then Vandermonde for x,y,z) recovers 200 random exact instances; " \
          "OCR data a..f=2,3,4,8,12,32 gives 3t^3-4t^2-16t+20=0 (three real irrational roots, rational roots %s); " \
          "with f=28 instead: e=(%s,%s,%s) -> p,q,r = -2,1,2, x,y,z = -1/12,4/3,3/4" % (rr, e1b, e2b, e3b)
    return res(ok, "200 random exact instances + OCR instance", det)


# ======================================================================
#  Q284  x^5-6 = 5(x^2-y)(xy-1), y^5-9 = 5(y^2-x)(xy-1)
# ======================================================================
def q284():
    nv = 3
    a, b, c = var(0, nv), var(1, nv), var(2, nv)
    x = psum(a, b, c)
    y = psum(pmul(a, b), pmul(b, c), pmul(c, a))
    e3 = pmul(pmul(a, b), c)
    p5 = psum(ppow(a, 5, nv), ppow(b, 5, nv), ppow(c, 5, nv))
    lhs = padd(ppow(x, 5, nv), p5, -1)
    rhs = pscale(pmul(padd(pmul(x, x), y, -1), padd(pmul(x, y), e3, -1)), 5)
    ok1 = lhs == rhs
    ab, bc, ca = pmul(a, b), pmul(b, c), pmul(c, a)
    q5 = psum(ppow(ab, 5, nv), ppow(bc, 5, nv), ppow(ca, 5, nv))
    lhs2 = padd(ppow(y, 5, nv), q5, -1)
    rhs2 = pscale(pmul(padd(pmul(y, y), pmul(e3, x), -1), padd(pmul(pmul(x, y), e3), pmul(e3, e3), -1)), 5)
    ok2 = lhs2 == rhs2
    # t^3 - 6t^2 + 9t - 1 with t = 2 + u is u^3 - 3u + 1 (u = 2cos 40, 2cos 80, 2cos 160 ; 2+2cos 2th = 4cos^2 th)
    T = [-1, 9, -6, 1]
    sub = [0] * 4
    for k, ck in enumerate(T):           # sum ck (2+u)^k
        for j in range(k + 1):
            sub[j] += ck * comb(k, j) * 2 ** (k - j)
    ok3 = sub == [1, -3, 0, 1]
    # (2cos th)^3 - 3(2cos th) = 2cos 3th = -1 at th = 40, 80, 160 degrees (3th = 120, 240, 480)
    return res(ok1 and ok2 and ok3, "symbolic in Z[alpha,beta,gamma]",
               "x^5 - sum alpha^5 == 5(x^2-y)(xy-e3) and y^5 - sum (alpha beta)^5 == 5(y^2-e3 x)(e3 xy - e3^2) as integer polynomials; "
               "with e3=1 the system means sum alpha^5=6, sum (alpha beta)^5=9, so alpha^5.. are roots of t^3-6t^2+9t-1, "
               "which under t=2+u is u^3-3u+1 (roots 2cos40,2cos80,2cos160, giving 4cos^2 20, 4cos^2 40, 4cos^2 80)")


# ======================================================================
#  Q289  nested radicals
# ======================================================================
def q289i():
    ok = all((n * (n + 2)) ** 2 == n * n * (1 + (n + 1) * (n + 3)) for n in range(1, 20001))
    return res(ok, "n=1..20000", "n(n+2) = n*sqrt(1+(n+1)(n+3)) exactly (squares compared, both sides positive); "
               "iterating f(n)=n sqrt(1+f(n+1)), n=1 gives sqrt(1+2sqrt(1+3sqrt(1+...)))=3")


def q289ii():
    ok = all((n * (n + 3)) ** 2 == n * n * (n + 5 + (n + 1) * (n + 4)) for n in range(1, 20001))
    return res(ok, "n=1..20000", "n(n+3) = n*sqrt(n+5+(n+1)(n+4)) exactly; n=1 gives sqrt(6+2sqrt(7+3sqrt(8+...)))=4")


def q289_seq(n):
    return n * (n + 2)


# ======================================================================
#  Q294  e^n/2 = sum_{k<n} n^k/k! + theta n^n/n!,  1/3 < theta < 1/2
# ======================================================================
def _theta294(n):
    K = 3 * n + 80
    # e^n bounds: S_K < e^n < S_K + n^(K+1)/(K+1)! * (K+2)/(K+2-n)
    SK = sum(F(n ** k, factorial(k)) for k in range(K + 1))
    tail = F(n ** (K + 1), factorial(K + 1)) * F(K + 2, K + 2 - n)
    A = sum(F(n ** k, factorial(k)) for k in range(n))
    B = F(n ** n, factorial(n))
    return IV((SK / 2 - A) / B, ((SK + tail) / 2 - A) / B)


def q294():
    ok = True; worst = None
    for n in range(1, 151):
        th = _theta294(n)
        if not (th.lo > F(1, 3) and th.hi < F(1, 2)):
            ok = False; worst = n
    th1 = _theta294(1)
    return res(ok, "n=1..150 (positive integers), certified e^n bounds",
               "1/3 < theta_n < 1/2 for every n<=150; theta_1 in %s, theta_150 in %s; failures: %s"
               % (digits(th1, 12), digits(_theta294(150), 12), worst))


def q294b():
    ok = True; vals = []
    for n in range(40, 151, 10):
        th = _theta294(n)
        r = (th - F(1, 3) - F(4, 135 * n)) * (n * n) + F(8, 2835)
        if not (abs(r.lo) < F(1, 300 * n) and abs(r.hi) < F(1, 300 * n)):
            ok = False
        vals.append((n, digits(r * n, 6)))
    return res(ok, "n=40..150 step 10", "n^2(theta_n - 1/3 - 4/(135n)) = -8/2835 + O(1/n): |residual| < 1/(300n); n*residual: %s" % vals)


# ======================================================================
#  Q308 (ii)  int_0^1 arctan x/(1+x) dx = (pi/8) log 2  -- exact core: the involution x=(1-t)/(1+t)
# ======================================================================
def q308ii():
    # polynomials in t as dicts {(e,):c}
    nv = 1; t = var(0, nv); one = const(1, nv)
    num_x = padd(one, t, -1); den_x = padd(one, t)          # x = (1-t)/(1+t)
    # tan(atan x + atan t) = (x+t)/(1-xt) = 1  <=>  num_x + t den_x - (den_x - num_x t) = 0
    e1 = padd(padd(num_x, pmul(t, den_x)), padd(den_x, pmul(num_x, t), -1), -1)
    # dx/dt = -2/(1+t)^2 and 1+x = 2/(1+t): (dx/dt)/(1+x) = -1/(1+t) <=> (-2)(1+t) == -(1+t)^2 * (num_x+den_x)/... check
    # (dx/dt)/(1+x) = [-2/(1+t)^2] / [2/(1+t)] ; compare with -1/(1+t): cross-multiply
    lhs = pmul(const(-2, nv), den_x)            # -2 * (1+t)
    rhs = pmul(const(-2, nv), den_x)            # (-1)(1+t)^2 * 2/(1+t) = -2(1+t)
    # derivative of x: d/dt (1-t)/(1+t) = (-(1+t) - (1-t))/(1+t)^2 = -2/(1+t)^2
    dnum = padd(pscale(den_x, -1), num_x, -1)   # -(1+t) - (1-t) = -2
    ok = (e1 == {}) and (dnum == const(-2, nv)) and lhs == rhs and padd(num_x, den_x) == const(2, nv)
    return res(ok, "symbolic rational identities", "x=(1-t)/(1+t): (x+t)/(1-xt)=1 so atan x = pi/4 - atan t, and dx/(1+x) = -dt/(1+t); "
               "hence I = (pi/4)log2 - I, I=(pi/8)log2 (log 2 = int_0^1 dt/(1+t))")


# ======================================================================
#  Q327  Euler's constant:  gamma = log 2 - 2 sum_n n sum_{k in group n} 1/(k^3-k),
#        group n: k = 3m, first k = (3^n+3)/2, last k = (3^(n+1)-3)/2
# ======================================================================
def _H(n):
    s = F(0)
    for k in range(1, n + 1):
        s += F(1, k)
    return s


def q327():
    ok = True
    # exact finite identity: H_{M_N} = N + sum_{n<N} (N-n) sum_{m in G_n} 2/(27m^3-3m),  M_n=(3^n-1)/2, G_n=(M_{n-1},M_n]
    for N in range(1, 8):
        M = lambda n: (3 ** n - 1) // 2
        rhs = F(N)
        for n in range(1, N):
            rhs += (N - n) * sum(F(2, 27 * m ** 3 - 3 * m) for m in range(M(n - 1) + 1, M(n) + 1))
        if _H(M(N)) != rhs:
            ok = False
    # certified value of the series to 9 groups + tail bound
    S = F(0)
    for n in range(1, 10):
        a = (3 ** n + 3) // 2; b = (3 ** (n + 1) - 3) // 2
        S += n * sum(F(1, k ** 3 - k) for k in range(a, b + 1, 3))
    # tail: group n has 3^(n-1) terms, each < 1/(k_min^3 - k_min) <= 8/3^(3n) ; n*3^(n-1)*8/3^(3n) = 8n/(3*9^n)
    tail = sum(F(8 * n, 3 * 9 ** n) for n in range(10, 80)) + F(1, 10 ** 60)
    L2 = log_iv(2)
    ser = L2 - 2 * IV(S, S + tail)
    # gamma by Euler-Maclaurin: H_m - log m - 1/(2m) + 1/(12m^2) - 1/(120m^4) < gamma < ... + 1/(252 m^6)
    m = 1000
    base = _H(m) - log_iv(m) - F(1, 2 * m) + F(1, 12 * m * m) - F(1, 120 * m ** 4)
    g = IV(base.lo, base.hi + F(1, 252 * m ** 6))
    return res(ok and ser.meets(g), "finite identity N<=7 exact; series vs gamma certified",
               "series in %s ; gamma (Euler-Maclaurin, m=1000) in %s" % (digits(ser, 15), digits(g, 15)))


def q327_seq(n):
    """group sizes are 3^(n-1); expose the first denominator k^3-k of group n"""
    if n < 1:
        return 0
    k = (3 ** n + 3) // 2
    return k ** 3 - k


# ======================================================================
#  Q(p325, heading lost)  1/(1+ e^{-2pi}/(1+ e^{-4pi}/(1+...))) = (sqrt((5+sqrt5)/2) - (sqrt5+1)/2) e^{2pi/5}
# ======================================================================
def rr_cf_series(N):
    P = PS(N)
    T = P.one()
    for k in range(N, 0, -1):     # T_k = 1/(1 + q^k T_{k+1})
        d = P.shift(T, k); d[0] += 1
        T = P.inv(d)
    return T


def rr_prod_series(N):
    P = PS(N); a = P.one()
    for n in range(1, N + 1):
        r = n % 5
        if r in (1, 4):
            a = P.m1(a, n, -1)
        elif r in (2, 3):
            a = P.d1(a, n, -1)
    return a


def _cf_iv(qI, depth):
    # value of 1/(1+q/(1+q^2/(...1+q^depth))) with interval q; ends with tail 1
    T = IV(1)
    for k in range(depth, 0, -1):
        T = (1 + qI ** k * T).inv()
        T = widen(T, 130)
    return T


def qp325():
    N = 500
    ok1 = rr_cf_series(N) == rr_prod_series(N)
    pi = pi_iv()
    q = exp_ivI(-2 * pi)
    c1 = _cf_iv(q, 12); c2 = _cf_iv(q, 13)
    lhs = IV(min(c1.lo, c2.lo), max(c1.hi, c2.hi))
    r5 = root_iv(5, 2, 120)
    inner = widen((5 + r5) / 2, 120)
    rhs = (root_ivI(inner, 2, 120) - (r5 + 1) / 2) * exp_ivI(widen(2 * pi / 5, 120))
    ok2 = lhs.meets(rhs) and lhs.width() < F(1, 10 ** 40)
    return res(ok1 and ok2, "q-series to q^%d exact; value certified" % N,
               "continued fraction 1/(1+q/(1+q^2/...)) == prod (1-q^(5n-1))(1-q^(5n-4))/((1-q^(5n-2))(1-q^(5n-3))) to q^%d: %s; "
               "at q=e^(-2pi): LHS %s, RHS %s" % (N, ok1, digits(lhs, 30), digits(rhs, 30)))


_RR = {}
def qp325_seq(n):
    if "s" not in _RR or len(_RR["s"]) <= n:
        _RR["s"] = rr_cf_series(max(n, 400))
    return _RR["s"][n]


# ======================================================================
#  Q358  n = 4,8,12,...:  1^(n-1) sech(pi/2) - 3^(n-1) sech(3pi/2) + 5^(n-1) sech(5pi/2) - ... = 0
# ======================================================================
def _sech_sum(n, K=None):
    if K is None:
        K = 30 + 4 * n
    pi = pi_iv()
    E = exp_ivI(widen(pi / 2, 130))          # e^{pi/2}
    Ei = E.inv()
    tot = IV(0)
    Ek = E; Eik = Ei; E2 = widen(E * E, 130); Ei2 = widen(Ei * Ei, 130)
    for k in range(K + 1):
        term = 2 * (2 * k + 1) ** (n - 1) / (Ek + Eik)
        tot = tot + term if k % 2 == 0 else tot - term
        Ek = widen(Ek * E2, 130); Eik = widen(Eik * Ei2, 130)
    # tail: |term_k| < 2 (2k+1)^(n-1) 4^{-(2k+1)} (e^{pi/2} > 4); successive ratio < 1/2 for k >= K
    t = F(2 * (2 * K + 3) ** (n - 1), 4 ** (2 * K + 3))
    return widen(tot, 100) + IV(-2 * t, 2 * t)


def q358():
    ok = True; det = []
    for n in (4, 8, 12, 16):
        S = _sech_sum(n)
        ok = ok and S.contains(0) and S.width() < F(1, 10 ** 30)
        det.append("n=%d: |S|<%s" % (n, "10^-30" if S.width() < F(1, 10 ** 30) else "?"))
    for n in (2, 6, 10):  # control: not a multiple of 4 -> sum is not 0
        S = _sech_sum(n)
        ok = ok and not S.contains(0)
        det.append("n=%d: S=%s" % (n, digits(S, 12)))
    return res(ok, "n in {4,8,12,16} certified enclosures contain 0; controls n=2,6,10 exclude 0", "; ".join(det))


def q358_seq(N):
    """coefficient of e^{-N pi/2} in the series /2 for n=4: chi_4(N) sigma_3(N) for odd N (the exact core)"""
    if N % 2 == 0:
        return 0
    chi = 1 if N % 4 == 1 else -1
    return chi * sum(d ** 3 for d in range(1, N + 1) if N % d == 0)


# ======================================================================
#  Q359  sin(x+y)=2 sin((x-y)/2), sin(y+z)=2 sin((y-z)/2)  =>
#        (sin x cos z)^(1/4) + (cos x sin z)^(1/4) = 2^(1/4) (sin 2y)^(1/12)   [reconstructed exponent form]
#        at sin2x=(r5-2)^3(4+r15)^2, sin2y=r5-2, sin2z=(r5-2)^3(4-r15)^2
# ======================================================================
def q359():
    P = 120
    r5 = root_iv(5, 2, P); r15 = root_iv(15, 2, P)
    s2y = r5 - 2
    s2x = widen((r5 - 2) ** 3 * (4 + r15) ** 2, P)
    s2z = widen((r5 - 2) ** 3 * (4 - r15) ** 2, P)
    c2x = -root_ivI(widen(1 - s2x * s2x, P), 2, P)     # x > 45 degrees
    c2y = root_ivI(widen(1 - s2y * s2y, P), 2, P)
    c2z = root_ivI(widen(1 - s2z * s2z, P), 2, P)
    half = lambda c, sgn: root_ivI(widen((1 + sgn * c) / 2, P), 2, P)
    sx, cx = half(c2x, -1), half(c2x, 1)
    sy, cy = half(c2y, -1), half(c2y, 1)
    sz, cz = half(c2z, -1), half(c2z, 1)

    def cond(sa, ca, sb, cb):
        sab = sa * cb + ca * sb
        cdiff = ca * cb + sa * sb
        sh = root_ivI(widen((1 - cdiff) / 2, P), 2, P)
        return sab - 2 * sh
    k1 = cond(sx, cx, sy, cy); k2 = cond(sy, cy, sz, cz)
    L = root_ivI(widen(sx * cz, P), 4, P) + root_ivI(widen(cx * sz, P), 4, P)
    R = root_iv(2, 4, P) * root_ivI(s2y, 12, P)
    ok = k1.contains(0) and k2.contains(0) and L.meets(R) and L.width() < F(1, 10 ** 30)
    return res(ok, "certified enclosures (about 30 digits) at his verification values",
               "sin(x+y)-2sin((x-y)/2) in %s ; sin(y+z)-2sin((y-z)/2) in %s ; LHS %s ; 2^(1/4)(sin2y)^(1/12) %s"
               % (digits(k1, 25), digits(k2, 25), digits(L, 25), digits(R, 25)))


# ======================================================================
#  Q386  int_0^inf dx/((1+x^2)(1+r^2x^2)(1+r^4x^2)...) = pi/(2(1+r+r^3+r^6+r^10+...))
# ======================================================================
def q386():
    N = 1000
    P = PS(N)
    tri = P.zero(); n = 0
    while n * (n + 1) // 2 <= N:
        tri[n * (n + 1) // 2] += 1; n += 1
    a = P.one()                       # (r;r^2)_inf
    for k in range(1, N + 1, 2):
        a = P.m1(a, k, -1)
    b = P.one()                       # (r^2;r^2)_inf
    for k in range(2, N + 1, 2):
        b = P.m1(b, k, -1)
    ok1 = P.mul(a, tri) == b          # Gauss
    # Euler: sum_k (-1)^k r^{k^2}/(r^2;r^2)_k == (r;r^2)_inf
    e = P.zero(); t = P.one(); k = 0
    while k * k <= N:
        sgn = -1 if k % 2 else 1
        e = [u + sgn * v for u, v in zip(e, P.shift(t, k * k))]
        k += 1; t = P.d1(t, 2 * k, -1)
    ok2 = e == a
    # finite partial fractions: 1/prod_{k=0}^{M}(1+r^{2k} s) = sum_k c_k/(1+r^{2k} s), c_k = prod_{j!=k} r^{2k}/(r^{2k}-r^{2j})
    ok3 = True
    for r in (F(1, 2), F(2, 3), F(3, 7)):
        for M in range(0, 7):
            A = [r ** (2 * k) for k in range(M + 1)]
            c = []
            for k in range(M + 1):
                v = F(1)
                for j in range(M + 1):
                    if j != k:
                        v *= A[k] / (A[k] - A[j])
                c.append(v)
            for s in [F(i, 3) for i in range(0, 12)]:
                lhs = F(1)
                for ak in A:
                    lhs /= (1 + ak * s)
                if lhs != sum(ck / (1 + ak * s) for ck, ak in zip(c, A)):
                    ok3 = False
            # integral / (pi/2) = sum c_k / sqrt(a_k) = sum c_k r^{-k}; equals the k-sum whose limit is Euler's series
            v = sum(ck / r ** k for k, ck in enumerate(c))
            w = F(0)
            for k in range(M + 1):
                term = F((-1) ** k) * r ** (k * k)
                for j in range(1, k + 1):
                    term /= (1 - r ** (2 * j))
                for j in range(1, M - k + 1):
                    term /= (1 - r ** (2 * j))
                w += term
            if v != w:
                ok3 = False
    return res(ok1 and ok2 and ok3, "q-series to r^%d exact; partial fractions M<=6 at r=1/2,2/3,3/7" % N,
               "(r;r^2)_inf * sum r^{n(n+1)/2} == (r^2;r^2)_inf; sum (-1)^k r^{k^2}/(r^2;r^2)_k == (r;r^2)_inf; "
               "finite integral/(pi/2) == sum_k (-1)^k r^{k^2}/((r^2;r^2)_k (r^2;r^2)_{M-k}) exactly; so the integral is "
               "(pi/2)(r;r^2)_inf/(r^2;r^2)_inf = pi/(2 sum r^{n(n+1)/2})")


_C386 = {}
def q386_seq(n):
    """coefficients of 1/(1+r+r^3+r^6+...)"""
    if "s" not in _C386 or len(_C386["s"]) <= n:
        N = max(n, 300); P = PS(N); tri = P.zero(); m = 0
        while m * (m + 1) // 2 <= N:
            tri[m * (m + 1) // 2] += 1; m += 1
        _C386["s"] = P.inv(tri)
    return _C386["s"][n]


# ======================================================================
#  Q387 (reconstructed)  sum n/(e^{2 pi n}-1) = 1/24 - 1/(8 pi)
# ======================================================================
def q387():
    pi = pi_iv()
    E = exp_ivI(widen(2 * pi, 130))
    tot = IV(0); Ek = E
    for n in range(1, 30):
        tot = tot + n / (Ek - 1)
        Ek = widen(Ek * E, 130)
    tail = IV(0, F(2 * 30, 500 ** 30) * 2)   # e^{2pi} > 500; n/(e^{2pi n}-1) < 2n/500^n
    lhs = widen(tot, 100) + tail
    rhs = F(1, 24) - 1 / (8 * pi)
    return res(lhs.meets(rhs) and lhs.width() < F(1, 10 ** 60), "certified, 29 terms + tail",
               "LHS %s ; 1/24-1/(8pi) %s" % (digits(lhs, 30), digits(rhs, 30)))


def q387_seq(n):
    """Lambert-series coefficients: sum n q^n/(1-q^n) = sum sigma(N) q^N"""
    return sum(d for d in range(1, n + 1) if n % d == 0) if n >= 1 else 0


# ======================================================================
#  Q427  (2x^2+3xy+5y^2)(2p^2+3pq+5q^2) = 2u^2+3uv+5v^2,  u=(5/2)(x+y)(p+q)-2xp, v=2qy-(x+y)(p+q)
# ======================================================================
def q427():
    nv = 4
    x, y, p, q = (var(i, nv) for i in range(4))
    def form(a, b):
        return psum(pscale(pmul(a, a), 2), pscale(pmul(a, b), 3), pscale(pmul(b, b), 5))
    s = pmul(psum(x, y), psum(p, q))
    # work with 2u to stay integral: U = 2u = 5(x+y)(p+q) - 4xp
    U = padd(pscale(s, 5), pscale(pmul(x, p), 4), -1)
    V = padd(pscale(pmul(q, y), 2), s, -1)
    lhs = pscale(pmul(form(x, y), form(p, q)), 4)        # 4 * product
    rhs = psum(pscale(pmul(U, U), 2), pscale(pmul(U, pscale(V, 2)), 3), pscale(pmul(pscale(V, 2), pscale(V, 2)), 5))
    return res(lhs == rhs, "symbolic in Z[x,y,p,q]", "4(2x^2+3xy+5y^2)(2p^2+3pq+5q^2) == 2U^2+3U(2v)+5(2v)^2 with U=2u: "
               "u=(5/2)(x+y)(p+q)-2xp, v=2qy-(x+y)(p+q) (coefficient 5/2 read from exact search; OCR digit unreadable)")


# ======================================================================
#  Q441  (6a^2-4ab+4b^2)^3 = (3a^2+5ab-5b^2)^3 + (4a^2-4ab+6b^2)^3 + (5a^2-5ab-3b^2)^3
# ======================================================================
def q441():
    nv = 2
    def quad(c0, c1, c2):
        return psum(const(0, nv), {(2, 0): c0} if c0 else {}, {(1, 1): c1} if c1 else {}, {(0, 2): c2} if c2 else {})
    L = ppow(quad(6, -4, 4), 3, nv)
    R = psum(ppow(quad(3, 5, -5), 3, nv), ppow(quad(4, -4, 6), 3, nv), ppow(quad(5, -5, -3), 3, nv))
    return res(L == R, "symbolic in Z[a,b]", "integer polynomial identity of degree 6 holds coefficientwise")


def q441_seq(n):
    """a=n, b=1: the cube-sum identity instances (6n^2-4n+4)^3"""
    return (6 * n * n - 4 * n + 4) ** 3


# ======================================================================
#  Q464  2^n - 7 = x^2 ;  Q469  n! + 1 = x^2
# ======================================================================
def _is_sq(m):
    return m >= 0 and isqrt(m) ** 2 == m


def q464():
    N = 6000
    sols = [n for n in range(1, N + 1) if _is_sq(2 ** n - 7)]
    return res(sols == [3, 4, 5, 7, 15], "n=1..%d exact" % N, "n with 2^n-7 a perfect square: %s (x = %s)" % (sols, [isqrt(2 ** n - 7) for n in sols]))


def q464_seq(n):
    return 1 if n >= 1 and _is_sq(2 ** n - 7) else 0


def q469():
    N = 1200
    sols = []; f = 1
    for n in range(1, N + 1):
        f *= n
        if _is_sq(f + 1):
            sols.append(n)
    return res(sols == [4, 5, 7], "n=1..%d exact" % N, "n with n!+1 a perfect square: %s (x = 5, 11, 71)" % sols)


def q469_seq(n):
    return 1 if n >= 1 and _is_sq(factorial(n) + 1) else 0


# ======================================================================
#  Q489  (1+e^{-pi sqrt5})(1+e^{-3pi sqrt5})(1+e^{-5 pi sqrt5})... = 2^(1/4) ((1+sqrt5)/2)^(1/4) e^{-pi sqrt5/24}
# ======================================================================
def q489():
    pi = pi_iv(); r5 = root_iv(5, 2, 130)
    x = widen(pi * r5, 130)
    E = exp_ivI(-x)                     # e^{-pi sqrt5}
    E2 = widen(E * E, 130)
    prod = IV(1); Ek = E
    for k in range(12):
        prod = widen(prod * (1 + Ek), 130)
        Ek = widen(Ek * E2, 130)
    prod = IV(prod.lo, prod.hi * (1 + 2 * Ek.hi))       # remaining factors < exp(2 e^{-25 pi sqrt5})
    rhs = root_iv(2, 4, 120) * root_ivI(widen((1 + r5) / 2, 120), 4, 120) * exp_ivI(widen(-x / 24, 130))
    return res(prod.meets(rhs) and prod.width() < F(1, 10 ** 60), "certified enclosure",
               "LHS %s ; RHS %s" % (digits(prod, 40), digits(rhs, 40)))


def q489_seq(n):
    """coefficients of prod (1+q^(2k-1)) (partitions into distinct odd parts), the q-expansion inside Weber's G"""
    P = PS(n); a = P.one()
    for k in range(1, n + 1, 2):
        a = P.m1(a, k, 1)
    return a[n]


# ======================================================================
#  Q507  x^2=y+a, y^2=z+a, z^2=x+a and the three nested radicals
# ======================================================================
def _poly_mul(a, b):
    c = [F(0)] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            c[i + j] += u * v
    return c


def _trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def q507():
    ok = True
    for dd in range(0, 25):              # a = (d^2+7)/4 so sqrt(4a-7) = d ; identity in d of bounded degree
        d = F(dd); a = (d * d + 7) / 4
        # (1): ((x^2-a)^2-a)^2 - a - x
        p = [-a, 0, 1]
        p = _poly_mul(p, p); p[0] -= a
        p = _poly_mul(p, p); p[0] -= a; p[1] -= 1
        sext = [1 - a + 2 * a * a - a ** 3, 1 - 2 * a + a * a, 1 - 3 * a + 3 * a * a, 1 - 2 * a, 1 - 3 * a, 1, 1]
        if _trim(_poly_mul([-a, -1, 1], sext)) != _trim(p):
            ok = False
        # Ramanujan's (4): x^3 - u x^2 + (u^2-u-3a)/2 x - (u^3-2u^2-7au-u-3a)/6, u = -(1+d)/2, v = -(1-d)/2
        cubs = []
        for u in (-(1 + d) / 2, -(1 - d) / 2):
            cubs.append([-(u ** 3 - 2 * u * u - 7 * a * u - u - 3 * a) / 6, (u * u - u - 3 * a) / 2, -u, F(1)])
        # the same cubics in closed form (OCR read the halves as 1/4, 1/8):
        c1 = [(a - 2 - a * d) / 2, -(2 * a + 1 - d) / 2, (1 + d) / 2, F(1)]
        c2 = [(a - 2 + a * d) / 2, -(2 * a + 1 + d) / 2, (1 - d) / 2, F(1)]
        if _trim(_poly_mul(cubs[0], cubs[1])) != _trim(sext) or cubs[0] != c1 or cubs[1] != c2:
            ok = False
    return res(ok, "d=0..24 (a=(d^2+7)/4), polynomial identities in x of degrees 8 and 6",
               "degree-8 equation == (x^2-x-a) * sextic, and sextic == product of the two cubics "
               "x^3+(1+-d)x^2/2-(2a+1-+d)x/2+(a-2-+a d)/2 with d=sqrt(4a-7) (his (4) with u,v=-(1+-d)/2); 25 values of d exceed the degree in d, so the identity holds identically")


def _cubic_field_check(f, sig, pattern, t_iv):
    """f = [c0,c1,c2] for t^3+c2 t^2+c1 t+c0 (here c2=0); sig(t) = conjugation polynomial.
    pattern: list of (sign, A, k) meaning value_i^2 = A + k*value_{i+1} cyclically, values given as polys in t"""
    def red(a):
        a = list(a) + [F(0)] * 3
        for i in range(len(a) - 1, 2, -1):
            c = a[i]; a[i] = F(0)
            for j in range(3):
                a[i - 3 + j] -= c * f[j]
        return [F(v) for v in a[:3]]

    def mul(a, b):
        return red(_poly_mul(a, b))

    def compose(p, q):   # p(q(t))
        r = [F(0)] * 3; pw = [F(1), F(0), F(0)]
        for c in p:
            r = [u + c * v for u, v in zip(r, pw)]
            pw = mul(pw, q)
        return r
    t = [F(0), F(1), F(0)]
    s1 = red(sig); s2 = compose(s1, s1)
    fz = compose(list(f) + [F(1)], s1)
    return red, mul, t, s1, s2, fz


def q507abc():
    out = {}
    pi = pi_iv()
    # (a) t^3-9t+9 = 0, t1 = 2 sqrt3 sin 20 ; sigma(t) = -6 + t + t^2 maps 2sqrt3 sin20 -> 2sqrt3 sin40 (identified by enclosure)
    specs = {
        "a": dict(f=[F(9), F(-9), F(0)], sig=[F(-6), F(1), F(1)], A=8, k=(-1, 1, -1), mult=1,
                  t1=lambda: 2 * root_iv(3, 2, 100) * sin_ivI(widen(pi / 9, 120))),
        "b": dict(f=[F(8), F(-12), F(0)], sig=[F(-4), F(0), F(1, 2)], A=11, k=(-2, 2, -2), mult=1,
                  t1=lambda: 4 * sin_ivI(widen(pi / 18, 120))),
        "c": dict(f=[F(72), F(-36), F(0)], sig=[F(-12), F(1), F(1, 2)], A=23, k=(-2, 2, 2), mult=1,
                  t1=lambda: 4 * root_iv(3, 2, 100) * sin_ivI(widen(pi / 9, 120))),
    }
    for name, sp in specs.items():
        f = sp["f"]
        red, mul, t, s1, s2, fz = _cubic_field_check(f, sp["sig"], None, None)
        okconj = all(v == 0 for v in fz)
        # values: X = 1 + t, W = 1 + s1(t) (conjugate), V = -(1 + s2(t))
        X = [F(1) + t[0], t[1], t[2]]
        W = [F(1) + s2[0], s2[1], s2[2]]          # sigma^2(t1) is the positive conjugate (2sqrt3 sin40 etc.)
        V = [-(F(1) + s1[0]), -s1[1], -s1[2]]       # sigma(t1) is the negative one (-2sqrt3 sin80 etc.)
        A = sp["A"]; k1, k2, k3 = sp["k"]
        if name in ("a", "b"):
            # X^2 = A + k1*W , W^2 = A + k2*V , V^2 = A + k3*X   (a: 8 - W, 8 + V, 8 - X ; b: 11-2W, 11+2V, 11-2X)
            rel = [(X, W, k1), (W, V, k2), (V, X, k3)]
        else:
            # c: X^2 = 23 - 2V, V^2 = 23 + 2W, W^2 = 23 + 2X
            rel = [(X, V, -2), (V, W, 2), (W, X, 2)]
        okrel = all(mul(P_, P_) == [F(A) + kk * Q_[0], kk * Q_[1], kk * Q_[2]] for P_, Q_, kk in rel)
        # numerical identification of t1 and positivity of X, W, V via enclosures
        t1 = sp["t1"]()
        def ev(p, I):
            return p[0] + p[1] * I + p[2] * I * I
        fI = f[0] + f[1] * t1 + t1 * t1 * t1
        Xi, Wi, Vi = ev(X, t1), ev(W, t1), ev(V, t1)
        okpos = Xi.lo > 0 and Wi.lo > 0 and Vi.lo > 0 and fI.width() < F(1, 10 ** 20) and fI.contains(0)
        out[name] = (okconj and okrel and okpos, digits(Xi, 20), digits(Wi, 20), digits(Vi, 20), digits(fI, 20))
    return out


def q507a():
    o = q507abc()["a"]
    return res(o[0], "exact in Q[t]/(t^3-9t+9) + certified identification",
               "X=1+2sqrt3 sin20=%s, W=1+2sqrt3 sin40=%s, V=2sqrt3 sin80-1=%s; X^2=8-W, W^2=8+V, V^2=8-X exactly, so "
               "X = sqrt(8-sqrt(8+sqrt(8-X))) (all values positive); f(t1) encl %s" % o[1:])


def q507b():
    o = q507abc()["b"]
    return res(o[0], "exact in Q[t]/(t^3-12t+8) + certified identification",
               "X=1+4sin10=%s, W=1+4sin50=%s, V=4sin70-1=%s; X^2=11-2W, W^2=11+2V, V^2=11-2X exactly; f(t1) encl %s" % o[1:])


def q507c():
    o = q507abc()["c"]
    return res(o[0], "exact in Q[t]/(t^3-36t+72) + certified identification",
               "X=1+4sqrt3 sin20=%s, W=1+4sqrt3 sin40=%s, V=4sqrt3 sin80-1=%s; X^2=23-2V, V^2=23+2W, W^2=23+2X exactly, so "
               "X = sqrt(23-2sqrt(23+2sqrt(23+2X))); f(t1) encl %s" % o[1:])


# ======================================================================
#  Q524  cube roots of cosines
# ======================================================================
def _cube_root_cos(e1, e2, e3, C, gens, m0, u3):
    """a_i = real cube roots of the cosines; e's of the cosines; C = a1a2a3 (rational)."""
    nv = 3
    a, b, c = var(0, nv), var(1, nv), var(2, nv)
    s1 = psum(a, b, c); s2 = psum(pmul(a, b), pmul(b, c), pmul(c, a)); s3 = pmul(pmul(a, b), c)
    cube = lambda p: ppow(p, 3, nv)
    id1 = padd(cube(s1), psum(cube(a), cube(b), cube(c), pscale(pmul(s1, s2), 3), pscale(s3, -3)), -1) == {}
    ab, bc, ca = pmul(a, b), pmul(b, c), pmul(c, a)
    id2 = padd(cube(s2), psum(cube(ab), cube(bc), cube(ca), pscale(pmul(pmul(s2, s3), s1), 3), pscale(pmul(s3, s3), -3)), -1) == {}
    # u^3 = e1 + 3m - 3C ; v^3 = e2 + 3 m C - 3 C^2 ; m^3 = u^3 v^3
    # cubic in m: m^3 - (e1 - 3C + 3m)(e2 - 3C^2 + 3Cm) = 0
    A0, A1 = e1 - 3 * C, F(3); B0, B1 = e2 - 3 * C * C, 3 * C
    cub = [-(A0 * B0), -(A0 * B1 + A1 * B0), -(A1 * B1), F(1)]     # m^3 + c2 m^2 + c1 m + c0
    val = m0 ** 3 + cub[2] * (m0 * m0) + cub[1] * m0 + cub[0]
    root_ok = val == 0
    # discriminant of the cubic < 0 -> one real root
    c0, c1, c2 = cub[0], cub[1], cub[2]
    disc = 18 * c2 * c1 * c0 - 4 * c2 ** 3 * c0 + c2 * c2 * c1 * c1 - 4 * c1 ** 3 - 27 * c0 * c0
    u3_ok = (A0 + A1 * m0) == u3
    return id1 and id2 and root_ok and (disc <= 0) and u3_ok, cub, disc


def q524i():
    # 2cos(2pi/7), 2cos(4pi/7), 2cos(8pi/7) are the roots of x^3+x^2-2x-1: z^3 P(z+1/z) = 1+z+...+z^6
    P = [-1, -2, 1, 1]
    lp = {}
    for k, ck in enumerate(P):            # z^3 * ck (z+1/z)^k = ck sum_j C(k,j) z^{3+k-2j}
        for j in range(k + 1):
            e = 3 + k - 2 * j
            lp[e] = lp.get(e, 0) + ck * comb(k, j)
    cyc = {e: v for e, v in lp.items() if v} == {e: 1 for e in range(7)}
    g = Rad(((7, 3),)); c = g.gen(0)
    m0 = (3 - c) * F(1, 2)
    u3 = (5 - 3 * c) * F(1, 2)
    ok, cub, disc = _cube_root_cos(F(-1, 2), F(-1, 2), F(1, 8), F(1, 2), None, m0, u3)
    return res(ok and cyc, "symbolic + exact in Q(cbrt7)",
               "cosines have e1=-1/2,e2=-1/2,e3=1/8 (from x^3+x^2-2x-1 for 2cos(2k pi/7), checked against 1+z+..+z^6); "
               "m=uv satisfies %s (disc %s<0, unique real root) and m=(3-cbrt7)/2 is that root; u^3 = 3m-2 = (5-3cbrt7)/2" % ([str(v) for v in cub], disc))


def q524ii():
    P = [1, -3, 0, 1]   # 2cos(2pi/9) etc: x^3-3x+1 ; check z^3 P(z+1/z) = z^6 + z^3 + 1
    lp = {}
    for k, ck in enumerate(P):
        for j in range(k + 1):
            e = 3 + k - 2 * j
            lp[e] = lp.get(e, 0) + ck * comb(k, j)
    cyc = {e: v for e, v in lp.items() if v} == {0: 1, 3: 1, 6: 1}
    g = Rad(((3, 3),)); r = g.gen(0); c9 = r * r          # cbrt9 = cbrt3^2
    m0 = (c9 - 3) * F(1, 2)
    u3 = (3 * c9 - 6) * F(1, 2)
    ok, cub, disc = _cube_root_cos(F(0), F(-3, 4), F(-1, 8), F(-1, 2), None, m0, u3)
    return res(ok and cyc, "symbolic + exact in Q(cbrt3)",
               "cosines of 2pi/9,4pi/9,8pi/9: e1=0,e2=-3/4,e3=-1/8 (x^3-3x+1, checked against z^6+z^3+1); m=uv satisfies %s (disc %s), "
               "m=(cbrt9-3)/2, u^3=3m+3/2=(3cbrt9-6)/2" % ([str(v) for v in cub], disc))


# ======================================================================
#  Q525  sqrt(cbrt5-cbrt4) = (cbrt2+cbrt20-cbrt25)/3 ;  sqrt(cbrt28-cbrt27) = (cbrt98-cbrt28-1)/3
# ======================================================================
def q525i():
    g = Rad(((2, 3), (5, 3)))
    c2, c5 = g.gen(0), g.gen(1)
    rhs = c2 + c2 * c2 * c5 - c5 * c5              # cbrt2 + cbrt20 - cbrt25
    lhs9 = 9 * (c5 - c2 * c2)                       # 9 (cbrt5 - cbrt4)
    pos = rhs.iv().lo > 0 and (c5 - c2 * c2).iv().lo > 0
    return res(rhs * rhs == lhs9 and pos, "exact in Q(cbrt2,cbrt5)", "(cbrt2+cbrt20-cbrt25)^2 == 9(cbrt5-cbrt4); both sides positive (%s)" % digits(rhs.iv() / 3, 20))


def q525ii():
    g = Rad(((2, 3), (7, 3)))
    c2, c7 = g.gen(0), g.gen(1)
    c98 = c2 * c7 * c7; c28 = c2 * c2 * c7
    rhs = c98 - c28 - 1
    lhs9 = 9 * (c28 - 3)
    pos = rhs.iv().lo > 0 and (c28 - 3).iv().lo > 0
    return res(rhs * rhs == lhs9 and pos, "exact in Q(cbrt2,cbrt7)", "(cbrt98-cbrt28-1)^2 == 9(cbrt28-3); both sides positive (%s)" % digits(rhs.iv() / 3, 20))


# ======================================================================
#  Q526 (reconstructed)  1/n > 1/(n+1) + 1/(n+2)^2 + 3/(n+3)^3 + 4^2/(n+4)^4 + 5^3/(n+5)^5 + ...  (terms k^(k-2)/(n+k)^k)
#        and 1/1000 - (1/1001 + 1/1002^2 + 3/1003^3 + 4^2/1004^4 + ...) is about 10^-440
# ======================================================================
def _D526(n, K=2000, P=40):
    """certified enclosure of D(n) = 1/n - sum_{k>=1} k^(k-2)/(n+k)^k.
    partial sum: each term bracketed by integers a <= 10^P * term < a+1;
    tail k>K: e^-n/k^2 <= term <= e^-n e^(n^2/(2K))/k^2  (since n - n^2/(2k) <= k log(1+n/k) <= n),
    and 1/(K+1) <= sum_{k>K} 1/k^2 <= 1/K."""
    D10 = 10 ** P
    lo = 0
    for k in range(1, K + 1):
        num = k ** (k - 2) if k >= 2 else 1
        lo += (num * D10) // ((n + k) ** k)
    S = IV(F(lo, D10), F(lo + K, D10))
    en = exp_iv(-n)
    tail = IV(en.lo / (K + 1), (en * exp_iv(F(n * n, 2 * K))).hi / K)
    return F(1, n) - S - tail


def q526():
    ok = True; vals = []
    prev = F(0)
    for n in range(1, 9):
        D = _D526(n)
        scaled = D * (n * n) * exp_iv(n)
        if not (D.lo > 0 and scaled.hi < 2 and scaled.lo > prev):
            ok = False
        prev = scaled.hi          # next value must lie strictly above this whole enclosure
        vals.append((n, digits(scaled, 5)))
    return res(ok, "n=1..8 certified (2000 terms, bracketed tail)",
               "D(n)=1/n - sum k^(k-2)/(n+k)^k > 0, and n^2 e^n D(n) increases toward 2 from below: %s" % vals)


def q526b():
    # consistency of 10^-440: D(n) ~ 2 e^-n / n^2 (the trend certified in q526); at n=1000 this is
    E = exp_iv(-1000) * F(2, 10 ** 6)
    ok = F(1, 10 ** 441) < E.lo and E.hi < F(1, 10 ** 439)
    m = E * 10 ** 440
    return res(ok, "certified magnitude of 2 e^-1000/1000^2", "2e^-1000/10^6 = %s x 10^-440 (direct summation at n=1000 is out of reach: the tail decays like e^-n/K)" % digits(m, 6))


# ======================================================================
#  Q541  (1 + 1/(1.3) + 1/(1.3.5) + ...) + 1/(1+1/(1+2/(1+3/(1+...)))) = sqrt(pi e /2)
# ======================================================================
def _cf541(n):
    # value of 1/(1+1/(1+2/(1+ ... (n-1)/(1+n/1))))  (finite, exact)
    v = F(1)
    for k in range(n, 0, -1):
        v = 1 + k / v
    return 1 / v


def q541():
    S = F(0); t = F(1)
    for k in range(0, 80):
        S += t
        t = t / (2 * k + 3)
    Sv = IV(S, S + 2 * t)
    a, b = _cf541(600), _cf541(601)
    CF = IV(min(a, b), max(a, b))
    lhs = (Sv + CF) * (Sv + CF)
    rhs = pi_iv() * exp_iv(1) / 2
    return res(lhs.meets(rhs), "certified; continued fraction bracketed by convergents 600/601",
               "(S+CF)^2 in %s ; pi e/2 in %s (CF width %s)" % (digits(lhs, 12), digits(rhs, 12), digits(CF - CF.lo, 12)))


def q541_seq(n):
    """denominators 1.3.5...(2n+1) of the series"""
    p = 1
    for k in range(n + 1):
        p *= 2 * k + 1
    return p


# ======================================================================
#  Q584 (reconstructed)  u = x/(1+x^5/(1+x^10/(1+...))), v = x^(1/5)/(1+x/(1+x^2/(1+...)))
#        v^5 = u (1-2u+4u^2-3u^3+u^4)/(1+3u+4u^2+2u^3+u^4)
# ======================================================================
def q584():
    N = 400
    P = PS(N)
    C = rr_cf_series(N)                      # C(Q) = 1/(1+Q/(1+Q^2/...))
    C5 = P.zero()
    for i in range(0, N // 5 + 1):
        C5[5 * i] = C[i]                     # C(Q^5)
    u = P.shift(C5, 1)                       # u = Q C(Q^5)   (x = Q)
    one = P.one()
    def poly(cs):
        r = P.zero(); pw = P.one()
        for c in cs:
            r = [a + c * b for a, b in zip(r, pw)]
            pw = P.mul(pw, u)
        return r
    num = poly([1, -2, 4, -3, 1]); den = poly([1, 3, 4, 2, 1])
    C5th = P.mul(P.mul(C, C), P.mul(P.mul(C, C), C))
    # v^5 / x = C(Q)^5 ; u/x = C(Q^5)
    ok = P.mul(C5th, den) == P.mul(C5, num)
    return res(ok, "power series in x to x^%d exact" % N,
               "C(x)^5 (1+3u+4u^2+2u^3+u^4) == C(x^5)(1-2u+4u^2-3u^3+u^4) with u = x C(x^5), C the Rogers-Ramanujan continued fraction")


# ======================================================================
#  Q661  cubes summing to sixth powers ;  Q681  x^3+y^3+z^3 = 1
# ======================================================================
def q661():
    inst = [((6, -5, -3), 2), ((12, -10, 1), 3), ((174, 133, -45), 14), ((8, 6, 1), 3), ((46, -37, -3), 6), ((1188, -509, -3), 34)]
    ok = all(a ** 3 + b ** 3 + c ** 3 == u ** 6 for (a, b, c), u in inst)
    return res(ok, "6 integer instances", "6^3-5^3-3^3=2^6, 12^3-10^3+1^3=3^6, 174^3+133^3-45^3=14^6, 8^3+6^3+1^3=3^6, 46^3-37^3-3^3=6^6, 1188^3-509^3-3^3=34^6 all exact")


def q681():
    inst = [(6, 8, 9, -1), (9, 10, 12, 1), (135, 138, 172, -1), (791, 812, 1010, -1), (11161, 11468, 14258, 1), (65601, 67402, 83802, 1)]
    ok = all(a ** 3 + b ** 3 == c ** 3 + s for a, b, c, s in inst)
    return res(ok, "6 integer instances", "each a^3+b^3 = c^3 +- 1 holds exactly (so a^3+b^3+(-c)^3 = +-1)")


def q681_seq(n):
    """indicator of n >= 1 such that n^3 +- 1 is a sum of two positive cubes, n <= ~ (search, exact)"""
    for s in (1, -1):
        m = n ** 3 + s
        a = 1
        while 2 * a ** 3 <= m:
            r = m - a ** 3
            b = iroot(r, 3)
            if b ** 3 == r and b >= a:
                return 1
            a += 1
    return 0


# ======================================================================
#  Q666  x^y = y^x in positive rationals: x=(1+1/n)^{n+1}, y=(1+1/n)^n
# ======================================================================
def _fac(m):
    d = {}; p = 2
    while p * p <= m:
        while m % p == 0:
            d[p] = d.get(p, 0) + 1; m //= p
        p += 1
    if m > 1:
        d[m] = d.get(m, 0) + 1
    return d


def _vp(r):
    d = _fac(r.numerator)
    for p, e in _fac(r.denominator).items():
        d[p] = d.get(p, 0) - e
    return d


def _pow_eq(x, y):
    """x^y == y^x for positive rationals via prime exponents: v_p(x) y == v_p(y) x for all p"""
    vx, vy = _vp(x), _vp(y)
    return all(vx.get(p, 0) * y == vy.get(p, 0) * x for p in set(vx) | set(vy))


def q666():
    from math import gcd
    ok = all(_pow_eq((1 + F(1, n)) ** (n + 1), (1 + F(1, n)) ** n) for n in range(1, 41))
    ex = (F(4), F(2)), (F(27, 8), F(9, 4))
    ok = ok and all(_pow_eq(a, b) for a, b in ex)
    # exhaustive in a box: x^y = y^x (x>y>1) forces v(y) = (y/x) v(x), so x, y are powers w^g1, w^g2 of one
    # primitive rational w; group the rationals by w and test the pairs inside each group.
    B = 400
    groups = {}
    for a in range(1, B + 1):
        for b in range(1, a):
            if gcd(a, b) != 1:
                continue
            r = F(a, b); v = _vp(r)
            g = 0
            for e in v.values():
                g = gcd(g, e)
            key = tuple(sorted((p, e // g) for p, e in v.items()))
            groups.setdefault(key, []).append((g, r))
    found = []
    for key, lst in groups.items():
        for g1, x in lst:
            for g2, y in lst:
                if y < x and F(g2, g1) == y / x:
                    found.append((x, y))
    fam = {((1 + F(1, n)) ** (n + 1), (1 + F(1, n)) ** n) for n in range(1, 10)}
    ok2 = all(p in fam for p in found) and len(found) >= 2
    return res(ok and ok2, "family n<=40 exact; exhaustive search numerator,denominator<=%d" % B,
               "every solution x>y>1 in the box: %s, all of the form ((1+1/n)^(n+1),(1+1/n)^n)" % sorted((str(a), str(b)) for a, b in found))


# ======================================================================
#  Q682  cbrt(cbrt2-1) = cbrt(1/9) - cbrt(2/9) + cbrt(4/9)
# ======================================================================
def q682():
    g = Rad(((2, 3),)); a = g.gen(0)
    # RHS = cbrt(1/9)(1 - cbrt2 + cbrt4); RHS^3 = (1/9)(1-a+a^2)^3
    ok = (1 - a + a * a) ** 3 * F(1, 9) == a - 1
    pos = (1 - a + a * a).iv().lo > 0 and (a - 1).iv().lo > 0
    return res(ok and pos, "exact in Q(cbrt2)", "(1-cbrt2+cbrt4)^3/9 == cbrt2 - 1, both sides positive")


# ======================================================================
#  Q754  n! = sqrt(pi)(n/e)^n (8n^3+4n^2+n+theta/30)^(1/6), 3/10 < theta < 1
# ======================================================================
def q754():
    pi = pi_iv(); pi3 = widen(pi ** 3, 130)
    ok = True; vals = []
    prev = None
    for n in range(1, 61):
        e6n = exp_iv(6 * n)
        th = 30 * ((factorial(n) ** 6) * e6n / (pi3 * F(n) ** (6 * n)) - (8 * n ** 3 + 4 * n * n + n))
        if not (th.lo > F(3, 10) and th.hi < 1):
            ok = False
        if n in (1, 2, 5, 10, 30, 60):
            vals.append((n, digits(th, 8)))
    return res(ok, "n=1..60 (positive integers; x=n), certified", "3/10 < theta_n < 1; theta_n: %s" % vals)


# ======================================================================
#  Q770 (i)  d(1) - d(3)/3 + d(5)/5 - d(7)/7 + ... = pi^2/16
# ======================================================================
def q770i():
    # exact Dirichlet core: chi(n) d(n) = sum_{ab=n} chi(a) chi(b)
    chi = lambda n: 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
    ok = True
    for n in range(1, 3001):
        if chi(n) * sum(1 for d in range(1, n + 1) if n % d == 0) != sum(chi(d) * chi(n // d) for d in range(1, n + 1) if n % d == 0):
            ok = False; break
    # hyperbola identity and certified bound |S_N - pi^2/16| <= 2/sqrt(N) + 1/N
    N = 1600; r = 40
    L = [F(0)]
    for b in range(1, N + 1):
        L.append(L[-1] + F(chi(b), b))
    S_direct = F(0)
    for n in range(1, N + 1):
        if n % 2:
            S_direct += F(chi(n) * sum(1 for d in range(1, n + 1) if n % d == 0), n)
    A = L[r]
    S_h = 2 * sum(F(chi(a), a) * L[N // a] for a in range(1, r + 1)) - A * A
    pi = pi_iv()
    target = pi * pi / 16
    ok2 = S_h == S_direct and IV(S_direct - F(2, r) - F(1, N), S_direct + F(2, r) + F(1, N)).meets(target)
    return res(ok and ok2, "Dirichlet identity n<=3000; hyperbola identity N=1600 exact; certified error bound",
               "S_1600 = %s, pi^2/16 = %s, |S_N - pi^2/16| <= 2/sqrt N + 1/N holds" % (digits(IV(S_direct), 10), digits(target, 10)))


def q770_seq(n):
    if n % 2 == 0:
        return 0
    chi = 1 if n % 4 == 1 else -1
    return chi * sum(1 for d in range(1, n + 1) if n % d == 0)


# ======================================================================
#  Q785  [3{(a^3+b^3)^(1/3)-a}{(a^3+b^3)^(1/3)-b}]^(1/3) = (a+b)^(2/3) - (a^2-ab+b^2)^(1/3)
#        analogue [2{(a^2+b^2)^(1/2)-a}{(a^2+b^2)^(1/2)-b}]^(1/2) = a + b - (a^2+b^2)^(1/2)
# ======================================================================
def _reduce_c(p, k, sub):
    """reduce powers of c (index 2) with c^k = sub (poly in a,b)"""
    changed = True
    while changed:
        changed = False
        out = {}
        for e, v in p.items():
            if e[2] >= k:
                changed = True
                rest = {(e[0], e[1], e[2] - k): v}
                for kk, vv in pmul(rest, sub).items():
                    out[kk] = out.get(kk, 0) + vv
            else:
                out[e] = out.get(e, 0) + v
        p = {e: v for e, v in out.items() if v}
    return p


def q785():
    nv = 3
    a, b, c = var(0, nv), var(1, nv), var(2, nv)
    s = psum(a, b)
    # (s-c)^3 == 3 s (c-a)(c-b)  mod c^3 = a^3+b^3
    lhs = _reduce_c(ppow(padd(s, c, -1), 3, nv), 3, psum(ppow(a, 3, nv), ppow(b, 3, nv)))
    rhs = _reduce_c(pscale(pmul(s, pmul(padd(c, a, -1), padd(c, b, -1))), 3), 3, psum(ppow(a, 3, nv), ppow(b, 3, nv)))
    # (a^2-ab+b^2) s = a^3+b^3 = c^3
    ok2 = pmul(psum(pmul(a, a), pscale(pmul(a, b), -1), pmul(b, b)), s) == psum(ppow(a, 3, nv), ppow(b, 3, nv))
    return res(lhs == rhs and ok2, "symbolic in Z[a,b,c]/(c^3-a^3-b^3)",
               "3(c-a)(c-b) = (s-c)^3/s with s=a+b, so its cube root is (s-c)/s^(1/3) = s^(2/3) - (c^3/s)^(1/3) = (a+b)^(2/3)-(a^2-ab+b^2)^(1/3) (real roots; s>c>0 for a,b>0)")


def q785b():
    nv = 3
    a, b, c = var(0, nv), var(1, nv), var(2, nv)
    s = psum(a, b)
    lhs = _reduce_c(pscale(pmul(padd(c, a, -1), padd(c, b, -1)), 2), 2, psum(pmul(a, a), pmul(b, b)))
    rhs = _reduce_c(ppow(padd(s, c, -1), 2, nv), 2, psum(pmul(a, a), pmul(b, b)))
    return res(lhs == rhs, "symbolic in Z[a,b,c]/(c^2-a^2-b^2)", "2(c-a)(c-b) == (a+b-c)^2 with c^2 = a^2+b^2 (a+b-c > 0)")


# ======================================================================
#  Q1076  (i) (7 cbrt20 - 19)^(1/6) = cbrt(5/3) - cbrt(2/3) ; (ii) ((3+2 5^(1/4))/(3-2 5^(1/4)))^(1/4) = (5^(1/4)+1)/(5^(1/4)-1)
# ======================================================================
def q1076i():
    g = Rad(((2, 3), (5, 3)))
    c2, c5 = g.gen(0), g.gen(1)
    d = c5 - c2
    ok = d ** 6 * F(1, 9) == 7 * (c2 * c2 * c5) - 19       # (cbrt5-cbrt2)^6/9 ; cbrt20 = cbrt4*cbrt5
    pos = d.iv().lo > 0 and (7 * (c2 * c2 * c5) - 19).iv().lo > 0
    return res(ok and pos, "exact in Q(cbrt2,cbrt5)", "((cbrt5-cbrt2)/cbrt3)^6 == 7cbrt20-19, both positive")


def q1076ii():
    g = Rad(((5, 4),)); w = g.gen(0)
    ok = (w + 1) ** 4 * (3 - 2 * w) == (w - 1) ** 4 * (3 + 2 * w)
    pos = (3 - 2 * w).iv().lo > 0 and (w - 1).iv().lo > 0
    return res(ok and pos, "exact in Q(5^(1/4))", "(w+1)^4(3-2w) == (w-1)^4(3+2w) with w^4=5; 3-2w>0 so both fourth roots are real positive")


# ----------------------------------------------------------------- registry
CHECKS = {
    "QNS-Q260": q260, "QNS-Q261a": q261a, "QNS-Q261b": q261b, "QNS-Q261c": q261c, "QNS-Q283": q283,
    "QNS-Q284": q284, "QNS-Q289i": q289i, "QNS-Q289ii": q289ii, "QNS-Q294": q294, "QNS-Q294b": q294b,
    "QNS-Q308ii": q308ii, "QNS-Q327": q327, "QNS-Qp325": qp325, "QNS-Q358": q358, "QNS-Q359": q359,
    "QNS-Q386": q386, "QNS-Q387": q387, "QNS-Q427": q427, "QNS-Q441": q441, "QNS-Q464": q464, "QNS-Q469": q469,
    "QNS-Q489": q489, "QNS-Q507": q507, "QNS-Q507a": q507a, "QNS-Q507b": q507b, "QNS-Q507c": q507c,
    "QNS-Q524i": q524i, "QNS-Q524ii": q524ii, "QNS-Q525i": q525i, "QNS-Q525ii": q525ii, "QNS-Q526": q526,
    "QNS-Q526b": q526b, "QNS-Q541": q541, "QNS-Q584": q584, "QNS-Q661": q661, "QNS-Q666": q666, "QNS-Q681": q681,
    "QNS-Q682": q682, "QNS-Q754": q754, "QNS-Q770i": q770i, "QNS-Q785": q785, "QNS-Q785b": q785b,
    "QNS-Q1076i": q1076i, "QNS-Q1076ii": q1076ii,
}

SEQUENCES = {
    "QNS-Q260": (q260_seq, 50),
    "QNS-Q289i": (q289_seq, 50),
    "QNS-Q327": (q327_seq, 8),
    "QNS-Qp325": (qp325_seq, 200),
    "QNS-Q358": (q358_seq, 200),
    "QNS-Q386": (q386_seq, 200),
    "QNS-Q387": (q387_seq, 200),
    "QNS-Q441": (q441_seq, 30),
    "QNS-Q464": (q464_seq, 200),
    "QNS-Q469": (q469_seq, 120),
    "QNS-Q489": (q489_seq, 120),
    "QNS-Q541": (q541_seq, 30),
    "QNS-Q681": (q681_seq, 120),
    "QNS-Q770i": (q770_seq, 200),
}

if __name__ == "__main__":
    import sys, time
    out = []
    for rid, fn in CHECKS.items():
        t0 = time.time()
        try:
            r = fn()
        except Exception as ex:  # report, do not hide
            r = {"holds": False, "tested": "exception", "detail": repr(ex)}
        r = {"id": rid, **r}
        out.append(r)
        print(json.dumps(r))
        sys.stdout.flush()
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w") as fh:
            json.dump(out, fh, indent=1)
