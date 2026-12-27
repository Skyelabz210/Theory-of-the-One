#!/usr/bin/env python3
"""t3_test_4M.py -- node T3: the preregistered test of the fitted "apart" rules (families A, B, G) at the primes above 337, window q^4,000,000.

Usage: python3 -I t3_test_4M.py PREDICTION_FILE OUT_DIR
  PREDICTION_FILE = t3_prediction_file.txt (its sha256 must equal the first word of OUT_DIR/T3_prediction_sha256.txt); OUT_DIR holds t3_lib.py and receives
  t3_cells_4M.csv, t3_laws_4M.csv, t3_test_4M_log.txt. Arrays: /home/claude/agents/_shared/arrays/ser_<prime>_4000000.bin (both lanes).
Exact integers only (numpy int64 residues); no floating point; no Fermat power. Every window comes from the prediction file, not from the data.
"""
import sys, os, hashlib, importlib.util, collections, csv
import numpy as np

PRED, OUT = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
N = 4000000
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def centered(x, P):
    x = int(x)
    return x if x <= P // 2 else x - P


# 1. the file is the one hashed before the run
stored = open(os.path.join(OUT, 'T3_prediction_sha256.txt')).read().split()[0]
raw = open(PRED, 'rb').read()
now = hashlib.sha256(raw).hexdigest()
say(f"prediction file sha256 now {now}; hash stored before the run {stored}; equal: {now == stored}")
assert now == stored

# 2. parse the cells and their windows from the file
cells, cur, on = [], None, False
for line in raw.decode().split('\n'):
    if line.startswith('5. THE CELLS'):
        on = True
        continue
    if not on:
        continue
    if line.startswith('l='):
        head, basis = line.split(' basis: ', 1)
        kv = dict(p.split('=') for p in head.split())
        cur = dict(l=int(kv['l']), fam=kv['fam'], pred=kv['pred'], tier=kv['tier'], Kmin=int(kv['Kmin']), basis=basis, laws=[])
        cells.append(cur)
    elif line.startswith('    ') and '->' in line:
        p = line.split()
        F, G = p[0].split('->')
        kv = dict(x.split('=') for x in p[1:])
        cur['laws'].append(dict(F=F, G=G, sign=1 if kv['sign'] == '+' else -1, r=int(kv['r']), t=int(kv['t']), K=int(kv['K']), last=int(kv['last'])))
say(f"cells parsed from the file: {len(cells)}; laws: {sum(len(c['laws']) for c in cells)}")

# 3. the file equals what the rules and the register's laws give (re-derived with the library)
bad = 0
for c in cells:
    l, fam = c['l'], c['fam']
    P = {k: v for k, v in T.predicted(l).items() if T.FAMILY[k[0]] == fam}
    mine = []
    for (F, G), sg in sorted(P.items()):
        r, t = T.rt(F, G, l)
        mine.append((F, G, sg, r, t, T.window(l, r, N)))
    theirs = [(x['F'], x['G'], x['sign'], x['r'], x['t'], x['K']) for x in c['laws']]
    pred = {'A': ('together' if T.rule_A_together(l) else 'apart'), 'B': ('together' if T.rule_B_together(l) else 'apart'),
            'G': ('apart' if T.rule_G_apart(l) else 'together')}[fam]
    bad += (mine != theirs) or (pred != c['pred'])
say(f"cells whose laws, windows or prediction differ from a fresh derivation: {bad} of {len(cells)}")
assert bad == 0

# 4. the arrays; oracle on the whole 4M window
lanes = T.open_lanes(N)
for which, nm in ((0, 'f0'), (1, 'f1')):
    ds = T.double_sum(which, N)
    i = T.NAMES.index(nm)
    nd = sum(1 for L in lanes if np.any((L['mm'][1 + i].astype(np.int64) - ds) % L['P']))
    say(f"oracle: Q:{nm} from the stored array against the double sum, {N + 1} coefficients, lanes that differ anywhere: {nd} of 2")

