"""Rounding search: scale the LP solution, round, then try small integer corrections; exact checks only."""
import sys, pickle, itertools, random; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd, floor, ceil
divs, classes, need, rlp, val = pickle.load(open("piece3_psi_lp.pkl", "rb"))
N = 900
def v2(d): return (d & -d).bit_length() - 1
def ok(r):
    if sum(r) % 2 or sum(r) > 10: return False
    if sum(d*x for d, x in zip(divs, r)) % 24: return False
    if sum((N//d)*x for d, x in zip(divs, r)) % 24: return False
    if sum(v2(d)*x for d, x in zip(divs, r)) % 2: return False
    for g in classes:
        if sum(Fr(x*gcd(d, g)**2, 24*d) for d, x in zip(divs, r)) < need[g]: return False
    return True
random.seed(1)
sol = None; tries = 0
for lam_num in range(100, 186, 3):
    lam = Fr(lam_num, 100)
    base = [lam*x for x in rlp]
    for _ in range(4000):
        tries += 1
        r = [floor(x) if random.random() < 0.5 else ceil(x) for x in base]
        # random small perturbation on a few coordinates
        for __ in range(random.randint(0, 3)):
            i = random.randrange(len(r)); r[i] += random.choice((-1, 1))
        if ok(r):
            w = Fr(sum(r), 2)
            if sol is None or w < sol[1]:
                sol = (r, w); print("found weight", w, {d: x for d, x in zip(divs, r) if x}, flush=True)
    if sol and sol[1] <= 4: break
print("tries", tries)
if sol: pickle.dump(({d: x for d, x in zip(divs, sol[0]) if x}, sol[1]), open("piece3_psi_round.pkl", "wb"))
