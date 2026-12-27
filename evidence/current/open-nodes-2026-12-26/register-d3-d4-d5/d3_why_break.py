#!/usr/bin/env python3
"""d3_why_break.py -- exploration after D3 clause 2: where does the first failing n of a would-be pair come from?
Hypothesis H1 (Claude's, formed after the differences by function were printed): at a break the difference is a function of (function, first failing n) only,
i.e. a second term that does not depend on l; and H2: the first failing n is the first n at which a Legendre symbol of the target's norm index M(n) = d_den (n + t) + d_num
changes against its value at n = 0.  Prints the data; nothing here is a verdict.
Usage: python3 d3_why_break.py DIR  (DIR holds scan_pairs_4M.csv).  Exact integers only."""
import sys, os, csv
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_lattice import *

DIR = sys.argv[1]
SHARED = '/home/claude/agents/_shared/arrays'
ROW = {'E': 0, 'f0': 1, 'f1': 2, 'psi0': 3, 'psi1': 4, 'F0': 5, 'F1': 6, 'chi0': 7, 'chi1': 8, 'G0': 9, 'G1': 10, 'G2': 11}
mm = [np.memmap(f'{SHARED}/ser_{P}_4000000.bin', dtype=np.uint32, mode='r').reshape(23, 4_000_001) for P in PR]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


R = []
for row in csv.DictReader(open(os.path.join(DIR, 'scan_pairs_4M.csv'))):
    if row['same_function'] == '1' and row['family_present'] == '0' and row['holds_all'] == '0':
        R.append(dict(l=int(row['l']), F=row['source'], G=row['target'], fam=row['family'], t=int(row['t']), r=int(row['r']), n=int(row['break_n']),
                      nz=int(row['nonzero_terms']), s=int(row['sign']), d1=int(row['diff_lane1']), d2=int(row['diff_lane2'])))
say(f"breaks of same-function absent-prime pairs: {len(R)}")

# H1: difference by (function, first failing n)
say('')
say('H1: |difference| and difference by (function, first failing n n*), all breaks with nz >= 1 (count of breaks; set of differences)')
tab = {}
for r in R:
    tab.setdefault((FUNC[r['F']], r['n']), []).append(r['d1'])
for k in sorted(tab):
    v = tab[k]
    say(f"   {k[0]:4s} n* = {k[1]:3d}: {len(v):4d} breaks, differences {dict(sorted({a: v.count(a) for a in set(v)}.items()))}")
one = [k for k, v in tab.items() if len({abs(a) for a in v}) == 1]
say(f"   (function, n*) cells with a single |difference|: {len(one)} of {len(tab)}")
many = {k: sorted({abs(a) for a in v}) for k, v in tab.items() if len({abs(a) for a in v}) > 1}
say(f"   cells with several |difference| values: {many}")

# the 10 breaks with |difference| = 4
say('')
say('breaks with |difference| = 4 (l, pair, nz, n*, K-window, differences):')
for r in R:
    if abs(r['d1']) == 4:
        say(f"   l={r['l']} {r['F']}->{r['G']} nz {r['nz']} n* {r['n']} differences {r['d1']}, {r['d2']}")

# H2: Legendre symbols of the target norm index
DEN = {'f0': (40, 1), 'f1': (40, 9), 'psi0': (40, 1), 'psi1': (40, 9), 'F0': (30, 1), 'F1': (30, 19), 'chi0': (30, 1), 'chi1': (30, 19), 'phi0': (30, 1), 'phi1': (30, -11),
       'G0': (28, 1), 'G1': (28, -3), 'G2': (28, 9)}


def M(G, j):
    a, b = DEN[G]
    return a * j + b


say('')
say('H2: for the chi1->chi1 breaks, target norm index M(n) = 30 (n + t) + 19 and the Jacobi symbols (M/l) for n = 0 .. n*; source and target coefficients (lane 1)')
for r in sorted([r for r in R if (r['F'], r['G']) == ('chi1', 'chi1') and r['nz'] >= 4], key=lambda r: r['l']):
    l = r['l']
    seq = [(n, M('chi1', n + r['t']), leg(M('chi1', n + r['t']), l)) for n in range(0, r['n'] + 2)]
    src = [int(mm[0][ROW['chi1']][l * l * n + r['r']]) for n in range(0, r['n'] + 2)]
    tgt = [int(mm[0][ROW['chi1']][n + r['t']]) for n in range(0, r['n'] + 2)]
    cen = lambda x: x if x < PR[0] // 2 else x - PR[0]
    say(f"   l={l} (mod 5 = {l % 5}) n*={r['n']} sign {r['s']:+d} diff {r['d1']:+d}: M = {[x[1] for x in seq]}")
    say(f"        (M/l) = {[x[2] for x in seq]}")
    say(f"        source {[cen(x) for x in src]}")
    say(f"        target {[cen(x) for x in tgt]}")
open(os.path.join(DIR, 'why_break_log.txt'), 'w').write('\n'.join(LOG) + '\n')
