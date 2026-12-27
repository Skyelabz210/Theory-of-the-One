# d8_n6b.py (latticeD8): node D8-N6b, replicate of N6 with K = 200000 jittered sets (10 blocks of 20000, seed 20261229), 102 tests, threshold 1/2040.
import sys, json, csv, time
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
mm = R.load_rows(); T = R.NMAX + 1; s = 483; KB = 20000; NB = 10; K = KB * NB
stars = R.star_positions(1, 483); S = [1] + [int(v) for v in stars] + [6 * 484 * 483 + 1]
first = []; size = []
for i in range(1, 484):
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(-((-(S[i] + S[i + 1])) // 2) - 1, R.NMAX)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    assert f % 12 == 1 and last % 12 == 1 and f <= S[i] <= last
    first.append(f); size.append((last - f) // 12 + 1)
rng = np.random.default_rng(20261229)
primes = (2, 3, 5, 7, 11, 13); d8 = ND.load_d8_decisions()
res_all = {}; tabs = {}; kstar = {}; nge = {}
for p in primes:
    for i, name in enumerate(R.SERIES):
        res = (np.asarray(mm[i]) % p).astype(np.int8); res_all[(i, p)] = res
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Os = np.bincount(res[stars], minlength=p)
        cells, Lc, g = ND.kappa_tables(T, s, Ns); tabs[(i, p)] = (cells, Lc, g)
        kstar[(i, p)] = sum(g[a][int(Os[a])] for a in cells); nge[(i, p)] = 0
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for i in range(s): pos[:, i] = first[i] + 12 * rng.integers(0, size[i], size=KB)
    assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= R.NMAX
    for p in primes:
        for i in range(17):
            cells, Lc, g = tabs[(i, p)]
            keys = ND.kappa_keys(cells, g, ND.counts_matrix(res_all[(i, p)][pos], p))
            ks = kstar[(i, p)]; nge[(i, p)] += sum(1 for k in keys if k >= ks)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
alpha = Fraction(1, 2040); recs = []
old = {}
import csv as _csv
for row in _csv.DictReader(open('/home/claude/results/latticeD8/D8_N6_jitter_102_tests.csv')): old[(row['series'], int(row['prime']))] = int(row['jitter_sets_ge_stars'])
for p in primes:
    for i, name in enumerate(R.SERIES):
        cells, Lc, g = tabs[(i, p)]; x2 = Fraction(kstar[(i, p)], T * s * Lc); n = nge[(i, p)]; emp = Fraction(1 + n, K + 1)
        dec = 'REACHED' if emp < alpha else 'not reached'
        recs.append(dict(series=name, prime=p, m=len(cells), x2=x2, n_ge=n, emp=emp, decision=dec, d8=d8[(name, p)], n6=old[(name, p)]))
        print(f"N6b {name:4s} p={p:2d} m={len(cells):2d} X2(stars)={R.sci(x2,5)} sets with X2 >= stars: {n} of {K} (N6 at K=20000: {old[(name,p)]}) -> empirical tail {L.dec(emp,6)} -> {dec} (D8 all-n: {d8[(name,p)]})")
reached = [(r['series'], r['prime']) for r in recs if r['decision'] == 'REACHED']
print('\nN6b: tests with empirical tail < 1/2040:', len(reached), reached)
print('smallest empirical tails:', sorted([(L.dec(r['emp'], 6), r['series'], r['prime']) for r in recs])[:14])
d8r = [r for r in recs if r['d8'] == 'REACHES']
print('among the 30 tests that REACHED in D8: empirical tail range', L.dec(min(r['emp'] for r in d8r), 6), 'to', L.dec(max(r['emp'] for r in d8r), 6), '; with empirical tail < 0.01:', sum(1 for r in d8r if r['emp'] < Fraction(1, 100)), 'of 30; < 0.05:', sum(1 for r in d8r if r['emp'] < Fraction(1, 20)), 'of 30')
print('N6b status (pass: some (X,p) with empirical tail < 1/2040; fail: none):', 'PASS' if reached else 'FAIL')
with open('/home/claude/results/latticeD8/D8_N6b_jitter200k_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['series', 'prime', 'm_cells', 'X2_stars', 'jitter_sets_ge_stars_K200000', 'K', 'empirical_tail_exact_fraction', 'empirical_tail_decimal', 'N6b_decision', 'D8_all_n_decision', 'N6_sets_ge_stars_K20000'])
    for r in recs: w.writerow([r['series'], r['prime'], r['m'], R.sci(r['x2'], 6), r['n_ge'], K, f"{r['emp'].numerator}/{r['emp'].denominator}", L.dec(r['emp'], 7), r['decision'], r['d8'], r['n6']])
print('total', round(time.time() - t_start), 's')
