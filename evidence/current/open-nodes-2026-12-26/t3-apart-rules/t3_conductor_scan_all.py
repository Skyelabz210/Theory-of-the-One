#!/usr/bin/env python3
"""t3_conductor_scan_all.py -- node T3, after the preregistered test.
(1) The old primes 5..337 on the 1,400,000 window, recomputed from the arrays and written as t3_old_primes_1p4M.csv (so the scan does not depend on a scratch file); checked against the step-1 table when that is present.
(2) Which conductors f = 1..60 make the ring-class statement ("together iff l splits in the CM field and its prime ideal class is non-ambiguous in the ring class group of conductor f") reproduce EVERY observed verdict:
    old primes (1.4M window) + new primes (4M window), all tiers, with the weak form at K = 1 (an observed verdict of 'mixed' or 'together' means at least one law failed).
Usage: python3 -I t3_conductor_scan_all.py OUT_DIR     (OUT_DIR holds t3_lib.py and t3_cells_4M.csv; writes t3_old_primes_1p4M.csv and t3_conductor_scan_all_log.txt)
Exact integers only; no floating point; no Fermat power.
"""
import sys, os, csv, json, collections, importlib.util

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


# ---------------------------------------------------------------- 1. old primes on the 1.4M window
N = 1400000
lanes = T.open_lanes(N)
PRIMES = [p for p in range(5, 338) if T.is_prime(p)]
laws = collections.defaultdict(list)
wh = collections.Counter()
for l in PRIMES:
    for (F, G), sg in T.predicted(l).items():
        r, t = T.rt(F, G, l)
        w = T.eval_law(lanes, N, F, G, l, r, t, sg, 'Q')
        p = T.eval_law(lanes, N, F, G, l, r, t, sg, 'PK')
        fam = T.FAMILY[F]
        wh[fam] += (w['first_fail'] is None)
        laws[(l, fam)].append(p['first_fail'] is None)
rows = []
for (l, fam), oks in sorted(laws.items(), key=lambda z: (z[0][1], z[0][0])):
    k = sum(oks)
    rows.append(dict(l=l, fam=fam, n_laws=len(oks), laws_apart=k, verdict='apart' if k == len(oks) else ('together' if k == 0 else 'mixed')))
with open(os.path.join(OUT, 't3_old_primes_1p4M.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=['l', 'fam', 'n_laws', 'laws_apart', 'verdict'])
    wr.writeheader()
    wr.writerows(rows)
say('1. OLD PRIMES 5..337 ON THE 1,400,000 WINDOW, from the arrays')
say(f"   cells {len(rows)}: " + ', '.join(f"{f} {sum(1 for r in rows if r['fam'] == f)}" for f in 'ABG') + f";  whole-series laws that hold on every term: A {wh['A']}, B {wh['B']}, G {wh['G']}")
for fam in 'ABG':
    for v in ('apart', 'together', 'mixed'):
        say(f"   family {fam} {v:<8} ({sum(1 for r in rows if r['fam'] == fam and r['verdict'] == v)}): {[r['l'] for r in rows if r['fam'] == fam and r['verdict'] == v]}")
S1 = '/home/claude/agents/t3T3/step1_cells.json'
if os.path.exists(S1):
    s1 = json.load(open(S1))
    bad = 0
    for r in rows:
        ls = s1[f"{r['l']}_{r['fam']}"]
        k = sum(1 for x in ls if x['piece_ok'])
        v = 'apart' if k == len(ls) else ('together' if k == 0 else 'mixed')
        bad += (v != r['verdict'])
    say(f"   against the step-1 table (scratch file): verdicts that differ {bad} of {len(rows)}")

# ---------------------------------------------------------------- 2. conductor scan on every observed verdict
cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
OBS = {fam: [] for fam in 'ABG'}     # (l, observed verdict, source tag)
for r in rows:
    OBS[r['fam']].append((r['l'], r['verdict'], 'old'))
for c in cells:
    OBS[c['fam']].append((int(c['l']), c['observed'], c['tier']))


def ambiguous(f):
    a, b, c = f
    return b == 0 or a == b or a == c


CACHE = {}


def tog(D, l):
    key = (D, l)
    if key not in CACHE:
        cl = T.classes_of_prime(D, l)
        CACHE[key] = bool(cl) and not all(ambiguous(f) for f in cl)
    return CACHE[key]


BASE = {'A': -8, 'B': -3, 'G': -4}
say('')
say('2. WHICH CONDUCTORS f = 1..60 REPRODUCE EVERY OBSERVED VERDICT (statement: together iff l splits in the CM field and its prime ideal class is non-ambiguous in the ring class group of conductor f; primes dividing f left out)')
say('   a cell counts as met when the statement says apart and no law failed (observed apart), or says together and at least one law failed (observed together or mixed)')
for fam in 'ABG':
    res_all, res_no3 = [], []
    for f in range(1, 61):
        D = BASE[fam] * f * f
        used = [o for o in OBS[fam] if f % o[0] != 0]
        met = [(o, tog(D, o[0]) == (o[1] != 'apart')) for o in used]
        res_all.append((f, sum(1 for o, m in met if m), len(used), [o[0] for o, m in met if not m]))
        used2 = [(o, m) for o, m in met if o[2] != 'T3']
        res_no3.append((f, sum(1 for o, m in used2 if m), len(used2)))
    perf_all = [f for f, ok, n, bad in res_all if ok == n]
    perf_no3 = [f for f, ok, n in res_no3 if ok == n]
    say(f"   family {fam} (D = {BASE[fam]} f^2): observed cells {len(OBS[fam])} (old {sum(1 for o in OBS[fam] if o[2] == 'old')}, new T1+T2 {sum(1 for o in OBS[fam] if o[2] in ('T1', 'T2'))}, new T3 {sum(1 for o in OBS[fam] if o[2] == 'T3')})")
    say(f"      conductors that meet every cell of old + T1 + T2 : {perf_no3}")
    say(f"      conductors that meet every cell of old + T1 + T2 + T3: {perf_all}")
    for f, ok, n, bad in res_all:
        if f in perf_no3 and f not in perf_all:
            say(f"      conductor {f} meets old + T1 + T2 but misses {len(bad)} cell(s) once T3 is added: primes {bad[:12]}")
    nxt = sorted([x for x in res_all if x[0] not in perf_all], key=lambda z: -z[1] * 1000 // z[2])[:3]
    say('      best conductors that miss somewhere: ' + ', '.join(f"f={f}: {ok} of {n}" for f, ok, n, bad in nxt))
open(os.path.join(OUT, 't3_conductor_scan_all_log.txt'), 'w').write('\n'.join(LOG) + '\n')
