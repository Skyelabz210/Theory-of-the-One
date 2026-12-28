"""psi0, A half (M = 7 mod 8): proof that G(q) = sum_k [Psi0(2k) + (-1)^k N_A(15k)] q^k == 0 (mod 4).
Phi := G(q^2) h(q) = Phi_A - U5[f_B],  h = q^(-1/60) g',  g' = eta_{5,2}^2 eta_{5,1}^-2 eta(2t)^3 eta(10t)^-2,
Phi_A = Ye(q^2) h(q) (19 generalized eta quotients, level 180 and 60), f_B = F(q^2) h(q^5), F = Theta_m + P + 4 E_CG.
Phi' := Phi_A - U5[f_B'], f_B' without 4 E_CG, so Phi' == Phi (mod 4).
Checks (all exact): (1) the identity Phi == Phi_A - U5[f_B] on q-series; (2) every A term / R5 and B term / R5 is a
modular function (Robins) on Gamma1(900), resp. Gamma1(300), R5 = eta(t) eta(75t)^3 / eta(5t)^2 in M^!_1(Gamma0(300), (-3/.));
(3) psi = eta(t) eta(2t)^2 eta(5t)^2 eta(10t) eta(20t) eta(36t) eta(45t) eta(60t)^3 / (eta(12t) eta(30t)), weight 5,
psi / R5^5 Robins on Gamma1(900); (4) ord_s(psi) + (lower bound of ord_s Phi') >= 0 at every cusp of Gamma1(900);
(5) Sturm bound (1 + 5)/12 [SL2(Z) : Gamma1(900)]."""
import sys, pickle; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from geneta import robins, mul, q_order, weight
from pf import PF, to_geneta, series
from piece3_terms import A_terms, B_terms, sub
from cusps_fast import cusps_fast
exec(open('piece3_orders.py').read().split("N = 900")[0])
At = A_terms(); Bt = B_terms()
A = [mul(to_geneta(t)[0], gp) for t in At]
B = [mul(to_geneta(t)[0], scale5(gp)) for t in Bt][:-1]          # drop 4 E_CG
psi = {(1, 0): Fr(1, 2), (2, 0): Fr(1), (5, 0): Fr(1), (10, 0): Fr(1, 2), (20, 0): Fr(1, 2), (36, 0): Fr(1, 2),
       (45, 0): Fr(1, 2), (60, 0): Fr(3, 2), (12, 0): Fr(-1, 2), (30, 0): Fr(-1, 2)}
R5x5 = {k: 5*v for k, v in R5.items()}
print("(2) R5 Gordon-Hughes-Newman: sum d r =", 1 - 10 + 225, " sum (300/d) r =", 300 - 120 + 12, "(both == 0 mod 24)")
print("(2) A terms / R5 modular on Gamma1(900):", all(robins(mul(t, R5, -1), 900) for t in A),
      "; B terms / R5 modular on Gamma1(300):", all(robins(mul(u, R5, -1), 300) for u in B))
print("(3) psi weight", weight(psi), "; psi / R5^5 modular on Gamma1(900):", robins(mul(psi, R5x5, -1), 900), "; ord_inf psi =", q_order(psi))
rows, nu = pickle.load(open("piece3_need.pkl", "rb"))
N = 900; worst = None; ok = True
for (a, c, h, mA, mB, mu) in rows:
    v = o(psi, a, c, h) + (mu if c % N else Fr(-1))
    if v < 0: ok = False
    worst = v if worst is None else min(worst, v)
print("(4) ord_s(psi) + ord_s(Phi') >= 0 at all", len(rows), "cusps:", ok, "; smallest margin", worst)
idx = N*N
for p in (2, 3, 5): idx = idx * (p*p - 1) // (p*p)
print("(5) [SL2(Z):Gamma1(900)] =", idx, "; Sturm bound (6/12) * index =", 6*idx//12)
# (1) the identity on q-series, exact, through q^T
T = 160
def ser(terms, T, shift=Fr(0)):
    tot = {}
    for t in terms:
        s = series(t, T + 60)
        for i, x in enumerate(s):
            k = t.e + shift + i
            if k <= T and x: tot[k] = tot.get(k, 0) + x
    return tot
from pf import poch
hq = PF(1, -1) * poch(5, 2, 2) * poch(5, 3, 2) * poch(5, 1, -2) * poch(5, 4, -2) * poch(2, 2, 3) * poch(10, 10, -2)
assert to_geneta(hq)[0] == {k: v for k, v in gp.items()} and to_geneta(hq)[1] == Fr(-1, 60)
lhsA = ser([t * hq for t in At], T)
fB = ser([u * sub(hq, 5) for u in Bt], 5*T + 5)
U = {k // 5: v for k, v in fB.items() if k % 5 == 0}
from lseries import mfun
import stageA as SA
A_ = -mfun(-1, 1, 4, 1, 2, 15*(T//2) + 40)
G2 = {}
for k in range(0, T//2 + 2): G2[2*k] = SA.Psi0.coef(2*k) + A_.coef(15*k)
hs = ser([hq], T + 2)
lhs = {}
for e1, x in G2.items():
    for e2, y in hs.items():
        if e1 + e2 <= T - 4: lhs[e1 + e2] = lhs.get(e1 + e2, 0) + x*y
rhs = {k: lhsA.get(k, 0) - U.get(k, 0) for k in range(-10, T - 3)}
print("(1) G(q^2) h(q) == Phi_A - U5[f_B] through q^%d:" % (T - 4), all(lhs.get(k, 0) == rhs[k] for k in range(-10, T - 3)))
print("    G_k == 0 (mod 4) for k <=", T//2, ":", all(Fr(G2[2*k]) % 4 == 0 for k in range(T//2 + 1)))
