"""Orders at the cusps of Gamma1(900) of Phi := G(q^2) h(q) = Phi_A - U5[f_B]  (weight 1),
h = q^(-1/60) g',  g' = eta_{5,2}^2 eta_{5,1}^-2 eta(2t)^3 eta(10t)^-2,  Phi_A = sum_A c_t eta_t g',  f_B = sum_B c_u eta_u g'(5t).
U5 bound: ord_s(f|alpha_j) = o_{300}(f, a'/c') * A h_s / (D h'), alpha_j = [[1,j],[0,5]], alpha_j gamma_s = gamma' [[A,*],[0,D]]."""
import sys, pickle, time; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from geneta import P2, mul, robins
from pf import to_geneta
from cusps_fast import cusps_fast
from piece3_terms import A_terms, B_terms
gp = {(5, 1): Fr(-2), (5, 2): Fr(2), (2, 0): Fr(3, 2), (10, 0): Fr(-1)}
R5 = {(1, 0): Fr(1, 2), (5, 0): Fr(-1), (75, 0): Fr(3, 2)}
def scale5(g): return {(5*d, 5*gg): r for (d, gg), r in g.items()}
A = [mul(to_geneta(t)[0], gp) for t in A_terms()]
B = [mul(to_geneta(t)[0], scale5(gp)) for t in B_terms()]
assert all(robins(mul(t, R5, -1), 900) for t in A) and all(robins(mul(u, R5, -1), 300) for u in B)
def o(f, a, c, h): return h * sum(r * Fr(gcd(d, c)**2, 2*d) * P2(Fr(a*g, gcd(d, c))) for (d, g), r in f.items())
def width(a, c, N):
    h0 = N // gcd(c*c, N); h = h0
    while True:
        A_, D_ = 1 - a*c*h, 1 + a*c*h
        if (A_ % N == 1 % N and D_ % N == 1 % N) or (A_ % N == (-1) % N and D_ % N == (-1) % N): return h
        h += h0
def egcd(a, b):
    if b == 0: return a, 1, 0
    g, x, y = egcd(b, a % b); return g, y, x - (a // b)*y
N = 900
cus = cusps_fast(N)
t0 = time.time()
rows = []
wcache = {}
for (a, c, h) in cus:
    muA = min(o(t, a, c, h) for t in A)
    # U5 part
    g_, x, y = egcd(a, c)          # a x + c y = 1  -> gamma_s = [[a, -y],[c, x]]
    b_, d_ = -y, x
    assert a*d_ - b_*c == 1
    muB = None
    for j in range(5):
        top, bot = a + j*c, 5*c
        gg = gcd(top, bot); a2, c2 = top // gg, bot // gg
        Aa, Dd = gg, 5 // gg
        key = (a2 % 300, c2 % 300)
        if key not in wcache: wcache[key] = width(a2, c2, 300)
        h2 = wcache[key]
        val = min(o(u, a2, c2, h2) for u in B) * Fr(Aa * h, Dd * h2)
        muB = val if muB is None else min(muB, val)
    rows.append((a, c, h, muA, muB, min(muA, muB)))
print("cusps of Gamma1(900):", len(cus), " time", round(time.time() - t0), "s")
inf = [r for r in rows if r[1] % N == 0][0]
print("at infinity: A", inf[3], " U5 part", inf[4])
others = [r for r in rows if r[1] % N != 0]
P = sum(max(Fr(0), -r[5]) for r in others)
print("sum over the other cusps of the pole orders (local parameters):", P, "; cusps with a pole:", sum(1 for r in others if r[5] < 0))
print("most negative:", sorted(others, key=lambda r: r[5])[:4])
print("max over cusps of pole/width (Delta power needed):", max(max(Fr(0), -r[5]) / r[2] for r in others))
pickle.dump(rows, open("piece3_orders.pkl", "wb"))
