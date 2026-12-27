# d8_n10.py (latticeD8): nodes D8-N10a (two-sided, X2 against the all-n counts) and D8-N10 (upper tail, X2 against the split-class counts).
# stars 1..816, buckets B_i* as in N9, K = 100000 jittered sets in 5 blocks of 20000, numpy default_rng seed 20261234.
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
cstar = cls[good[cls]]; Tp = len(cstar)
print('split class (n = 1 mod 12, 1 <= n <= 4,000,000, every prime factor 1 or 11 mod 12): T\' =', Tp)
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_4000000.bin', dtype=np.uint32, mode='r', shape=(19, N4 + 1))
stars = R.star_positions(1, 816); s = len(stars)
assert all(bool(good[int(x)]) for x in stars)
S = {k: 6 * k * (k - 1) + 1 for k in range(0, 818)}
Bstar = []
for i in range(1, 817):
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(N4, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bs = B[good[B]]
    assert (Bs == S[i]).any() and len(Bs) >= 1
    Bstar.append(Bs)
rng = np.random.default_rng(20261234); primes6 = (2, 3, 5, 7, 11, 13)
res_all = {}; tabA = {}; tabB = {}; ksA = {}; ksB = {}; Ostar = {}
cnt_ge_A = {}; cnt_le_A = {}; cnt_ge_B = {}; sumA = {}; sumB = {}; osum = {}
for p in primes6:
    for i in range(17):
        res = (np.asarray(mm[i]) % p).astype(np.int8); res_all[(i, p)] = res
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Nsp = [int(v) for v in np.bincount(res[cstar], minlength=p)]
        Os = np.bincount(res[stars], minlength=p); Ostar[(i, p)] = [int(v) for v in Os]
        tabA[(i, p)] = ND.kappa_tables(T, s, Ns); tabB[(i, p)] = ND.kappa_tables(Tp, s, Nsp)
        cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
        assert all(Nsp[a] > 0 for a in range(p) if Os[a] > 0)
        ksA[(i, p)] = sum(gA[a][int(Os[a])] for a in cA); ksB[(i, p)] = sum(gB[a][int(Os[a])] for a in cB)
        cnt_ge_A[(i, p)] = 0; cnt_le_A[(i, p)] = 0; cnt_ge_B[(i, p)] = 0; sumA[(i, p)] = 0; sumB[(i, p)] = 0; osum[(i, p)] = np.zeros(p, dtype=np.int64)
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for i in range(s): pos[:, i] = Bstar[i][rng.integers(0, len(Bstar[i]), size=KB)]
    assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= N4 and good[pos].all()
    for p in primes6:
        for i in range(17):
            cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
            cnt = ND.counts_matrix(res_all[(i, p)][pos], p)
            keysA = ND.kappa_keys(cA, gA, cnt); keysB = ND.kappa_keys(cB, gB, cnt)
            ka = ksA[(i, p)]; kb = ksB[(i, p)]
            cnt_ge_A[(i, p)] += sum(1 for k in keysA if k >= ka); cnt_le_A[(i, p)] += sum(1 for k in keysA if k <= ka)
            cnt_ge_B[(i, p)] += sum(1 for k in keysB if k >= kb)
            sumA[(i, p)] += sum(int(k) for k in keysA); sumB[(i, p)] += sum(int(k) for k in keysB)
            osum[(i, p)] += cnt.sum(axis=0)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
alpha = Fraction(1, 4080); recs = []
def dec1(num, den):
    q = (num * 10 + den // 2) // den
    return f'{q // 10}.{q % 10}'
for p in primes6:
    for i, name in enumerate(R.SERIES):
        cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
        xA = Fraction(ksA[(i, p)], T * s * LA); xB = Fraction(ksB[(i, p)], Tp * s * LB)
        jA = Fraction(sumA[(i, p)], K * T * s * LA); jB = Fraction(sumB[(i, p)], K * Tp * s * LB)
        nge = cnt_ge_A[(i, p)]; nle = cnt_le_A[(i, p)]; ngeB = cnt_ge_B[(i, p)]
        p2 = min(Fraction(1), Fraction(2 * (1 + min(nge, nle)), K + 1)); tB = Fraction(1 + ngeB, K + 1)
        dA = 'REACHED' if p2 < alpha else 'not reached'; dB = 'REACHED' if tB < alpha else 'not reached'
        direc = 'below' if xA < jA else ('above' if xA > jA else 'equal')
        E = [dec1(int(v), K) for v in osum[(i, p)]]
        recs.append(dict(series=name, prime=p, mA=len(cA), mB=len(cB), xA=xA, jA=jA, nge=nge, nle=nle, p2=p2, dA=dA, direc=direc, xB=xB, jB=jB, ngeB=ngeB, tB=tB, dB=dB, O=Ostar[(i, p)], E=E))
        rA = f'{R.sci(xA / jA, 4)}' if jA != 0 else 'n/a'; rB = f'{R.sci(xB / jB, 4)}' if jB != 0 else 'n/a'
        print(f"N10 {name:4s} p={p:2d} A: X2all(stars)={R.sci(xA,5)} jitter mean={R.sci(jA,5) if jA != 0 else '0'} ratio={rA} n_ge={nge} n_le={nle} p2={L.dec(p2,6)} {dA} ({direc}) | B: X2split(stars)={R.sci(xB,5)} jitter mean={R.sci(jB,5) if jB != 0 else '0'} ratio={rB} n_ge={ngeB} tail={L.dec(tB,6)} {dB} | O={Ostar[(i, p)]} E={E}")
rA_ = [(r['series'], r['prime'], r['direc']) for r in recs if r['dA'] == 'REACHED']
rB_ = [(r['series'], r['prime']) for r in recs if r['dB'] == 'REACHED']
print('\nN10a: tests with two-sided p2 < 1/4080:', len(rA_), rA_)
print('N10a: smallest p2:', sorted([(L.dec(r['p2'], 6), r['series'], r['prime'], r['direc']) for r in recs])[:20])
print('N10a status (pass: some p2 < 1/4080; fail: none):', 'PASS' if rA_ else 'FAIL')
print('N10: tests with upper tail < 1/4080:', len(rB_), rB_)
print('N10: smallest upper tails:', sorted([(L.dec(r['tB'], 6), r['series'], r['prime']) for r in recs])[:14])
print('N10: number with tail < 0.01:', sum(1 for r in recs if r['tB'] < Fraction(1, 100)), '; < 0.05:', sum(1 for r in recs if r['tB'] < Fraction(1, 20)))
print('N10 status (pass: some upper tail < 1/4080; fail: none):', 'PASS' if rB_ else 'FAIL')
print('N10a direction among the reaching tests: below', sum(1 for x in rA_ if x[2] == 'below'), ', above', sum(1 for x in rA_ if x[2] == 'above'))
with open('/home/claude/results/latticeD8/D8_N10_two_statistics_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['series', 'prime', 'm_cells_all_n', 'm_cells_split', 'X2all_stars', 'X2all_jitter_mean', 'A_sets_ge', 'A_sets_le', 'K', 'A_p2_exact_fraction', 'A_p2_decimal', 'N10a_decision', 'A_direction', 'X2split_stars', 'X2split_jitter_mean', 'B_sets_ge', 'B_tail_exact_fraction', 'B_tail_decimal', 'N10_decision', 'O_stars_by_residue', 'E_jitter_mean_by_residue'])
    for r in recs: w.writerow([r['series'], r['prime'], r['mA'], r['mB'], R.sci(r['xA'], 6), R.sci(r['jA'], 6) if r['jA'] != 0 else '0', r['nge'], r['nle'], K, f"{r['p2'].numerator}/{r['p2'].denominator}", L.dec(r['p2'], 7), r['dA'], r['direc'], R.sci(r['xB'], 6), R.sci(r['jB'], 6) if r['jB'] != 0 else '0', r['ngeB'], f"{r['tB'].numerator}/{r['tB'].denominator}", L.dec(r['tB'], 7), r['dB'], ' '.join(map(str, r['O'])), ' '.join(r['E'])])
print('total', round(time.time() - t_start), 's')
