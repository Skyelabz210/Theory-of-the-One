"""Self-test of the order formula and the cusp list of Gamma1(900) and Gamma1(300): every modular function used
(A terms / R5, psi / R5^5 on Gamma1(900); B terms / R5 on Gamma1(300)) must have total order 0 over all cusps,
and R5 itself total order (1/12) * sum of widths."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from geneta import mul
exec(open('piece3_orders.py').read().split("N = 900")[0])
from piece3_terms1 import A1_terms, B1_terms
g1 = {(5, 1): Fr(-3), (5, 2): Fr(3), (2, 0): Fr(3, 2), (10, 0): Fr(-1)}
A1 = [mul(to_geneta(t)[0], g1) for t in A1_terms()]; B1 = [mul(to_geneta(t)[0], scale5(g1)) for t in B1_terms()]
psi0 = {(d, 0): Fr(r, 2) for d, r in {1: 1, 2: 2, 5: 2, 10: 1, 12: -1, 20: 1, 30: -1, 36: 1, 45: 1, 60: 3}.items()}
psi1 = {(d, 0): Fr(r, 2) for d, r in {2: 2, 3: -1, 4: 1, 5: 3, 6: 2, 10: 1, 12: -1, 18: 2, 30: 1, 36: -1, 60: 1}.items()}
R5x5 = {k: 5*v for k, v in R5.items()}
for N, funcs, label in ((900, [mul(t, R5, -1) for t in A + A1] + [mul(psi0, R5x5, -1), mul(psi1, R5x5, -1)], "Gamma1(900)"),
                        (300, [mul(u, R5, -1) for u in B + B1], "Gamma1(300)")):
    cus = cusps_fast(N)
    tot = [sum(o(f, a, c, h) for (a, c, h) in cus) for f in funcs]
    ws = sum(h for (a, c, h) in cus)
    r5 = sum(o(R5, a, c, h) for (a, c, h) in cus)
    print(label, ": cusps", len(cus), "; total orders of", len(funcs), "modular functions all 0:", all(t == 0 for t in tot),
          "; R5 total order", r5, "== (1/12) * width sum", Fr(ws, 12), ":", r5 == Fr(ws, 12))
cus = cusps_fast(300)
for name, L_ in (("B (psi0)", B), ("B1 (psi1)", B1)):
    print(name, [sum(o(mul(u, R5, -1), a, c, h) for (a, c, h) in cus) for u in L_])
    print("   on Gamma1(300) Robins:", [robins(mul(u, R5, -1), 300) for u in L_])
from piece3_terms import A_terms
def levels_ok(fs, N): return all(N % d == 0 for f in fs for (d, g) in f)
psi0g = psi0
print("every eta level divides N: A, A1, psi0, psi1, R5 | 900:", levels_ok(A + A1 + [psi0, psi1, R5], 900),
      "; B, B1 without 4 E_CG | 300:", levels_ok(B[:-1] + B1[:-1] + [R5], 300),
      "; the 4 E_CG term (left out of the Sturm argument) | 300:", levels_ok([B[-1]], 300))
