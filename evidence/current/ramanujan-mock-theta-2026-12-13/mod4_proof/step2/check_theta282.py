import sys; sys.path.insert(0, '.')
from pf import *; from theta282 import theta282; from lseries import mfun, jfun as jser, L as LS
from fractions import Fraction as Fr
T = 80
def to_series(terms, T, shift=0):
    tot = {}
    for t in terms:
        s = series(t, T + 200)
        e = t.e + shift
        assert e.denominator == 1
        for i, x in enumerate(s):
            k = int(e) + i
            if k <= T and x: tot[k] = tot.get(k, 0) + x
    return tot
def f282(ax, ay, T):
    d = {}
    for a in range(-100, 101):
        for b in range(-100, 101):
            if (a >= 0) != (b >= 0): continue
            ee = a*a - a + 8*a*b + b*b - b + ax*a + ay*b
            if ee > T: continue
            d[ee] = d.get(ee, 0) + (1 if a >= 0 else -1) * (-1)**((a+b) % 2)
    return d
for (ax, ay) in ((5, 6), (8, 3)):
    th = to_series(theta282(1, ax, 1, ay), T)
    Jb = series(jfun(-1, 0, 30), T+1)            # Jbar_{0,30} = j(-1; q^30)
    # h_{2,8,2}(x,y,q,-1,-1) = j(x;q^2) m(q^18 y x^-4, q^30, -1) + j(y;q^2) m(q^18 x y^-4, q^30, -1)
    from lseries import L
    h = LS(0, [0], T)
    jx = jser(1, ax, 2, T); jy = jser(1, ay, 2, T)
    h = jx * mfun(1, 18 + ay - 4*ax, 30, -1, 0, T) + jy * mfun(1, 18 + ax - 4*ay, 30, -1, 0, T)
    f = f282(ax, ay, T)
    # check f == h - theta / Jbar^2  <=>  (h - f) * Jbar^2 == theta
    hf = h - LS(min(f), [f.get(k, 0) for k in range(min(f), T+1)], T)
    Jb2 = LS(0, Jb, T) * LS(0, Jb, T)
    lhs = hf * Jb2
    ok = all(lhs.coef(k) == th.get(k, 0) for k in range(0, T - 40))
    print(f"x=q^{ax}, y=q^{ay}: f = h - theta/Jbar_(0,30)^2 holds to q^{T-40}:", ok)
