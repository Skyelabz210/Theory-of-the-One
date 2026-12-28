#!/usr/bin/env python3
"""t3_extras.py -- node T3, after the preregistered test: (1) the old primes 5..337 on the 4,000,000 window; (2) how much evidence each PASS carries;
(3) comparators (Claude's first reading for A, best single quadratic character); (4) the three rules as one statement in ring class groups (conductors 5, 10, 7).
Usage: python3 -I t3_extras.py OUT_DIR      (OUT_DIR holds t3_lib.py, t3_cells_4M.csv, t3_laws_4M.csv; reads the arrays and /home/claude/agents/t3T3/step1_cells.json)
Exact integers only; no floating point; no Fermat power.
"""
import sys, os, csv, json, collections, importlib.util
from math import isqrt
import numpy as np

OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location('t3_lib', os.path.join(OUT, 't3_lib.py'))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
for c in cells:
    c['l'] = int(c['l']); c['Kmin'] = int(c['Kmin']); c['nvR_min'] = int(c['nvR_min']); c['nzQ_min'] = int(c['nzQ_min'])

# ---------------------------------------------------------------- 1. old primes on the 4M window
say('1. THE OLD PRIMES 5..337 ON THE 4,000,000 WINDOW (same code as the 1.4M run; lanes both)')
N = 4000000
lanes = T.open_lanes(N)
PRIMES = [p for p in range(5, 338) if T.is_prime(p)]
old = collections.defaultdict(list)
wholec = collections.defaultdict(lambda: [0, 0])
wfail = []
for l in PRIMES:
    for (F, G), sg in T.predicted(l).items():
        r, t = T.rt(F, G, l)
        w = T.eval_law(lanes, N, F, G, l, r, t, sg, 'Q')
        p = T.eval_law(lanes, N, F, G, l, r, t, sg, 'PK')
        fam = T.FAMILY[F]
        wholec[fam][0] += (w['first_fail'] is None); wholec[fam][1] += 1
        if w['first_fail'] is not None:
            wfail.append((l, F, G, w['first_fail'], w['K']))
        old[(l, fam)].append(dict(K=w['K'], ok=p['first_fail'] is None, first=p['first_fail']))
say('   whole series, every term of the 4M window: ' + ';  '.join(f"family {f}: {v[0]} of {v[1]} laws hold" for f, v in sorted(wholec.items())))
say(f"   whole-series laws that fail somewhere (l, source, target, first failing n, K): {wfail if wfail else 'none'}")
s1 = json.load(open('/home/claude/agents/t3T3/step1_cells.json'))
def verdict(laws):
    k = sum(1 for x in laws if x['ok'])
    return 'apart' if k == len(laws) else ('together' if k == 0 else 'mixed')
chg = []
for (l, fam), laws in sorted(old.items()):
    v14 = verdict([{'ok': x['piece_ok']} for x in s1[f"{l}_{fam}"]])
    v40 = verdict(laws)
    if v14 != v40:
        chg.append((l, fam, v14, v40))
say(f"   cells whose verdict on the 4M window differs from the verdict on the 1.4M window: {len(chg)} of {len(old)}  {chg if chg else ''}")
rules = {'A': lambda l: 'together' if T.rule_A_together(l) else 'apart', 'B': lambda l: 'together' if T.rule_B_together(l) else 'apart', 'G': lambda l: 'apart' if T.rule_G_apart(l) else 'together'}
for fam in 'ABG':
    cs = [(l, verdict(v)) for (l, f), v in old.items() if f == fam]
    say(f"   family {fam} rule on the 4M window at the old primes: agrees at {sum(1 for l, v in cs if rules[fam](l) == v)} of {len(cs)}")
say(f"   terms per law: fewest {min(x['K'] for v in old.values() for x in v)}, most {max(x['K'] for v in old.values() for x in v)} (1.4M window: fewest 12)")

# ---------------------------------------------------------------- 2. evidence carried by the PASSes
say('')
say('2. HOW MUCH EVIDENCE EACH PASS CARRIES (new primes; nvR = terms where the product part is nonzero at the source or the target, the terms at which a failure could have shown)')
for fam in 'ABG':
    for tier in ('T1', 'T2', 'T3'):
        ap = [c for c in cells if c['fam'] == fam and c['tier'] == tier and c['pred'] == 'apart']
        tg = [c for c in cells if c['fam'] == fam and c['tier'] == tier and c['pred'] == 'together']
        say(f"   family {fam} {tier}: predicted apart {len(ap)} (nvR_min >= 1: {sum(1 for c in ap if c['nvR_min'] >= 1)}, >= 2: {sum(1 for c in ap if c['nvR_min'] >= 2)}, >= 3: {sum(1 for c in ap if c['nvR_min'] >= 3)}, >= 6: {sum(1 for c in ap if c['nvR_min'] >= 6)});"
            f"  predicted together {len(tg)}, of which a failure was seen in every law: {sum(1 for c in tg if c['observed'] == 'together')}, in at least one law: {sum(1 for c in tg if c['laws_apart'] != str(c['n_laws']) and c['laws_apart'] != c['n_laws'])}")
