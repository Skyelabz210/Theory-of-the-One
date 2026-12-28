#!/usr/bin/env python3
"""d3_followups2.py -- more next tests after the D5 FAIL and beside D4, on the pairs with fewer than 3 nonzero terms (signs fixed by one or two terms).
NEXT 4: the D4 form -kappa eps5 (s/l) on every order-5 same-function absent-prime pair with nz >= 1 (not used by D4, which reads nz >= 3).
NEXT 5: character scan by pair type, nz >= 1, all 13 types: sign = nu * (eps)^a * (d/l), d one of the 75 fundamental discriminants of |d| <= 120, nu = +-1, a = 0 or 1,
        eps = eps5 for orders 5 and eps7 for order 7.  An exact fit on a type with at least 12 pairs has chance 300/2^n under fair coins.
Usage: python3 d3_followups2.py DIR (DIR holds scan_pairs_4M.csv; writes followups2_log.txt). Exact integers only."""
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
                  K=int(row['K']), L=int(row['matched_prefix']), sign=int(row['sign']), nz=int(row['nonzero_terms']), hold=int(row['holds_all']), seen=row['register_status']))
SF = [r for r in R if r['same'] and not r['present']]

say('NEXT 4: the D4 form -kappa eps5(l) (s/l), s = 10 (A) and 5 (B), on every order-5 same-function absent-prime pair, by number of nonzero terms nz')
say('   claim: the observed sign of an A or B same-function absent-prime pair equals -kappa eps5(l) (s/l) at every nz >= 1;  pass: all agree; fail: any disagrees (a disagreement at nz = 1 or 2 would not change D4, which reads nz >= 3)')
for fam in ('A', 'B'):
    for lo, hi in ((3, 999), (2, 2), (1, 1)):
        s = [r for r in SF if r['fam'] == fam and lo <= r['nz'] <= hi]
        ag = sum(r['sign'] == p3_sign(r['l'], r['F'], r['G']) for r in s)
        bad = [(r['l'], r['F'], r['G'], r['nz']) for r in s if r['sign'] != p3_sign(r['l'], r['F'], r['G'])]
        say(f"   family {fam}, nz {'>= 3' if lo == 3 else '= ' + str(lo)}: {len(s)} pairs at {len({r['l'] for r in s})} primes, agree {ag}, disagree {len(s) - ag}" + (f"; disagreeing {bad[:12]}" if bad else ''))
A1 = [r for r in SF if r['fam'] in ('A', 'B') and r['nz'] >= 1]
tname = lambda r: r['F'] + '->' + r['G']
by_t = []
for t_ in sorted({tname(r) for r in A1}):
    tot_ = sum(1 for r in A1 if tname(r) == t_)
    ok_ = sum(1 for r in A1 if tname(r) == t_ and r['sign'] == p3_sign(r['l'], r['F'], r['G']))
    by_t.append(t_ + ': ' + str(ok_) + ' of ' + str(tot_))
say(f"   all A and B pairs with nz >= 1: {len(A1)}; agree {sum(r['sign'] == p3_sign(r['l'], r['F'], r['G']) for r in A1)}; by pair type (source->target): " + '; '.join(by_t))
dis = [(r['l'], r['F'], r['G'], r['nz'], r['sign']) for r in A1 if r['sign'] != p3_sign(r['l'], r['F'], r['G'])]
say(f"   disagreeing pairs (all nz >= 1): {len(dis)}  {dis[:40]}")

say('')
say('NEXT 5: character scan by pair type on every same-function absent-prime pair with nz >= 1')
FD = fundamental(120)
types = sorted({(r['F'], r['G']) for r in SF})
for typ in types:
    S = [r for r in SF if (r['F'], r['G']) == typ and r['nz'] >= 1]
    if len(S) < 6:
        say(f"   {typ[0]}->{typ[1]}: {len(S)} pairs (too few)")
        continue
    order7 = typ[0] in ('G0', 'G1', 'G2')
    eps = eps7 if order7 else eps5
    best = []
    for d in FD:
        for a in (0, 1):
            for nu in (1, -1):
                ag = sum(1 for r in S if r['sign'] == nu * (eps(r['l']) if a else 1) * leg(d, r['l']))
                best.append((ag, d, a, nu))
    # trivial candidates: constant sign, eps alone
    for a in (0, 1):
        for nu in (1, -1):
            ag = sum(1 for r in S if r['sign'] == nu * (eps(r['l']) if a else 1))
            best.append((ag, 1, a, nu))
    best.sort(reverse=True)
    n = len(S)
    top = best[0]
    say(f"   {typ[0]}->{typ[1]:5s}: {n:3d} pairs at {len({r['l'] for r in S})} primes; best candidate agrees at {top[0]} (d = {top[1]}, eps factor {top[2]}, nu = {top[3]:+d}); next best {best[1][0]} (d = {best[1][1]}, a = {best[1][2]}, nu = {best[1][3]:+d}); "
        f"exact fit: {'YES' if top[0] == n else 'no'}; chance of an exact fit by some one of the candidates under fair coins: {sci(min(Fr(1), Fr(300, 2 ** n)), 3)}")
open(os.path.join(DIR, 'followups2_log.txt'), 'w').write('\n'.join(LOG) + '\n')
