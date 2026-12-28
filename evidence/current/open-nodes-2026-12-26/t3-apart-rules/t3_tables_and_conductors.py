#!/usr/bin/env python3
"""t3_tables_and_conductors.py -- node T3, after the preregistered test.
(1) The report tables, written from t3_cells_4M.csv: every T1 cell in full; the T2 and T3 cells by class (primes listed).
(2) Where the larger conductors that also fit the old primes first differ from the smallest conductor (exact integers; no floating point; no Fermat power).
Usage: python3 -I t3_tables_and_conductors.py OUT_DIR      (OUT_DIR holds t3_lib.py and t3_cells_4M.csv; writes t3_report_tables.md and t3_tables_and_conductors_log.txt)
"""
import sys, os, csv, collections, importlib.util

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
LOG = []
MD = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
for c in cells:
    c['l'] = int(c['l']); c['Kmin'] = int(c['Kmin'])
FAM = ['A', 'B', 'G']

# ---------------------------------------------------------------- 1. tables
MD.append('# Node T3 at the 4,000,000 window: report tables (written from t3_cells_4M.csv)')
MD.append('')
MD.append('## T1 cells in full (every law of the family has at least 12 terms; 59 cells)')
MD.append('')
MD.append('| l | family | K_min | rule predicts | observed | status | why the rule says so (preregistered) |')
MD.append('|---|---|---|---|---|---|---|')
for fam in FAM:
    for c in sorted([c for c in cells if c['fam'] == fam and c['tier'] == 'T1'], key=lambda c: c['l']):
        MD.append(f"| {c['l']} | {fam} | {c['Kmin']} | {c['pred']} | {c['observed']} | {c['status']} | {c['basis'].replace('|', '/')} |")
MD.append('')
for tier, title in (('T2', 'T2 cells (K_min from 2 to 11), primes by class'), ('T3', 'T3 cells (K_min = 1, one term; weak form), primes by class')):
    MD.append(f'## {title}')
    MD.append('')
    for fam in FAM:
        cs = [c for c in cells if c['fam'] == fam and c['tier'] == tier]
        groups = collections.defaultdict(list)
        for c in cs:
            groups[(c['pred'], c['observed'], c['status'])].append(c['l'])
        for key in sorted(groups):
            ls = sorted(groups[key])
            MD.append(f"- family {fam}, rule predicts {key[0]}, observed {key[1]}, status {key[2]}: {len(ls)} cells: {', '.join(str(x) for x in ls)}")
    MD.append('')
open(os.path.join(OUT, 't3_report_tables.md'), 'w').write('\n'.join(MD) + '\n')
say('1. REPORT TABLES written to t3_report_tables.md')
say(f"   cells read {len(cells)}; T1 rows written {sum(1 for c in cells if c['tier'] == 'T1')}; statuses seen {sorted(set(c['status'] for c in cells))}")
say('   T1 table (l, family, K_min, rule predicts, observed, status):')
for fam in FAM:
    for c in sorted([c for c in cells if c['fam'] == fam and c['tier'] == 'T1'], key=lambda c: c['l']):
        say(f"     {c['l']:>5} {fam} K_min={c['Kmin']:>3} predicts {c['pred']:<8} observed {c['observed']:<8} {c['status']}   [{c['basis']}]")

# ---------------------------------------------------------------- 2. conductors
say('')
say('2. WHERE THE LARGER CONDUCTORS THAT ALSO FIT THE OLD PRIMES FIRST DIFFER FROM THE SMALLEST ONE (present primes 5 <= l < 6000; primes dividing either conductor left out)')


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


SIMPLE = {'A': T.rule_A_together, 'B': T.rule_B_together, 'G': lambda l: not T.rule_G_apart(l)}
CASES = {'A': (-8, 5, [10, 15, 30]), 'B': (-3, 10, [20, 40]), 'G': (-4, 7, [14, 21, 28, 35, 42, 49, 56, 53, 59])}
for fam in FAM:
    base, f0, others = CASES[fam]
    D0 = base * f0 * f0
    say(f"   family {fam}: smallest conductor f0 = {f0} (D = {D0}); fitted simple rule against f0 statement: " + str(sum(1 for l in range(5, 6000) if T.is_prime(l) and T.present(l, fam) and f0 % l != 0 and tog(D0, l) != SIMPLE[fam](l))) + ' disagreements')
    for f in others:
        D = base * f * f
        ps = [l for l in range(5, 6000) if T.is_prime(l) and T.present(l, fam) and f0 % l != 0 and f % l != 0]
        diff = [l for l in ps if tog(D, l) != tog(D0, l)]
        say(f"      conductor f = {f:>3} against f0 = {f0}: {len(ps)} present primes compared, {len(diff)} differ; first differing primes {diff[:6]}")
open(os.path.join(OUT, 't3_tables_and_conductors_log.txt'), 'w').write('\n'.join(LOG) + '\n')
