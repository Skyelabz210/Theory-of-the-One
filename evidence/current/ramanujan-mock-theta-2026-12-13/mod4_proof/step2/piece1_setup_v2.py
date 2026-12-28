import sys; sys.path.insert(0, '.')
from pf import *; from geneta import robins, weight, P2
from piece1_defs import build
WHICH = int(sys.argv[1])
from fractions import Fraction as Fr
from math import gcd
Yq, T0, SIGN = build(WHICH)
Ym = [neg_q(t) * PF(SIGN, 0) for t in Yq]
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
import pickle; pickle.dump((ratios, gT, sT), open("piece1_ratios_psi%d.pkl" % WHICH, "wb"))
