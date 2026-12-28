"""Pochhammer forms: c * q^e * prod (q^u; q^v)_inf^p over keys (v, u), 1 <= u <= v. Exact (Fraction coefficient c)."""
from fractions import Fraction as Fr
class PF:
    def __init__(self, c=1, e=0, fac=None): self.c, self.e, self.fac = Fr(c), Fr(e), dict(fac or {})
    def __mul__(self, o):
        f = dict(self.fac)
        for k, p in o.fac.items(): f[k] = f.get(k, 0) + p
        return PF(self.c*o.c, self.e+o.e, {k: p for k, p in f.items() if p})
    def inv(self): return PF(1/self.c, -self.e, {k: -p for k, p in self.fac.items()})
    def __truediv__(self, o): return self * o.inv()
def poch(v, u, p=1):
    u %= v
    if u == 0: u = v
    return PF(1, 0, {(v, u): p})
def jfun(eps, u, v):
    """j(eps q^u; q^v) as PF (or None if it is 0). eps = +-1, u, v integers, v > 0."""
    n, u0 = divmod(u, v)
    # j(q^{nv} X; q^v) = (-1)^n q^{-v C(n,2)} X^{-n} j(X; q^v),  X = eps q^{u0}
    pre = PF((-1)**(n % 2) * (eps**(n % 2) if eps in (1, -1) else 1), -v*n*(n-1)//2 - u0*n)
    if u0 == 0:
        if eps == 1: return None
        core = PF(2, 0, {(2*v, 2*v): 2, (v, v): -1})                   # j(-1;q^v) = 2 (-q^v;q^v)^2 (q^v;q^v)
    elif eps == 1:
        core = poch(v, u0) * poch(v, v-u0) * poch(v, v)
    else:
        core = poch(2*v, 2*u0) * poch(2*v, 2*v-2*u0) * poch(v, u0, -1) * poch(v, v-u0, -1) * poch(v, v)
    return pre * core
def neg_q(pf):
    """substitute q -> -q."""
    out = PF(pf.c * (-1)**int(pf.e % 2) if pf.e.denominator == 1 else None, pf.e, {})
    for (v, u), p in pf.fac.items():
        if v % 2 == 0:
            if u % 2 == 0: out = out * poch(v, u, p)
            else: out = out * poch(2*v, 2*u, p) * poch(v, u, -p)
        else:
            # n == u (mod v): n == u (mod 2v) and n == u+v (mod 2v); the even one stays, the odd one n gives (1+q^n)
            for w in (u, u + v):
                if w % 2 == 0: out = out * poch(2*v, w, p)
                else: out = out * poch(4*v, 2*w, p) * poch(2*v, w, -p)
    return out
def to_geneta(pf):
    """Return (dict {(d,g): r} in Robins' notation, q-shift s) with pf = c * q^s * prod eta_{d,g}^r."""
    from geneta import P2
    by = {}
    for (v, u), p in pf.fac.items(): by.setdefault(v, {})[u] = p
    g = {}
    for v, dd in by.items():
        for u, p in dd.items():
            if u == v: g[(v, 0)] = g.get((v, 0), 0) + Fr(p, 2)
            elif 2*u == v:
                g[(v, u)] = g.get((v, u), 0) + Fr(p, 2)     # eta_{v,v/2} = q^.. (q^{v/2}; q^v)^2
            elif u < v - u:
                if dd.get(v - u, 0) != p: return None, None
                g[(v, u)] = g.get((v, u), 0) + p
    g = {k: r for k, r in g.items() if r}
    qo = sum(Fr(d, 2)*P2(Fr(gg, d))*r for (d, gg), r in g.items())
    return g, pf.e - qo
def series(pf, L):
    """exact coefficient list of pf (requires integral e >= 0 handled by caller), length L, of prod part times c."""
    s = [0]*L; s[0] = 1
    for (v, u), p in sorted(pf.fac.items()):
        m = u
        while m < L:
            if p > 0:
                for _ in range(p):
                    for i in range(L-1, m-1, -1): s[i] -= s[i-m]
            else:
                for _ in range(-p):
                    for i in range(m, L): s[i] += s[i-m]
            m += v
    return [pf.c * x for x in s]
