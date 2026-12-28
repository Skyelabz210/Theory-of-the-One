#!/usr/bin/env python3
"""t3_holdout_conductor.py -- node T3, after the preregistered test. Hold-out of the ring-class statement ("together iff l splits in the CM field K and its prime ideal class is non-ambiguous in the ring class group of conductor f"):
choose the conductor f (1..60) from the OLD primes only (5..337, 1.4M window; t3_old_primes_1p4M.csv), then predict the NEW primes (above 337; tiers T1+T2, 4M window; t3_cells_4M.csv) and count lane by lane (t3_laws_4M.csv).
Usage: python3 -I t3_holdout_conductor.py OUT_DIR     (OUT_DIR holds t3_lib.py, t3_old_primes_1p4M.csv, t3_cells_4M.csv, t3_laws_4M.csv; writes t3_holdout_conductor_log.txt)
Exact integers only; no floating point; no Fermat power.
"""
import sys, os, csv, importlib.util

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def ambiguous(f):
    a, b, c = f
    return b == 0 or a == b or a == c


CACHE = {}


def together_by_class(D, l):
    key = (D, l)
    if key not in CACHE:
        cl = T.classes_of_prime(D, l)
        CACHE[key] = bool(cl) and not all(ambiguous(f) for f in cl)
    return CACHE[key]


old = {fam: {} for fam in 'ABG'}
for r in csv.DictReader(open(os.path.join(OUT, 't3_old_primes_1p4M.csv'))):
    old[r['fam']][int(r['l'])] = r['verdict']
cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
new = {fam: [(int(c['l']), c['observed'], c['tier']) for c in cells if c['fam'] == fam and c['tier'] in ('T1', 'T2')] for fam in 'ABG'}
BASE = {'A': -8, 'B': -3, 'G': -4}
say('HOLD-OUT OF THE RING-CLASS STATEMENT: choose the conductor f (1..60) from the OLD primes only (5..337, 1.4M window), then predict the NEW primes (338..; tiers T1+T2, 4M window), verdicts lane by lane')
lanes_same = list(csv.DictReader(open(os.path.join(OUT, 't3_laws_4M.csv'))))
say(f"   law verdicts that differ between the two lanes (new primes): {sum(1 for r in lanes_same if r['piece_ok_lane1'] != r['piece_ok_lane2'])} of {len(lanes_same)}")
for fam in 'ABG':
    fits_old = []
    for f in range(1, 61):
        D = BASE[fam] * f * f
        used = [l for l in old[fam] if f % l != 0]
        ok = sum(1 for l in used if together_by_class(D, l) == (old[fam][l] == 'together'))
        fits_old.append((f, ok, len(used)))
    perfect_old = [f for f, ok, n in fits_old if ok == n]
    res = []
    for f in perfect_old:
        D = BASE[fam] * f * f
        used = [(l, o) for l, o, t in new[fam] if f % l != 0]
        ok = sum(1 for l, o in used if together_by_class(D, l) == (o == 'together'))
        res.append((f, ok, len(used)))
    say(f"   family {fam}: conductors f <= 60 that fit all {len(old[fam])} old primes: {perfect_old}")
    say(f"      their score on the {len(new[fam])} new primes (T1+T2): " + ', '.join(f"f={f}: {ok} of {n}" for f, ok, n in res))
    best_old_small = perfect_old[0] if perfect_old else None
    say(f"      smallest conductor chosen from old primes alone: f = {best_old_small}")
open(os.path.join(OUT, 't3_holdout_conductor_log.txt'), 'w').write('\n'.join(LOG) + '\n')
