"""MEASURED BASELINE (floating point, outside the CRAM path): J2, the non-vacuous check of the cylinder formula.
The four cone pieces of F0's weight each have a nonzero cell sum (exact, from item3_piece_sums in REPORT): piece K1 (a > 0, b > 0):
sum w = 0, sum w B1(x1) = 0, sum w B1(x2) = -14, sum w Z0 = 5/6; piece K2 (a > 0, b < 0): 0, 0, 14, -1/6.
Prediction from the cylinder (P = 84, so eps' = eps P^2/168 = 42 eps):
   S_K(eps) = sum_{x in K} w(x) exp(-eps Q(x)/168) = -(sum w B1(x2)) (1/2) sqrt(pi/(14 eps')) - (sum w B1(x1)) (1/2) sqrt(pi/(7 eps')) + sum w Z0 + o(1).
Direct summation over the lattice points of each piece is the judge. Every number printed is a measured baseline."""
import math
def kron12(n):
    r = n % 12
    return 1 if r in (1, 11) else (-1 if r in (5, 7) else 0)
def leg7(n):
    r = n % 7
    return 0 if r == 0 else (1 if r in (1, 2, 4) else -1)
pred = {'K1': (-14, 0, 5 / 6), 'K2': (14, 0, -1 / 6)}
for eps in (0.2, 0.1, 0.05, 0.02, 0.01, 0.005):
    cut = 168 * 60 / eps
    sK = {'K1': 0.0, 'K2': 0.0}
    a = 1
    while 14 * a * a / 9 <= cut:
        ka = kron12(a)
        if ka:
            bmax = (7 * a - 1) // 3
            for b in range(1, bmax + 1):
                for bb, key in ((b, 'K1'), (-b, 'K2')):
                    if bb % 42 not in (1, 13): continue
                    kb = kron12(bb); lb = leg7(bb)
                    if kb == 0 or lb == 0: continue
                    Q = 7 * a * a - bb * bb
                    if Q > cut: continue
                    w = (1 if bb > 0 else -1) * ka * kb * lb
                    sK[key] += w * math.exp(-eps * Q / 168)
        a += 6
    line = []
    for key in ('K1', 'K2'):
        s2, s1, z = pred[key]
        e1 = 42 * eps
        div = -s2 * 0.5 * math.sqrt(math.pi / (14 * e1)) - s1 * 0.5 * math.sqrt(math.pi / (7 * e1))
        line.append('%s: direct %.9f, divergent part %.9f, direct minus divergent %.9f (predicted constant %.9f)' % (key, sK[key], div, sK[key] - div, z))
    print('eps = %.3f: %s' % (eps, ' | '.join(line)))
