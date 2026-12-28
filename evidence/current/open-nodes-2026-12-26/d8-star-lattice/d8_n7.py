# d8_n7.py (latticeD8): node D8-N7, pooled jitter control over both windows (stars 1..816, all n 0..4,000,000, K = 100000, seed 20261231).
import sys, csv, time
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
N4 = 4000000; T = N4 + 1; KB = 20000; NB = 5; K = KB * NB
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_4000000.bin', dtype=np.uint32, mode='r', shape=(19, N4 + 1))
stars = R.star_positions(1, 816); s = len(stars)
S = {k: 6 * k * (k - 1) + 1 for k in range(0, 818)}
assert s == 816 and S[0] == 1 and S[1] == 1 and S[816] == 3990241 and S[817] == 4000033 and int(stars[-1]) <= N4
first = []; size = []
for i in range(1, 817):
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(N4, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    assert f % 12 == 1 and last % 12 == 1 and f <= S[i] <= last
    first.append(f); size.append((last - f) // 12 + 1)
print('B_i sizes: min', min(size), 'max', max(size), 'last five', size[-5:])
rng = np.random.default_rng(20261231); primes = (2, 3, 5, 7, 11, 13); d8 = ND.load_d8_decisions()
res_all = {}; tabs = {}; kstar = {}; nge = {}
for p in primes:
    for i in range(17):
        res = (np.asarray(mm[i]) % p).astype(np.int8); res_all[(i, p)] = res
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Os = np.bincount(res[stars], minlength=p)
        cells, Lc, g = ND.kappa_tables(T, s, Ns); tabs[(i, p)] = (cells, Lc, g)
        kstar[(i, p)] = sum(g[a][int(Os[a])] for a in cells); nge[(i, p)] = 0
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for i in range(s): pos[:, i] = first[i] + 12 * rng.integers(0, size[i], size=KB)
    assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= N4
    for p in primes:
        for i in range(17):
            cells, Lc, g = tabs[(i, p)]
            keys = ND.kappa_keys(cells, g, ND.counts_matrix(res_all[(i, p)][pos], p))
            ks = kstar[(i, p)]; nge[(i, p)] += sum(1 for k in keys if k >= ks)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
alpha = Fraction(1, 2040); recs = []
for p in primes:
    for i, name in enumerate(R.SERIES):
        cells, Lc, g = tabs[(i, p)]; x2 = Fraction(kstar[(i, p)], T * s * Lc); n = nge[(i, p)]; emp = Fraction(1 + n, K + 1)
        dec = 'REACHED' if emp < alpha else 'not reached'
        recs.append(dict(series=name, prime=p, m=len(cells), x2=x2, n_ge=n, emp=emp, decision=dec, d8=d8[(name, p)]))
        print(f"N7 {name:4s} p={p:2d} m={len(cells):2d} X2(stars)={R.sci(x2,5)} sets with X2 >= stars: {n} of {K} -> empirical tail {L.dec(emp,6)} -> {dec} (D8 window 1: {d8[(name,p)]})")
reached = [(r['series'], r['prime']) for r in recs if r['decision'] == 'REACHED']
print('\nN7: tests with empirical tail < 1/2040:', len(reached), reached)
print('smallest empirical tails:', sorted([(L.dec(r['emp'], 6), r['series'], r['prime']) for r in recs])[:14])
print('number of tests with empirical tail < 0.01:', sum(1 for r in recs if r['emp'] < Fraction(1, 100)), '; < 0.05:', sum(1 for r in recs if r['emp'] < Fraction(1, 20)))
print('N7 status (pass: some (X,p) with empirical tail < 1/2040; fail: none):', 'PASS' if reached else 'FAIL')
with open('/home/claude/results/latticeD8/D8_N7_pooled_jitter_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['series', 'prime', 'm_cells', 'X2_stars', 'jitter_sets_ge_stars', 'K', 'empirical_tail_exact_fraction', 'empirical_tail_decimal', 'N7_decision', 'D8_window1_decision'])
    for r in recs: w.writerow([r['series'], r['prime'], r['m'], R.sci(r['x2'], 6), r['n_ge'], K, f"{r['emp'].numerator}/{r['emp'].denominator}", L.dec(r['emp'], 7), r['decision'], r['d8']])
print('total', round(time.time() - t_start), 's')
