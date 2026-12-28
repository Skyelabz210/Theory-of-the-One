"""psi1: a weight <= 5 pure eta quotient clearing the poles of Phi1'. First test psi0's psi, else LP + rounding."""
import sys, pickle, random; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd, floor, ceil
from exact_lp import lp_min
rows, nu = pickle.load(open("piece3_need1.pkl", "rb"))
N = 900; divs = [d for d in range(1, N + 1) if N % d == 0]
classes = sorted(set(gcd(r[1], N) for r in rows))
need = {g: (nu.get(g, Fr(0)) if g != N else Fr(1)) for g in classes}
def v2(d): return (d & -d).bit_length() - 1
def ok(r):
    if sum(r) % 2 or sum(r) > 10: return False
    if sum(d*x for d, x in zip(divs, r)) % 24 or sum((N//d)*x for d, x in zip(divs, r)) % 24: return False
    if sum(v2(d)*x for d, x in zip(divs, r)) % 2: return False
    return all(sum(Fr(x*gcd(d, g)**2, 24*d) for d, x in zip(divs, r)) >= need[g] for g in classes)
psi0 = {1: 1, 2: 2, 5: 2, 10: 1, 12: -1, 20: 1, 30: -1, 36: 1, 45: 1, 60: 3}
r0 = [psi0.get(d, 0) for d in divs]
print("psi0's psi works for psi1:", ok(r0))
if not ok(r0):
    A = []; b = []
    for g in classes:
        coef = [Fr(gcd(d, g)**2, 24*d) for d in divs]; A.append(coef + [-x for x in coef]); b.append(need[g])
    A.append([Fr(1)]*len(divs) + [Fr(-1)]*len(divs)); b.append(Fr(0))
    x, val = lp_min([Fr(1, 2)]*len(divs) + [Fr(-1, 2)]*len(divs), A, b)
    rlp = [x[i] - x[i + len(divs)] for i in range(len(divs))]
    print("LP minimum weight", val)
    random.seed(2); sol = None
    for lam_num in range(100, 186, 3):
        base = [Fr(lam_num, 100)*v for v in rlp]
        for _ in range(5000):
            r = [floor(v) if random.random() < 0.5 else ceil(v) for v in base]
            for __ in range(random.randint(0, 3)):
                i = random.randrange(len(r)); r[i] += random.choice((-1, 1))
            if ok(r) and (sol is None or sum(r) < sum(sol)):
                sol = r; print("found weight", Fr(sum(r), 2), {d: v for d, v in zip(divs, r) if v}, flush=True)
        if sol and sum(sol) <= 8: break
    if sol: pickle.dump({d: v for d, v in zip(divs, sol) if v}, open("piece3_psi1.pkl", "wb"))
else:
    pickle.dump(psi0, open("piece3_psi1.pkl", "wb"))
