#!/usr/bin/env python3
"""d3_repro.py -- control for the scan: reproduce the register's published numbers (Sections 2 to 5 of "Laws register exact output") with this scan,
at the register's own windows (q^1,400,000; chi0, chi1 only q^480,000), from the first 1,400,001 (480,001) coefficients of the 4,000,000-term arrays
and the rows built by gen_extra. Every line ends with the register's number and a verdict.
Usage: python3 d3_repro.py OUT_LOG.   Exact integers; numpy for integer arrays only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_scan import *

OUT = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def chk(label, mine, reg):
    say(f"   {label}: mine {mine}; register {reg}; {'EQUAL' if mine == reg else 'DIFFERENT'}")
    return mine == reg


def sci_trunc(fr, digits=4):
    """like sci() but cuts the decimals off instead of rounding them (the register's last digit differs from the rounded one in three tails)."""
    fr = Fr(fr)
    e = len(str(fr.numerator)) - len(str(fr.denominator))
    while fr < Fr(10) ** e:
        e -= 1
    while fr >= Fr(10) ** (e + 1):
        e += 1
    m = fr / Fr(10) ** e * 10 ** digits
    s = str(m.numerator // m.denominator)
    return f"{s[0]}.{s[1:]}e{e}"


data = Data(4_000_000)
W = lambda s: 480_000 if s in ('chi0', 'chi1') else 1_400_000
primes = [p for p in primes_upto(337) if p >= 5]
# the register counts a pair on the shorter of its two series' windows, applied to the source index (its F1->chi1 at l = 29 has K = 571, i.e. 480,000)
rows = []
for l_ in primes:
    for c_ in combos(l_):
        N_ = min(W(c_['F']), W(c_['G']))
        res_ = prefix(data, l_, c_['F'], c_['G'], c_['r'], c_['t'], N_, N_)
        if res_ is None:
            continue
        row_ = dict(c_)
        row_.update(res_)
        rows.append(row_)
allok = True
say('REGISTER REPRODUCTION at its windows, primes 5 to 337, orders 5 and 7 (q^1,400,000; chi q^480,000), both lanes')
say('1. counts')
ab = [r for r in rows if not r['present']]
allok &= chk('admissible pairs of orders 5 and 7 with at least one term', len(rows), 1885)
allok &= chk('at absent primes', len(ab), 921)
allok &= chk('same-function among them', sum(r['same'] for r in ab), 409)
hold = {}
for r in rows:
    if r['hold']:
        hold[(r['fam'], r['present'])] = hold.get((r['fam'], r['present']), 0) + 1
allok &= chk('whole-window holds by (family, present prime) [register: A 140, B 70 + 1 absent, C 54, G 102 + 1 absent]', sorted(hold.items()),
             sorted({('A', True): 140, ('B', False): 1, ('B', True): 70, ('C', True): 54, ('G', False): 1, ('G', True): 102}.items()))
say('2. the closure laws themselves (rule sign, every term, both lanes)')
lawc = {}
for l in primes:
    for (F, G), sg in predicted_laws(l).items():
        a = admissible(F, G, l)
        res = prefix(data, l, F, G, a[0], a[1], W(F), W(G), sign=sg)
        k = FAMILY[F]
        lawc.setdefault(k, [0, 0])
        lawc[k][0] += res['hold']
        lawc[k][1] += 1
say(f"   laws holding on every term / laws predicted by the rules: {', '.join(f'{k} {v[0]} of {v[1]}' for k, v in sorted(lawc.items()))}   [register: A 140, B 70, G 102, C 54, all hold]")
allok &= (lawc.get('A') == [140, 140] and lawc.get('B') == [70, 70] and lawc.get('G') == [102, 102] and lawc.get('C') == [54, 54])

say('3. histogram of nonzero terms matched before the first failure, absent-prime combinations (10 = 10 or more)')
def hist(sel):
    h = {}
    for r in ab:
        if sel(r):
            k = min(r['nz'], 10)
            h[k] = h.get(k, 0) + 1
    return dict(sorted(h.items()))
allok &= chk('same-function pairs', hist(lambda r: r['same']), {0: 205, 1: 161, 2: 19, 3: 8, 4: 7, 5: 2, 6: 2, 7: 1, 9: 1, 10: 3})
allok &= chk('cross pairs', hist(lambda r: not r['same']), {0: 301, 1: 188, 2: 13, 3: 9, 6: 1})
say('4. enrichment of same-function pairs among the matched ones: exact hypergeometric tails')
REG = {2: (66, 43, '3.5275e-4'), 3: (34, 24, '1.5360e-3'), 4: (17, 16, '1.9476e-5'), 5: (10, 9, '3.8694e-3'), 6: (8, 7, '1.6286e-2'), 8: (4, 4, '3.8574e-2')}
for k, (n_reg, x_reg, tail_reg) in REG.items():
    m = [r for r in ab if r['nz'] >= k]
    x = sum(r['same'] for r in m)
    tail = hyper_tail(len(ab), sum(r['same'] for r in ab), len(m), x)
    say(f"   nz >= {k}: exact tail to 8 significant digits, rounded {sci(tail, 7)}, cut off {sci_trunc(tail, 7)}; register prints {tail_reg}")
    allok &= chk(f"nz >= {k}: combinations, same-function, tail cut off at 5 digits", (len(m), x, sci_trunc(tail, 4)), (n_reg, x_reg, tail_reg))
    say(f"      (rounded at 5 digits: {sci(tail, 4)}; equal to the register's digits: {sci(tail, 4) == tail_reg})")
say('5. the 17 combinations with at least 4 nonzero terms matched (l, pair, sign, first failing n or None, K, nz, difference lane 1, lane 2)')
EXP17 = {(53, 'G0', 'G1'): ('-', 54, 498, 19, -2, -2), (179, 'chi1', 'chi1'): ('+', None, 15, 14, None, None), (179, 'F1', 'F1'): ('+', 21, 44, 12, 1, 1),
         (251, 'G2', 'G2'): ('+', None, 22, 9, None, None), (53, 'G2', 'G0'): ('-', 17, 499, 7, -2, -2), (29, 'F1', 'chi1'): ('-', 6, 571, 6, -2, -2),
         (53, 'G1', 'G2'): ('+', 16, 499, 6, 2, 2), (251, 'chi1', 'chi1'): ('-', 6, 7, 6, -3, -3), (19, 'G2', 'G1'): ('-', 12, 3878, 5, 2, 2),
         (251, 'phi1', 'phi1'): ('+', 6, 22, 5, 1, 1), (157, 'f0', 'f1'): ('-', 6, 57, 4, 2, 2), (157, 'psi0', 'psi1'): ('-', 6, 57, 4, -1, -1),
         (191, 'chi1', 'chi1'): ('-', 4, 13, 4, -3, -3), (199, 'G0', 'G1'): ('+', 9, 35, 4, -2, -2), (251, 'G1', 'G1'): ('+', 11, 22, 4, -2, -2),
         (311, 'phi1', 'phi1'): ('-', 4, 14, 4, -1, -1), (311, 'chi1', 'chi1'): ('-', 4, 5, 4, -3, -3)}
mine17 = {}
for r in sorted([r for r in ab if r['nz'] >= 4], key=lambda r: -r['nz']):
    key = (r['l'], r['F'], r['G'])
    val = ('+' if r['sign'] > 0 else '-', None if r['hold'] else r['L'], r['K'], r['nz'], r['d1'], r['d2'])
    mine17[key] = val
    say(f"   l={r['l']:>3d} {NAME[r['F']]}->{NAME[r['G']]:3s}  sign {val[0]}  break {val[1]}  K {val[2]}  nz {val[3]}  differences {val[4]}, {val[5]}   register {EXP17.get(key)}   {'EQUAL' if EXP17.get(key) == val else 'DIFFERENT'}")
allok &= (mine17 == EXP17)
say(f"   all 17 equal: {mine17 == EXP17}")
say('6. sign of the matched prefix against the L7 / L8 rule sign, same-function pairs at absent primes (pairs same/opposite; primes)')
EXP6 = {(2, 5): (5, 20, [19, 31, 109, 229, 271], [41, 59, 71, 101, 149, 151, 157, 179, 191, 251, 269, 311]),
        (2, 7): (8, 8, [19, 47, 53, 193, 199, 311], [37, 59, 103, 109, 227, 251, 281]),
        (3, 5): (0, 14, [], [71, 151, 157, 179, 191, 251, 311]),
        (3, 7): (5, 3, [19, 53, 199], [109, 251]),
        (4, 5): (0, 7, [], [157, 179, 191, 251, 311]),
        (4, 7): (5, 2, [19, 53, 199], [251])}
for (k, order), (s_reg, o_reg, ps_reg, po_reg) in EXP6.items():
    sel = [r for r in ab if r['same'] and r['nz'] >= k and ((order == 5 and r['fam'] in 'AB') or (order == 7 and r['fam'] == 'G'))]
    same, opp = [], []
    for r in sel:
        rule = l7_sign(r['l'], r['F'], r['G']) if order == 5 else l8_sign(r['l'], r['F'], r['G'])
        (same if r['sign'] == rule else opp).append(r)
    pS = sorted({r['l'] for r in same})
    pO = sorted({r['l'] for r in opp})
    allok &= chk(f"nz >= {k}, order {order}", (len(same), len(opp), pS, pO), (s_reg, o_reg, ps_reg, po_reg))
sel = [r for r in ab if r['same'] and r['nz'] >= 3 and r['fam'] in 'AB']
say(f"   unified order-5 form -kappa eps5 (s/l) agrees with the observed sign at {sum(r['sign'] == p3_sign(r['l'], r['F'], r['G']) for r in sel)} of {len(sel)} pairs with at least 3 nonzero terms   [register: 14 of 14]")
allok &= all(r['sign'] == p3_sign(r['l'], r['F'], r['G']) for r in sel) and len(sel) == 14
say('7. the 75 characters on the order-7 set')
FD = fundamental(120)
def verdicts(k):
    v = {}
    for r in ab:
        if r['same'] and r['fam'] == 'G' and r['nz'] >= k:
            v.setdefault(r['l'], set()).add('same' if r['sign'] == l8_sign(r['l'], r['F'], r['G']) else 'opp')
    return v
v3, v2 = verdicts(3), verdicts(2)
sep = []
for d in FD:
    A_ = {leg(d, l) for l, s in v3.items() if s == {'same'}}
    B_ = {leg(d, l) for l, s in v3.items() if s == {'opp'}}
    if len(A_) == 1 and len(B_) == 1 and A_ != B_ and 0 not in A_ | B_:
        sep.append(d)
allok &= chk('discriminants that separate the nz >= 3 primes exactly', sep, [-104, 12, 21, 88])
agree = []
for d in sep:
    sv = {leg(d, l) for l, s in v3.items() if s == {'same'}}.pop()
    ag = sum(1 for l, s in v2.items() if len(s) == 1 and ((leg(d, l) == sv) == (s == {'same'})))
    agree.append(ag)
allok &= chk('agreement of those four on the 13 primes with nz >= 2', (len(v2), agree), (13, [8, 8, 8, 9]))
say('8. the order-3 clock on the 1.4M window (first failing M of Q:psi(l^2 M) = (-2/l) Q:psi(M); difference; Q:f for l = 1 mod 4), l = 5 .. 53')
EXPC = {5: (6, -1, 6), 7: (9, 1, None), 11: (21, 1, None), 13: (29, 1, 29), 17: (49, 1, 49), 19: (61, 1, None), 23: (89, 1, None), 29: (141, 1, 141),
        31: (161, 1, None), 37: (229, 1, 229), 41: (281, 1, 281), 43: (309, 1, None), 47: (369, 1, None), 53: (469, 1, 469)}
okc = True
for l, (mpsi, dd, mf) in EXPC.items():
    Kp, fp, d1, d2 = clock(data, l, 'psi3', leg(-2, l), N=1_400_000)
    Kf, ff, e1, e2 = clock(data, l, 'f3', 1, N=1_400_000)
    f_mine = ff if l % 4 == 1 else None
    good = (fp, d1, d2) == (mpsi, dd, dd) and f_mine == mf
    okc &= good
    say(f"   l = {l:>2d}  K {Kp:>6d}  psi first failure M {fp}  difference {d1}, {d2}  f first failure {f_mine}   register: psi {mpsi} difference {dd}, f {mf}   {'EQUAL' if good else 'DIFFERENT'}")
allok &= okc
say('')
say(f"ALL REPRODUCTION CHECKS EQUAL: {allok}")
open(OUT, 'w').write('\n'.join(LOG) + '\n')
