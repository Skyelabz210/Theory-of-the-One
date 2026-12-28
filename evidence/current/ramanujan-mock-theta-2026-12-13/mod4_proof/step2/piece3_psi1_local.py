"""psi1: local search for an integer exponent vector (weight <= 5, GHN congruences, conductor | 900) meeting every class need."""
import sys, pickle, random; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
rows, nu = pickle.load(open("piece3_need1.pkl", "rb"))
N = 900; divs = [d for d in range(1, N + 1) if N % d == 0]
classes = sorted(set(gcd(r[1], N) for r in rows))
need = {g: (nu.get(g, Fr(0)) if g != N else Fr(1)) for g in classes}
M = {g: [Fr(gcd(d, g)**2, 24*d) for d in divs] for g in classes}
def v2(d): return (d & -d).bit_length() - 1
def cong(r):
    return sum(r) % 2 == 0 and sum(d*x for d, x in zip(divs, r)) % 24 == 0 and sum((N//d)*x for d, x in zip(divs, r)) % 24 == 0 \
        and sum(v2(d)*x for d, x in zip(divs, r)) % 2 == 0
def deficit(r): return sum(max(Fr(0), need[g] - sum(a*x for a, x in zip(M[g], r))) for g in classes)
random.seed(3); best = None
psi0 = {1: 1, 2: 2, 5: 2, 10: 1, 12: -1, 20: 1, 30: -1, 36: 1, 45: 1, 60: 3}
for restart in range(300):
    r = [psi0.get(d, 0) for d in divs] if restart % 2 == 0 else [0]*len(divs)
    cur = deficit(r) + (0 if sum(r) <= 10 else 100)
    for step in range(3000):
        r2 = list(r)
        for _ in range(random.randint(1, 3)):
            i = random.randrange(len(divs)); r2[i] += random.choice((-1, 1))
        if sum(r2) > 10: continue
        d2 = deficit(r2)
        if d2 <= cur:
            r, cur = r2, d2
            if cur == 0 and cong(r):
                if best is None or sum(r) < sum(best): best = list(r); print("found weight", Fr(sum(r), 2), {d: x for d, x in zip(divs, r) if x}, flush=True)
                break
    if best and sum(best) <= 8: break
if best: pickle.dump({d: x for d, x in zip(divs, best) if x}, open("piece3_psi1.pkl", "wb"))
print("done", best is not None)
