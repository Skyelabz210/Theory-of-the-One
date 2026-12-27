"""A(q) half of psi0 (Psi0 at even m against N_A(15k)): the Appell-Lerch parts cancel exactly.
G2(q) := sum_k [Psi0(2k) + (-1)^k N_A(15k)] q^{2k} = AL0(q) + Yeven(q) + U15[A(-q)](q^2),
AL0 = m(q^14,q^30,-1) - q^-2 m(q^4,q^30,-1)  (Hickerson-Mortenson Thm 0.4 for psi0),
A(-q) = -m(-q, q^4, q^2)                       (Hickerson-Mortenson (4.1) at q -> -q).
Dissect AL0 with n = 2 and A(-q) with n = 15 (H-M Theorem 2.5, z' = -1). Exact series checks."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from lseries import L, mfun
from hm35 import hm35, al_series
K = int(sys.argv[1]) if len(sys.argv) > 1 else 40
T2 = 2*K                    # G2 exponents
TA = 15*K                   # A(-q) exponents needed
# Psi side
alA, thA = hm35(1, 14, 30, -1, 0, -1, 0, 2, T2 + 10)
alB, thB = hm35(1, 4, 30, -1, 0, -1, 0, 2, T2 + 10)
alPsi = alA + [(-ps, pe - 2, as_, ae, BB, szp, cp) for (ps, pe, as_, ae, BB, szp, cp) in alB]
thPsi = thA - L.mono(-2, 1, T2 + 10) * thB
# A side: A(-q) = -m(-q, q^4, q^2), n = 15
alM, thM = hm35(-1, 1, 4, 1, 2, -1, 0, 15, TA + 60)
keep = [t for t in alM if t[1] % 15 == 0]
print("A side: Appell-Lerch terms kept by U15:", len(keep), "of", len(alM), " (prefactor exponents", [t[1] for t in keep], ")")
# U15 then q -> q^2 on an AL term  pre*q^pe*m(as q^ae, q^BB, szp q^cp): exponents all divisible by 15 when ae, BB, cp are
assert all(t[3] % 15 == 0 and t[4] % 15 == 0 and t[6] % 15 == 0 for t in alM)
alAside = [(-ps, 2*pe//15, as_, 2*ae//15, 2*BB//15, szp, 2*cp//15) for (ps, pe, as_, ae, BB, szp, cp) in keep]
ALsum = al_series(alPsi + alAside, T2)
print("Appell-Lerch parts of Psi side + A side sum to exactly 0 through q^%d:" % T2, all(ALsum.coef(k) == 0 for k in range(-80, T2 + 1)))
print("  Psi side terms:", [(ps, pe, as_, ae, BB) for (ps, pe, as_, ae, BB, a, b) in alPsi])
print("  A side terms:  ", [(ps, pe, as_, ae, BB) for (ps, pe, as_, ae, BB, a, b) in alAside])
# theta parts
thAU = (-thM).U(15).sub_q(2)
# compare with G2 directly
import stageA as SA
from piece1_defs import build
from pf import series, neg_q, PF
Y, Tt, sg = build(0)
ye = {}
for t in Y:
    for tt in (t, neg_q(t)):
        s = series(tt, T2 + 10)
        for i, x in enumerate(s):
            k = int(tt.e) + i
            if k <= T2 and x: ye[k] = ye.get(k, 0) + Fr(x, 2)
A_ = (-mfun(-1, 1, 4, 1, 2, TA + 30))
G2 = {2*k: SA.Psi0.coef(2*k) + A_.coef(15*k) for k in range(0, K + 1)}
TH = {k: thPsi.coef(k) + thAU.coef(k) + ye.get(k, 0) for k in range(-80, T2 + 1)}
print("G2 == theta part of the Psi side + even part of Y0 + U15(theta part of A side) through q^%d:" % T2,
      all(G2.get(k, 0) == TH[k] for k in range(-80, T2 + 1) if k >= 0) and all(TH[k] == 0 for k in range(-80, 0)))
from fractions import Fraction as Fr
bad = [(k, G2.get(k, 0), TH[k]) for k in range(-80, T2 + 1) if (G2.get(k, 0) if k >= 0 else 0) != TH[k]]
print("mismatches (k, G2, theta sum):", bad[:8])
print("G2 coefficients / 4 integral:", all((Fr(G2[k]) / 4).denominator == 1 for k in G2), [G2[k] for k in sorted(G2)][:12])
