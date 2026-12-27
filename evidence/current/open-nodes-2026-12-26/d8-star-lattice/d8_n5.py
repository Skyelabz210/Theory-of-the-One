# d8_n5.py (latticeD8): node D8-N5, lattice-shifted index sets {S_k + c}, c in -12, -1, +1, +12, reference all n, 408 tests, threshold 1/8160.
import sys, json, time
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
mm = R.load_rows(); T = R.NMAX + 1; t0 = time.time()
S = [6 * k * (k - 1) + 1 for k in range(1, 484)]; alpha = Fraction(1, 8160)
d8 = ND.load_d8_decisions(); d8x = {}
for p in (2, 3, 5, 7, 11, 13):
    for r in json.load(open(f'/home/claude/results/latticeD8/D8_tests_p{p}.json')): d8x[(r['series'], p)] = Fraction(int(r['X2'][0]), int(r['X2'][1]))
allrecs = []
for c in (-12, -1, 1, 12):
    pos = np.array([v + c for v in S if 0 <= v + c <= R.NMAX], dtype=np.int64)
    print(f'--- shift c = {c:+d}: {len(pos)} positions, smallest {int(pos.min())}, largest {int(pos.max())}, residues mod 12 of the set: {sorted(set((pos % 12).tolist()))}', flush=True)
    recs = ND.run_node(f'N5 c={c:+d}', mm, None, pos, [2, 3, 5, 7, 11, 13], alpha, ctarget=300, scales=(1, 5, 20, 80))
    for r in recs: r['shift'] = c
    allrecs += recs
    dec = [r['decision'] for r in recs]
    print(f'c={c:+d}: REACHES {dec.count("REACHES")}, NOT_REACHED {dec.count("NOT_REACHED")}, UNSETTLED {dec.count("UNSETTLED")}', flush=True)
reach = [(r['shift'], r['series'], r['prime']) for r in allrecs if r['decision'] == 'REACHES']
unset = [(r['shift'], r['series'], r['prime']) for r in allrecs if r['decision'] == 'UNSETTLED']
print('\nN5 totals: REACHES', len(reach), ' UNSETTLED', len(unset), ' of', len(allrecs))
print('REACHES list (c, series, p):', reach)
print('N5 status (pass: some test REACHES; fail: none):', 'PASS' if reach else ('BLOCKED' if unset else 'FAIL'))
xs = {(r['shift'], r['series'], r['prime']): r['x'] for r in allrecs}
print('\nDESCRIPTIVE: Pearson X2 of the sets S_k + c for the 30 tests that REACHED in D8   (c=-12, c=-1, stars c=0, c=+1, c=+12)')
for p in (2, 3, 5, 7, 11, 13):
    for name in R.SERIES:
        if d8[(name, p)] == 'REACHES':
            print(f"  {name:4s} p={p:2d}: " + '  '.join(R.sci(xs[(c, name, p)], 4) if c != 0 else R.sci(d8x[(name, p)], 4) for c in (-12, -1, 0, 1, 12)))
ND.write_csv(allrecs, '/home/claude/results/latticeD8/D8_N5_shifted_408_tests.csv', extra={'shift_c': lambda r: r['shift']})
print('total', round(time.time() - t0), 's')
