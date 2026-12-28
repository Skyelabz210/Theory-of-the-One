import sys, pickle, time; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from geneta import P2
from cusps_fast import cusps_fast
N = int(sys.argv[1]) if len(sys.argv) > 1 else 960
WHICH = int(sys.argv[2]) if len(sys.argv) > 2 else 0
ratios, gT, sT = pickle.load(open("piece1_ratios_psi%d.pkl" % WHICH if WHICH else "piece1_ratios.pkl", "rb"))
cusps = cusps_fast(N)
t0 = time.time()
B = Fr(0); worst = []
inf_orders = []
for (a, c, h) in cusps:
    pre = {}
    m = Fr(0)
    isinf = (c % N == 0)
    for coef, r in ratios:
        o = h * sum(e * Fr(gcd(d, c)**2, 2*d) * P2(Fr(a*g, gcd(d, c))) for (d, g), e in r.items())
        if isinf: inf_orders.append(o)
        m = min(m, o)
    if not isinf:
        B += -m
        worst.append((-m, a, c, h))
worst.sort(reverse=True)
print("N =", N, "cusps", len(cusps), "time", round(time.time()-t0), "s")
print("orders of the ratios at infinity: min", min(inf_orders), "max", max(inf_orders))
print("pole bound B (sum over cusps other than infinity of the deepest pole) =", B)
print("largest poles:", worst[:6])
