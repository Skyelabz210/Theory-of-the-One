"""Per gcd class g = gcd(c, 900): nu_g = max over cusps of the class of (pole order / width), for
Phi' = Phi_A - U5[f_B'] with f_B' = f_B without the 4 E_CG term (U5[4 E_CG(q^2) h(q^5)] == 0 mod 4)."""
import sys, pickle; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
exec(open('piece3_orders.py').read().split("N = 900")[0])
N = 900
B = B[:-1]                       # drop 4 E_CG
cus = cusps_fast(N)
wcache = {}
def U5ord(f, a, c, h):
    muB = None
    for j in range(5):
        top, bot = a + j*c, 5*c
        gg = gcd(top, bot); a2, c2 = top // gg, bot // gg
        key = (a2 % 300, c2 % 300)
        if key not in wcache: wcache[key] = width(a2, c2, 300)
        h2 = wcache[key]
        val = min(o(u, a2, c2, h2) for u in B) * Fr(gg * h, (5 // gg) * h2)
        muB = val if muB is None else min(muB, val)
    return muB
nu = {}; P = Fr(0); rows = []
for (a, c, h) in cus:
    mA = min(o(t, a, c, h) for t in A); mB = U5ord(None, a, c, h) if False else None
    mB = U5ord(B, a, c, h) if False else None
    muB = None
    for j in range(5):
        top, bot = a + j*c, 5*c
        gg = gcd(top, bot); a2, c2 = top // gg, bot // gg
        key = (a2 % 300, c2 % 300)
        if key not in wcache: wcache[key] = width(a2, c2, 300)
        h2 = wcache[key]
        val = min(o(u, a2, c2, h2) for u in B) * Fr(gg * h, (5 // gg) * h2)
        muB = val if muB is None else min(muB, val)
    mu = min(mA, muB)
    rows.append((a, c, h, mA, muB, mu))
    g = gcd(c, N)
    if g == N: continue
    need = max(Fr(0), -mu)
    P += need
    nu[g] = max(nu.get(g, Fr(0)), need / h)
print("pole sum over cusps other than infinity:", P, " (A part alone", sum(max(Fr(0), -r[3]) for r in rows if r[1] % N), ")")
print("nu_g by class:", {g: nu[g] for g in sorted(nu)})
inf = [r for r in rows if r[1] % N == 0][0]; print("order bound at infinity:", inf[5])
pickle.dump((rows, nu), open("piece3_need.pkl", "wb"))
