#!/usr/bin/env python3
"""d3_followups.py -- next tests after the D5 FAIL (the register's Fail column: l mod 7, the pair type and c are tried next) and two things the 4,000,000 scan
shows beside D3 and D4 (family C sign at absent primes; size of the defect at a break by function). Reads scan_pairs_4M.csv written by d3_nodes.py.
Usage: python3 d3_followups.py DIR      (DIR holds scan_pairs_4M.csv; writes followups_log.txt and followups_classes.csv there). Exact integers only."""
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
                  r=int(row['r']), t=int(row['t']), K=int(row['K']), L=int(row['matched_prefix']), sign=int(row['sign']), nz=int(row['nonzero_terms']),
                  hold=int(row['holds_all']), d1=iv(row['diff_lane1']), d2=iv(row['diff_lane2']), seen=row['register_status']))
SF = [r for r in R if r['same'] and not r['present']]
say(f"scan table read: {len(R)} pairs; same-function at absent primes {len(SF)}")
CL = []   # rows of followups_classes.csv


def table(name, rows, feat, label):
    """class table of verdicts by a feature; returns (number of classes, mixed classes)."""
    cls = {}
    for r in rows:
        cls.setdefault(feat(r), [0, 0, set()])
        cls[feat(r)][0 if r['verdict'] == 'same' else 1] += 1
        cls[feat(r)][2].add(r['l'])
    mixed = [k for k, v in cls.items() if v[0] and v[1]]
    say(f"      {label:34s}: {len(cls)} classes, mixed classes {len(mixed)}: " + '; '.join(f"{k}: same {v[0]} opp {v[1]} ({len(v[2])} primes)" for k, v in sorted(cls.items(), key=lambda kv: str(kv[0]))))
    for k, v in sorted(cls.items(), key=lambda kv: str(kv[0])):
        CL.append((name, label, str(k), v[0], v[1], len(v[2])))
    return len(cls), mixed


# ---------------------------------------------------------------------------------------------------------------------------------
say('')
say('NEXT 1 (after D5 FAIL; the register names: l mod 7, the pair type, c): does the verdict "same as L8 / opposite to L8" separate by those features?')
say('   claim: the verdict of an order-7 same-function absent-prime pair is a function of l mod 7, of the pair type, or of c = min(l mod 7, 7 - l mod 7)')
say('   test: group the pairs (nz >= 3; and nz >= 2) by the feature; the feature separates if every class has one verdict only; pass: at least one feature separates; fail: none does')
for k in (3, 2):
    G = [r for r in SF if r['fam'] == 'G' and r['nz'] >= k]
    for r in G:
        r['verdict'] = 'same' if r['sign'] == l8_sign(r['l'], r['F'], r['G']) else 'opp'
    say(f"   nz >= {k}: {len(G)} pairs at {len({r['l'] for r in G})} primes; same {sum(r['verdict'] == 'same' for r in G)}, opposite {sum(r['verdict'] == 'opp' for r in G)}")
    res = {}
    for label, feat in (('l mod 7', lambda r: r['l'] % 7), ('c = min(l mod 7, 7 - l mod 7)', lambda r: min(r['l'] % 7, 7 - r['l'] % 7)),
                        ('pair type (source->target)', lambda r: f"{r['F']}->{r['G']}"),
                        ('c and pair type', lambda r: (min(r['l'] % 7, 7 - r['l'] % 7), f"{r['F']}->{r['G']}")),
                        ('l mod 4 (beyond the register list)', lambda r: r['l'] % 4), ('l mod 28 (beyond the register list)', lambda r: r['l'] % 28),
                        ('l mod 3 (beyond the register list)', lambda r: r['l'] % 3), ('l mod 8 (beyond the register list)', lambda r: r['l'] % 8)):
        res[label] = table(f'D5next_nz{k}', G, feat, label)
    sep = [lab for lab, (n, mx) in res.items() if not mx]
    say(f"   nz >= {k}: features that separate (no mixed class): {sep if sep else 'none'}")
    if k == 3:
        sep3 = sep
        G3 = G
say(f"   NEXT 1 status: {'PASS (' + ', '.join(sep3) + ')' if sep3 else 'FAIL: none of l mod 7, c, pair type separates the verdict'}")
# the identity pairs (c = 1) and the observation that every one of them is opposite
idp = [r for r in G3 if r['F'] == r['G']]
say(f"   observation: identity pairs (source = target, c = 1) with nz >= 3: {len(idp)} pairs at primes {sorted({r['l'] for r in idp})}, opposite {sum(r['verdict'] == 'opp' for r in idp)} of {len(idp)}")
idp2 = [r for r in SF if r['fam'] == 'G' and r['nz'] >= 2 and r['F'] == r['G']]
say(f"   same, nz >= 2: {len(idp2)} identity pairs at primes {sorted({r['l'] for r in idp2})}, opposite {sum(r['sign'] != l8_sign(r['l'], r['F'], r['G']) for r in idp2)} of {len(idp2)}")
idp1 = [r for r in SF if r['fam'] == 'G' and r['nz'] >= 1 and r['F'] == r['G']]
say(f"   same, nz >= 1: {len(idp1)} identity pairs, opposite {sum(r['sign'] != l8_sign(r['l'], r['F'], r['G']) for r in idp1)} of {len(idp1)}; (nz = 1 pairs fix the sign by one term only)")

