#!/usr/bin/env python3
"""d3_scope.py -- scope of the D3 and D4 results (reads scan_pairs_4M.csv): (1) the difference at a break by threshold on the nonzero matched terms nz;
(2) the D4 form -kappa eps5 (s/l) by pair type and nz class, and which pair types the register's 14 and the 54 new pairs of D4 contain (kappa = -1 types included).
Usage: python3 d3_scope.py DIR (writes scope_log.txt). Exact integers only."""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_lattice import *

DIR = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def iv(x):
    return None if x == '' else int(x)


R = []
for row in csv.DictReader(open(os.path.join(DIR, 'scan_pairs_4M.csv'))):
    R.append(dict(l=int(row['l']), F=row['source'], G=row['target'], fam=row['family'], same=int(row['same_function']), present=int(row['family_present']),
                  K=int(row['K']), L=int(row['matched_prefix']), sign=int(row['sign']), nz=int(row['nonzero_terms']), hold=int(row['holds_all']),
                  d1=iv(row['diff_lane1']), d2=iv(row['diff_lane2']), seen=row['register_status']))
SF = [r for r in R if r['same'] and not r['present']]
say('(1) difference at the first failing n of same-function absent-prime pairs, by the threshold on nonzero matched terms')
for k in (1, 2, 3, 4):
    b = [r for r in SF if not r['hold'] and r['nz'] >= k]
    ds = sorted({r['d1'] for r in b})
    big = [(r['l'], r['F'], r['G'], r['nz'], r['L'], r['d1']) for r in b if abs(r['d1']) > 3]
    say(f"   nz >= {k}: {len(b)} breaks; lanes equal at {sum(1 for r in b if r['d1'] == r['d2'])}; signed range {ds[0]} .. {ds[-1]}; |difference| > 3 at {len(big)}: {big}")
say('')
say('(2) pair types of the order-5 same-function absent-prime pairs with nz >= 3 (D4 population): the register\'s 14 and the 54 new')
old = [r for r in SF if r['fam'] in ('A', 'B') and r['nz'] >= 3 and r['seen'] != 'new']
new = [r for r in SF if r['fam'] in ('A', 'B') and r['nz'] >= 3 and r['seen'] == 'new']
tn = lambda r: r['F'] + '->' + r['G']
say('   register\'s 14 (seen): ' + str(sorted({tn(r) for r in old})))
say('   new 54: ' + str(sorted({tn(r) for r in new})) + ' counts ' + str({t: sum(1 for r in new if tn(r) == t) for t in sorted({tn(r) for r in new})}))
kap = [r for r in SF if r['fam'] == 'A' and (r['F'], r['G']) in (('f1', 'f0'), ('psi1', 'psi0'))]
say(f"   kappa = -1 pair types (f1->f0, psi1->psi0) among same-function absent-prime pairs: {len(kap)} pairs; with nz >= 2: {sum(1 for r in kap if r['nz'] >= 2)}; with nz >= 3: {sum(1 for r in kap if r['nz'] >= 3)}; nz histogram {dict(sorted({k: sum(1 for r in kap if r['nz'] == k) for k in {r['nz'] for r in kap}}.items()))}")
say(f"   those with nz = 1: observed sign equals -kappa eps5 (s/l) at {sum(1 for r in kap if r['nz'] == 1 and r['sign'] == p3_sign(r['l'], r['F'], r['G']))} of {sum(1 for r in kap if r['nz'] == 1)}; equals -(that) at {sum(1 for r in kap if r['nz'] == 1 and r['sign'] == -p3_sign(r['l'], r['F'], r['G']))}")
say('')
say('(3) the factor (s/l) at the absent primes of the order-5 families: values taken')
for fam, s in (('A', 10), ('B', 5)):
    v = sorted({leg(s, r['l']) for r in SF if r['fam'] == fam})
    say(f"   family {fam}: (s/l) with s = {s} over all {sum(1 for r in SF if r['fam'] == fam)} absent-prime same-function pairs takes the values {v}")
say('')
say('(4) D4 form by pair type and nz class (A and B), agree / total')
for t in sorted({tn(r) for r in SF if r['fam'] in ('A', 'B')}):
    cells = []
    for lo, hi, lab in ((3, 99, 'nz>=3'), (2, 2, 'nz=2'), (1, 1, 'nz=1')):
        s = [r for r in SF if r['fam'] in ('A', 'B') and tn(r) == t and lo <= r['nz'] <= hi]
        cells.append(f"{lab}: {sum(1 for r in s if r['sign'] == p3_sign(r['l'], r['F'], r['G']))}/{len(s)}")
    say(f"   {t:12s} " + '  '.join(cells))
open(os.path.join(DIR, 'scope_log.txt'), 'w').write('\n'.join(LOG) + '\n')
