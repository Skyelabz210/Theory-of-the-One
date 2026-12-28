# d8_n9.py (latticeD8): node D8-N9, pooled jitter control matched on the prime-factor restriction of the star numbers.
# stars 1..816, all n 0..4,000,000, K = 100000 jittered sets in 5 blocks of 20000, numpy default_rng seed 20261232.
import sys, csv, time, math
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
N4 = 4000000; T = N4 + 1; KB = 20000; NB = 5; K = KB * NB
isp = np.ones(N4 + 1, dtype=bool); isp[:2] = False
for q in range(2, math.isqrt(N4) + 1):
    if isp[q]: isp[q * q::q] = False
primes = np.nonzero(isp)[0]
badp = primes[(primes % 12 != 1) & (primes % 12 != 11)]
bad = np.zeros(N4 + 1, dtype=bool)
for q in badp.tolist(): bad[q::q] = True
good = ~bad; good[0] = False
cls = np.arange(1, N4 + 1, 12)
print('primes up to 4,000,000:', len(primes), '; primes that are not 1 or 11 mod 12:', len(badp), '; sieve done at', round(time.time() - t_start, 1), 's')
print('n = 1 mod 12 up to 4,000,000:', len(cls), '; of these with every prime factor 1 or 11 mod 12:', int(good[cls].sum()))
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_4000000.bin', dtype=np.uint32, mode='r', shape=(19, N4 + 1))
stars = R.star_positions(1, 816); s = len(stars)
ok = [bool(good[int(x)]) for x in stars]
print('star numbers 1..816 with every prime factor 1 or 11 mod 12:', sum(ok), 'of', s)
assert all(ok)
row0 = np.asarray(mm[0][:30001]).astype(np.int64); sg = np.where(row0 > 15015, row0 - 30030, row0)
nbad = 0
for n in range(1, 30001):
    two_n = 2 * n; tot = 0
    for m in range(1, math.isqrt(two_n // 3) + 2):
        if two_n % m == 0:
            t = two_n // m
            if t >= 3 * m + 1 and (m + t) % 2 == 1: tot += (-1) ** (m + (t - 3 * m - 1) // 2)
    if 4 * tot != int(sg[n]): nbad += 1
print('factor-pair formula for Q:f(n), n = 1..30000, against row 0 (signed small-integer read of the mod-30030 residues): entries that differ:', nbad, 'of 30000')
S = {k: 6 * k * (k - 1) + 1 for k in range(0, 818)}
assert S[0] == 1 and S[1] == 1 and S[816] == 3990241 and S[817] == 4000033
Bstar = []; sz_full = []; sz_star = []
for i in range(1, 817):
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(N4, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bs = B[good[B]]
    assert (Bs == S[i]).any() and len(Bs) >= 1
    Bstar.append(Bs); sz_full.append(len(B)); sz_star.append(len(Bs))
print('bucket sizes |B_i|: min', min(sz_full), 'max', max(sz_full), '; |B_i*|: min', min(sz_star), 'max', max(sz_star), '; buckets with |B_i*| = 1:', sum(1 for z in sz_star if z == 1), '; share of class members kept overall', len(cls) and sum(sz_star) / sum(sz_full) if False else '')
print('sum |B_i*| =', sum(sz_star), ' sum |B_i| =', sum(sz_full))
rng = np.random.default_rng(20261232); primes6 = (2, 3, 5, 7, 11, 13); d8 = ND.load_d8_decisions()
n7 = {}
with open('/home/claude/results/latticeD8/D8_N7_pooled_jitter_102_tests.csv') as fh:
    for r in csv.DictReader(fh): n7[(r['series'], int(r['prime']))] = r['empirical_tail_decimal']
res_all = {}; tabs = {}; kstar = {}; nge = {}; ksum = {}
for p in primes6:
    for i in range(17):
        res = (np.asarray(mm[i]) % p).astype(np.int8); res_all[(i, p)] = res
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Os = np.bincount(res[stars], minlength=p)
        cells, Lc, g = ND.kappa_tables(T, s, Ns); tabs[(i, p)] = (cells, Lc, g)
        kstar[(i, p)] = sum(g[a][int(Os[a])] for a in cells); nge[(i, p)] = 0; ksum[(i, p)] = 0
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for i in range(s): pos[:, i] = Bstar[i][rng.integers(0, len(Bstar[i]), size=KB)]
    assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= N4 and good[pos].all()
    for p in primes6:
        for i in range(17):
            cells, Lc, g = tabs[(i, p)]
            keys = ND.kappa_keys(cells, g, ND.counts_matrix(res_all[(i, p)][pos], p))
            ks = kstar[(i, p)]; nge[(i, p)] += sum(1 for k in keys if k >= ks); ksum[(i, p)] += sum(int(k) for k in keys)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
alpha = Fraction(1, 2040); recs = []
for p in primes6:
    for i, name in enumerate(R.SERIES):
        cells, Lc, g = tabs[(i, p)]; x2 = Fraction(kstar[(i, p)], T * s * Lc); n = nge[(i, p)]; emp = Fraction(1 + n, K + 1)
        jm = Fraction(ksum[(i, p)], K * T * s * Lc)
        ratio = (x2 / jm) if jm != 0 else None
        dec = 'REACHED' if emp < alpha else 'not reached'
        recs.append(dict(series=name, prime=p, m=len(cells), x2=x2, jm=jm, ratio=ratio, n_ge=n, emp=emp, decision=dec))
        print(f"N9 {name:4s} p={p:2d} m={len(cells):2d} X2(stars)={R.sci(x2,5)} jitter mean X2={R.sci(jm,5) if jm != 0 else '0'} ratio={R.sci(ratio,4) if ratio is not None else 'n/a'} sets >= stars: {n} of {K} -> tail {L.dec(emp,6)} -> {dec} (N7 tail {n7[(name,p)]}; D8 window 1: {d8[(name,p)]})")
reached = [(r['series'], r['prime']) for r in recs if r['decision'] == 'REACHED']
print('\nN9: tests with empirical tail < 1/2040:', len(reached), reached)
print('smallest empirical tails:', sorted([(L.dec(r['emp'], 6), r['series'], r['prime']) for r in recs])[:14])
print('number of tests with empirical tail < 0.01:', sum(1 for r in recs if r['emp'] < Fraction(1, 100)), '; < 0.05:', sum(1 for r in recs if r['emp'] < Fraction(1, 20)))
print('N9 status (pass: some (X,p) with empirical tail < 1/2040; fail: none):', 'PASS' if reached else 'FAIL')
with open('/home/claude/results/latticeD8/D8_N9_split_matched_jitter_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['series', 'prime', 'm_cells', 'X2_stars', 'X2_jitter_mean', 'ratio_stars_over_jitter_mean', 'jitter_sets_ge_stars', 'K', 'empirical_tail_exact_fraction', 'empirical_tail_decimal', 'N9_decision', 'N7_tail_decimal', 'D8_window1_decision'])
    for r in recs: w.writerow([r['series'], r['prime'], r['m'], R.sci(r['x2'], 6), R.sci(r['jm'], 6) if r['jm'] != 0 else '0', R.sci(r['ratio'], 5) if r['ratio'] is not None else 'n/a', r['n_ge'], K, f"{r['emp'].numerator}/{r['emp'].denominator}", L.dec(r['emp'], 7), r['decision'], n7[(r['series'], r['prime'])], d8[(r['series'], r['prime'])]])
print('total', round(time.time() - t_start), 's')
