#!/usr/bin/env python3
"""d3_defect_form.py -- exploration beside D3 clause 2: at the first failing n of a would-be pair (same-function, absent prime, at least 4 nonzero matched terms)
compare the source value v = Q:F(l^2 n* + r) with the expected value e = sign * Q:G(n* + t) (lane 1, centered residues) and print d = v - e, sgn(e) and the
product sgn(d) sgn(e).  Hypothesis H3 (Claude's, formed after the |difference| by function was printed): d = -c_function * sgn(e) at every break.
Also gives the distribution of the first failing n by function and the target values there.  Not a verdict.  Usage: python3 d3_defect_form.py DIR."""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_scan import *

DIR = sys.argv[1]
data = Data(4_000_000)
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def cen(x):
    return x if x <= PR[0] // 2 else x - PR[0]


def sg(x):
    return (x > 0) - (x < 0)


R = []
for row in csv.DictReader(open(os.path.join(DIR, 'scan_pairs_4M.csv'))):
    if row['same_function'] == '1' and row['family_present'] == '0' and row['holds_all'] == '0' and int(row['nonzero_terms']) >= 4:
        R.append(dict(l=int(row['l']), F=row['source'], G=row['target'], r=int(row['r']), t=int(row['t']), n=int(row['break_n']), s=int(row['sign']), nz=int(row['nonzero_terms'])))
say(f"breaks with at least 4 nonzero matched terms (same-function, absent primes, 4M window): {len(R)}")
say('   function  l  pair  n*  nz  sign  expected e = s Q:G(n*+t)  source v  d = v - e  sgn(d) sgn(e)  v == e - c sgn(e)?')
tab = {}
for r in sorted(R, key=lambda r: (FUNC[r['F']], r['l'], r['F'])):
    n = r['n']
    v = cen(int(data.row(r['F'], 0)[r['l'] ** 2 * n + r['r']]))
    e = r['s'] * cen(int(data.row(r['G'], 0)[n + r['t']]))
    d = v - e
    fn = FUNC[r['F']]
    tab.setdefault(fn, []).append((d, e, v, sg(d) * sg(e), n))
    say(f"   {fn:4s} l={r['l']:4d} {r['F']}->{r['G']:5s} n*={n:3d} nz={r['nz']:3d} sign {r['s']:+d}  e = {e:+d}  v = {v:+d}  d = {d:+d}  sgn(d)sgn(e) = {sg(d) * sg(e):+d}")
say('')
say('summary by function: |d| values, products sgn(d) sgn(e), values of (e, v), breaks')
for fn in sorted(tab):
    t = tab[fn]
    say(f"   {fn:4s}: {len(t):2d} breaks; |d| {sorted({abs(x[0]) for x in t})}; sgn(d)sgn(e) {sorted({x[3] for x in t})}; (e, v) pairs {sorted({(x[1], x[2]) for x in t})}")
allprod = [x[3] for t in tab.values() for x in t]
say(f"   all {len(allprod)} breaks: sgn(d) sgn(e) = -1 at {sum(1 for p in allprod if p == -1)}, = +1 at {sum(1 for p in allprod if p == 1)}, = 0 at {sum(1 for p in allprod if p == 0)}")
# H3 as an equation: v = e - c sgn(e), with c the function's |d|
bad = 0
for fn, t in tab.items():
    c = abs(t[0][0])
    for (d, e, v, p, n) in t:
        if v != e - c * sg(e):
            bad += 1
say(f"   H3  v = e - c_fn sgn(e) with c_fn the |d| of the function's first break: fails at {bad} of {len(allprod)} breaks")
open(os.path.join(DIR, 'defect_form_log.txt'), 'w').write('\n'.join(LOG) + '\n')
