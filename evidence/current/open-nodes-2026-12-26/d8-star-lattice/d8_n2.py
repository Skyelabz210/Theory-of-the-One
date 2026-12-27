# d8_n2.py (latticeD8): node D8-N2, calibration with K = 5000 random 483-subsets of {0..1,400,000} (seed 20261226), 102 tests; criteria (i), (ii'), (iii) of Addenda 1-2.
import sys, json, csv, time, math
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
mm = R.load_rows(); T = R.NMAX + 1; s = 483; K = 5000
stars = R.star_positions(1, 483)
rng = np.random.default_rng(20261226)
pos = np.empty((K, s), dtype=np.int64)
for k in range(K): pos[k] = rng.choice(T, size=s, replace=False)
assert all(len(set(r)) == s for r in pos[:50].tolist())
d8 = {}
for p in (2, 3, 5, 7, 11, 13):
    for r in json.load(open(f'/home/claude/results/latticeD8/D8_tests_p{p}.json')): d8[(r['series'], p)] = r
def fr(v): return None if v is None else Fraction(int(v[0]), int(v[1]))
a0 = Fraction(1, 2040); rows = []; viol_i = viol_ii = viol_iii = 0; t0 = time.time()
for p in (2, 3, 5, 7, 11, 13):
    for i, name in enumerate(R.SERIES):
        res = (np.asarray(mm[i]) % p).astype(np.int64)
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Os = np.bincount(res[stars], minlength=p)
        cells, Lc, g = ND.kappa_tables(T, s, Ns); m = len(cells); den = T * s * Lc
        keys = ND.kappa_keys(cells, g, ND.counts_matrix(res[pos], p)); ks = sum(g[a][int(Os[a])] for a in cells)
        # (i) sample mean of X2 against the exact mean, within 3 standard errors (squared form, exact)
        S1 = sum(keys); S2 = sum(k * k for k in keys)
        mean = Fraction(S1, K * den); Ex = Fraction((m - 1) * (T - s), T - 1)
        var = (Fraction(S2, den * den) - Fraction(S1 * S1, K * den * den)) / (K - 1) if K > 1 else Fraction(0)
        off = (mean - Ex) ** 2; lim = 9 * var / K
        bad_i = (off > lim) and m >= 2
        z2 = (off * K / var) if var > 0 else Fraction(0)
        # (ii') consistency of the exact-tail enclosure with the count of random sets at or above the stars
        n_ge = sum(1 for k in keys if k >= ks); rec = d8[(name, p)]
        lo = fr(rec['lo']); up = fr(rec['up']); emp_freq = Fraction(n_ge, K)
        tstar = emp_freq if lo <= emp_freq <= up else (lo if emp_freq < lo else up)
        Kt = K * tstar
        if m < 2: bad_ii = False
        elif Kt >= 5: bad_ii = (n_ge - Kt) ** 2 > 16 * Kt * (1 - tstar)
        else: bad_ii = n_ge > 20
        # (iii) share of random sets whose leave-one-out empirical tail (count of sets at or above, itself included, over K) is below 1/2040
        sk = sorted(keys); cnt_below = 0
        import bisect
        for k in keys:
            ge = K - bisect.bisect_left(sk, k)
            if Fraction(ge, K) < a0: cnt_below += 1
        share = Fraction(cnt_below, K)
        bad_iii = share > a0 and (share - a0) ** 2 > 9 * a0 * (1 - a0) / K
        viol_i += bad_i; viol_ii += bad_ii; viol_iii += bad_iii
        rows.append((name, p, m, mean, Ex, z2, n_ge, lo, up, emp_freq, bad_i, bad_ii, bad_iii, share))
        print(f"N2 {name:4s} p={p:2d} m={m:2d} (i) mean X2 {R.sci(mean,5)} vs exact {R.sci(Ex,5)} z^2={L.dec(z2,3)} {'VIOLATES' if bad_i else 'ok'} | (ii') sets>=stars {n_ge}/{K} vs D8 tail [{R.sci(lo,3)}, {R.sci(up,3)}] {'INCONSISTENT' if bad_ii else 'ok'} | (iii) share {L.dec(share,5)} {'VIOLATES' if bad_iii else 'ok'}", flush=True)
print(f'\nviolations: (i) {viol_i} of 102 (chance expectation about 0.27); (ii\') {viol_ii} of 102 (chance expectation about 0.01); (iii) {viol_iii} of 102 (cannot occur by construction, share <= 2/K = {L.dec(Fraction(2, K), 5)})')
print('N2 status (pass: no violation of (i), (ii\'), (iii)):', 'PASS' if (viol_i + viol_ii + viol_iii) == 0 else 'FAIL')
print('largest z^2 among (i):', L.dec(max(r[5] for r in rows), 3), ' (3-sigma limit is 9);  number of tests with z^2 > 4:', sum(1 for r in rows if r[5] > 4), ' (chance expectation about 4.6 of 102 for a normal statistic)')
with open('/home/claude/results/latticeD8/D8_N2_calibration_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['series', 'prime', 'm_cells', 'sample_mean_X2', 'exact_mean_X2', 'z_squared', 'criterion_i_violated', 'sets_ge_stars_K5000', 'D8_tail_lower', 'D8_tail_upper', 'criterion_ii_prime_inconsistent', 'share_loo_tail_below_1_2040', 'criterion_iii_violated'])
    for r in rows: w.writerow([r[0], r[1], r[2], R.sci(r[3], 6), R.sci(r[4], 6), L.dec(r[5], 4), r[10], r[6], R.sci(r[7], 4), R.sci(r[8], 4), r[11], L.dec(r[13], 5), r[12]])
print('total', round(time.time() - t0), 's')
