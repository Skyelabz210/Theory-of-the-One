"""Hickerson-Mortenson Theorem 0.3 theta part for n = 1, p = 3 (f_{1,4,1}), as PF terms. Base q (caller substitutes).
theta_{1,3}(x,y,q) = sum_{r,s=0}^{2} q^{C(r,2) + 4 r (s+1) + C(s+1,2)} (-x)^r (-y)^{s+1} J_45^3
   j(-q^{3(s-r)} x/y; q^9) j(q^{15(r+s)+12} x^3 y^3; q^45) / ( j(q^{15r+6} (-y)^4/(-x); q^45) j(q^{15s+6} (-x)^4/(-y); q^45) ).
x = ex q^ax, y = ey q^ay, with a base scale B (q -> q^B)."""
import sys; sys.path.insert(0, '.')
from pf import PF, poch, jfun
def C2(n): return n*(n-1)//2
def theta13(ex, ax, ey, ay, B=1):
    out = []
    for r in range(3):
        for s in range(3):
            t = PF((-ex)**r * (-ey)**(s+1), B*(C2(r) + 4*r*(s+1) + C2(s+1)) + ax*r + ay*(s+1))
            t = t * poch(45*B, 45*B, 3)
            j1 = jfun(-ex*ey, B*3*(s-r) + ax - ay, 9*B)
            j2 = jfun(ex**3 * ey**3, B*(15*(r+s) + 12) + 3*ax + 3*ay, 45*B)
            d1 = jfun((-ey)**4 * (-ex), B*(15*r + 6) + 4*ay - ax, 45*B)
            d2 = jfun((-ex)**4 * (-ey), B*(15*s + 6) + 4*ax - ay, 45*B)
            if d1 is None or d2 is None: raise ZeroDivisionError((r, s))
            if j1 is None or j2 is None: continue
            out.append(t * j1 * j2 / (d1 * d2))
    return out
