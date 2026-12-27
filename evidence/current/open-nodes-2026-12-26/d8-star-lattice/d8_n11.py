# d8_n11.py (latticeD8): node D8-N11, relatives of the stars: the sets S_i + c (c = -60, -84) against the prime-factor-matched jitter, with the stars i = 15..816 as control.
# K = 100000 jittered sets in 5 blocks of 20000, numpy default_rng seed 20261236.
import sys, csv, time, math
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R, d8_nodes as ND
t_start = time.time()
N4 = 4000000; T = N4 + 1; KB = 20000; NB = 5; K = KB * NB; I0 = 15
R10A = set(); R10B = set()
with open('/home/claude/results/latticeD8/D8_N10_two_statistics_102_tests.csv') as fh:
    for r in csv.DictReader(fh):
        if r['N10a_decision'] == 'REACHED': R10A.add((r['series'], int(r['prime'])))
        if r['N10_decision'] == 'REACHED': R10B.add((r['series'], int(r['prime'])))
nR = len(R10A) + len(R10B); alpha11 = Fraction(1, 20 * nR)
print('R10: A-type', len(R10A), ', B-type', len(R10B), ', |R10| =', nR, '; threshold 0.05 / |R10| = 1/' + str(20 * nR))
isp = np.ones(N4 + 1, dtype=bool); isp[:2] = False
for q in range(2, math.isqrt(N4) + 1):
    if isp[q]: isp[q * q::q] = False
