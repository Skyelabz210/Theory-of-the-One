# d8_n4.py (latticeD8): node D8-N4 in three versions on the second window (star indices 484..816, positions 1,400,001..4,000,000).
import sys, time, csv, json
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
BIN4 = '/home/claude/agents/latticeD8/ser17_30030_4000000.bin'; N4 = 4000000
mm = np.memmap(BIN4, dtype=np.uint32, mode='r', shape=(19, N4 + 1))
W0, W1 = 1400001, 4000000
stars = R.star_positions(484, 816); s = len(stars)
assert s == 333 and int(stars[0]) == 1402633 and int(stars[-1]) == 3990241 and 6 * 817 * 816 + 1 == 4000033 and all(int(v) % 12 == 1 for v in stars)
alpha = Fraction(1, 2040); primes = [2, 3, 5, 7, 11, 13]; d8 = ND.load_d8_decisions()
print('window 2: positions', W0, 'to', W1, '(T =', W1 - W0 + 1, '); stars k = 484..816:', s)
# ---- N4a: reference all n of the window
recsA = ND.run_node('N4a', mm, slice(W0, W1 + 1), stars, primes, alpha, verbose=False)
decA = [r['decision'] for r in recsA]
print(f'N4a (all n of the window, exact tails): REACHES {decA.count("REACHES")}, NOT_REACHED {decA.count("NOT_REACHED")}, UNSETTLED {decA.count("UNSETTLED")}')
for r in recsA: print(ND.compact('N4a', r['series'], r['prime'], r, r['seconds']))
# ---- N4b: reference all n = 1 mod 12 of the window
refB = slice(1400005, W1 + 1, 12); TB = len(range(1400005, W1 + 1, 12)); assert TB == 216667
recsB = ND.run_node('N4b', mm, refB, stars, primes, alpha, verbose=False)
decB = [r['decision'] for r in recsB]
print(f'\nN4b (all n = 1 mod 12 of the window, T = {TB}): REACHES {decB.count("REACHES")}, NOT_REACHED {decB.count("NOT_REACHED")}, UNSETTLED {decB.count("UNSETTLED")}')
for r in recsB: print(ND.compact('N4b', r['series'], r['prime'], r, r['seconds']))
# ---- N4c: jitter control in the window
K = 20000; T = W1 - W0 + 1
S = {k: 6 * k * (k - 1) + 1 for k in range(483, 818)}
first = []; size = []
for i in range(484, 817):
    lo = max(W0, -((-(S[i - 1] + S[i])) // 2)); hi = min(W1, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    assert f % 12 == 1 and last % 12 == 1 and f <= S[i] <= last and f >= W0 and last <= W1
    first.append(f); size.append((last - f) // 12 + 1)
print('\nN4c: B_i sizes: min', min(size), 'max', max(size), 'first five', size[:5], 'last five', size[-5:])
rng = np.random.default_rng(20261230)
pos = np.empty((K, s), dtype=np.int64)
for j in range(s): pos[:, j] = first[j] + 12 * rng.integers(0, size[j], size=K)
assert (pos % 12 == 1).all() and pos.min() >= W0 and pos.max() <= W1
recsC = []
for p in primes:
    for i, name in enumerate(R.SERIES):
        res = (np.asarray(mm[i]) % p).astype(np.int8)
        Ns = [int(v) for v in np.bincount(res[W0:W1 + 1], minlength=p)]; Os = np.bincount(res[stars], minlength=p)
        cells, Lc, g = ND.kappa_tables(T, s, Ns); den = T * s * Lc
        ks = sum(g[a][int(Os[a])] for a in cells)
        keys = ND.kappa_keys(cells, g, ND.counts_matrix(res[pos], p))
        n_ge = sum(1 for k in keys if k >= ks); emp = Fraction(1 + n_ge, K + 1)
        recsC.append(dict(series=name, prime=p, m=len(cells), x2=Fraction(ks, den), n_ge=n_ge, emp=emp, decision='REACHED' if emp < alpha else 'not reached'))
reachedC = [(r['series'], r['prime']) for r in recsC if r['decision'] == 'REACHED']
for r in recsC: print(f"N4c {r['series']:4s} p={r['prime']:2d} m={r['m']:2d} X2(stars)={R.sci(r['x2'],5)} sets with X2 >= stars: {r['n_ge']} of {K} -> empirical tail {L.dec(r['emp'],5)} -> {r['decision']}")
print(f'\nN4c (jitter control in the window): empirical tail < 1/2040 in {len(reachedC)} tests: {reachedC}')
print('smallest N4c empirical tails:', sorted([(L.dec(r['emp'], 5), r['series'], r['prime']) for r in recsC])[:10])
# ---- replication table: the tests with N6b empirical tail < 0.01 in window 1
n6b = {}
for row in csv.DictReader(open('/home/claude/results/latticeD8/D8_N6b_jitter200k_102_tests.csv')): n6b[(row['series'], int(row['prime']))] = Fraction(row['empirical_tail_exact_fraction'].split('/')[0] and int(row['empirical_tail_exact_fraction'].split('/')[0]), int(row['empirical_tail_exact_fraction'].split('/')[1]))
da = {(r['series'], r['prime']): r['decision'] for r in recsA}; db = {(r['series'], r['prime']): r['decision'] for r in recsB}; dc = {(r['series'], r['prime']): r for r in recsC}
print('\nREPLICATION TABLE: tests with window-1 jitter tail (N6b) < 0.01: window-1 D8 decision | window-2 N4a | N4b | N4c empirical tail')
for key in sorted(n6b, key=lambda k: n6b[k]):
    if n6b[key] < Fraction(1, 100):
        print(f"  {key[0]:4s} p={key[1]:2d}: N6b tail {L.dec(n6b[key],5)} | D8 {d8[key]:11s} | N4a {da[key]:11s} | N4b {db[key]:11s} | N4c tail {L.dec(dc[key]['emp'],5)}")
ND.write_csv(recsA, '/home/claude/results/latticeD8/D8_N4a_window2_all_n_102_tests.csv')
ND.write_csv(recsB, '/home/claude/results/latticeD8/D8_N4b_window2_class_102_tests.csv')
with open('/home/claude/results/latticeD8/D8_N4c_window2_jitter_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['series', 'prime', 'm_cells', 'X2_stars', 'jitter_sets_ge_stars', 'K', 'empirical_tail_exact_fraction', 'empirical_tail_decimal', 'N4c_decision'])
    for r in recsC: w.writerow([r['series'], r['prime'], r['m'], R.sci(r['x2'], 6), r['n_ge'], K, f"{r['emp'].numerator}/{r['emp'].denominator}", L.dec(r['emp'], 6), r['decision']])
print('\nN4a status (pass: some test REACHES):', 'PASS' if 'REACHES' in decA else ('BLOCKED' if 'UNSETTLED' in decA else 'FAIL'))
print('N4b status (pass: some test REACHES):', 'PASS' if 'REACHES' in decB else ('BLOCKED' if 'UNSETTLED' in decB else 'FAIL'))
print('N4c status (pass: some empirical tail < 1/2040):', 'PASS' if reachedC else 'FAIL')
print('total', round(time.time() - t_start), 's')
