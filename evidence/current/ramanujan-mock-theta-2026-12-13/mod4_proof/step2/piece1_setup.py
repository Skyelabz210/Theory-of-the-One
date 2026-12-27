import sys; sys.path.insert(0, '.')
from pf import *; from theta282 import theta282; from geneta import robins, weight, P2
from fractions import Fraction as Fr
from math import gcd
Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2)
den = Jb * Jb * th4
Yq = [PF(1, 2) * t / den for t in theta282(1, 5, 1, 6)] + [PF(1, 1) * t / den for t in theta282(1, 8, 1, 3)]
Ym = [neg_q(t) * PF(-1, 0) for t in Yq]
T0 = PF(-2, 1) * poch(4, 4, 3) * poch(6, 6, 2) * poch(10, 10, 1) * poch(2, 2, -4) * poch(12, 12, -1) \
     * poch(10, 2) * poch(10, 8) * poch(10, 4, -1) * poch(10, 6, -1)
gT, sT = to_geneta(T0)
print("terms:", len(Yq), "+", len(Ym), "; target offset", sT, "weight", weight(gT))
ratios = []
bad = 0
lev = 1
for t in Yq + Ym:
    g, s = to_geneta(t)
    if g is None: print("unpaired factors"); bad += 1; continue
    if s != sT: bad += 1; print("offset mismatch", s, sT); continue
    r = {k: g.get(k, 0) - gT.get(k, 0) for k in set(g) | set(gT)}; r = {k: v for k, v in r.items() if v}
    ratios.append((t.c / T0.c, r))
    for (d, gg) in r: lev = lev * d // gcd(lev, d)
print("offset/pairing failures:", bad, "; lcm of eta levels:", lev, "; weights of ratios:", set(weight(r) for c, r in ratios))
for N in (lev, 2*lev, 3*lev, 4*lev):
    print("N =", N, "all ratios satisfy Robins:", all(robins(r, N) for c, r in ratios))
import pickle; pickle.dump((ratios, gT, sT), open("piece1_ratios.pkl", "wb"))
