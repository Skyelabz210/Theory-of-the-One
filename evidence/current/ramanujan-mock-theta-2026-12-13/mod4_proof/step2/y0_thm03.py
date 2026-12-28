"""Y0 (theta part of Psi0) from H-M Theorem 0.3 with f_{2,8,2}(x,y,q) = f_{1,4,1}(x,y,q^2):
Y0 = -(q^2 theta_{1,3}(q^5,q^6;q^2) + q theta_{1,3}(q^8,q^3;q^2)) / (Jbar_{0,30} theta4). Compare with the Theorem 0.4 form."""
import sys; sys.path.insert(0, '.')
from pf import PF, poch, jfun, series, to_geneta
from theta13 import theta13
from piece1_defs import build
T = 200
Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2)
den = Jb * th4
Y3 = [PF(-1, 2) * t / den for t in theta13(1, 5, 1, 6, 2)] + [PF(-1, 1) * t / den for t in theta13(1, 8, 1, 3, 2)]
def ser(terms):
    tot = {}
    for t in terms:
        s = series(t, T + 40)
        for i, x in enumerate(s):
            k = int(t.e) + i
            if k <= T and x: tot[k] = tot.get(k, 0) + x
    return tot
a = ser(Y3); Y4, _, _ = build(0); b = ser(Y4)
print("terms:", len(Y3), "; Theorem 0.3 theta part == Theorem 0.4 theta part through q^%d:" % T,
      all(a.get(k, 0) == b.get(k, 0) for k in range(-10, T + 1)))
lev = 1
from math import gcd
for t in Y3:
    g, s = to_geneta(t)
    for (d, gg) in g: lev = lev*d//gcd(lev, d)
print("lcm of eta levels in the Theorem 0.3 form:", lev)
