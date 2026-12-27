#!/usr/bin/env python3
"""t3_defect_structure.py -- node T3, after the preregistered test: what the failing laws look like, read from the stored arrays and t3_laws_4M.csv.
(1) The leading term (c q^s) of each of the eleven pieces, read from the arrays against the record's table.
(2) The range of the piece coefficients over the whole 4,000,000 window (lane 1, centered residues).
(3) At the first failing term of every failing law: the defect (piece with its constant at the source minus sign times the same at the target) against the piece's leading coefficient c, in both lanes,
    and the pair (source value, sign x target value) there.
(4) At n = 0 and n = 1 of every law that holds (apart cells): the common value of both sides.
Usage: python3 -I t3_defect_structure.py OUT_DIR    (OUT_DIR holds t3_lib.py and t3_laws_4M.csv; writes t3_defect_structure_log.txt). Exact integers only; no floating point.
"""
import sys, os, csv, collections, importlib.util
import numpy as np

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def cen(x, P):
    x = int(x) % P
    return x - P if x > P // 2 else x


N = 4000000
lanes = T.open_lanes(N)
PIECE = {'f0': (-2, 2), 'f1': (-2, 3), 'psi0': (1, 2), 'psi1': (1, 3), 'F0': (1, 1), 'F1': (1, 1), 'chi0': (3, 1), 'chi1': (3, 1), 'G0': (2, 1), 'G1': (2, 2), 'G2': (2, 2)}

say('1. LEADING TERM OF EACH PIECE, read from the arrays (row 12 + series number), both lanes, against the record table 3.2: (c, s) with c q^s the first nonzero term')
ok = 0
for i, nm in enumerate(T.NAMES):
    got = []
    for L in lanes:
        row = L['mm'][12 + i, :16].astype(np.int64)
        nzp = [j for j in range(16) if int(row[j]) != 0]
        got.append((cen(row[nzp[0]], L['P']), nzp[0]))
    same = got[0] == got[1] == PIECE[nm]
    ok += same
    say(f"   {nm:<5} lane 1 (c, s) = {got[0]}, lane 2 = {got[1]}, record {PIECE[nm]}: {'equal' if same else 'DIFFERENT'}")
say(f"   equal at {ok} of {len(T.NAMES)} series")

say('')
say('2. RANGE OF THE PIECE COEFFICIENTS OVER THE WHOLE WINDOW 0..4,000,000 (lane 1, centered residues; the piece alone, without the constant of its form)')
for i, nm in enumerate(T.NAMES):
    P = lanes[0]['P']
    row = lanes[0]['mm'][12 + i, :].astype(np.int64)
    cr = np.where(row > P // 2, row - P, row)
    vals_, cnt = np.unique(cr, return_counts=True)
    say(f"   {nm:<5} smallest {int(cr.min()):>4}, largest {int(cr.max()):>4}; distinct values {len(vals_)}; positions (of {N + 1}) where the coefficient is 0: {int(cnt[vals_ == 0][0]) if (vals_ == 0).any() else 0}")

rows = list(csv.DictReader(open(os.path.join(OUT, 't3_laws_4M.csv'))))
fail = [r for r in rows if r['piece_ok'] == '0']
hold = [r for r in rows if r['piece_ok'] == '1']
say('')
say(f"3. THE FAILING LAWS (piece with its constant): {len(fail)} of {len(rows)} laws; passing laws {len(hold)}")
agree_csv = agree_c = same_lane = 0
byfam = collections.defaultdict(lambda: dict(n=collections.Counter(), pair=collections.Counter(), below=0, tot=0, defects=collections.Counter()))
for r in fail:
    l, n, rr, t, sg = int(r['l']), int(r['piece_first']), int(r['r']), int(r['t']), int(r['sign'])
    F, G = r['F'], r['G']
    src, tgt = l * l * n + rr, n + t
    vs = []
    for L in lanes:
        a = cen(T.vals(L, 'PK', F, np.array([src]))[0], L['P'])
        b = cen(T.vals(L, 'PK', G, np.array([tgt]))[0], L['P'])
        vs.append((a, sg * b, a - sg * b))
    agree_csv += (vs[0][2] == int(r['diff_lane1']) and vs[1][2] == int(r['diff_lane2']))
    c = PIECE[F][0]
    agree_c += (abs(vs[0][2]) == abs(c) and abs(vs[1][2]) == abs(c))
    same_lane += (vs[0][2] == vs[1][2])
    d = byfam[r['fam']]
    d['n'][n] += 1
    d['pair'][(n, vs[0][0], vs[0][1])] += 1
    d['below'] += (tgt < PIECE[G][1])
    d['tot'] += 1
    d['defects'][(F, vs[0][2])] += 1
say(f"   defect recomputed from the arrays equals the defect column of the table (both lanes): {agree_csv} of {len(fail)}")
say(f"   |defect| equals |c| of the series (A: f 2, psi 1; B: F 1, chi 3; G 2), both lanes: {agree_c} of {len(fail)}")
say(f"   defect the same in lane 1 and lane 2: {same_lane} of {len(fail)}")
for fam in 'ABG':
    d = byfam[fam]
    say(f"   family {fam}: failing laws {d['tot']}; first failing n {dict(sorted(d['n'].items()))}; target position below the target piece's first term s: {d['below']} of {d['tot']}")
    say(f"      defect by source series: " + ', '.join(f"{k[0]}: {k[1]:+d} x {v}" for k, v in sorted(d['defects'].items())))
    say(f"      (first failing n, source value, sign x target value) -> laws: " + '; '.join(f"({k[0]}, {k[1]:+d}, {k[2]:+d}) -> {v}" for k, v in sorted(d['pair'].items())))
say(f"   first failing n is 0 or 1 in {sum(1 for r in fail if int(r['piece_first']) <= 1)} of {len(fail)} failing laws; largest first failing n {max(int(r['piece_first']) for r in fail)}")

say('')
say('4. THE LAWS THAT HOLD (apart cells): the common value of the two sides at n = 0 and n = 1 (piece with its constant, lane 1)')
for fam in 'ABG':
    for n in (0, 1):
        cnt = collections.Counter()
        for r in hold:
            if r['fam'] != fam or int(r['K']) <= n:
                continue
            l, rr, t, sg = int(r['l']), int(r['r']), int(r['t']), int(r['sign'])
            L = lanes[0]
            a = cen(T.vals(L, 'PK', r['F'], np.array([l * l * n + rr]))[0], L['P'])
            b = cen(T.vals(L, 'PK', r['G'], np.array([n + t]))[0], L['P'])
            assert a == sg * b
            cnt[a] += 1
        say(f"   family {fam}, n = {n}: laws {sum(cnt.values())}; common value -> laws: {dict(sorted(cnt.items()))}")
open(os.path.join(OUT, 't3_defect_structure_log.txt'), 'w').write('\n'.join(LOG) + '\n')
