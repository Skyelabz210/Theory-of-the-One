"""Exact truncated Laurent series in q (Fractions / ints), with the Appell-Lerch sum m(x, q^B, z) and
j(x; q^B) of Hickerson-Mortenson for x, z = sign * q^a. No floats anywhere."""
from fractions import Fraction
class L:
    __slots__ = ("lo", "c", "T")
    def __init__(self, lo, c, T):  # c[i] = coefficient of q^(lo+i), valid through q^T
        self.lo, self.c, self.T = lo, list(c), T
        self._trim()
    def _trim(self):
        n = self.T - self.lo + 1
        if n < 0: self.c = []; return
        self.c = self.c[:n] + [0]*max(0, n - len(self.c))
    @staticmethod
    def mono(e, coef, T): return L(e, [coef], T)
    def coef(self, e):
        i = e - self.lo
        return self.c[i] if 0 <= i < len(self.c) else 0
    def __add__(self, o):
        if not isinstance(o, L): o = L(0, [o], self.T)
        T = min(self.T, o.T); lo = min(self.lo, o.lo)
        return L(lo, [self.coef(e) + o.coef(e) for e in range(lo, T+1)], T)
    __radd__ = __add__
    def __neg__(self): return L(self.lo, [-x for x in self.c], self.T)
    def __sub__(self, o): return self + (-o if isinstance(o, L) else -o)
    def __rsub__(self, o): return (-self) + o
    def __mul__(self, o):
        if not isinstance(o, L): return L(self.lo, [x*o for x in self.c], self.T)
        lo = self.lo + o.lo
        # precision: valid through min(self.T + o.lo, o.T + self.lo)
        T = min(self.T + o.lo, o.T + self.lo)
        n = T - lo + 1
        if n <= 0: return L(lo, [], T)
        out = [0]*n
        oc = [(j, y) for j, y in enumerate(o.c) if y]
        for i, x in enumerate(self.c):
            if not x or i >= n: continue
            for j, y in oc:
                if i + j >= n: break
                out[i+j] += x*y
        return L(lo, out, T)
    __rmul__ = __mul__
    def valuation(self):
        for i, x in enumerate(self.c):
            if x: return self.lo + i
        return None
    def inv(self):
        v = self.valuation(); i0 = v - self.lo; a0 = self.c[i0]
        b = self.c[i0:]                       # series starting at q^v
        prec = self.T - v                     # relative precision
        out = [Fraction(0)]*(prec+1)
        out[0] = Fraction(1, 1) / a0
        for k in range(1, prec+1):
            s = Fraction(0)
            for j in range(1, min(k, len(b)-1)+1):
                if b[j]: s += b[j]*out[k-j]
            out[k] = -s / a0
        return L(-v, out, -v + prec - 2*v + v) if False else L(-v, out, prec - v)
    def __truediv__(self, o):
        if not isinstance(o, L): return L(self.lo, [Fraction(x)/o for x in self.c], self.T)
        return self * o.inv()
    def sub_q(self, k):            # q -> q^k  (k >= 1)
        out = {}
        return L(self.lo*k, [self.c[i//k] if i % k == 0 else 0 for i in range((len(self.c)-1)*k+1)], self.T*k)
    def neg_q(self): return L(self.lo, [x if (self.lo+i) % 2 == 0 else -x for i, x in enumerate(self.c)], self.T)
    def U(self, n, r=0):           # sum a(n k + r) q^k
        ks = range(-((-(self.lo - r))//n), (self.T - r)//n + 1)
        ks = list(ks)
        if not ks: return L(0, [], -1)
        return L(ks[0], [self.coef(n*k + r) for k in ks], ks[-1])
    def intlist(self, e0, e1): return [self.coef(e) for e in range(e0, e1+1)]

def jfun(sx, a, B, T):
    """j(x; q^B) = sum_n (-1)^n q^(B n(n-1)/2) x^n with x = sx q^a."""
    terms = {}
    n = 0
    lo_seen = None
    for n in range(-400, 401):
        e = B*n*(n-1)//2 + a*n
        if e > T: continue
        terms[e] = terms.get(e, 0) + (-1)**(n % 2) * (sx**(n % 2) if sx in (1, -1) else sx**n)
    lo = min(terms) if terms else 0
    return L(lo, [terms.get(e, 0) for e in range(lo, T+1)], T)

def mfun(sx, a, B, sz, c, T, R=400):
    """Hickerson-Mortenson m(x, q^B, z) = (1/j(z; q^B)) sum_r (-1)^r q^(B r(r-1)/2) z^r / (1 - q^(B(r-1)) x z),
    x = sx q^a, z = sz q^c. Exact. T = truncation; extra precision is taken internally."""
    TT = T + 4*B + abs(c)*2 + abs(a)*2 + 200
    num = {}
    s = sx*sz
    for r in range(-R, R+1):
        base = B*r*(r-1)//2 + c*r
        sg = (-1)**(r % 2) * (sz**(r % 2))
        er = B*(r-1) + a + c
        if er == 0: raise ZeroDivisionError("pole")
        if er > 0:
            k = 0
            while base + k*er <= TT:
                num[base + k*er] = num.get(base + k*er, 0) + sg * (s**(k % 2))
                k += 1
                if k > 100000: break
        else:
            k = 1
            while base - k*er <= TT:
                num[base - k*er] = num.get(base - k*er, 0) - sg * (s**(k % 2))
                k += 1
    lo = min(num)
    N = L(lo, [num.get(e, 0) for e in range(lo, TT+1)], TT)
    J = jfun(sz, c, B, TT)
    res = N / J
    return L(res.lo, res.c[:T - res.lo + 1], T)
