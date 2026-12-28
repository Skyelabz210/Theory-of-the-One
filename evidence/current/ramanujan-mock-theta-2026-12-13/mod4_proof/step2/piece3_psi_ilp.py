"""Integer search (branch and bound on exact-rational LPs) for psi = prod eta(d tau)^{r_d}, d | 900:
order >= nu_g on every gcd class, >= 1 at infinity, weight sum(r)/2 an integer <= WMAX,
sum d r == 0 (24), sum (900/d) r == 0 (24) (Gordon-Hughes-Newman), sum r v2(d) even (character conductor | 900)."""
import sys, pickle, math, time; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
from exact_lp import lp_min
divs, classes, need, rlp, val = pickle.load(open("piece3_psi_lp.pkl", "rb"))
WMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5
N = 900; nd = len(divs)
def v2(d): return (d & -d).bit_length() - 1
# variables: r_d (nd, free), t1, t2, t3, t4 (free)  -> split each into +/-: x = [p..., m...]
nv = nd + 4
def row_free(coefs):   # coefs on nv free variables -> on 2nv split variables
    return [Fr(c) for c in coefs] + [-Fr(c) for c in coefs]
base_A, base_b = [], []
for g in classes:
    base_A.append(row_free([Fr(gcd(d, g)**2, 24*d) for d in divs] + [0]*4)); base_b.append(need[g])
eqs = [([d for d in divs] + [-24, 0, 0, 0]), ([N // d for d in divs] + [0, -24, 0, 0]),
       ([v2(d) for d in divs] + [0, 0, -2, 0]), ([1]*nd + [0, 0, 0, -2])]
for e in eqs:
    base_A.append(row_free(e)); base_b.append(Fr(0))
    base_A.append(row_free([-x for x in e])); base_b.append(Fr(0))
wrow = [Fr(1, 2)]*nd + [0]*4
base_A.append(row_free([-x for x in wrow])); base_b.append(Fr(-WMAX))      # weight <= WMAX
cost = row_free(wrow)
best = [None]; nodes = [0]; t0 = time.time()
def solve(extraA, extrab):
    res = lp_min(cost, base_A + extraA, base_b + extrab)
    if res is None: return None
    x, v = res
    return [x[i] - x[i + nv] for i in range(nv)], v
def bb(extraA, extrab, depth=0):
    nodes[0] += 1
    if nodes[0] > 4000 or time.time() - t0 > 2400: return
    s = solve(extraA, extrab)
    if s is None: return
    y, v = s
    if best[0] is not None and v >= best[0][1]: return
    frac = [(abs(y[i] - math.floor(y[i]) - Fr(1, 2)), i) for i in range(nv) if y[i].denominator != 1]
    if not frac:
        best[0] = (y, v); print("integer solution, weight", v, {divs[i]: y[i] for i in range(nd) if y[i]}, flush=True); return
    _, i = min(frac)
    e = [Fr(0)]*nv; e[i] = Fr(1)
    fl = math.floor(y[i])
    order = [(fl + 1, 'ge'), (fl, 'le')] if y[i] - fl >= Fr(1, 2) else [(fl, 'le'), (fl + 1, 'ge')]
    for bnd, kind in order:
        if kind == 'ge': bb(extraA + [row_free(e)], extrab + [Fr(bnd)], depth + 1)
        else: bb(extraA + [row_free([-x for x in e])], extrab + [Fr(-bnd)], depth + 1)
bb([], [])
print("nodes", nodes[0], "time", round(time.time() - t0), "s")
if best[0]:
    y, v = best[0]
    pickle.dump(({divs[i]: int(y[i]) for i in range(nd) if y[i]}, v), open("piece3_psi.pkl", "wb"))
