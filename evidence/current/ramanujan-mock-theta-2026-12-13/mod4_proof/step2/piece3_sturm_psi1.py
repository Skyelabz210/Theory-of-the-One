"""psi1, A half (m odd, M = 7 mod 8): proof that G1(q) = sum_k [Psi1(2k+1) - (-1)^k N_A(15k+9)] q^k == 0 (mod 4).
Phi1 := q G1(q^2) h1(q) = Phi1_A - U5[f1_B], h1 = q^(11/60) g1', g1' = eta_{5,2}^3 eta_{5,1}^-3 eta(2t)^3 eta(10t)^-2,
Phi1_A = (Y1(q) - E(q^2)/rho(q^2)) h1(q), f1_B = q^-1 F(q^2) h1(q^5).  psi1 = eta(2t)^2 eta(4t) eta(5t)^3 eta(6t)^2 eta(10t)
eta(18t)^2 eta(30t) eta(60t) / (eta(3t) eta(12t) eta(36t)), weight 5. Same checks (1)-(5) as piece3_sturm_psi0.py."""
import sys, pickle; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from geneta import robins, mul, q_order, weight
from pf import PF, poch, to_geneta, series
from piece3_terms import sub
from piece3_terms1 import A1_terms, B1_terms
exec(open('piece3_need1.py').read().split("N = 900")[0])
At = A1_terms(); Bt = B1_terms()
psi = {(d, 0): Fr(r, 2) for d, r in {2: 2, 3: -1, 4: 1, 5: 3, 6: 2, 10: 1, 12: -1, 18: 2, 30: 1, 36: -1, 60: 1}.items()}
R5x5 = {k: 5*v for k, v in R5.items()}
print("(2) A1 terms / R5 modular on Gamma1(900):", all(robins(mul(t, R5, -1), 900) for t in A),
      "; B1 terms / R5 modular on Gamma1(300):", all(robins(mul(u, R5, -1), 300) for u in B))
print("(3) psi1 weight", weight(psi), "; psi1 / R5^5 modular on Gamma1(900):", robins(mul(psi, R5x5, -1), 900), "; ord_inf psi1 =", q_order(psi))
rows, nu = pickle.load(open("piece3_need1.pkl", "rb"))
N = 900; ok = True; worst = None
for (a, c, h, mA, mB, mu) in rows:
    v = o(psi, a, c, h) + (mu if c % N else Fr(0))
    ok = ok and v >= 0; worst = v if worst is None else min(worst, v)
print("(4) ord_s(psi1) + ord_s(Phi1') >= 0 at all", len(rows), "cusps:", ok, "; smallest margin", worst)
idx = N*N
for p in (2, 3, 5): idx = idx * (p*p - 1) // (p*p)
print("(5) Sturm bound (6/12) [SL2(Z):Gamma1(900)] =", 6*idx//12)
T = 160
def ser(terms, T):
    tot = {}
    for t in terms:
        s = series(t, T + 60)
        for i, x in enumerate(s):
            k = int(t.e) + i
            if k <= T and x: tot[k] = tot.get(k, 0) + x
    return tot
hq = PF(1, -1) * poch(5, 2, 3) * poch(5, 3, 3) * poch(5, 1, -3) * poch(5, 4, -3) * poch(2, 2, 3) * poch(10, 10, -2)
assert to_geneta(hq)[0] == g1 and to_geneta(hq)[1] == Fr(11, 60)
lhsA = ser([t * hq for t in At], T)
fB = ser([u * sub(hq, 5) for u in Bt], 5*T + 5)
U = {k // 5: v for k, v in fB.items() if k % 5 == 0}
from lseries import mfun
import stageA as SA
A_ = -mfun(-1, 1, 4, 1, 2, 15*(T//2) + 40)
G2 = {2*k + 1: SA.Psi1.coef(2*k + 1) + A_.coef(15*k + 9) for k in range(0, T//2 + 2)}   # q G1(q^2)
hs = ser([hq], T + 2); lhs = {}
for e1, x in G2.items():
    for e2, y in hs.items():
        if e1 + e2 <= T - 4: lhs[e1 + e2] = lhs.get(e1 + e2, 0) + x*y
print("(1) q G1(q^2) h1(q) == Phi1_A - U5[f1_B] through q^%d:" % (T - 4), all(lhs.get(k, 0) == lhsA.get(k, 0) - U.get(k, 0) for k in range(-10, T - 3)))
print("    G1_k == 0 (mod 4) for k <=", T//2, ":", all(Fr(G2[2*k + 1]) % 4 == 0 for k in range(T//2 + 1)))
