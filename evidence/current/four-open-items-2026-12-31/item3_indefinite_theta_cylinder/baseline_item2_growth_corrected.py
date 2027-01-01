"""MEASURED BASELINE: J3 with the normalizing powers of q put back. H^(7) carries q^(-1/168) F0, q^(-25/168) F1, q^(47/168) F2, so the
prediction for F_j(e^-eps) sqrt(eps/2pi) e^(-pi^2/(42 eps)) is (2/sqrt7) sin(pi k_j/7) exp(-c_j eps), c_j = 1/168, 25/168, -47/168.
Compares with the measured values printed by baseline_item23_judge.py at eps = 0.02 and 0.025."""
import math
meas = {0.025: (0.3279367009, 0.5888044578, 0.7421387521), 0.020: (0.3279462499, 0.5892518493, 0.7411104851)}
c = (1 / 168, 25 / 168, -47 / 168)
for eps, m in meas.items():
    pred = [2 / math.sqrt(7) * math.sin(math.pi * k / 7) * math.exp(-c[k - 1] * eps) for k in (1, 2, 3)]
    print('eps = %.3f: predicted %s ; measured %s ; measured/predicted %s' % (eps, ['%.10f' % x for x in pred], ['%.10f' % x for x in m], ['%.8f' % (a / b) for a, b in zip(m, pred)]))
