#!/usr/bin/env python3
"""d3_t2.py -- node T2 of the record "one_series_for_the_seventeen" at q^4,000,000 (and at q^1,400,000 as the control against the earlier log):
    Q:F1(l^2 n + r)   = -eps5(l) (Q:F0(n)   - (q;q)(n)),      Q:chi1(l^2 n + r) = -eps5(l) (Q:chi0(n) - 2 (q;q)(n)),      r = (l^2 - 19)/30, t = 0,
at every prime l >= 7 with (5/l) = -1 and l <= 1999, both lanes, every available term. Controls: other sign, constant left on, both.
Usage: python3 d3_t2.py SHARED_DIR OUT_CSV EARLIER_LOG        (SHARED_DIR holds ser_<prime>_4000000.bin). Exact integers only (int64 residues)."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_lattice import *

SHARED, OUTCSV, EARLIER = sys.argv[1], sys.argv[2], sys.argv[3]
N4, N14 = 4_000_000, 1_400_000
ROW = {'E': 0, 'F0': 5, 'F1': 6, 'chi0': 7, 'chi1': 8}
mm = [np.memmap(f'{SHARED}/ser_{P}_{N4}.bin', dtype=np.uint32, mode='r').reshape(23, N4 + 1) for P in PR]


def case(l, F, G, const, N, sign, with_const=True):
    """returns (K, nonzero source terms in lane 1, first failing n over both lanes or None)."""
    r = (l * l - 19) // 30
    K = (N - r) // (l * l) + 1
    n = np.arange(K, dtype=np.int64)
    first = None
    nz = 0
    for i in (0, 1):
        P = PR[i]
        a = mm[i][ROW[F]][l * l * n + r].astype(np.int64)
        g = mm[i][ROW[G]][n].astype(np.int64)
        e = mm[i][ROW['E']][n].astype(np.int64)
        b = (g - const * e) % P if with_const else g
        bad = np.flatnonzero((a - sign * b) % P)
        if bad.size and (first is None or bad[0] < first):
            first = int(bad[0])
        if i == 0:
            nz = int(np.count_nonzero(a))
    return K, nz, first


rows = []
log = []
say = lambda s='': (print(s, flush=True), log.append(s))
P_all = [p for p in primes_upto(1999) if p >= 7 and leg(5, p) == -1]
say(f"primes l >= 7, l <= 1999 with (5/l) = -1: {len(P_all)}")
ctl = {}
for l in P_all:
    e5 = eps5(l)
    for F, G, c in (('F1', 'F0', 1), ('chi1', 'chi0', 2)):
        res = {}
        for tag, N in (('1.4M', N14), ('4M', N4)):
            K, nz, first = case(l, F, G, c, N, -e5)
            res[tag] = (K, nz, first)
        K, nz, first = res['4M']
        # controls only where the case carries evidence (at least 8 terms, 6 nonzero)
        if K >= 8 and nz >= 6:
            for nm, sg, wc in (('other sign', e5, True), ('constant left on', -e5, False), ('both', e5, False)):
                kk, nzc, fc = case(l, F, G, c, N4, sg, wc)
                ctl.setdefault(nm, [0, 0])
                ctl[nm][0] += fc is None
                ctl[nm][1] += 1
        rows.append((l, F, G, -e5, (l * l - 19) // 30, res['1.4M'], res['4M']))
# ---- the earlier log (1.4M window): every line must be reproduced
earlier = {}
for line in open(EARLIER):
    line = line.strip()
    if line.startswith('l =') and 'F1->F0' in line:
        l = int(line.split('l =')[1].split('(')[0])
        parts = line.split(': ')[1].split(';')
        vals = []
        for p in parts:
            nums = [int(x) for x in p.replace('(', ' ').replace(')', ' ').replace(',', ' ').split() if x.isdigit()]
            vals.append((nums[0], nums[1], 'holds' in p))
        earlier[l] = vals
rep = 0
tot_lines = 0
for l in sorted(earlier):
    mine = {F: r for (ll, F, G, s, r0, a, b) in rows if ll == l for r in [a]}
    ok = (mine['F1'][0], mine['F1'][1], mine['F1'][2] is None) == earlier[l][0] and (mine['chi1'][0], mine['chi1'][1], mine['chi1'][2] is None) == earlier[l][1]
    rep += ok
    tot_lines += 1
say(f"control: the earlier log's lines for l = 7 .. 337 (q^1,400,000): reproduced by this script from the 4,000,000 arrays: {rep} of {tot_lines} (terms, nonzero terms and holds)")
# ---- results
def summ(sel, tag):
    cases = [(l, F, G, s, r0, a, b) for (l, F, G, s, r0, a, b) in rows if sel(l)]
    idx = 5 if tag == '1.4M' else 6
    hold = sum(1 for x in cases if x[idx][2] is None)
    return len(cases), hold, cases, idx

say('')
say('RESULT  Q:F1(l^2 n + r) = -eps5(l) (Q:F0(n) - (q;q)(n))  and  Q:chi1(l^2 n + r) = -eps5(l) (Q:chi0(n) - 2 (q;q)(n)),  r = (l^2 - 19)/30')
for lab, sel in (('l <= 337', lambda l: l <= 337), ('337 < l <= 1999', lambda l: l > 337), ('all l <= 1999', lambda l: True)):
    for tag in ('1.4M', '4M'):
        n, h, cases, idx = summ(sel, tag)
        ev = [x for x in cases if x[idx][0] >= 8 and x[idx][1] >= 6]
        evh = sum(1 for x in ev if x[idx][2] is None)
        fails = [(x[0], x[1], x[idx][2]) for x in cases if x[idx][2] is not None]
        say(f"   window q^{tag:>4s}, {lab:16s}: cases (prime, pair) {n}; hold on every available term in both lanes {h}; with at least 8 terms and 6 nonzero (evidence) {len(ev)}, of which hold {evh}; failures {fails if fails else 'none'}")
say(f"   controls on the evidence cases at q^4M (other sign; constant left on the target; both): cases that hold " + '; '.join(f"{k} {v[0]} of {v[1]}" for k, v in ctl.items()))
n, h, cases, idx = summ(lambda l: True, '4M')
ev = [x for x in cases if x[idx][0] >= 8 and x[idx][1] >= 6]
say(f"   largest prime with at least 8 terms: {max([x[0] for x in cases if x[idx][0] >= 8])}; largest prime with a hold on at least 6 nonzero terms: {max([x[0] for x in ev])}")
say(f"   fewest nonzero terms among the evidence cases: {min(x[idx][1] for x in ev)}; smallest K among them: {min(x[idx][0] for x in ev)}")
say('')
say('per-prime lines for 337 < l <= 1999 with K >= 8 (l, r, sign, then each pair: terms, nonzero, holds):')
for (l, F, G, s, r0, a, b) in rows:
    if l > 337 and F == 'F1':
        c2 = [x for x in rows if x[0] == l and x[1] == 'chi1'][0]
        if b[0] >= 8:
            say(f"   l = {l:>4d} (r = {r0}, sign {'+' if s > 0 else '-'}): F1->F0 {'holds' if b[2] is None else 'FAILS at n=%d' % b[2]} ({b[0]} terms, {b[1]} nonzero);  chi1->chi0 {'holds' if c2[6][2] is None else 'FAILS at n=%d' % c2[6][2]} ({c2[6][0]} terms, {c2[6][1]} nonzero)")
with open(OUTCSV, 'w') as f:
    f.write('l,pair,sign,r,K_1.4M,nz_1.4M,first_fail_1.4M,K_4M,nz_4M,first_fail_4M,holds_4M\n')
    for (l, F, G, s, r0, a, b) in rows:
        f.write(f"{l},{F}->{G},{s},{r0},{a[0]},{a[1]},{'' if a[2] is None else a[2]},{b[0]},{b[1]},{'' if b[2] is None else b[2]},{int(b[2] is None)}\n")
open(OUTCSV.replace('.csv', '_log.txt'), 'w').write('\n'.join(log) + '\n')
