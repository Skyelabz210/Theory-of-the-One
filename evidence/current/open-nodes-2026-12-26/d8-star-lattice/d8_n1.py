# d8_n1.py (latticeD8): node D8-N1, class-matched reference (all n = 1 mod 12), 102 tests, threshold 1/2040; plus the exploratory class profile.
import sys, json
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
mm = R.load_rows(); stars = R.star_positions(1, 483)
assert all(int(v) % 12 == 1 for v in stars)
ref = slice(1, None, 12)
T = len(range(1, R.NMAX + 1, 12)); print('class reference size T =', T, '(preregistered 116,667); stars:', len(stars))
assert T == 116667
alpha = Fraction(1, 2040)
recs = ND.run_node('N1', mm, ref, stars, [2, 3, 5, 7, 11, 13], alpha)
d8 = ND.load_d8_decisions()
tab = {}
for r in recs:
    key = (d8[(r['series'], r['prime'])], r['decision']); tab[key] = tab.get(key, 0) + 1
print('\ncross-table (D8 all-n decision, N1 class-matched decision):')
for k in sorted(tab): print('  ', k, tab[k])
both = [(r['series'], r['prime']) for r in recs if r['decision'] == 'REACHES' and d8[(r['series'], r['prime'])] == 'REACHES']
lost = [(r['series'], r['prime']) for r in recs if r['decision'] != 'REACHES' and d8[(r['series'], r['prime'])] == 'REACHES']
new = [(r['series'], r['prime']) for r in recs if r['decision'] == 'REACHES' and d8[(r['series'], r['prime'])] != 'REACHES']
print('REACHES in D8 and in N1:', len(both), both)
print('REACHES in D8, not in N1:', len(lost), lost)
print('REACHES in N1, not in D8:', len(new), new)
print('N1 decisions: REACHES', sum(r['decision'] == 'REACHES' for r in recs), ' NOT_REACHED', sum(r['decision'] == 'NOT_REACHED' for r in recs), ' UNSETTLED', sum(r['decision'] == 'UNSETTLED' for r in recs))
print('N1 status (pass: no (X,p) that REACHED in D8 still REACHES; fail: some REACH in both):', 'PASS' if not both else 'FAIL')
ND.write_csv(recs, '/home/claude/results/latticeD8/D8_N1_class_matched_102_tests.csv', extra={'D8_all_n_decision': lambda r: d8[(r['series'], r['prime'])]})
# exploratory description: residue counts by n mod 12 (all n), for series that reached in D8
print('\nEXPLORATORY (not a node): residue counts of Q:X(n) by n mod 12, over all n in 0..1,400,000')
for name, p in (('f', 3), ('psi', 2), ('phi1', 5), ('G1', 2)):
    i = R.SERIES.index(name); res = (np.asarray(mm[i]) % p).astype(np.int64); n = np.arange(R.NMAX + 1)
    print(f'-- {name} mod {p}: class c = n mod 12 -> counts of residues 0..{p-1}; share of residue 0')
    for c in range(12):
        cnt = np.bincount(res[c::12], minlength=p); tot = int(cnt.sum())
        print(f'   c={c:2d}: {cnt.tolist()}  share0 = {L.dec(Fraction(int(cnt[0]), tot), 4)}')