primes = np.nonzero(isp)[0]; badp = primes[(primes % 12 != 1) & (primes % 12 != 11)]
bad = np.zeros(N4 + 1, dtype=bool)
for q in badp.tolist(): bad[q::q] = True
good = ~bad; good[0] = False
cls = np.arange(1, N4 + 1, 12); cstar = cls[good[cls]]; Tp = len(cstar)
print('split class: T\' =', Tp)
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_4000000.bin', dtype=np.uint32, mode='r', shape=(19, N4 + 1))
S = {k: 6 * k * (k - 1) + 1 for k in range(0, 818)}
idx = list(range(I0, 817)); s = len(idx)
sets = {'stars': np.array([S[i] for i in idx], dtype=np.int64), 'c-60': np.array([S[i] - 60 for i in idx], dtype=np.int64), 'c-84': np.array([S[i] - 84 for i in idx], dtype=np.int64)}
Bstar = []
for i in idx:
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(N4, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bs = B[good[B]]
    assert (Bs == S[i]).any() and len(Bs) >= 1
    for lab, arr in sets.items():
        v = int(arr[i - I0]); assert lo <= v <= hi and v % 12 == 1 and bool(good[v]), (lab, i, v)
    Bstar.append(Bs)
print('sets:', {k: (len(v), int(v[0]), int(v[-1])) for k, v in sets.items()}, '; all members 1 mod 12, split-class and inside their own bucket range: asserted')
rng = np.random.default_rng(20261236); primes6 = (2, 3, 5, 7, 11, 13)
res_all = {}; tabA = {}; tabB = {}; ksA = {}; ksB = {}; Ostar = {}
cge = {}; cle = {}; cgeB = {}
for p in primes6:
    for i in range(17):
        res = (np.asarray(mm[i]) % p).astype(np.int8); res_all[(i, p)] = res
        Ns = [int(v) for v in np.bincount(res, minlength=p)]; Nsp = [int(v) for v in np.bincount(res[cstar], minlength=p)]
        tabA[(i, p)] = ND.kappa_tables(T, s, Ns); tabB[(i, p)] = ND.kappa_tables(Tp, s, Nsp)
        cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
        for lab, arr in sets.items():
            Os = np.bincount(res[arr], minlength=p); Ostar[(lab, i, p)] = [int(v) for v in Os]
            assert all(Nsp[a] > 0 for a in range(p) if Os[a] > 0)
            ksA[(lab, i, p)] = sum(gA[a][int(Os[a])] for a in cA); ksB[(lab, i, p)] = sum(gB[a][int(Os[a])] for a in cB)
            cge[(lab, i, p)] = 0; cle[(lab, i, p)] = 0; cgeB[(lab, i, p)] = 0
for b in range(NB):
    pos = np.empty((KB, s), dtype=np.int64)
    for j in range(s): pos[:, j] = Bstar[j][rng.integers(0, len(Bstar[j]), size=KB)]
    assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= N4 and good[pos].all()
    for p in primes6:
        for i in range(17):
            cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
            cnt = ND.counts_matrix(res_all[(i, p)][pos], p)
            keysA = ND.kappa_keys(cA, gA, cnt); keysB = ND.kappa_keys(cB, gB, cnt)
            for lab in sets:
                ka = ksA[(lab, i, p)]; kb = ksB[(lab, i, p)]
                cge[(lab, i, p)] += sum(1 for k in keysA if k >= ka); cle[(lab, i, p)] += sum(1 for k in keysA if k <= ka); cgeB[(lab, i, p)] += sum(1 for k in keysB if k >= kb)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
recs = []
for lab in sets:
    for p in primes6:
        for i, name in enumerate(R.SERIES):
            cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
            xA = Fraction(ksA[(lab, i, p)], T * s * LA); xB = Fraction(ksB[(lab, i, p)], Tp * s * LB)
            nge = cge[(lab, i, p)]; nle = cle[(lab, i, p)]; ngeB = cgeB[(lab, i, p)]
            p2 = min(Fraction(1), Fraction(2 * (1 + min(nge, nle)), K + 1)); tB = Fraction(1 + ngeB, K + 1)
            memA = (name, p) in R10A; memB = (name, p) in R10B
            direc = 'below' if nle < nge else ('above' if nge < nle else 'equal')
            recs.append(dict(lab=lab, series=name, prime=p, xA=xA, xB=xB, nge=nge, nle=nle, p2=p2, ngeB=ngeB, tB=tB, memA=memA, memB=memB, repA=memA and p2 < alpha11, repB=memB and tB < alpha11, direc=direc, O=Ostar[(lab, i, p)]))
            if memA or memB:
                print(f"N11 {lab:5s} {name:4s} p={p:2d} A{'*' if memA else ' '}: X2all={R.sci(xA,5)} n_ge={nge} n_le={nle} p2={L.dec(p2,6)} ({direc}){' PASS' if memA and p2 < alpha11 else ''} | B{'*' if memB else ' '}: X2split={R.sci(xB,5)} n_ge={ngeB} tail={L.dec(tB,6)}{' PASS' if memB and tB < alpha11 else ''} | O={Ostar[(lab, i, p)]}")
print('\nN11 threshold 0.05 / |R10| = 1/' + str(20 * nR))
verdict = {}
for lab in sets:
    rs = [r for r in recs if r['lab'] == lab]
    a = [r for r in rs if r['memA']]; bb = [r for r in rs if r['memB']]
    na = sum(1 for r in a if r['repA']); nb = sum(1 for r in bb if r['repB'])
    print(f"N11 set {lab}: A-type triples below 1/640: {na} of {len(a)}; with p2 < 0.05: {sum(1 for r in a if r['p2'] < Fraction(1, 20))}; direction below: {sum(1 for r in a if r['direc'] == 'below')}, above: {sum(1 for r in a if r['direc'] == 'above')} | B-type triples below 1/640: {nb} of {len(bb)}; with tail < 0.05: {sum(1 for r in bb if r['tB'] < Fraction(1, 20))}")
    verdict[lab] = (na + nb) > 0
print('set passes (some R10 triple below 1/640):', verdict)
if not verdict['stars']: status = 'BLOCKED (the star control itself has no R10 triple below 1/640)'
elif verdict['c-60'] and verdict['c-84']: status = 'PASS (both relatives pass: the footprint is shared by norm-form relatives)'
elif (not verdict['c-60']) and (not verdict['c-84']): status = 'FAIL (neither relative passes: the stars differ from these relatives)'
else: status = 'MIXED (exactly one relative passes; not a PASS)'
print('N11 status:', status)
with open('/home/claude/results/latticeD8/D8_N11_relatives_306_tests.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['set', 'series', 'prime', 'in_R10_A', 'in_R10_B', 'X2all', 'A_sets_ge', 'A_sets_le', 'K', 'A_p2_exact_fraction', 'A_p2_decimal', 'A_direction', 'A_below_threshold', 'X2split', 'B_sets_ge', 'B_tail_exact_fraction', 'B_tail_decimal', 'B_below_threshold', 'O_by_residue'])
    for r in recs: w.writerow([r['lab'], r['series'], r['prime'], r['memA'], r['memB'], R.sci(r['xA'], 6), r['nge'], r['nle'], K, f"{r['p2'].numerator}/{r['p2'].denominator}", L.dec(r['p2'], 7), r['direc'], r['repA'], R.sci(r['xB'], 6), r['ngeB'], f"{r['tB'].numerator}/{r['tB'].denominator}", L.dec(r['tB'], 7), r['repB'], ' '.join(map(str, r['O']))])
print('total', round(time.time() - t_start), 's')
