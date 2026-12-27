# d8_n13.py (latticeD8): node D8-N13, window 3 replication of the (phi1, 7/11/13) lead with the divisor-count-matched jitter.
# stars 817..1155, positions 4,000,001..8,000,000, K = 100000 in 5 blocks of 20000, numpy default_rng seed 20261238.  Exact integers / Fractions on every result path.
import sys, csv, time, math
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
NN = 8000000; W0 = 4000001; T = NN - W0 + 1; KB = 20000; NB = 5; K = KB * NB
DEC = [('phi1', 7), ('phi1', 11), ('phi1', 13)]; alpha13 = Fraction(1, 60)
isp = np.ones(NN + 1, dtype=bool); isp[:2] = False
for q in range(2, math.isqrt(NN) + 1):
    if isp[q]: isp[q * q::q] = False
primes = np.nonzero(isp)[0]
badp = primes[(primes % 12 != 1) & (primes % 12 != 11)]
bad = np.zeros(NN + 1, dtype=bool)
for q in badp.tolist(): bad[q::q] = True
good = ~bad; good[0] = False
first = W0 + ((1 - W0) % 12); cls = np.arange(first, NN + 1, 12); cstar = cls[good[cls]]; Tp = len(cstar)
print('window 3: positions', W0, 'to', NN, '(T =', T, '); n = 1 mod 12 in the window:', len(cls), '; split class: T\' =', Tp)
tau = np.zeros(NN + 1, dtype=np.int32)
for d in range(1, math.isqrt(NN) + 1):
    tau[d * d::d] += 2; tau[d * d] -= 1
