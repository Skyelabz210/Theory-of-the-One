# d8_n8.py (latticeD8): node D8-N8, window 3 replication of the triples that reached in N10a (statistic A, two-sided) and N10 (statistic B, upper tail).
# stars 817..1155 (S_817 = 4,000,033 ... S_1155 = 7,997,221), all n 4,000,001..8,000,000, K = 100000 jittered sets in 5 blocks of 20000, numpy default_rng seed 20261235.
import sys, csv, time, math
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
NN = 8000000; W0 = 4000001; T = NN - W0 + 1; KB = 20000; NB = 5; K = KB * NB
R10A = set(); R10B = set()
with open('/home/claude/results/latticeD8/D8_N10_two_statistics_102_tests.csv') as fh:
    for r in csv.DictReader(fh):
        if r['N10a_decision'] == 'REACHED': R10A.add((r['series'], int(r['prime'])))
        if r['N10_decision'] == 'REACHED': R10B.add((r['series'], int(r['prime'])))
nR = len(R10A) + len(R10B); alpha8 = Fraction(1, 20 * nR)
print('R10: A-type triples', len(R10A), ', B-type triples', len(R10B), ', |R10| =', nR, '; Bonferroni threshold 0.05 / |R10| = 1/' + str(20 * nR))
print('A-type:', sorted(R10A)); print('B-type:', sorted(R10B))
isp = np.ones(NN + 1, dtype=bool); isp[:2] = False
for q in range(2, math.isqrt(NN) + 1):
    if isp[q]: isp[q * q::q] = False
