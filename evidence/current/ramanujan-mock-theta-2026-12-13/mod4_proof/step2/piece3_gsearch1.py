"""psi1: weight 1/2 generalized eta quotient g1' with q-order == -11/60 (mod 1) so that A1 terms * g1' / R5 are modular
functions on Gamma1(900) and B1 terms * g1'(5t) / R5 on Gamma1(300) (Robins). Same R5 as psi0."""
import sys, itertools; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from geneta import robins, q_order, mul, weight
from pf import to_geneta
from piece3_terms1 import A1_terms, B1_terms
A = [to_geneta(t)[0] for t in A1_terms()]; B = [to_geneta(t)[0] for t in B1_terms()][:-1]
R5 = {(1, 0): Fr(1, 2), (5, 0): Fr(-1), (75, 0): Fr(3, 2)}
def scale5(g): return {(5*d, 5*gg): r for (d, gg), r in g.items()}
found = None
for a, b in itertools.product(range(-3, 4), repeat=2):
    base = {}
    if a: base[(5, 1)] = Fr(a)
    if b: base[(5, 2)] = Fr(b)
    for (d1, d2) in itertools.product([1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30, 60], repeat=2):
        for (r1, r2) in ((1, 0), (2, -1), (-1, 2), (3, -2)):
            if d1 == d2 and r2: continue
            g = dict(base); g[(d1, 0)] = g.get((d1, 0), 0) + Fr(r1, 2)
            if r2: g[(d2, 0)] = g.get((d2, 0), 0) + Fr(r2, 2)
            g = {k: v for k, v in g.items() if v}
            if weight(g) != Fr(1, 2) or (q_order(g) + Fr(11, 60)).denominator != 1: continue
            if all(robins(mul(mul(t, g), R5, -1), 900) for t in A) and all(robins(mul(mul(u, scale5(g)), R5, -1), 300) for u in B):
                found = g; break
        if found: break
    if found: break
print("g1' =", found, "q-order", q_order(found) if found else None)
