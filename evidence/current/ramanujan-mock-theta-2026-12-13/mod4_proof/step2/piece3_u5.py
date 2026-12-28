"""A half of psi0 through U_5 of the sixth order phi_- (Chen-Garvan Lemma 3.7: U_3 A(-q) = phi_- - 4 E_CG exactly,
E_CG = q J1^2 J4^8 J6^2 / (J2^10 J3); H-M (5.30): phi_- = -m(q, q^3, q) - q J6^6 / (J2^2 J3^3)).
Dissect m(q, q^3, q) at n = 5 (H-M Theorem 2.5, z' = -1). U_5 keeps r = 0 and r = 3, giving
-m(q^7, q^15, -1) + q^-3 m(q^-2, q^15, -1) = -m(q^7, q^15, -1) + q^-1 m(q^2, q^15, -1)   by (2.2b),
the exact negative of the partner's Appell-Lerch part m(q^7,q^15,-1) - q^-1 m(q^2,q^15,-1).  So
  G(q) := sum_k [Psi0(2k) + (-1)^k N_A(15k)] q^k
        = Ye(q) - U_5[Theta_m] - U_5[q J6^6/(J2^2 J3^3)] - 4 U_5[E_CG]        (Ye: even part of Y0 at q^(1/2)).
Exact series checks."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from lseries import L, mfun, jfun
from hm35 import hm35, al_series
K = int(sys.argv[1]) if len(sys.argv) > 1 else 60
T5 = 5*K + 5
al, th = hm35(1, 1, 3, 1, 1, -1, 0, 5, T5 + 30)
keep = [t for t in al if t[1] % 5 == 0]
print("U5 keeps", len(keep), "of", len(al), "Appell-Lerch terms; prefactor exponents", [t[1] for t in keep])
assert all(t[3] % 5 == 0 and t[4] % 5 == 0 and t[6] % 5 == 0 for t in keep)
alU = [(ps, pe//5, s, e//5, B//5, z, c//5) for (ps, pe, s, e, B, z, c) in keep]
alPsi = [(1, 0, 1, 7, 15, -1, 0), (-1, -1, 1, 2, 15, -1, 0)]
S = al_series(alU + alPsi, K)
print("U5 Appell-Lerch part of m(q,q^3,q) equals the partner's Appell-Lerch part m(q^7,q^15,-1) - q^-1 m(q^2,q^15,-1):",
      all(S.coef(k) == 0 for k in range(-40, K + 1)) if False else None)
D = al_series(alU, K) - al_series(alPsi, K)
print("U5 AL part of m(q,q^3,q) minus partner AL part is 0 through q^%d:" % K, all(D.coef(k) == 0 for k in range(-40, K + 1)))
def etaq(spec, T):
    s = [0]*(T + 1); s[0] = 1
    for d, r in spec.items():
        for _ in range(abs(r)):
            m = d
            while m <= T:
                if r > 0:
                    for i in range(T, m - 1, -1): s[i] -= s[i - m]
                else:
                    for i in range(m, T + 1): s[i] += s[i - m]
                m += d
    return L(0, s, T)
P = L.mono(1, 1, T5) * etaq({6: 6, 2: -2, 3: -3}, T5)
E = L.mono(1, 1, T5) * etaq({6: 2, 4: 8, 1: 2, 3: -1, 2: -10}, T5)
# check CG Lemma 3.7 and H-M (5.30) on series
A_ = -mfun(-1, 1, 4, 1, 2, 3*T5 + 10)
phim = -mfun(1, 1, 3, 1, 1, T5) - P
print("Chen-Garvan (3.11) U3 A(-q) == phi_- - 4 E_CG through q^%d:" % T5, all(A_.coef(3*k) == phim.coef(k) - 4*E.coef(k) for k in range(0, T5 + 1)))
import stageA as SA
from piece1_defs import build
from pf import series, neg_q
Y, Tt, sg = build(0)
ye = {}
for t in Y:
    for tt in (t, neg_q(t)):
        s = series(tt, 2*K + 10)
        for i, x in enumerate(s):
            k = int(tt.e) + i
            if k <= 2*K and x and k % 2 == 0: ye[k//2] = ye.get(k//2, 0) + Fr(x, 2)
thU = th.U(5); PU = P.U(5); EU = E.U(5)
G = {k: SA.Psi0.coef(2*k) + A_.coef(15*k) for k in range(K + 1)}
R = {k: ye.get(k, 0) - thU.coef(k) - PU.coef(k) - 4*EU.coef(k) for k in range(-10, K + 1)}
bad = [(k, G.get(k, 0), R[k]) for k in range(-10, K + 1) if (G.get(k, 0) if k >= 0 else 0) != R[k]]
print("G == Ye - U5[Theta_m] - U5[q J6^6/(J2^2 J3^3)] - 4 U5[E_CG] through q^%d:" % K, not bad, bad[:4])
print("Ye coefficients:", [ye.get(k, 0) for k in range(0, 16)])
from prodexp import prod_exponents, period
def show(name, seq):
    i0 = next(i for i, x in enumerate(seq) if x)
    c, b = prod_exponents([Fr(x) for x in seq[i0:]], min(60, len(seq) - i0 - 1))
    bb = [int(x) if Fr(x).denominator == 1 else x for x in b[:40]]
    print(name, ": q^%d *" % i0, c, "* prod, exponents", bb, "period", period(b))
show("2 Ye", [2*ye.get(k, 0) for k in range(K + 1)])
show("U5[Theta_m]", [thU.coef(k) for k in range(K + 1)])
show("U5[P]", [PU.coef(k) for k in range(K + 1)])
show("U5[Theta_m + P]", [thU.coef(k) + PU.coef(k) for k in range(K + 1)])
show("G + 4 U5 E_CG", [G[k] + 4*EU.coef(k) for k in range(K + 1)])
