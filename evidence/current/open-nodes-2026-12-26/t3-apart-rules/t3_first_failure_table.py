#!/usr/bin/env python3
"""t3_first_failure_table.py -- node T3, after the preregistered test. Family A together cells fail at n = 0 or at n = 1 (68 of 250 failing laws fail first at n = 1).
A one-term window (tier T3, K = 1) cannot see an n = 1 failure, which is why the 57 predicted-together A cells of tier T3 read 'mixed'. Test of that reading, out of sample:
fit the first failing n of a law as a function of (source series, target series, l mod m) on the tier T1 and T2 together cells of family A (primes up to 1789);
predict, for every law of the 57 tier-T3 together cells (primes above 1789 mostly), whether the law fails in the one-term window (first failing n = 0) or holds there (first failing n = 1); compare with t3_laws_4M.csv.
Part 3 reads the same quantity at the old primes 5..337 on the 1,400,000 window (recomputed from the arrays) and asks whether the first failing n of a family A law is the subscript of its target series.
Usage: python3 -I t3_first_failure_table.py OUT_DIR   (OUT_DIR holds t3_lib.py, t3_cells_4M.csv and t3_laws_4M.csv; writes t3_first_failure_table_log.txt). Exact integers only; no floating point.
"""
import sys, os, csv, collections, importlib.util

OUT = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
laws = list(csv.DictReader(open(os.path.join(OUT, 't3_laws_4M.csv'))))
cellmap = {(int(c['l']), c['fam']): c for c in cells}
train = [x for x in laws if x['fam'] == 'A' and x['tier'] in ('T1', 'T2') and cellmap[(int(x['l']), 'A')]['observed'] == 'together']
test = [x for x in laws if x['fam'] == 'A' and x['tier'] == 'T3' and cellmap[(int(x['l']), 'A')]['pred'] == 'together']
say(f"training laws (family A, tiers T1 and T2, together cells): {len(train)} in {len(set(int(x['l']) for x in train))} primes; first failing n: {dict(sorted(collections.Counter(int(x['piece_first']) for x in train).items()))}")
say(f"test laws (family A, tier T3, predicted-together cells): {len(test)} in {len(set(int(x['l']) for x in test))} primes; observed in the one-term window: fail {sum(1 for x in test if x['piece_ok'] == '0')}, hold {sum(1 for x in test if x['piece_ok'] == '1')}")
say(f"test cells: {len(set(int(x['l']) for x in test))}; observed laws failing per cell: {dict(sorted(collections.Counter(sum(1 for y in test if y['l'] == x['l'] and y['piece_ok'] == '0') for x in test if x['F'] == 'f0').items()))}  (cells by number of failing laws among 4)")
say('')
say('fit: first failing n as a function of (source, target, l mod m); conflicts = keys that carry both 0 and 1')
best = None
for m in (5, 8, 10, 16, 20, 40, 80, 120, 240):
    tab = collections.defaultdict(collections.Counter)
    for x in train:
        tab[(x['F'], x['G'], int(x['l']) % m)][int(x['piece_first'])] += 1
    conflicts = sum(1 for v in tab.values() if len(v) > 1)
    pred = collections.Counter()
    for x in test:
        v = tab.get((x['F'], x['G'], int(x['l']) % m))
        if v is None:
            pred['unseen key'] += 1
        elif len(v) > 1:
            pred['conflicting key'] += 1
        else:
            n0 = next(iter(v))
            fails_here = (n0 == 0)
            pred['right' if fails_here == (x['piece_ok'] == '0') else 'wrong'] += 1
    say(f"   m = {m:>3}: keys {len(tab):>3}, conflicts {conflicts:>2}; on the {len(test)} test laws: {dict(pred)}")
    if conflicts == 0 and (best is None):
        best = m
say('')
say(f"smallest m with no conflict in the fit: {best}")

