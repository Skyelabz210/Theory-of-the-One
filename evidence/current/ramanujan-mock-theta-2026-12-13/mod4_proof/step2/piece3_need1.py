"""psi1: lower bounds of the orders of Phi1' = Phi1_A - U5[f1_B'] at the cusps of Gamma1(900) (same method as
piece3_need.py), Phi1 = q G1(q^2) h1(q), h1 = q^(11/60) g1', g1' = eta_{5,2}^3 eta_{5,1}^-3 eta(2t)^3 eta(10t)^-2."""
import sys, pickle; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from geneta import P2, mul, robins
from pf import to_geneta
from cusps_fast import cusps_fast
from piece3_terms1 import A1_terms, B1_terms
g1 = {(5, 1): Fr(-3), (5, 2): Fr(3), (2, 0): Fr(3, 2), (10, 0): Fr(-1)}
R5 = {(1, 0): Fr(1, 2), (5, 0): Fr(-1), (75, 0): Fr(3, 2)}
def scale5(g): return {(5*d, 5*gg): r for (d, gg), r in g.items()}
A = [mul(to_geneta(t)[0], g1) for t in A1_terms()]
B = [mul(to_geneta(t)[0], scale5(g1)) for t in B1_terms()][:-1]
assert all(robins(mul(t, R5, -1), 900) for t in A) and all(robins(mul(u, R5, -1), 300) for u in B)
def o(f, a, c, h): return h * sum(r * Fr(gcd(d, c)**2, 2*d) * P2(Fr(a*g, gcd(d, c))) for (d, g), r in f.items())
def width(a, c, N):
    h0 = N // gcd(c*c, N); h = h0
    while True:
        A_, D_ = 1 - a*c*h, 1 + a*c*h
        if (A_ % N == 1 % N and D_ % N == 1 % N) or (A_ % N == (-1) % N and D_ % N == (-1) % N): return h
        h += h0
N = 900; cus = cusps_fast(N); wcache = {}; rows = []; nu = {}; P = Fr(0)
for (a, c, h) in cus:
    mA = min(o(t, a, c, h) for t in A); muB = None
    for j in range(5):
        top, bot = a + j*c, 5*c
        gg = gcd(top, bot); a2, c2 = top // gg, bot // gg
        key = (a2 % 300, c2 % 300)
        if key not in wcache: wcache[key] = width(a2, c2, 300)
        h2 = wcache[key]
        val = min(o(u, a2, c2, h2) for u in B) * Fr(gg * h, (5 // gg) * h2)
        muB = val if muB is None else min(muB, val)
    mu = min(mA, muB); rows.append((a, c, h, mA, muB, mu))
    g = gcd(c, N)
    if g == N: continue
    need = max(Fr(0), -mu); P += need; nu[g] = max(nu.get(g, Fr(0)), need / h)
print("pole sum over cusps other than infinity:", P)
print("nu_g:", {g: nu[g] for g in sorted(nu)})
print("order bound at infinity:", [r for r in rows if r[1] % N == 0][0][5])
pickle.dump((rows, nu), open("piece3_need1.pkl", "wb"))