# 5. every law of every cell: whole series (control), piece, product part; both lanes
laws_rows = []
for c in cells:
    l = c['l']
    for x in c['laws']:
        K = x['K']
        n = np.arange(K, dtype=np.int64)
        src = l * l * n + x['r']
        tgt = n + x['t']
        assert int(src[-1]) == x['last'] and int(src[-1]) <= N
        res = {}
        for key in ('Q', 'PK', 'R'):
            bl, dl = [], []
            for L in lanes:
                a = T.vals(L, key, x['F'], src)
                b = T.vals(L, key, x['G'], tgt)
                dd = (a - x['sign'] * b) % L['P']
                bl.append(dd != 0)
                dl.append(dd)
                if key == 'Q' and L is lanes[0]:
                    nzQ = int(np.count_nonzero(a))
                if key == 'R' and L is lanes[0]:
                    nvR = int(np.count_nonzero((a != 0) | (b != 0)))
            res[key] = (bl, dl)
        def first(bl):
            w = np.nonzero(bl[0] | bl[1])[0]
            return (int(w[0]) if len(w) else None), int(len(w))
        wf, wn = first(res['Q'][0])
        pf, pn = first(res['PK'][0])
        rf, rn = first(res['R'][0])
        d1 = d2 = ''
        if pf is not None:
            d1 = centered(res['PK'][1][0][pf], lanes[0]['P'])
            d2 = centered(res['PK'][1][1][pf], lanes[1]['P'])
        laws_rows.append(dict(l=l, fam=c['fam'], tier=c['tier'], F=x['F'], G=x['G'], sign=x['sign'], r=x['r'], t=x['t'], K=K,
                              whole_ok=int(wf is None), whole_first='' if wf is None else wf,
                              piece_ok=int(pf is None), piece_first='' if pf is None else pf, piece_nfail=pn,
                              piece_ok_lane1=int(not res['PK'][0][0].any()), piece_ok_lane2=int(not res['PK'][0][1].any()),
                              prod_same_fail=int((pf, pn) == (rf, rn)), diff_lane1=d1, diff_lane2=d2, nzQ=nzQ, nvR=nvR))
say(f"laws evaluated: {len(laws_rows)}; piece law and product-part law fail on exactly the same terms: {sum(r['prod_same_fail'] for r in laws_rows)} of {len(laws_rows)}")
say(f"laws where the two lanes give different piece verdicts: {sum(1 for r in laws_rows if r['piece_ok_lane1'] != r['piece_ok_lane2'])} of {len(laws_rows)}")

# 6. cell verdicts and status
byc = collections.defaultdict(list)
for r in laws_rows:
    byc[(r['l'], r['fam'])].append(r)
rows = []
for c in cells:
    ls = byc[(c['l'], c['fam'])]
    k = sum(r['piece_ok'] for r in ls)
    verdict = 'apart' if k == len(ls) else ('together' if k == 0 else 'mixed')
    control = all(r['whole_ok'] for r in ls)
    if not control:
        status = 'CONTROL-FAIL'
    elif c['tier'] == 'T3':
        status = 'PASS' if ((c['pred'] == 'apart' and k == len(ls)) or (c['pred'] == 'together' and k < len(ls))) else 'MISS'
    else:
        status = 'PASS' if verdict == c['pred'] else 'MISS'
    ffs = [r['piece_first'] for r in ls if r['piece_first'] != '']
    rows.append(dict(l=c['l'], fam=c['fam'], tier=c['tier'], Kmin=c['Kmin'], pred=c['pred'], observed=verdict, status=status, n_laws=len(ls), laws_apart=k,
                     control_ok=int(control), first_fail_max=(max(ffs) if ffs else ''), nvR_min=min(r['nvR'] for r in ls), nzQ_min=min(r['nzQ'] for r in ls), basis=c['basis']))

