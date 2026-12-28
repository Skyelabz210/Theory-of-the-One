# d8_n12.py (latticeD8): node D8-N12, divisor-count-matched jitter for the stars i = 15..816 and for S_i - 60, S_i - 84.
# K = 100000 jittered sets per set in 5 blocks of 20000, numpy default_rng seed 20261237.  Exact integers / Fractions on every result path.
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
nR = len(R10A) + len(R10B); alpha12 = Fraction(1, 20 * nR)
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
tau = np.zeros(N4 + 1, dtype=np.int32)
for d in range(1, math.isqrt(N4) + 1):
    tau[d * d::d] += 2; tau[d * d] -= 1
ok = all(int(tau[n]) == sum(1 for d in range(1, n + 1) if n % d == 0) for n in range(1, 2001))
print('divisor-count sieve checked against direct counting for n = 1..2000:', ok, '; tau(12) =', int(tau[12]), ', tau(1) =', int(tau[1]), ', tau(4000000) =', int(tau[4000000]))
assert ok
mm = np.memmap('/home/claude/agents/latticeD8/ser17_30030_4000000.bin', dtype=np.uint32, mode='r', shape=(19, N4 + 1))
S = {k: 6 * k * (k - 1) + 1 for k in range(0, 818)}
idx = list(range(I0, 817)); s = len(idx)
labs = ('stars', 'c-60', 'c-84'); cval = {'stars': 0, 'c-60': -60, 'c-84': -84}
sets = {lab: np.array([S[i] + cval[lab] for i in idx], dtype=np.int64) for lab in labs}
Btau = {lab: [] for lab in labs}
for i in idx:
    lo = -((-(S[i - 1] + S[i])) // 2); hi = min(N4, -((-(S[i] + S[i + 1])) // 2) - 1)
    f = lo + ((1 - lo) % 12); last = hi - ((hi - 1) % 12)
    B = np.arange(f, last + 1, 12, dtype=np.int64); Bs = B[good[B]]
    for lab in labs:
        v = int(sets[lab][i - I0]); assert lo <= v <= hi and v % 12 == 1 and bool(good[v])
        Bt = Bs[tau[Bs] == tau[v]]; assert (Bt == v).any() and len(Bt) >= 1
        Btau[lab].append(Bt)
for lab in labs:
    sz = np.array([len(b) for b in Btau[lab]])
    szl = sorted(int(v) for v in sz); medf = Fraction(szl[len(szl) // 2]) if len(szl) % 2 else Fraction(szl[len(szl) // 2 - 1] + szl[len(szl) // 2], 2)
    print(f'{lab}: tau-matched bucket sizes: min {int(sz.min())}, median {L.dec(medf, 1)}, max {int(sz.max())}; buckets with fewer than 5 members: {int((sz < 5).sum())} of {s}; singletons: {int((sz == 1).sum())}; mean tau of the set {L.dec(Fraction(int(tau[sets[lab]].sum()), s), 3)} (exact sum {int(tau[sets[lab]].sum())} over {s} positions)')
blocked = int((np.array([len(b) for b in Btau['stars']]) < 5).sum()) > s // 2
rng = np.random.default_rng(20261237); primes6 = (2, 3, 5, 7, 11, 13)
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
tau_sum_jit = {lab: 0 for lab in labs}
for b in range(NB):
    for lab in labs:
        pos = np.empty((KB, s), dtype=np.int64)
        for j in range(s): pos[:, j] = Btau[lab][j][rng.integers(0, len(Btau[lab][j]), size=KB)]
        assert (pos % 12 == 1).all() and pos.min() >= 1 and pos.max() <= N4 and good[pos].all()
        tau_sum_jit[lab] += int(tau[pos].sum())
        for p in primes6:
            for i in range(17):
                cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
                cnt = ND.counts_matrix(res_all[(i, p)][pos], p)
                keysA = ND.kappa_keys(cA, gA, cnt); keysB = ND.kappa_keys(cB, gB, cnt)
                ka = ksA[(lab, i, p)]; kb = ksB[(lab, i, p)]
                cge[(lab, i, p)] += sum(1 for k in keysA if k >= ka); cle[(lab, i, p)] += sum(1 for k in keysA if k <= ka); cgeB[(lab, i, p)] += sum(1 for k in keysB if k >= kb)
    print(f'block {b + 1} of {NB} done, {time.time() - t_start:.0f} s elapsed', flush=True)
for lab in labs:
    print(f'{lab}: mean tau of the set {L.dec(Fraction(int(tau[sets[lab]].sum()), s), 3)} ; mean tau over the {K} jittered sets {L.dec(Fraction(tau_sum_jit[lab], K * s), 3)} ; integer sums: set {int(tau[sets[lab]].sum())} x {K} = {int(tau[sets[lab]].sum()) * K} versus jitter {tau_sum_jit[lab]}')
recs = []
for lab in labs:
    for p in primes6:
        for i, name in enumerate(R.SERIES):
            cA, LA, gA = tabA[(i, p)]; cB, LB, gB = tabB[(i, p)]
            xA = Fraction(ksA[(lab, i, p)], T * s * LA); xB = Fraction(ksB[(lab, i, p)], Tp * s * LB)
            nge = cge[(lab, i, p)]; nle = cle[(lab, i, p)]; ngeB = cgeB[(lab, i, p)]
            p2 = min(Fraction(1), Fraction(2 * (1 + min(nge, nle)), K + 1)); tB = Fraction(1 + ngeB, K + 1)
            memA = (name, p) in R10A; memB = (name, p) in R10B
            direc = 'below' if nle < nge else ('above' if nge < nle else 'equal')
            recs.append(dict(lab=lab, series=name, prime=p, xA=xA, xB=xB, nge=nge, nle=nle, p2=p2, ngeB=ngeB, tB=tB, memA=memA, memB=memB, repA=memA and p2 < alpha12, repB=memB and tB < alpha12, direc=direc, O=Ostar[(lab, i, p)]))
            if memA or memB:
                print(f"N12 {lab:5s} {name:4s} p={p:2d} A{'*' if memA else ' '}: X2all={R.sci(xA,5)} n_ge={nge} n_le={nle} p2={L.dec(p2,6)} ({direc}){' REMAINS' if memA and p2 < alpha12 else ''} | B{'*' if memB else ' '}: X2split={R.sci(xB,5)} n_ge={ngeB} tail={L.dec(tB,6)}{' REMAINS' if memB and tB < alpha12 else ''} | O={Ostar[(lab, i, p)]}")
print('\nN12 threshold 0.05 / |R10| = 1/' + str(20 * nR))
remain = {}
for lab in labs:
    rs = [r for r in recs if r['lab'] == lab]
    a = [r for r in rs if r['memA']]; bb = [r for r in rs if r['memB']]
    na = sum(1 for r in a if r['repA']); nb = sum(1 for r in bb if r['repB'])
    print(f"N12 set {lab}: A-type triples below 1/640: {na} of {len(a)}; with p2 < 0.05: {sum(1 for r in a if r['p2'] < Fraction(1, 20))}; direction below: {sum(1 for r in a if r['direc'] == 'below')}, above: {sum(1 for r in a if r['direc'] == 'above')}, equal: {sum(1 for r in a if r['direc'] == 'equal')} | B-type triples below 1/640: {nb} of {len(bb)}; with tail < 0.05: {sum(1 for r in bb if r['tB'] < Fraction(1, 20))}")
    remain[lab] = (na + nb) > 0
    outside = [(r['series'], r['prime']) for r in rs if (not r['memA']) and r['p2'] < alpha12] + [(r['series'], r['prime'], 'B') for r in rs if (not r['memB']) and r['tB'] < alpha12]
    print(f'N12 set {lab}: tests outside R10 below 1/640 (descriptive): {outside}')
print('footprint remains (some R10 triple below 1/640):', remain)
if blocked: status = 'BLOCKED (more than half of the star buckets have fewer than 5 members)'
elif not remain['stars']: status = 'PASS (no R10 triple of the stars stays below 1/640: the divisor-count matching explains the footprint)'
else: status = 'FAIL (some R10 triple of the stars stays below 1/640: a residue remains beyond divisor-count matching)'
print('N12 status:', status)
with open('/home/claude/results/latticeD8/D8_N12_tau_matched_306_tests.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['set', 'series', 'prime', 'in_R10_A', 'in_R10_B', 'X2all', 'A_sets_ge', 'A_sets_le', 'K', 'A_p2_exact_fraction', 'A_p2_decimal', 'A_direction', 'A_below_threshold', 'X2split', 'B_sets_ge', 'B_tail_exact_fraction', 'B_tail_decimal', 'B_below_threshold', 'O_by_residue'])
    for r in recs: w.writerow([r['lab'], r['series'], r['prime'], r['memA'], r['memB'], R.sci(r['xA'], 6), r['nge'], r['nle'], K, f"{r['p2'].numerator}/{r['p2'].denominator}", L.dec(r['p2'], 7), r['direc'], r['repA'], R.sci(r['xB'], 6), r['ngeB'], f"{r['tB'].numerator}/{r['tB'].denominator}", L.dec(r['tB'], 7), r['repB'], ' '.join(map(str, r['O']))])
print('total', round(time.time() - t_start), 's')