ok = all(int(tau[n]) == sum(1 for d in range(1, n + 1) if n % d == 0) for n in range(1, 2001))
print('divisor-count sieve checked against direct counting for n = 1..2000:', ok, '; tau(12) =', int(tau[12]), ', tau(1) =', int(tau[1]), ', tau(8000000) =', int(tau[8000000]))
assert ok
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_8000000.bin', dtype=np.uint32, mode='r', shape=(19, NN + 1))
stars = R.star_positions(817, 1155); s = len(stars)
S = {k: 6 * k * (k - 1) + 1 for k in range(816, 1158)}
assert s == 339 and int(stars[0]) == S[817] == 4000033 and int(stars[-1]) == S[1155] == 7997221 and S[1156] == 8011081 and W0 <= int(stars[0]) and int(stars[-1]) <= NN
assert all(bool(good[int(x)]) for x in stars)
Bt = []
for i in range(817, 1156):
    lo = max(W0, -((-(S[i - 1] + S[i])) // 2)); hi = min(NN, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bs = B[good[B]]
    assert (Bs == S[i]).any()
    Btt = Bs[tau[Bs] == tau[S[i]]]; assert (Btt == S[i]).any() and len(Btt) >= 1
    Bt.append(Btt)
sz = np.array([len(b) for b in Bt]); szl = sorted(int(v) for v in sz); medf = Fraction(szl[len(szl) // 2]) if len(szl) % 2 else Fraction(szl[len(szl) // 2 - 1] + szl[len(szl) // 2], 2)
tsum = int(tau[stars].sum())
print(f'stars 817..1155 (s = {s}): tau-matched bucket sizes: min {int(sz.min())}, median {L.dec(medf, 1)}, max {int(sz.max())}; buckets with fewer than 5 members: {int((sz < 5).sum())} of {s}; singletons: {int((sz == 1).sum())}; mean tau of the stars {L.dec(Fraction(tsum, s), 3)} (exact sum {tsum})')
rng = np.random.default_rng(20261238); primes6 = (2, 3, 5, 7, 11, 13)
res_w = {}; tabA = {}; tabB = {}; ksA = {}; ksB = {}; Ostar = {}
cnt_ge_A = {}; cnt_le_A = {}; cnt_ge_B = {}; sumA = {}; sumB = {}; osum = {}
sw = stars - W0; cw = cstar - W0
for p in primes6:
    for i in range(17):
        res = (np.asarray(mm[i, W0:NN + 1]) % p).astype(np.int8); res_w[(i, p)] = res
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Nsp = [int(v) for v in np.bincount(res[cw], minlength=p)]
        Os = np.bincount(res[sw], minlength=p); Ostar[(i, p)] = [int(v) for v in Os]
        tabA[(i, p)] = ND.kappa_tables(T, s, Ns); tabB[(i, p)] = ND.kappa_tables(Tp, s, Nsp)
        cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
        assert all(Nsp[a] > 0 for a in range(p) if Os[a] > 0)
        ksA[(i, p)] = sum(gA[a][int(Os[a])] for a in cA); ksB[(i, p)] = sum(gB[a][int(Os[a])] for a in cB)
        cnt_ge_A[(i, p)] = 0; cnt_le_A[(i, p)] = 0; cnt_ge_B[(i, p)] = 0; sumA[(i, p)] = 0; sumB[(i, p)] = 0; osum[(i, p)] = np.zeros(p, dtype=np.int64)
tau_sum_jit = 0
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for i in range(s): pos[:, i] = Bt[i][rng.integers(0, len(Bt[i]), size=KB)]
    assert (pos % 12 == 1).all() and pos.min() >= W0 and pos.max() <= NN and good[pos].all()
    tau_sum_jit += int(tau[pos].sum())
    posr = pos - W0
    for p in primes6:
        for i in range(17):
            cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
            cnt = ND.counts_matrix(res_w[(i, p)][posr], p)
            keysA = ND.kappa_keys(cA, gA, cnt); keysB = ND.kappa_keys(cB, gB, cnt)
            ka = ksA[(i, p)]; kb = ksB[(i, p)]
            cnt_ge_A[(i, p)] += sum(1 for k in keysA if k >= ka); cnt_le_A[(i, p)] += sum(1 for k in keysA if k <= ka)
            cnt_ge_B[(i, p)] += sum(1 for k in keysB if k >= kb)
            sumA[(i, p)] += sum(int(k) for k in keysA); sumB[(i, p)] += sum(int(k) for k in keysB)
            osum[(i, p)] += cnt.sum(axis=0)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
print(f'integer tau sums: stars {tsum} x {K} = {tsum * K} versus jittered sets {tau_sum_jit}')
def dec1(num, den):
    q = (num * 10 + den // 2) // den
    return f'{q // 10}.{q % 10}'
recs = []
for p in primes6:
    for i, name in enumerate(R.SERIES):
        cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
        xA = Fraction(ksA[(i, p)], T * s * LA); xB = Fraction(ksB[(i, p)], Tp * s * LB)
        jA = Fraction(sumA[(i, p)], K * T * s * LA); jB = Fraction(sumB[(i, p)], K * Tp * s * LB)
        nge = cnt_ge_A[(i, p)]; nle = cnt_le_A[(i, p)]; ngeB = cnt_ge_B[(i, p)]
        p2 = min(Fraction(1), Fraction(2 * (1 + min(nge, nle)), K + 1)); upA = Fraction(1 + nge, K + 1); tB = Fraction(1 + ngeB, K + 1)
        direc = 'below' if nle < nge else ('above' if nge < nle else 'equal')
        E = [dec1(int(v), K) for v in osum[(i, p)]]
        recs.append(dict(series=name, prime=p, xA=xA, jA=jA, nge=nge, nle=nle, p2=p2, upA=upA, direc=direc, xB=xB, jB=jB, ngeB=ngeB, tB=tB, O=Ostar[(i, p)], E=E, dec=((name, p) in DEC)))
        rA = R.sci(xA / jA, 4) if jA != 0 else 'n/a'
        if (name, p) in DEC:
            print(f"N13 {name:4s} p={p:2d} A*: X2all(stars)={R.sci(xA,5)} jitter mean={R.sci(jA,5)} ratio={rA} n_ge={nge} n_le={nle} upper tail={L.dec(upA,6)} two-sided p2={L.dec(p2,6)} ({direc}){' REPLICATED' if upA < alpha13 else ''} | B : X2split(stars)={R.sci(xB,5)} n_ge={ngeB} tail={L.dec(tB,6)} | O={Ostar[(i, p)]} E={E}")
print('\nN13 threshold 0.05 / 3 = 1/60')
dec_recs = [r for r in recs if r['dec']]
print('N13 triples with upper tail below 1/60:', [(r['series'], r['prime'], L.dec(r['upA'], 6)) for r in dec_recs if r['upA'] < alpha13])
print('N13 triples not below 1/60:', [(r['series'], r['prime'], L.dec(r['upA'], 6)) for r in dec_recs if not r['upA'] < alpha13])
newA = [(r['series'], r['prime'], r['direc'], L.dec(r['p2'], 6)) for r in recs if (not r['dec']) and r['p2'] < Fraction(1, 4080)]; newB = [(r['series'], r['prime'], L.dec(r['tB'], 6)) for r in recs if r['tB'] < Fraction(1, 4080)]
print('exploratory, tests outside the three triples with two-sided p2 below 1/4080 (statistic A):', newA, '; statistic B upper tail below 1/4080 (all tests):', newB)
print('exploratory, number of tests with two-sided p2 < 0.05 (statistic A):', sum(1 for r in recs if r['p2'] < Fraction(1, 20)), 'of', len(recs), '; direction above among them:', sum(1 for r in recs if r['p2'] < Fraction(1, 20) and r['direc'] == 'above'), ', below:', sum(1 for r in recs if r['p2'] < Fraction(1, 20) and r['direc'] == 'below'))
ok13 = any(r['upA'] < alpha13 for r in dec_recs)
print('N13 status (pass: some of the three triples with upper tail < 1/60; fail: none):', 'PASS' if ok13 else 'FAIL')
with open('/home/claude/results/latticeD8/D8_N13_window3_tau_matched_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['series', 'prime', 'in_decisive_three', 'X2all_stars', 'X2all_jitter_mean', 'A_sets_ge', 'A_sets_le', 'K', 'A_upper_tail_exact_fraction', 'A_upper_tail_decimal', 'A_p2_exact_fraction', 'A_p2_decimal', 'A_direction', 'X2split_stars', 'X2split_jitter_mean', 'B_sets_ge', 'B_tail_exact_fraction', 'B_tail_decimal', 'O_stars_by_residue', 'E_jitter_mean_by_residue'])
    for r in recs: w.writerow([r['series'], r['prime'], r['dec'], R.sci(r['xA'], 6), R.sci(r['jA'], 6) if r['jA'] != 0 else '0', r['nge'], r['nle'], K, f"{r['upA'].numerator}/{r['upA'].denominator}", L.dec(r['upA'], 7), f"{r['p2'].numerator}/{r['p2'].denominator}", L.dec(r['p2'], 7), r['direc'], R.sci(r['xB'], 6), R.sci(r['jB'], 6) if r['jB'] != 0 else '0', r['ngeB'], f"{r['tB'].numerator}/{r['tB'].denominator}", L.dec(r['tB'], 7), ' '.join(map(str, r['O'])), ' '.join(r['E'])])
print('total', round(time.time() - t_start), 's')