primes = np.nonzero(isp)[0]
badp = primes[(primes % 12 != 1) & (primes % 12 != 11)]
bad = np.zeros(NN + 1, dtype=bool)
for q in badp.tolist(): bad[q::q] = True
good = ~bad; good[0] = False
first = W0 + ((1 - W0) % 12); cls = np.arange(first, NN + 1, 12); cstar = cls[good[cls]]; Tp = len(cstar)
print('window 3: positions', W0, 'to', NN, '(T =', T, '); n = 1 mod 12 in the window:', len(cls), '; split class (every prime factor 1 or 11 mod 12): T\' =', Tp)
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_8000000.bin', dtype=np.uint32, mode='r', shape=(19, NN + 1))
stars = R.star_positions(817, 1155); s = len(stars)
S = {k: 6 * k * (k - 1) + 1 for k in range(816, 1158)}
assert s == 339 and int(stars[0]) == S[817] == 4000033 and int(stars[-1]) == S[1155] == 7997221 and S[1156] == 8011081 and W0 <= int(stars[0]) and int(stars[-1]) <= NN
assert all(bool(good[int(x)]) for x in stars)
Bstar = []; szf = []
for i in range(817, 1156):
    lo = max(W0, -((-(S[i - 1] + S[i])) // 2)); hi = min(NN, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bs = B[good[B]]
    assert (Bs == S[i]).any() and len(Bs) >= 1
    Bstar.append(Bs); szf.append(len(B))
print('bucket sizes |B_i|: min', min(szf), 'max', max(szf), '; |B_i*|: min', min(len(b) for b in Bstar), 'max', max(len(b) for b in Bstar))
rng = np.random.default_rng(20261235); primes6 = (2, 3, 5, 7, 11, 13)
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
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for i in range(s): pos[:, i] = Bstar[i][rng.integers(0, len(Bstar[i]), size=KB)]
    assert (pos % 12 == 1).all() and pos.min() >= W0 and pos.max() <= NN and good[pos].all()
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
        p2 = min(Fraction(1), Fraction(2 * (1 + min(nge, nle)), K + 1)); lowA = Fraction(1 + nle, K + 1); tB = Fraction(1 + ngeB, K + 1)
        memA = (name, p) in R10A; memB = (name, p) in R10B
        repA = memA and p2 < alpha8; repB = memB and tB < alpha8
        direc = 'below' if xA < jA else ('above' if xA > jA else 'equal')
        E = [dec1(int(v), K) for v in osum[(i, p)]]
        recs.append(dict(series=name, prime=p, mA=len(cA), mB=len(cB), xA=xA, jA=jA, nge=nge, nle=nle, p2=p2, lowA=lowA, memA=memA, repA=repA, direc=direc, xB=xB, jB=jB, ngeB=ngeB, tB=tB, memB=memB, repB=repB, O=Ostar[(i, p)], E=E))
        rA = R.sci(xA / jA, 4) if jA != 0 else 'n/a'; rB = R.sci(xB / jB, 4) if jB != 0 else 'n/a'
        print(f"N8 {name:4s} p={p:2d} A{'*' if memA else ' '}: X2all(stars)={R.sci(xA,5)} jitter mean={R.sci(jA,5) if jA != 0 else '0'} ratio={rA} n_ge={nge} n_le={nle} p2={L.dec(p2,6)} lower tail={L.dec(lowA,6)} ({direc}){' REPLICATED' if repA else ''} | B{'*' if memB else ' '}: X2split(stars)={R.sci(xB,5)} jitter mean={R.sci(jB,5) if jB != 0 else '0'} ratio={rB} n_ge={ngeB} tail={L.dec(tB,6)}{' REPLICATED' if repB else ''} | O={Ostar[(i, p)]} E={E}")
mA_ = [r for r in recs if r['memA']]; mB_ = [r for r in recs if r['memB']]
print('\nN8 threshold 0.05 / |R10| = 1/' + str(20 * nR))
print('A-type triples replicated (p2 < threshold):', sum(1 for r in mA_ if r['repA']), 'of', len(mA_), '; with p2 < 0.05:', sum(1 for r in mA_ if r['p2'] < Fraction(1, 20)), '; stars below the jitter mean:', sum(1 for r in mA_ if r['direc'] == 'below'), '; lower tail (1 + n_le)/(K + 1) < 0.05:', sum(1 for r in mA_ if r['lowA'] < Fraction(1, 20)))
print('B-type triples replicated (upper tail < threshold):', sum(1 for r in mB_ if r['repB']), 'of', len(mB_), '; with upper tail < 0.05:', sum(1 for r in mB_ if r['tB'] < Fraction(1, 20)))
print('A-type replicated:', [(r['series'], r['prime'], r['direc']) for r in mA_ if r['repA']])
print('B-type replicated:', [(r['series'], r['prime']) for r in mB_ if r['repB']])
print('A-type not replicated:', [(r['series'], r['prime'], L.dec(r['p2'], 5), r['direc']) for r in mA_ if not r['repA']])
print('B-type not replicated:', [(r['series'], r['prime'], L.dec(r['tB'], 5)) for r in mB_ if not r['repB']])
newA = [(r['series'], r['prime'], r['direc']) for r in recs if (not r['memA']) and r['p2'] < Fraction(1, 4080)]; newB = [(r['series'], r['prime']) for r in recs if (not r['memB']) and r['tB'] < Fraction(1, 4080)]
print('exploratory, tests outside R10 below 1/4080: statistic A', newA, '; statistic B', newB)
ok = any(r['repA'] or r['repB'] for r in recs)
print('N8 status (pass: some triple of R10 with tail < 0.05 / |R10|; fail: none):', 'PASS' if ok else 'FAIL')
with open('/home/claude/results/latticeD8/D8_N8_window3_102_tests.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['series', 'prime', 'in_R10_A', 'in_R10_B', 'm_cells_all_n', 'm_cells_split', 'X2all_stars', 'X2all_jitter_mean', 'A_sets_ge', 'A_sets_le', 'K', 'A_p2_exact_fraction', 'A_p2_decimal', 'A_lower_tail_decimal', 'A_direction', 'A_replicated', 'X2split_stars', 'X2split_jitter_mean', 'B_sets_ge', 'B_tail_exact_fraction', 'B_tail_decimal', 'B_replicated', 'O_stars_by_residue', 'E_jitter_mean_by_residue'])
    for r in recs: w.writerow([r['series'], r['prime'], r['memA'], r['memB'], r['mA'], r['mB'], R.sci(r['xA'], 6), R.sci(r['jA'], 6) if r['jA'] != 0 else '0', r['nge'], r['nle'], K, f"{r['p2'].numerator}/{r['p2'].denominator}", L.dec(r['p2'], 7), L.dec(r['lowA'], 7), r['direc'], r['repA'], R.sci(r['xB'], 6), R.sci(r['jB'], 6) if r['jB'] != 0 else '0', r['ngeB'], f"{r['tB'].numerator}/{r['tB'].denominator}", L.dec(r['tB'], 7), r['repB'], ' '.join(map(str, r['O'])), ' '.join(r['E'])])
print('total', round(time.time() - t_start), 's')
