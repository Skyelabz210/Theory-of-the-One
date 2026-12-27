#!/usr/bin/env python3
"""t3_summary_counts.py -- node T3: totals and a few counts read from t3_cells_4M.csv and t3_laws_4M.csv, so that every number quoted in REPORT.md is printed by a cell.
Usage: python3 -I t3_summary_counts.py OUT_DIR     (OUT_DIR holds t3_cells_4M.csv and t3_laws_4M.csv; writes t3_summary_counts_log.txt). Exact integers only; no floating point.
"""
import sys, os, csv, collections

OUT = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
laws = list(csv.DictReader(open(os.path.join(OUT, 't3_laws_4M.csv'))))
for c in cells:
    c['l'] = int(c['l']); c['Kmin'] = int(c['Kmin']); c['nvR_min'] = int(c['nvR_min']); c['n_laws'] = int(c['n_laws'])
say('1. CELLS AND PASSES BY TIER (all three families), and by family')
for tiers, name in ((('T1',), 'T1'), (('T2',), 'T2'), (('T3',), 'T3 (weak form)'), (('T1', 'T2'), 'T1+T2 (strict)'), (('T1', 'T2', 'T3'), 'every cell')):
    cs = [c for c in cells if c['tier'] in tiers]
    say(f"   {name:<16}: cells {len(cs):>3}, PASS {sum(1 for c in cs if c['status'] == 'PASS'):>3}   by family: " + ', '.join(f"{f} {sum(1 for c in cs if c['fam'] == f)}" for f in 'ABG'))
say(f"   primes with at least one cell: {len(set(c['l'] for c in cells))}; smallest {min(c['l'] for c in cells)}, largest {max(c['l'] for c in cells)}")
say('')
say('2. LAWS')
for f in 'ABG':
    ls = [x for x in laws if x['fam'] == f]
    say(f"   family {f}: laws {len(ls)}; piece law fails somewhere in {sum(1 for x in ls if x['piece_ok'] == '0')}, holds on every term in {sum(1 for x in ls if x['piece_ok'] == '1')}; whole series holds on every term in {sum(1 for x in ls if x['whole_ok'] == '1')}")
say(f"   all families: laws {len(laws)}; piece law fails in {sum(1 for x in laws if x['piece_ok'] == '0')}; holds in {sum(1 for x in laws if x['piece_ok'] == '1')}; whole series holds in {sum(1 for x in laws if x['whole_ok'] == '1')}")
say('')
say('3. SHORTEST WINDOW OF A CELL (K_min) BY FAMILY AND TIER')
for f in 'ABG':
    for t in ('T1', 'T2', 'T3'):
        cs = [c for c in cells if c['fam'] == f and c['tier'] == t]
        say(f"   family {f} {t}: K_min from {min(c['Kmin'] for c in cs)} to {max(c['Kmin'] for c in cs)}; primes {min(c['l'] for c in cs)} to {max(c['l'] for c in cs)}")
say('')
say('4. PREDICTED-APART CELLS WITH A LAW THAT CANNOT FAIL (nvR_min = 0: in at least one law of the cell the product part is zero at the source and at the target on every window term, so that law holds whatever the rule says)')
for f in 'ABG':
    for t in ('T1', 'T2', 'T3'):
        cs = [c for c in cells if c['fam'] == f and c['tier'] == t and c['pred'] == 'apart']
        say(f"   family {f} {t}: predicted apart {len(cs):>3}; nvR_min = 0 at {sum(1 for c in cs if c['nvR_min'] == 0):>3}; nvR_min >= 1 at {sum(1 for c in cs if c['nvR_min'] >= 1):>3}")
say('')
say('5. WINDOW THAT WOULD GIVE EVERY LAW OF THE LARGEST CELL TWO TERMS (r < l^2 in every law, so N = 2 l^2 is enough)')
for f in 'ABG':
    lm = max(c['l'] for c in cells if c['fam'] == f)
    say(f"   family {f}: largest prime with a cell {lm}; 2 l^2 = {2 * lm * lm}")
open(os.path.join(OUT, 't3_summary_counts_log.txt'), 'w').write('\n'.join(LOG) + '\n')
