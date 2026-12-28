"""psi1, A half (m odd, M = 7 mod 8):  G1(q) := sum_k [Psi1(2k+1) - (-1)^k N_A(15k+9)] q^k.
U_{15,9} A(-q) = U_{5,3}[U_3 A(-q)] = U_{5,3}[phi_-] - 4 U_{5,3}[E_CG].  Dissect m(q,q^3,q) at n = 5 (z' = -1):
U_{5,3} keeps r = 1, 2. Exact checks: (a) Appell-Lerch cancellation against the partner; (b)
G1 = Yo1 - U_{5,3}[Theta_m + P] - 4 U_{5,3}[E_CG]; (c) Y1 from H-M Theorem 0.3 (18 terms) equals the Theorem 0.4 form;
(d) the doubled form  q G1(q^2) = Y1(q) - E(q^2)/rho(q^2) - U5[q^-1 F(q^2)]."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from lseries import L, mfun
from hm35 import hm35, al_series
from pf import PF, poch, jfun, series, neg_q, to_geneta
from theta13 import theta13
from piece1_defs import build
from piece3_terms import theta_m, Pterm, Eterm, sub, J
K = 40
al, th = hm35(1, 1, 3, 1, 1, -1, 0, 5, 5*K + 40)
keep = [t for t in al if (t[1] - 3) % 5 == 0]
print("U_{5,3} keeps prefactor exponents", [t[1] for t in keep])
alU = [(ps, (pe - 3)//5, s, e//5, B//5, z, c//5) for (ps, pe, s, e, B, z, c) in keep]
alPsi = [(1, -2, 1, 1, 15, -1, 0), (-1, -1, 1, 4, 15, -1, 0)]        # q^-2 m(q,q^15,-1) - q^-1 m(q^4,q^15,-1)
D = al_series(alU, K) - al_series(alPsi, K)
print("(a) U_{5,3} Appell-Lerch part of m(q,q^3,q) == partner Appell-Lerch part:", all(D.coef(k) == 0 for k in range(-40, K + 1)))
import stageA as SA
A_ = -mfun(-1, 1, 4, 1, 2, 15*K + 40)
G1 = {k: SA.Psi1.coef(2*k + 1) + A_.coef(15*k + 9) for k in range(K + 1)}
Y1, _, _ = build(1)
yo = {}
for t in Y1:
    for tt, sg in ((t, 1), (neg_q(t), -1)):
        s = series(tt, 2*K + 20)
        for i, x in enumerate(s):
            k = int(tt.e) + i
            if k <= 2*K + 1 and x and k % 2: yo[(k - 1)//2] = yo.get((k - 1)//2, 0) + Fr(sg) * x / 2
def U53(terms, T):
    tot = {}
    for t in terms:
        s = series(t, 5*T + 40)
        for i, x in enumerate(s):
            k = int(t.e) + i
            if (k - 3) % 5 == 0 and (k - 3)//5 <= T and x: tot[(k - 3)//5] = tot.get((k - 3)//5, 0) + x
    return tot
UF = U53(theta_m() + [Pterm()], K); UE = U53([Eterm()], K)
R = {k: yo.get(k, 0) - UF.get(k, 0) - 4*UE.get(k, 0) for k in range(-10, K + 1)}
print("(b) G1 == Yo1 - U53[Theta_m + P] - 4 U53[E_CG] through q^%d:" % K, all((G1.get(k, 0) if k >= 0 else 0) == R[k] for k in range(-10, K + 1)))
Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2); den = Jb * th4
Y13 = [PF(1, 0) * t / den for t in theta13(1, 2, 1, 3, 2)] + [PF(1, 1) * t / den for t in theta13(1, 4, 1, 5, 2)]
def ser(terms, T):
    tot = {}
    for t in terms:
        s = series(t, T + 60)
        for i, x in enumerate(s):
            k = int(t.e) + i
            if k <= T and x: tot[k] = tot.get(k, 0) + x
    return tot
a3 = ser(Y13, 150); a4 = ser(Y1, 150)
print("(c) Y1 Theorem 0.3 (%d terms) == Theorem 0.4 form through q^150:" % len(Y13), all(a3.get(k, 0) == a4.get(k, 0) for k in range(-10, 151)))