big = {}
for fam in 'ABG':
    for tiers, nm in ((('T1', 'T2'), 'K_min >= 2'), (('T1',), 'K_min >= 12')):
        cs = [c for c in cells if c['fam'] == fam and c['tier'] in tiers]
        big[(fam, nm)] = max(c['l'] for c in cs)
say(f"   largest prime with a cell: " + '; '.join(f"{fam}: K_min >= 2 up to {big[(fam, 'K_min >= 2')]}, K_min >= 12 up to {big[(fam, 'K_min >= 12')]}, any window up to {max(c['l'] for c in cells if c['fam'] == fam)}" for fam in 'ABG'))

# ---------------------------------------------------------------- 3. comparators
say('')
say('3. COMPARATORS ON THE NEW PRIMES (strict verdicts, tiers T1 + T2)')
def sqfree(x):
    x = abs(x)
    return all(x % (p * p) for p in range(2, isqrt(x) + 1))
def fundamental(lim):
    out = []
    for d in range(-lim, lim + 1):
        if d in (0, 1):
            continue
        if d % 4 == 1 and sqfree(d):
            out.append(d)
        elif d % 4 == 0 and (d // 4) % 4 in (2, 3) and sqfree(d // 4):
            out.append(d)
    return out
FD = fundamental(120)
for fam in 'ABG':
    cs = [c for c in cells if c['fam'] == fam and c['tier'] in ('T1', 'T2')]
    best = []
    for d in FD:
        for s in (1, -1):
            ag = sum(1 for c in cs if T.leg(d, c['l']) != 0 and ((T.leg(d, c['l']) == s) == (c['observed'] == 'together')))
            best.append((ag, d, s))
    best.sort(reverse=True)
    say(f"   family {fam}: {len(cs)} cells; the rule agrees at {sum(1 for c in cs if c['pred'] == c['observed'])}; best single quadratic character of {len(FD)} fundamental discriminants |d| <= 120 (together iff (d/l) = s): " + ', '.join(f"d={d} s={s:+d} {ag}" for ag, d, s in best[:3]))
csA = [c for c in cells if c['fam'] == 'A' and c['tier'] in ('T1', 'T2')]
first = lambda l: 'apart' if l % 8 in (5, 7) else 'together'
say(f"   family A, Claude's first reading (apart when l = 5 or 7 mod 8): agrees at {sum(1 for c in csA if first(c['l']) == c['observed'])} of {len(csA)}; the corrected rule at {sum(1 for c in csA if c['pred'] == c['observed'])} of {len(csA)}")
csA3 = [c for c in cells if c['fam'] == 'A' and c['tier'] == 'T3']
say(f"   family A, T3 cells (one term, weak form): first reading would call together at {sum(1 for c in csA3 if first(c['l']) == 'together' and c['pred'] == 'apart')} cells where the corrected rule says apart and the data show apart (no law fails)")

# ---------------------------------------------------------------- 4. the three rules in ring class groups
say('')
say('4. THE THREE RULES AS ONE STATEMENT: "together iff l splits in the CM field K and its prime ideal has a non-ambiguous class in the ring class group of conductor f" (conductors 5, 10, 7)')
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
SIMPLE = {'A': (-8, 5, lambda l: T.rule_A_together(l)), 'B': (-3, 10, lambda l: T.rule_B_together(l)), 'G': (-4, 7, lambda l: not T.rule_G_apart(l))}
for fam in 'ABG':
    base, f, simple = SIMPLE[fam]
    D = base * f * f
    ps = [l for l in range(5, 6000) if T.is_prime(l) and T.present(l, fam) and (D % l != 0)]
    agree = sum(1 for l in ps if together_by_class(D, l) == simple(l))
    say(f"   family {fam}: discriminant {D} (reduced forms {T.reduced_forms(D)}; ambiguous ones {[x for x in T.reduced_forms(D) if ambiguous(x)]}); class statement equals the fitted rule at {agree} of {len(ps)} present primes below 6000")
say('   which conductors f fit every observed verdict? (old primes 5..337 from the 1.4M run, new primes tiers T1 + T2 from the 4M run; primes dividing f left out)')
obs = {fam: {} for fam in 'ABG'}
for k, laws in s1.items():
    l, fam = k.split('_')
    obs[fam][int(l)] = 'together' if not any(x['piece_ok'] for x in laws) else ('apart' if all(x['piece_ok'] for x in laws) else 'mixed')
for c in cells:
    if c['tier'] in ('T1', 'T2'):
        obs[c['fam']][c['l']] = c['observed']
for fam in 'ABG':
    base = SIMPLE[fam][0]
    fits = []
    for f in range(1, 31):
        D = base * f * f
        used = [l for l in obs[fam] if f % l != 0]
        ok = sum(1 for l in used if (together_by_class(D, l) == (obs[fam][l] == 'together')))
        fits.append((f, ok, len(used)))
    perfect = [f for f, ok, n in fits if ok == n]
    say(f"   family {fam} (D = {base} f^2), {len(obs[fam])} observed primes: conductors f = 1..30 that agree at every prime: {perfect}; others best: " + ', '.join(f"f={f}: {ok} of {n}" for f, ok, n in sorted(fits, key=lambda z: -z[1])[:4] if f not in perfect))
open(os.path.join(OUT, 't3_extras_log.txt'), 'w').write('\n'.join(LOG) + '\n')
