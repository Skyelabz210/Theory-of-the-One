"""Hickerson-Mortenson theta_{a,b,c} for a = c = 2, b = 8 (their Theorem 0.4), as a list of PF terms."""
import sys; sys.path.insert(0, '.')
from pf import *
def theta282(ex, ax, ey, ay):
    """x = ex q^ax, y = ey q^ay."""
    a, b, c = 2, 8, 2
    A = b*b//a - c; Bc = b*b//c - a; K = b*(b*b//(a*c) - 1); b2a = b*b//a; big = b2a*(b*b//(a*c) - 1); s192 = b**3*(b-a)//(2*a*a*c)
    Cba = (b//a)*(b//a-1)//2; Cbc = (b//c)*(b//c-1)//2
    terms = []
    def C2(n): return n*(n-1)//2
    for d in range(b//c):
        for e in range(b//a):
            for f in range(b//a):
                t = PF(1, A*C2(d+2) + Bc*C2(e+f+2) + a*C2(f))   # C(d+1,2) = (d+1)d/2 = C2(d+1)... fixed below
                t = PF(1, A*(d+1)*d//2 + Bc*(e+f+1)*(e+f)//2 + a*f*(f-1)//2)
                j1 = jfun(ey, A*(d+1) + b*f + ay, b2a)
                # (-x)^f
                mx = PF((-ex)**f, ax*f)
                # j(q^{K(e+f+1) - A(d+1) + s192} (-x)^{b/a} y^{-1}; q^big)
                e2 = ((-ex)**(b//a)) * ey            # ey^-1 == ey for signs
                j2 = jfun(e2, K*(e+f+1) - A*(d+1) + s192 + ax*(b//a) - ay, big)
                J3 = poch(K, K, 3)
                e3 = ((-ex)**(1 - b//a % 2 if False else 1)) # placeholder (recomputed below)
                # j(q^{Bc(e+1) + A(d+1) - c C(b/c,2) - a C(b/a,2)} (-x)^{1-b/a} (-y)^{1-b/c}; q^K)
                sx = (-ex)**((1 - b//a) % 2); sy = (-ey)**((1 - b//c) % 2)
                j3 = jfun(sx*sy, Bc*(e+1) + A*(d+1) - c*Cbc - a*Cba + ax*(1 - b//a) + ay*(1 - b//c), K)
                # denominators j(q^{Bc(e+1) - c C(b/c,2)} (-x)(-y)^{-b/c}; q^K) and j(q^{A(d+1) - a C(b/a,2)} (-x)^{-b/a} (-y); q^K)
                d1 = jfun((-ex)*((-ey)**((b//c) % 2)), Bc*(e+1) - c*Cbc + ax - ay*(b//c), K)
                d2 = jfun(((-ex)**((b//a) % 2))*(-ey), A*(d+1) - a*Cba - ax*(b//a) + ay, K)
                if d1 is None or d2 is None: raise ZeroDivisionError((d, e, f))
                if j1 is None or j2 is None or j3 is None: continue
                terms.append(t * j1 * mx * j2 * J3 * j3 / (d1 * d2))
    return terms
