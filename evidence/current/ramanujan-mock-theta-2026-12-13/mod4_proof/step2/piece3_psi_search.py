"""Find a pure eta quotient psi = prod eta(d tau)^{r_d} (d | 900) of weight w with order >= nu_g on every gcd class g
(and >= 1 at infinity), so that Phi' psi is holomorphic on Gamma1(900). LP relaxation (exact rationals), then integer search."""
import sys, pickle, itertools; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from exact_lp import lp_min
rows, nu = pickle.load(open("piece3_need.pkl", "rb"))
N = 900
divs = [d for d in range(1, N + 1) if N % d == 0]
classes = sorted(set(gcd(r[1], N) for r in rows))
def ordg(r, g): return sum(Fr(r[i]) * Fr(gcd(d, g)**2, 24*d) for i, d in enumerate(divs))
need = {g: (nu.get(g, Fr(0)) if g != N else Fr(1)) for g in classes}
# variables r = rp - rm
A = []; b = []
for g in classes:
    coef = [Fr(gcd(d, g)**2, 24*d) for d in divs]
    A.append(coef + [-x for x in coef]); b.append(need[g])
c = [Fr(1, 2)]*len(divs) + [Fr(-1, 2)]*len(divs)     # weight = sum r / 2 ... minimize weight; rm has negative weight
# weight must be >= 0: add constraint sum r >= 0 implicitly via min; rm unbounded => need bound: weight >= 0 row
A.append([Fr(1)]*len(divs) + [Fr(-1)]*len(divs)); b.append(Fr(0))
res = lp_min(c, A, b)
x, val = res
r = [x[i] - x[i + len(divs)] for i in range(len(divs))]
print("LP minimum weight:", val, "; support:", {divs[i]: r[i] for i in range(len(divs)) if r[i]})
pickle.dump((divs, classes, need, r, val), open("piece3_psi_lp.pkl", "wb"))
