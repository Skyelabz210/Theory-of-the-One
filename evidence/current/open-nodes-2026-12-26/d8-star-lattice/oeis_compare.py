# oeis_compare.py (latticeD8): compare the first terms of the OEIS entries of the 17 mock theta functions with
#   (a) X(q) computed directly from the definitions to q^300 (exact integers), and
#   (b) X(q) recovered from the lifted Q:X rows used in D8:  X = Q:X / (q;q)_inf  (multiply by the partition numbers p(n)).
import json, sys
import numpy as np
O = json.load(open('/home/claude/results/latticeD8/oeis_terms.json'))['entries']
Xd = json.load(open('/home/claude/agents/latticeD8/X_coeffs_0_300.json'))['X']
lift = np.load('/home/claude/agents/latticeD8/lift_rows_int64.npy', mmap_mode='r')
names = ['f','phi','psi','chi','f0','f1','F0','F1','phi0','phi1','psi0','psi1','chi0','chi1','G0','G1','G2']
anum = {'f':'A000025','phi':'A053250','psi':'A053251','chi':'A053252','f0':'A053256','f1':'A053257','phi0':'A053258','phi1':'A053259',
        'psi0':'A053260','psi1':'A053261','chi0':'A053262','chi1':'A053263','F0':'A053264','F1':'A053265','G0':'A053275','G1':'A053276','G2':'A053277'}
print('keys in X_coeffs_0_300.json:', list(Xd.keys()))
assert sorted(Xd.keys()) == sorted(names), 'unexpected names'
NN = 301
# partition numbers p(0..NN-1) by Euler's pentagonal recurrence (exact integers)
p = [0] * NN; p[0] = 1
for n in range(1, NN):
    tot = 0; k = 1
    while True:
        g1 = k * (3 * k - 1) // 2; g2 = k * (3 * k + 1) // 2
        if g1 > n: break
        sgn = 1 if k % 2 == 1 else -1
        tot += sgn * p[n - g1]
        if g2 <= n: tot += sgn * p[n - g2]
        k += 1
    p[n] = tot
print('p(0..10) =', p[:11], ' p(100) =', p[100], ' p(300) =', p[300])
allok = True
for i, nm in enumerate(names):
    a = anum[nm]; t = O[a]['terms']
    Q = [int(v) for v in lift[i, :NN]]
    Xl = [sum(Q[k] * p[n - k] for k in range(n + 1)) for n in range(NN)]      # X from the lifted Q:X row
    same_direct = (Xl == Xd[nm][:NN])
    found = None
    for off in (0, 1, 2):
        m = min(len(t), NN - off)
        if all(t[j] == Xd[nm][j + off] for j in range(m)):
            found = (off, m); break
    if found is None:
        m0 = min(len(t), NN); bad = sum(1 for j in range(m0) if t[j] != Xd[nm][j])
        print(f'{nm:4s} {a}: OEIS terms {len(t)}; NO alignment matches (offset 0: {bad} of {m0} differ)'); allok = False
    else:
        off, m = found
        match_l = all(t[j] == Xl[j + off] for j in range(m))
        print(f'{nm:4s} {a}: OEIS lists {len(t)} terms starting at q^{off}; compared {m}; direct-X match {m} of {m}; lifted-Q:X-derived X match: {match_l}; lifted-derived X == direct X to q^300: {same_direct}')
        allok = allok and match_l and same_direct
print('ALL 17 AGREE' if allok else 'SOME DISAGREE')
