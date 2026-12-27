# d8_n6.py (latticeD8): node D8-N6, jittered class-and-size-matched control, K = 20000 sets (seed 20261227), 102 tests, threshold 1/2040.
import sys, json, csv, time
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
mm = R.load_rows(); T = R.NMAX + 1; s = 483; K = 20000
stars = R.star_positions(1, 483); S = [1] + [int(v) for v in stars] + [6 * 484 * 483 + 1]
assert S[1] == 1 and S[2] == 13 and S[484] == 1402633
first = []; size = []
for i in range(1, 484):
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(-((-(S[i] + S[i + 1])) // 2) - 1, R.NMAX)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    assert f % 12 == 1 and last % 12 == 1 and f <= S[i] <= last
    first.append(f); size.append((last - f) // 12 + 1)
print('B_i sizes: min', min(size), 'max', max(size), 'first ten', size[:10], 'last five', size[-5:], ' number of i with |B_i| = 1:', sum(1 for v in size if v == 1))
rng = np.random.default_rng(20261227)
pos = np.empty((K, s), dtype=np.int64)
for i in range(s): pos[:, i] = first[i] + 12 * rng.integers(0, size[i], size=K)
assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= R.NMAX
print('jittered sets drawn:', pos.shape, ' distinct sets (rows):', len({tuple(r) for r in pos[:2000].tolist()}), 'of the first 2000')
d8 = ND.load_d8_decisions(); alpha = Fraction(1, 2040); recs = []; csvrows = []
for p in (2, 3, 5, 7, 11, 13):
    for i, name in enumerate(R.SERIES):
        res = (np.asarray(mm[i]) % p).astype(np.int64)
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Os = np.bincount(res[stars], minlength=p)
        cells, Lc, g = ND.kappa_tables(T, s, Ns)
        kstar = sum(g[a][int(Os[a])] for a in cells)
        keys = ND.kappa_keys(cells, g, ND.counts_matrix(res[pos], p))
        n_ge = sum(1 for k in keys if k >= kstar)
        emp = Fraction(1 + n_ge, K + 1); ks = sorted(keys)
        den = T * s * Lc
        q = lambda frac: Fraction(ks[min(K - 1, int(frac * K))], den)      # quantile positions (index arithmetic only)
        dec = 'REACHED' if emp < alpha else 'not reached'
        rec = dict(series=name, prime=p, m=len(cells), x2_star=Fraction(kstar, den), n_ge=n_ge, emp=emp, median=Fraction(ks[K // 2], den), q99=Fraction(ks[(99 * K) // 100], den), mx=Fraction(ks[-1], den), decision=dec, d8=d8[(name, p)])
        recs.append(rec)
        print(f"N6 {name:4s} p={p:2d} m={rec['m']:2d} X2(stars)={R.sci(rec['x2_star'],5)} jitter X2 median {R.sci(rec['median'],4)} q99 {R.sci(rec['q99'],4)} max {R.sci(rec['mx'],4)} | sets with X2 >= stars: {n_ge} of {K} -> empirical tail {L.dec(emp,5)} -> {dec} (D8 all-n: {rec['d8']})", flush=True)
reached = [(r['series'], r['prime']) for r in recs if r['decision'] == 'REACHED']
print('\nN6: tests with empirical tail < 1/2040:', len(reached), reached)
print('smallest empirical tails:', sorted([(L.dec(r['emp'], 5), r['series'], r['prime']) for r in recs])[:8])
d8r = [r for r in recs if r['d8'] == 'REACHES']
print('among the 30 tests that REACHED in D8: empirical tails range', L.dec(min(r['emp'] for r in d8r), 4), 'to', L.dec(max(r['emp'] for r in d8r), 4), '; number with empirical tail < 0.05:', sum(1 for r in d8r if r['emp'] < Fraction(1, 20)), 'of 30')
print('N6 status (pass: some (X,p) with empirical tail < 1/2040; fail: none):', 'PASS' if reached else 'FAIL')
with open('/home/claude/results/latticeD8/D8_N6_jitter_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['series', 'prime', 'm_cells', 'X2_stars', 'jitter_X2_median', 'jitter_X2_q99', 'jitter_X2_max', 'jitter_sets_ge_stars', 'K', 'empirical_tail_exact_fraction', 'empirical_tail_decimal', 'N6_decision', 'D8_all_n_decision'])
    for r in recs: w.writerow([r['series'], r['prime'], r['m'], R.sci(r['x2_star'], 6), R.sci(r['median'], 5), R.sci(r['q99'], 5), R.sci(r['mx'], 5), r['n_ge'], K, f"{r['emp'].numerator}/{r['emp'].denominator}", L.dec(r['emp'], 6), r['decision'], r['d8']])
