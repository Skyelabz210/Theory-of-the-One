#!/usr/bin/env python3
"""d3_nodes.py -- nodes D3, D4, D5 of the register on the 4,000,000-term arrays, with the rules fixed beforehand in d3_prediction_file.txt
(sha256 in D3_prediction_sha256.txt). Also: the full scan table, the order-3 clock, the closure-law control and P1 on new primes.
Usage: python3 d3_nodes.py OUT_DIR      (writes scan_pairs_4M.csv, order3_clock_4M.csv, d3_nodes_log.txt into OUT_DIR). Exact integers; numpy for integer arrays only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_scan import *

OUT = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def seen_tag(l, F, G):
    return 'S17' if (l, F, G) in SEEN17 else ('S24' if (l, F, G) in SEEN24 else 'new')


def fmt_d(r):
    return 'none (holds on all %d terms)' % r['K'] if r['hold'] else f"{r['d1']:+d}, {r['d2']:+d}"


N = 4_000_000
data = Dat = Data(N)
PRIMES = [p for p in primes_upto(1999) if p >= 5]
say('D3, D4, D5 on the 4,000,000-term arrays, both lanes (primes 2147145001 and 2147024881); rules as in d3_prediction_file.txt')
say(f"prediction file sha256 (read from D3_prediction_sha256.txt): {open(os.path.join(OUT, 'D3_prediction_sha256.txt')).read().split()[0]}")
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('A. D3 clause 1: the order-3 clock (Q:psi(l^2 M) = (-2/l) Q:psi(M), Q:f(l^2 M) = Q:f(M)), K = floor(4,000,000/l^2) + 1 terms')
say('     l      K   M0=(l^2+5)/6  eps   psi first failure (lane 1, lane 2 differences)   f first failure (l = 1 mod 4: difference; l = 3 mod 4: failure at)')
clk = []
for l in [p for p in PRIMES if p <= 337]:
    K, fp, d1, d2 = clock(data, l, 'psi3', leg(-2, l))
    Kf, ff, e1, e2 = clock(data, l, 'f3', 1)
    M0 = (l * l + 5) // 6
    clk.append((l, K, M0, leg(-2, l), fp, d1, d2, ff, e1, e2))
    if l <= 113:
        say(f"   {l:>4d} {K:>6d} {M0:>9d}    {'+' if leg(-2, l) > 0 else '-'}    psi: {fp} ({d1}, {d2}){'   <- registered' if l in (59, 61, 67) else ''}     f: {ff} ({e1}, {e2}) [{'1' if l % 4 == 1 else '3'} mod 4]")
with open(os.path.join(OUT, 'order3_clock_4M.csv'), 'w') as f:
    f.write('l,K,M0,eps_psi,psi_first_fail,psi_d_lane1,psi_d_lane2,f_first_fail,f_d_lane1,f_d_lane2,l_mod_4\n')
    for c in clk:
        f.write(','.join('' if x is None else str(x) for x in c) + f",{c[0] % 4}\n")
REGD3 = {59: (1, 581, 1), 61: (-1, 621, 1), 67: (1, 749, 1)}
say('   registered: psi first fails at M = 581, 621, 749 for l = 59, 61, 67 (eps = +, -, +), difference +1; f at l = 61 at M = 621; l^2 M = 2,022,461, 2,310,741, 3,362,261')
c1_ok = True
for l, (eps, M, dif) in REGD3.items():
    c = [x for x in clk if x[0] == l][0]
    ok = (c[3] == eps and c[4] == M and c[5] == dif and c[6] == dif and l * l * M <= N)
    c1_ok &= ok
    say(f"   psi at l = {l}: eps {c[3]:+d} (registered {eps:+d}), first failure M = {c[4]} (registered {M}), l^2 M = {l * l * M:,}, difference {c[5]}, {c[6]} (registered {dif:+d}): {'AS REGISTERED' if ok else 'MISS'}")
c61 = [x for x in clk if x[0] == 61][0]
okf = c61[7] == 621
c1_ok &= okf
say(f"   f at l = 61 (1 mod 4): first failure M = {c61[7]} (registered 621), difference {c61[8]}, {c61[9]}: {'AS REGISTERED' if okf else 'MISS'}")
for l in (59, 67):
    c = [x for x in clk if x[0] == l][0]
    say(f"   (T3, scored separately) f at l = {l} (3 mod 4): first failure M = {c[7]} (T3: 2), difference {c[8]}, {c[9]}")
say(f"   psi at the 14 clock primes 5 .. 53 and the three new ones: every first failure equals M0 = (l^2 + 5)/6 except l = 5 (T2 of the register: off by one there): " +
    str([(c[0], c[4], c[2]) for c in clk if c[0] <= 67 and c[4] != c[2]]))
hold_psi = [c[0] for c in clk if c[4] is None]
say(f"   primes 71 .. 337 at which the psi relation holds on every available term (no failure inside the window): {len([l for l in hold_psi if l >= 71])} of {len([c for c in clk if c[0] >= 71])}; first failures at l >= 71: {[c[0] for c in clk if c[0] >= 71 and c[4] is not None]}")
say(f"   f relation at l = 1 mod 4, 59 <= l <= 337: holds on every available term at {len([c for c in clk if c[0] >= 59 and c[0] % 4 == 1 and c[7] is None])} of {len([c for c in clk if c[0] >= 59 and c[0] % 4 == 1])} primes")
for l in (59, 61, 67):
    Kc, fc, dc1, dc2 = clock(data, l, 'psi3', -leg(-2, l))
    say(f"   control, l = {l}: the relation with the opposite sign ({'+' if -leg(-2, l) > 0 else '-'}) first fails at M = {fc} (difference {dc1}, {dc2}); it must fail well before M = {(l * l + 5) // 6}")
say(f"   CLAUSE 1 (clock): {'MET' if c1_ok else 'MISSED'}")
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('B. the scan: every lattice-admissible pair of orders 5 and 7 at every prime 5 <= l <= 1999 on the 4,000,000 window')
rows = scan(data, PRIMES)
for r in rows:
    r['seen'] = seen_tag(r['l'], r['F'], r['G'])
    r['rule'] = (l7_sign(r['l'], r['F'], r['G']) if r['fam'] in 'AB' else (l8_sign(r['l'], r['F'], r['G']) if r['fam'] == 'G' else None)) if r['same'] else None
    r['p3'] = p3_sign(r['l'], r['F'], r['G']) if (r['same'] and r['fam'] in 'AB') else None
say(f"   pairs scanned: {len(rows)}; at absent primes: {sum(1 for r in rows if not r['present'])}; same-function at absent primes: {sum(1 for r in rows if not r['present'] and r['same'])}")
with open(os.path.join(OUT, 'scan_pairs_4M.csv'), 'w') as f:
    f.write('l,source,target,family,same_function,family_present,r,t,K,matched_prefix,sign,nonzero_terms,holds_all,break_n,diff_lane1,diff_lane2,register_status,L7_L8_rule_sign,P3_sign\n')
    for r in rows:
        f.write(f"{r['l']},{r['F']},{r['G']},{r['fam']},{int(r['same'])},{int(r['present'])},{r['r']},{r['t']},{r['K']},{r['L']},{r['sign']},{r['nz']},{int(r['hold'])},"
                f"{'' if r['hold'] else r['L']},{'' if r['d1'] is None else r['d1']},{'' if r['d2'] is None else r['d2']},{r['seen']},{'' if r['rule'] is None else r['rule']},{'' if r['p3'] is None else r['p3']}\n")
ab = [r for r in rows if not r['present']]
sf = [r for r in ab if r['same']]
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('C. D3 clause 2: new would-be pairs = same-function pairs at absent primes with at least 4 nonzero matched terms on the 4,000,000 window, not among the 17 of P1')
nw = sorted([r for r in sf if r['nz'] >= 4 and r['seen'] != 'S17'], key=lambda r: (r['l'], r['F'], r['G']))
say('   l  source->target  fam  K  matched prefix  nz  sign  break n  difference (lane 1, lane 2)   status')
for r in nw:
    say(f"   {r['l']:>4d} {NAME[r['F']]}->{NAME[r['G']]:3s} {r['fam']}  K={r['K']:<6d} prefix={r['L']:<6d} nz={r['nz']:<4d} sign {'+' if r['sign'] > 0 else '-'}  {'break n = %d' % r['L'] if not r['hold'] else 'no break'}  difference {fmt_d(r)}   [{r['seen']}]")
brk = [r for r in nw if not r['hold']]
big = [r for r in brk if abs(r['d1']) > 3 or abs(r['d2']) > 3]
lane = [r for r in brk if r['d1'] != r['d2']]
nobrk = [r for r in nw if r['hold']]
say(f"   new would-be pairs: {len(nw)}; with a break: {len(brk)}; without a break in their window: {len(nobrk)} {[(r['l'], r['F'], r['G'], r['K']) for r in nobrk]}")
dist = {}
for r in brk:
    dist[r['d1']] = dist.get(r['d1'], 0) + 1
say(f"   differences at the new breaks (lane 1): {dict(sorted(dist.items()))}; |difference| > 3 in either lane: {[(r['l'], r['F'], r['G'], r['d1'], r['d2']) for r in big]}; lanes differ: {[(r['l'], r['F'], r['G'], r['d1'], r['d2']) for r in lane]}")
c2_ok = not big
say(f"   CLAUSE 2 (defect range of new would-be-pair breaks, |difference| <= 3 in both lanes): {'MET' if c2_ok else 'MISSED'}  [{len(brk)} new breaks tested{'; no new break exists, so the clause is vacuous' if not brk else ''}]")
say('')
say('   all same-function absent-prime breaks with at least 4 nonzero terms, old and new (P2 on the 4M window): difference range')
allbrk = [r for r in sf if r['nz'] >= 4 and not r['hold']]
d_all = {}
for r in allbrk:
    d_all[r['d1']] = d_all.get(r['d1'], 0) + 1
say(f"   {len(allbrk)} breaks; difference counts {dict(sorted(d_all.items()))}; lanes equal at {sum(1 for r in allbrk if r['d1'] == r['d2'])} of {len(allbrk)}")
say('')
say('   D3 clause 3: G2->G2 at l = 251 (r = 20250, t = 0) and, as my extension, chi1->chi1 at l = 179 (r = 20292, t = 0)')
for key in ((251, 'G2', 'G2'), (179, 'chi1', 'chi1')):
    r = [x for x in rows if (x['l'], x['F'], x['G']) == key][0]
    ok = r['hold'] or (abs(r['d1']) <= 3 and abs(r['d2']) <= 3)
    say(f"   l = {r['l']} {NAME[r['F']]}->{NAME[r['G']]}: r = {r['r']}, t = {r['t']}, K = {r['K']} terms (n = 0 .. {r['K'] - 1}), matched prefix {r['L']}, sign {'+' if r['sign'] > 0 else '-'}, nonzero terms in the prefix {r['nz']}; "
        f"{'holds on all %d terms' % r['K'] if r['hold'] else 'breaks at n = %d with difference %+d, %+d' % (r['L'], r['d1'], r['d2'])}: {'MET' if ok else 'MISSED'}")
    if key[0] == 251:
        c3_ok = ok
say(f"   CLAUSE 3 (G2->G2 at 251): {'MET' if c3_ok else 'MISSED'}")
say('')
say(f"   D3 as a whole (all three clauses): {'PASS' if (c1_ok and c2_ok and c3_ok) else 'FAIL'}   [clause 1 {c1_ok}, clause 2 {c2_ok}, clause 3 {c3_ok}]")
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('D. D4: order-5 sign. New absent-prime same-function pairs of A and B with at least 3 nonzero terms (not among the 24 of the register), observed sign against -kappa eps5(l) (s/l)')
n5 = sorted([r for r in sf if r['fam'] in ('A', 'B') and r['nz'] >= 3 and r['seen'] == 'new'], key=lambda r: (r['l'], r['F'], r['G']))
say('   l  source->target  fam  mod5  K  prefix  nz  observed sign  predicted -kappa eps5 (s/l)  L7 rule sign   agree   new prime?')
for r in n5:
    say(f"   {r['l']:>4d} {NAME[r['F']]}->{NAME[r['G']]:3s} {r['fam']}   {r['l'] % 5}   K={r['K']:<5d} prefix={r['L']:<5d} nz={r['nz']:<3d} observed {'+' if r['sign'] > 0 else '-'}   predicted {'+' if r['p3'] > 0 else '-'}   L7 {'+' if r['rule'] > 0 else '-'}   {'AGREE' if r['sign'] == r['p3'] else 'DISAGREE'}   {'new' if r['l'] not in SEVEN_PRIMES else 'old prime'}")
pr5 = {}
for r in n5:
    pr5.setdefault(r['l'], []).append(r['sign'] == r['p3'])
newp = sorted(l for l in pr5 if l not in SEVEN_PRIMES)
agp = [l for l in newp if all(pr5[l])]
dis = [(r['l'], r['F'], r['G']) for r in n5 if r['sign'] != r['p3']]
say(f"   new pairs {len(n5)}; at {len(pr5)} primes; new primes (outside {SEVEN_PRIMES}): {len(newp)} {newp}; new primes all agreeing: {len(agp)}; disagreeing pairs: {dis if dis else 'none'}")
old5 = sorted([r for r in sf if r['fam'] in ('A', 'B') and r['nz'] >= 3 and r['seen'] != 'new'], key=lambda r: (r['l'], r['F'], r['G']))
say(f"   the register's own 14 order-5 pairs re-scanned on the 4M window: nz >= 3 still at {len(old5)}; agree with the P3 form at {sum(1 for r in old5 if r['sign'] == r['p3'])} of {len(old5)}")
if dis:
    d4 = 'FAIL'
elif len(newp) >= 6:
    d4 = 'PASS'
else:
    d4 = 'PENDING'
say(f"   chance that {len(newp)} new primes all agree under a fair coin: 1/{2 ** len(newp)}")
say(f"   D4: {d4}  ({len(newp)} new primes, {len(agp)} agreeing, {len(dis)} disagreeing pairs; pass needs at least 6 new primes all agreeing)")
c5 = sorted([r for r in sf if r['fam'] == 'C' and r['nz'] >= 3], key=lambda r: (r['l'], r['F'], r['G']))
say(f"   beside D4, family C same-function absent-prime pairs with at least 3 nonzero terms ({len(c5)}): " + '; '.join(f"l={r['l']} {NAME[r['F']]}->{NAME[r['G']]} sign {'+' if r['sign'] > 0 else '-'} nz {r['nz']} K {r['K']}" for r in c5))
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('E. D5: order-7 sign. Absent-prime same-function G pairs with at least 3 nonzero terms (old and new): verdict per prime against the L8 sign, then the 75 characters')
FD = fundamental(120)
def verdict_sets(k):
    v = {}
    for r in sf:
        if r['fam'] == 'G' and r['nz'] >= k:
            v.setdefault(r['l'], []).append(('same' if r['sign'] == r['rule'] else 'opp', r))
    return v
for k in (3, 2):
    v = verdict_sets(k)
    pure_s = sorted(l for l, x in v.items() if {a for a, _ in x} == {'same'})
    pure_o = sorted(l for l, x in v.items() if {a for a, _ in x} == {'opp'})
    mixed = sorted(l for l, x in v.items() if len({a for a, _ in x}) > 1)
    say(f"   nz >= {k}: {len(v)} primes; same as L8 at {len(pure_s)} {pure_s}; opposite at {len(pure_o)} {pure_o}; mixed {mixed}")
    if k == 3:
        for l in sorted(v):
            say(f"      l = {l:>4d} (mod 7 = {l % 7}, c = {min(l % 7, 7 - l % 7)}): " + '; '.join(f"{NAME[r['F']]}->{NAME[r['G']]} observed {'+' if r['sign'] > 0 else '-'} L8 {'+' if r['rule'] > 0 else '-'} nz {r['nz']} K {r['K']} [{r['seen']}]" for _, r in v[l]))
    sep = []
    best = []
    for d in FD:
        sv = {leg(d, l) for l in pure_s}
        ov = {leg(d, l) for l in pure_o}
        if len(sv) == 1 and len(ov) == 1 and sv != ov and 0 not in sv | ov:
            sep.append(d)
        # agreement of the best orientation over the pure primes
        a1 = sum(1 for l in pure_s if leg(d, l) == 1) + sum(1 for l in pure_o if leg(d, l) == -1)
        a2 = sum(1 for l in pure_s if leg(d, l) == -1) + sum(1 for l in pure_o if leg(d, l) == 1)
        best.append((max(a1, a2), d))
    best.sort(reverse=True)
    n_pure = len(pure_s) + len(pure_o)
    say(f"   nz >= {k}: discriminants of the 75 that separate the {n_pure} pure primes exactly: {sep if sep else 'none'}; chance of at least one by a fair coin among 75: {sci(min(Fr(1), Fr(75 * 2, 2 ** n_pure)), 3) if n_pure else 'n/a'} (75 x 2/2^{n_pure})")
    if n_pure and (not pure_s or not pure_o):
        say(f"   nz >= {k}: NOTE all {n_pure} pure primes carry one verdict ({'same as L8' if pure_s else 'opposite to L8'}); that is a sign law of its own, not a character separation, and no character can separate an empty class")
    say(f"   nz >= {k}: best three characters by agreement over the pure primes: {[(d, a) for a, d in best[:3]]} of {n_pure}")
    if k == 3:
        sep3, n3, mixed3 = sep, n_pure, mixed
# rule c6 of the prediction file: mixed primes are excluded from the scan; PASS iff >= 12 pure primes and one of the 75 separates all of them;
# FAIL iff >= 12 pure primes and none separates (reading b); reading a (FAIL only when the set has no mixed prime at all) is printed beside it
if sep3 and n3 >= 12:
    d5 = 'PASS'
    d5a = 'PASS'
elif n3 >= 12 and not sep3:
    d5 = 'FAIL'
    d5a = 'FAIL' if not mixed3 else 'PENDING (mixed primes present)'
else:
    d5 = 'PENDING'
    d5a = 'PENDING'
say(f"   D5 (set with at least 3 nonzero terms): {d5}   ({n3} pure primes, {len(sep3)} separating discriminants {sep3}, mixed primes {mixed3}; pass needs one character separating at least 12 primes exactly)")
say(f"   D5 under reading a of rule c6 (FAIL only when the set holds no mixed prime): {d5a}")
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('F. P1 on primes it has not seen (R9): absent primes 337 < l <= 1999 with K >= 4, same-function and cross pairs, exact hypergeometric tails')
pop = [r for r in ab if r['l'] > 337 and r['K'] >= 4]
Kpop = sum(r['same'] for r in pop)
say(f"   population: {len(pop)} pairs, {Kpop} same-function ({sci(Fr(Kpop, len(pop)), 4)} of all)")
for k in (2, 3, 4, 5, 6):
    m = [r for r in pop if r['nz'] >= k]
    x = sum(r['same'] for r in m)
    say(f"   nz >= {k}: {len(m)} pairs matched, {x} same-function; exact tail P(>= {x}) = {sci(hyper_tail(len(pop), Kpop, len(m), x), 4) if m else 'n/a'}")
m3 = [r for r in pop if r['nz'] >= 3]
t3 = hyper_tail(len(pop), Kpop, len(m3), sum(r['same'] for r in m3)) if m3 else None
say(f"   R9 pass (tail at nz >= 3 below 1/20): {'PASS' if (t3 is not None and t3 < Fr(1, 20)) else 'FAIL' if t3 is not None else 'no matched pairs'}")
pop2 = [r for r in ab if r['l'] <= 337 and r['K'] >= 4]
say(f"   for comparison, absent primes l <= 337 on the 4M window: population {len(pop2)}; " + '; '.join(f"nz >= {k}: {len([r for r in pop2 if r['nz'] >= k])} matched, {sum(r['same'] for r in pop2 if r['nz'] >= k)} same-function" for k in (3, 4)))
say('')
# ------------------------------------------------------------------------------------------------------------------------------
say('G. control: the register\'s closure laws on the whole 4,000,000 window, every prime 5 <= l <= 1999, rule sign, both lanes')
lc = {}
fails = []
for l in PRIMES:
    for (F, G), sg in predicted_laws(l).items():
        a = admissible(F, G, l)
        res = prefix(data, l, F, G, a[0], a[1], sign=sg)
        if res is None:
            continue
        k = FAMILY[F]
        ev = res['K'] >= 8 and res['nz'] >= 6
        for key in ((k, 'all'), (k, 'evidence')):
            if key[1] == 'evidence' and not ev:
                continue
            lc.setdefault(key, [0, 0])
            lc[key][0] += res['hold']
            lc[key][1] += 1
        if not res['hold']:
            fails.append((l, F, G, res['L'], res['K'], res['d1'], res['d2']))
for k in 'ABCG':
    a_ = lc.get((k, 'all'), [0, 0])
    e_ = lc.get((k, 'evidence'), [0, 0])
    say(f"   family {k}: laws holding on every term {a_[0]} of {a_[1]}; with at least 8 terms and 6 nonzero (evidence) {e_[0]} of {e_[1]}")
say(f"   laws that fail somewhere: {fails if fails else 'none'}")
# one table of the pairs the three nodes read
with open(os.path.join(OUT, 'd3_d4_d5_pairs_4M.csv'), 'w') as f:
    f.write('node_sets,l,source,target,family,sign_observed,sign_rule_L7_L8,sign_P3,agrees_P3,nonzero_terms,K,break_n,diff_lane1,diff_lane2,register_status\n')
    for r in sorted(sf, key=lambda r: (r['l'], r['F'], r['G'])):
        sets = []
        if r['nz'] >= 4 and r['seen'] != 'S17':
            sets.append('D3new')
        if r['fam'] in ('A', 'B') and r['nz'] >= 3 and r['seen'] == 'new':
            sets.append('D4new')
        if r['fam'] == 'G' and r['nz'] >= 3:
            sets.append('D5')
        if r['fam'] == 'G' and r['nz'] == 2:
            sets.append('D5nz2')
        if not sets:
            continue
        f.write(f"{'+'.join(sets)},{r['l']},{r['F']},{r['G']},{r['fam']},{r['sign']},{'' if r['rule'] is None else r['rule']},{'' if r['p3'] is None else r['p3']},"
                f"{'' if r['p3'] is None else int(r['sign'] == r['p3'])},{r['nz']},{r['K']},{'' if r['hold'] else r['L']},{'' if r['d1'] is None else r['d1']},{'' if r['d2'] is None else r['d2']},{r['seen']}\n")
with open(os.path.join(OUT, 'd3_nodes_log.txt'), 'w') as f:
    f.write('\n'.join(LOG) + '\n')