# ---------------------------------------------------------------------------------------------------------------------------------
say('')
say('NEXT 2 (beside D4): family C same-function pairs at C-absent primes, observed sign against the sign factor of the C laws, -eps5(l) (2/l) for phi1->phi1 and phi0->phi0')
say('   (Claude\'s candidate, formed after the nz >= 3 signs had been printed: not a prediction. The nz = 2 and nz = 1 pairs below were not used in forming it.)')
C = [r for r in SF if r['fam'] == 'C']
for typ in (('phi1', 'phi1'), ('phi0', 'phi0'), ('phi0', 'phi1'), ('phi1', 'phi0')):
    sub = [r for r in C if (r['F'], r['G']) == typ]
    if not sub:
        continue
    for r in sub:
        base = -eps5(r['l']) * leg(2, r['l'])
        r['cand'] = base if typ in (('phi1', 'phi1'), ('phi0', 'phi0'), ('phi0', 'phi1')) else -base
    for lo, hi, lab in ((3, 99, 'nz >= 3 (used to form the candidate)'), (2, 2, 'nz = 2 (not used)'), (1, 1, 'nz = 1 (not used)')):
        s = [r for r in sub if lo <= r['nz'] <= hi]
        if s:
            ag = sum(r['sign'] == r['cand'] for r in s)
            say(f"   {typ[0]}->{typ[1]}, {lab}: {len(s)} pairs at {len({r['l'] for r in s})} primes, agree with the candidate {ag}, disagree {len(s) - ag}" + ('' if ag == len(s) else '; disagreeing: ' + str([(r['l'], r['nz'], r['sign'], r['cand']) for r in s if r['sign'] != r['cand']])))
c3 = [r for r in C if r['F'] == r['G'] == 'phi1' and r['nz'] >= 3]
say(f"   the nz >= 3 phi1->phi1 pairs: " + '; '.join(f"l={r['l']} (mod 5 = {r['l'] % 5}, (2/l) = {leg(2, r['l']):+d}) observed {r['sign']:+d}, candidate {r['cand']:+d}, nz {r['nz']}, K {r['K']}" for r in sorted(c3, key=lambda r: r['l'])))
say(f"   chance that one candidate fixed in advance agrees at {len(c3)} of {len(c3)} primes: 1/{2 ** len(c3)}; chance that some one of the 150 (75 characters x 2 signs) would: {sci(min(Fr(1), Fr(150, 2 ** len(c3))), 3)}")
say('   NEXT 2 test node (written before the run it needs): claim: at every C-absent prime l = +-1 mod 5 the identity pair phi1->phi1 has sign -eps5(l)(2/l); test: the next array (N > 4,000,000) and the nz = 2 pairs above; pass: all agree; fail: any disagrees; status PENDING')

# ---------------------------------------------------------------------------------------------------------------------------------
say('')
say('NEXT 3 (beside D3 clause 2): size and sign of the difference at the first failing n, by function, all same-function absent-prime breaks')
br = [r for r in SF if not r['hold'] and r['d1'] is not None]
for lo, lab in ((4, 'nz >= 4 (the P2 population)'), (1, 'nz >= 1')):
    b = [r for r in br if r['nz'] >= lo]
    say(f"   {lab}: {len(b)} breaks, lanes equal at {sum(r['d1'] == r['d2'] for r in b)}, |difference| counts {dict(sorted({a: sum(abs(r['d1']) == a for r in b) for a in {abs(r['d1']) for r in b}}.items()))}, largest |difference| {max(abs(r['d1']) for r in b)}")
    for fn in ('f', 'psi', 'F', 'chi', 'phi', 'G'):
        s = [r for r in b if FUNC[r['F']] == fn]
        if s:
            say(f"      function {fn:3s}: {len(s):3d} breaks, |difference| values {sorted({abs(r['d1']) for r in s})}, differences {dict(sorted({a: sum(r['d1'] == a for r in s) for a in {r['d1'] for r in s}}.items()))}, first failing n values {sorted({r['L'] for r in s})}")
b4 = [r for r in br if r['nz'] >= 4]
one = {fn: {abs(r['d1']) for r in b4 if FUNC[r['F']] == fn} for fn in ('f', 'psi', 'F', 'chi', 'phi', 'G')}
say(f"   functions whose breaks (nz >= 4) all have one and the same |difference|: {sorted(fn for fn, v in one.items() if len(v) == 1)}; with several: {sorted(fn for fn, v in one.items() if len(v) > 1)}")
b1 = [r for r in br if r['nz'] >= 1]
one1 = {fn: {abs(r['d1']) for r in b1 if FUNC[r['F']] == fn} for fn in ('f', 'psi', 'F', 'chi', 'phi', 'G')}
say(f"   the same over nz >= 1: single |difference| {sorted(fn for fn, v in one1.items() if len(v) == 1)}; several: {sorted((fn, sorted(v)) for fn, v in one1.items() if len(v) > 1)}")
say('   NEXT 3 test node (written before the run it needs): claim: the |difference| at a first failing n depends on the function only (f 2, psi 1, F 1, chi 3, phi 1, G 2 if the nz >= 4 table above holds); test: every break of the next array; pass: all equal their function value; fail: any other |difference|; status PENDING')
with open(os.path.join(DIR, 'followups_classes.csv'), 'w') as f:
    f.write('test,feature,class,pairs_same_as_L8,pairs_opposite_to_L8,primes\n')
    for row in CL:
        f.write(','.join(str(x).replace(',', ';') for x in row) + '\n')
open(os.path.join(DIR, 'followups_log.txt'), 'w').write('\n'.join(LOG) + '\n')