say('')
say('the fit at m = 5, in full: (source series -> target series, l mod 5) -> first failing n, with the number of training laws behind each entry')
tab5 = collections.defaultdict(collections.Counter)
for x in train:
    tab5[(x['F'], x['G'], int(x['l']) % 5)][int(x['piece_first'])] += 1
for k in sorted(tab5, key=lambda k: (k[2], k[0])):
    say(f"   l = {k[2]} mod 5: {k[0]:>4} -> {k[1]:<4}: first failing n = {next(iter(tab5[k]))}  ({sum(tab5[k].values())} laws)")
percell = collections.defaultdict(list)
for x in train:
    percell[int(x['l'])].append(int(x['piece_first']))
say(f"training cells: {len(percell)}; per cell, the first failing n of its four laws: " + str(dict(sorted(collections.Counter(tuple(sorted(v)) for v in percell.values()).items()))))
say(f"training primes {min(percell)} to {max(percell)}; test primes {min(int(x['l']) for x in test)} to {max(int(x['l']) for x in test)}; test primes below the largest training prime: {len(set(int(x['l']) for x in test if int(x['l']) <= max(percell)))}")
for lane in (1, 2):
    tabm = {}
    for x in train:
        tabm[(x['F'], x['G'], int(x['l']) % 5)] = int(x['piece_first'])
    right = sum(1 for x in test if (tabm[(x['F'], x['G'], int(x['l']) % 5)] == 0) == (x['piece_ok_lane%d' % lane] == '0'))
    say(f"lane {lane} alone (does the law fail in the one-term window in this lane?), table of m = 5: right at {right} of {len(test)} test laws")

say('')
say('2. THE SUBSCRIPT READING, family A, 4M window: first failing n = subscript of the target series (f0, psi0 -> 0; f1, psi1 -> 1)')
sub = lambda name: int(name[-1])
tr_ok = sum(1 for x in train if int(x['piece_first']) == sub(x['G']))
say(f"   tiers T1 and T2, together cells: first failing n equals the target subscript at {tr_ok} of {len(train)} laws")
te_fail_ok = sum(1 for x in test if (x['piece_ok'] == '0') == (sub(x['G']) == 0))
say(f"   tier T3, predicted-together cells (one term): the law fails in the window exactly when the target subscript is 0, at {te_fail_ok} of {len(test)} laws")

say('')
say('3. THE SAME AT THE OLD PRIMES 5..337 ON THE 1,400,000 WINDOW (piece with its constant, first failing n of every failing law, recomputed from the arrays)')
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
N = 1400000
lanes = T.open_lanes(N)
firsts = collections.defaultdict(collections.Counter)
exc = []
excBG = []
nfail = collections.Counter()
nlaws = collections.Counter()
for l in [p for p in range(5, 338) if T.is_prime(p)]:
    for (F, G), sg in T.predicted(l).items():
        r, t = T.rt(F, G, l)
        p = T.eval_law(lanes, N, F, G, l, r, t, sg, 'PK')
        fam = T.FAMILY[F]
        nlaws[fam] += 1
        if p['first_fail'] is None:
            continue
        nfail[fam] += 1
        firsts[fam][p['first_fail']] += 1
        if fam == 'A' and p['first_fail'] != sub(G):
            exc.append((l, F, G, p['first_fail']))
        if fam in ('B', 'G') and p['first_fail'] != 0:
            excBG.append((l, fam, F, G, p['first_fail'], p['K']))
for fam in 'ABG':
    say(f"   family {fam}: laws {nlaws[fam]}, failing laws {nfail[fam]}; first failing n -> laws: {dict(sorted(firsts[fam].items()))}")
say(f"   family A failing laws whose first failing n differs from the target subscript: {len(exc)} of {nfail['A']}  {exc if exc else ''}")
say(f"   family B or G failing laws whose first failing n is not 0 (prime, family, source, target, first failing n, K): {excBG if excBG else 'none'}")
open(os.path.join(OUT, 't3_first_failure_table_log.txt'), 'w').write('\n'.join(LOG) + '\n')
