"""A(q) half of psi1 (Psi1 at odd m against N_A(15k+9)): Appell-Lerch parts cancel exactly.
G2'(q) := sum_k [Psi1(2k+1) - (-1)^k N_A(15k+9)] q^{2k+1} = AL1(q) + Yodd1(q) + q * U_{15,9}[A(-q)](q^2),
AL1 = q^-3 m(q^2,q^30,-1) - q^-1 m(q^8,q^30,-1). Same dissections as piece3_structure.py (n = 2 and n = 15, z' = -1)."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from lseries import L, mfun
from hm35 import hm35, al_series
K = int(sys.argv[1]) if len(sys.argv) > 1 else 40
T2 = 2*K + 1; TA = 15*K + 9
a1, t1 = hm35(1, 2, 30, -1, 0, -1, 0, 2, T2 + 10)
a2, t2 = hm35(1, 8, 30, -1, 0, -1, 0, 2, T2 + 10)
alPsi = [(ps, pe - 3, s, e, B, z, c) for (ps, pe, s, e, B, z, c) in a1] + [(-ps, pe - 1, s, e, B, z, c) for (ps, pe, s, e, B, z, c) in a2]
thPsi = L.mono(-3, 1, T2 + 10) * t1 - L.mono(-1, 1, T2 + 10) * t2
alM, thM = hm35(-1, 1, 4, 1, 2, -1, 0, 15, TA + 60)
keep = [t for t in alM if (t[1] - 9) % 15 == 0]
print("A side: Appell-Lerch terms kept by U_{15,9}:", len(keep), "of", len(alM), " (prefactor exponents", [t[1] for t in keep], ")")
alAside = [(-ps, 2*(pe - 9)//15 + 1, s, 2*e//15, 2*B//15, z, 2*c//15) for (ps, pe, s, e, B, z, c) in keep]
ALsum = al_series(alPsi + alAside, T2)
print("Appell-Lerch parts of Psi1 side + A side sum to exactly 0 through q^%d:" % T2, all(ALsum.coef(k) == 0 for k in range(-80, T2 + 1)))
print("  Psi1 side terms:", [(ps, pe, s, e, B) for (ps, pe, s, e, B, a, b) in alPsi])
print("  A side terms:   ", [(ps, pe, s, e, B) for (ps, pe, s, e, B, a, b) in alAside])
thAU = L.mono(1, 1, 2*K + 200) * (-thM).U(15, 9).sub_q(2)
import stageA as SA
from piece1_defs import build
from pf import series, neg_q
Y, Tt, sg = build(1)
yo = {}
for t in Y:
    for tt, sgn in ((t, 1), (neg_q(t), -1)):
        s = series(tt, T2 + 10)
        for i, x in enumerate(s):
            k = int(tt.e) + i
            if k <= T2 and x: yo[k] = yo.get(k, 0) + Fr(sgn) * x / 2
A_ = (-mfun(-1, 1, 4, 1, 2, TA + 30))
G2 = {2*k + 1: SA.Psi1.coef(2*k + 1) + A_.coef(15*k + 9) for k in range(0, K + 1)}
TH = {k: thPsi.coef(k) + thAU.coef(k) + yo.get(k, 0) for k in range(-80, T2 + 1)}
bad = [(k, G2.get(k, 0), TH[k]) for k in range(-80, T2 + 1) if (G2.get(k, 0) if k >= 0 else 0) != TH[k]]
print("G2' == theta part of the Psi1 side + odd part of Y1 + q U_{15,9}(theta part of A side) through q^%d:" % T2, not bad, bad[:4])
print("G2' coefficients / 4 integral:", all((Fr(G2[k]) / 4).denominator == 1 for k in G2))
