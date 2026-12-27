"""Find (i) a weight 1 eta quotient R5 on Gamma0(300) (Gordon-Hughes-Newman conditions, character conductor | 300),
(ii) a weight 1/2 generalized eta quotient g' of level | 60 with q-order == 1/60 (mod 1) such that
  eta_t g' / R5 is a modular function on Gamma1(900) for every A term, and eta_u g'(5 tau) / R5 one on Gamma1(300)
  for every B term (Robins)."""
import sys, itertools; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from geneta import robins, q_order, mul, weight
from pf import to_geneta
from piece3_terms import A_terms, B_terms
A = [to_geneta(t)[0] for t in A_terms()]; B = [to_geneta(t)[0] for t in B_terms()]
divs300 = [d for d in range(1, 301) if 300 % d == 0]
# (i) R5 = prod eta(d tau)^{r_d}, sum r = 2, sum d r == 0 (24), sum (300/d) r == 0 (24); try two or three factors
def kron_cond(s):   # conductor of the character (-s/.) restricted: just check primes of s within {2,3,5}
    return all(p in (2, 3, 5) for p in range(2, abs(s) + 1) if abs(s) % p == 0 and all(p % k for k in range(2, p)))
Rs = []
for d1, d2 in itertools.combinations_with_replacement(divs300, 2):
    for r1, r2 in ((1, 1), (2, 0)) if d1 != d2 else ((2, 0),):
        if (d1*r1 + d2*r2) % 24 == 0 and ((300//d1)*r1 + (300//d2)*r2) % 24 == 0:
            Rs.append({d1: r1, d2: r2} if r2 else {d1: r1})
for combo in itertools.combinations(divs300, 3):
    for rs in ((1, 1, 0), (2, -1, 1), (1, 2, -1), (-1, 1, 2), (3, -2, 1), (1, -2, 3), (-2, 3, 1), (2, 1, -1), (1, -1, 2), (-1, 2, 1)):
        if sum(rs) != 2 or 0 in rs: continue
        if sum(d*r for d, r in zip(combo, rs)) % 24 == 0 and sum((300//d)*r for d, r in zip(combo, rs)) % 24 == 0:
            Rs.append(dict(zip(combo, rs)))
print("weight 1 eta quotients on Gamma0(300) found:", len(Rs), Rs[:6])
def as_gen(R): return {(d, 0): Fr(r, 2) for d, r in R.items()}
def scale5(g): return {(5*d, 5*gg): r for (d, gg), r in g.items()}
# (ii) g' candidates
pieces = [(5, 1), (5, 2), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (10, 0), (12, 0), (15, 0), (20, 0), (30, 0), (60, 0)]
found = []
for R in Rs[:40]:
    Rg = as_gen(R)
    for a in range(-2, 3):
        for b in range(-2, 3):
            base = {}
            if a: base[(5, 1)] = Fr(a)
            if b: base[(5, 2)] = Fr(b)
            # one or two plain eta factors giving weight 1/2
            for (d1, d2) in itertools.product([1, 2, 3, 4, 5, 6, 10, 12, 15, 20, 30, 60], repeat=2):
                for (r1, r2) in ((1, 0), (2, -1), (-1, 2), (3, -2)):
                    if d1 == d2 and r2: continue
                    g = dict(base)
                    g[(d1, 0)] = g.get((d1, 0), 0) + Fr(r1, 2)
                    if r2: g[(d2, 0)] = g.get((d2, 0), 0) + Fr(r2, 2)
                    g = {k: v for k, v in g.items() if v}
                    if weight(g) != Fr(1, 2): continue
                    if (q_order(g) - Fr(1, 60)).denominator != 1: continue
                    if not all(robins(mul(mul(t, g), Rg, -1), 900) for t in A): continue
                    g5 = scale5(g)
                    if not all(robins(mul(mul(u, g5), Rg, -1), 300) for u in B): continue
                    found.append((R, g)); break
                if found: break
            if found: break
        if found: break
    if found: break
print("found:", found[:1])