with open(os.path.join(OUT, 't3_cells_4M.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(os.path.join(OUT, 't3_laws_4M.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(laws_rows[0].keys())); w.writeheader(); w.writerows(laws_rows)

say('')
say('A. CONTROL: the whole series obeys the register laws at the new primes (law by law, both lanes, every window term)')
for fam in 'ABG':
    ls = [r for r in laws_rows if r['fam'] == fam]
    say(f"   family {fam}: {sum(r['whole_ok'] for r in ls)} of {len(ls)} laws hold on every term")
cf = [(r['l'], r['F'], r['G'], r['whole_first'], r['K']) for r in laws_rows if not r['whole_ok']]
say(f"   laws that fail somewhere (l, source, target, first failing n, K): {cf if cf else 'none'}")

say('')
say('B. HEADLINE: verdict of the piece alone against the rule, by family and tier')
for fam in 'ABG':
    for tiers, name in ((('T1',), 'T1'), (('T2',), 'T2'), (('T1', 'T2'), 'T1+T2'), (('T3',), 'T3 (weak form)')):
        sub = [r for r in rows if r['fam'] == fam and r['tier'] in tiers]
        sc = collections.Counter(r['status'] for r in sub)
        say(f"   family {fam} {name:15s}: cells {len(sub):3d}  PASS {sc['PASS']:3d}  MISS {sc['MISS']:3d}  CONTROL-FAIL {sc['CONTROL-FAIL']:3d}")
sub = [r for r in rows if r['tier'] in ('T1', 'T2')]
sc = collections.Counter(r['status'] for r in sub)
say(f"   all families T1+T2: cells {len(sub)}  PASS {sc['PASS']}  MISS {sc['MISS']}  CONTROL-FAIL {sc['CONTROL-FAIL']}")
sub = rows
sc = collections.Counter(r['status'] for r in sub)
say(f"   every cell (T1+T2+T3): cells {len(sub)}  PASS {sc['PASS']}  MISS {sc['MISS']}  CONTROL-FAIL {sc['CONTROL-FAIL']}")

say('')
say('C. OBSERVED CLASSES BY FAMILY (strict verdict of the piece alone; tier in brackets)')
for fam in 'ABG':
    for v in ('apart', 'together', 'mixed'):
        ps = [f"{r['l']}" + ('' if r['tier'] != 'T3' else '*') for r in rows if r['fam'] == fam and r['observed'] == v and r['tier'] in ('T1', 'T2')]
        say(f"   family {fam} {v:8s} (T1+T2, {len(ps)}): {ps}")
    ps3 = collections.Counter((r['pred'], r['observed']) for r in rows if r['fam'] == fam and r['tier'] == 'T3')
    say(f"   family {fam} T3 cells, (predicted, observed) counts: {dict(sorted(ps3.items()))}")

say('')
say('D. THE MISSES (every tier)')
ms = [r for r in rows if r['status'] == 'MISS']
if not ms:
    say('   none')
for r in ms:
    ls = byc[(r['l'], r['fam'])]
    say(f"   l={r['l']} fam {r['fam']} tier {r['tier']} Kmin {r['Kmin']} predicted {r['pred']} ({r['basis']}), observed {r['observed']}: " +
        '; '.join(f"{x['F']}->{x['G']} K={x['K']} {'holds' if x['piece_ok'] else 'fails at n=' + str(x['piece_first']) + ' (nfail ' + str(x['piece_nfail']) + ', diff ' + str(x['diff_lane1']) + '/' + str(x['diff_lane2']) + ')'}" for x in ls))

say('')
say('E. SECONDARY PREDICTIONS (S5)')
tg = [r for r in rows if r['pred'] == 'together' and r['Kmin'] >= 2]
a_ok = 0
for r in tg:
    ls = byc[(r['l'], r['fam'])]
    a_ok += all((x['piece_first'] != '' and x['piece_first'] <= 1) for x in ls)
say(f"   (a) together-predicted cells with K_min >= 2 in which every law first fails at n = 0 or 1: {a_ok} of {len(tg)}")
say(f"   (b) cells in which the whole-series control passes on every law: {sum(r['control_ok'] for r in rows)} of {len(rows)}")
disc = [r for r in rows if r['fam'] == 'A' and r['pred'] == 'apart' and r['basis'].startswith('l = ') and r['l'] % 8 in (1, 3)]
say(f"   (c) A primes where Rule A differs from the first reading (apart although l = 1 or 3 mod 8): {len(disc)} cells; observed apart in {sum(1 for r in disc if r['observed'] == 'apart')} (strict) ; tiers {dict(collections.Counter(r['tier'] for r in disc))}; primes {[r['l'] for r in disc if r['tier'] != 'T3']} (T1+T2), {len([r for r in disc if r['tier'] == 'T3'])} more at T3")
disc12 = [r for r in disc if r['tier'] != 'T3']
say(f"       strict verdicts at those T1+T2 primes: {dict(collections.Counter(r['observed'] for r in disc12))}")
say(f"   evidence columns: fewest terms where the product part is nonzero (nvR_min) over apart-predicted PASS cells in T1+T2: {min([r['nvR_min'] for r in rows if r['pred'] == 'apart' and r['tier'] != 'T3'] or [0])}; fewest nonzero source terms of the whole series (nzQ_min) over all T1+T2 cells: {min(r['nzQ_min'] for r in rows if r['tier'] != 'T3')}")

open(os.path.join(OUT, 't3_test_4M_log.txt'), 'w').write('\n'.join(LOG) + '\n')
