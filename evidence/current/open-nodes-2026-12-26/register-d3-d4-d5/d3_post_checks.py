#!/usr/bin/env python3
"""d3_post_checks.py -- two checks added while the postD3 report was written. Exact integers only; no floating point.
(1) Profile of the kappa = -1 pair types (f1->f0, psi1->psi0) among the same-function pairs at absent primes, from scan_pairs_4M.csv:
    how many nonzero terms and how long a matched prefix they reach (D4 reads nz >= 3; the kappa = -1 clause of P3 needs such pairs).
(2) How the four characters d = -104, 12, 21, 88 (the discriminants the register's own 75-character scan found separating its order-7 primes)
    agree with the verdicts of the D5 sets that d3_nodes.py printed (19 pure primes at nz >= 3, 41 at nz >= 2), recomputed here with an
    independent Jacobi symbol (by reciprocity) and an independent list of the 75 fundamental discriminants; the recomputed 'best three' must equal
    the ones in d3_nodes_log.txt.
Usage: python3 d3_post_checks.py DIR   (DIR holds scan_pairs_4M.csv and d3_nodes_log.txt; writes post_checks_log.txt there)."""
import sys, os, csv, re, ast, collections

DIR = sys.argv[1]
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


# ---------- (1) kappa = -1 types
rows = list(csv.DictReader(open(os.path.join(DIR, 'scan_pairs_4M.csv'), newline='')))
say('(1) the kappa = -1 pair types of the P3 form (f1->f0, psi1->psi0) among same-function pairs at absent primes')
say(f'   scan table rows {len(rows)}')
absent_same = [r for r in rows if r['family_present'] == '0' and r['same_function'] == '1']
say(f'   same-function pairs at absent primes (all families): {len(absent_same)}')
kap = [r for r in absent_same if (r['source'], r['target']) in {('f1', 'f0'), ('psi1', 'psi0')}]
say(f'   kappa = -1 types at absent primes: {len(kap)}; by type {dict(collections.Counter((r["source"], r["target"]) for r in kap))}')
say(f'   nonzero terms matched, histogram: {dict(sorted(collections.Counter(int(r["nonzero_terms"]) for r in kap).items()))}')
say(f'   matched prefix (terms), histogram: {dict(sorted(collections.Counter(int(r["matched_prefix"]) for r in kap).items()))}; largest {max(int(r["matched_prefix"]) for r in kap)}')
say(f'   window terms K: smallest {min(int(r["K"]) for r in kap)}, largest {max(int(r["K"]) for r in kap)}')
say(f'   pairs with no failing term inside their window: {sum(1 for r in kap if r["holds_all"] == "1")}')
say(f'   pairs with K >= 8: {sum(1 for r in kap if int(r["K"]) >= 8)}; their nonzero-term histogram {dict(sorted(collections.Counter(int(r["nonzero_terms"]) for r in kap if int(r["K"]) >= 8).items()))}')
six_types = {('F1', 'F1'), ('chi1', 'chi1'), ('f0', 'f1'), ('f1', 'f1'), ('psi0', 'psi1'), ('psi1', 'psi1')}
six = [r for r in absent_same if (r['source'], r['target']) in six_types]
say(f'   for comparison, the six target-component-1 types: {len(six)} pairs, with nz >= 3: {sum(1 for r in six if int(r["nonzero_terms"]) >= 3)}')

# ---------- (2) the register's four characters on the D5 sets
say('')
say('(2) the four discriminants that separated the register\'s order-7 primes, on the D5 sets of this run')
nodes = open(os.path.join(DIR, 'd3_nodes_log.txt'), encoding='utf-8').read().split('\n')


def parse_sets(k):
    for ln in nodes:
        m = re.match(r'\s+nz >= %d: (\d+) primes; same as L8 at (\d+) (\[.*?\]); opposite at (\d+) (\[.*?\]); mixed (\[.*?\])\s*$' % k, ln)
        if m:
            return int(m.group(1)), ast.literal_eval(m.group(3)), ast.literal_eval(m.group(5)), ast.literal_eval(m.group(6))
    raise SystemExit('D5 set line not found for nz >= %d' % k)


def nodes_best(k):
    for ln in nodes:
        m = re.match(r'\s+nz >= %d: best three characters by agreement over the pure primes: (\[.*?\]) of (\d+)' % k, ln)
        if m:
            return ast.literal_eval(m.group(1))
    raise SystemExit('best-three line not found for nz >= %d' % k)


def jacobi(a, n):
    """Jacobi symbol (a/n), n odd positive, by quadratic reciprocity (no Euler criterion, no modular power)."""
    assert n > 0 and n % 2 == 1
    a %= n
    result = 1
    while a != 0:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


def squarefree(m):
    m = abs(m)
    p = 2
    while p * p <= m:
        if m % (p * p) == 0:
            return False
        p += 1
    return True


FD = []
for d in range(-120, 121):
    if d in (0, 1):
        continue
    if d % 4 == 1 and squarefree(d):
        FD.append(d)
    elif d % 4 == 0 and (d // 4) % 4 in (2, 3) and squarefree(d // 4):
        FD.append(d)
say(f'   fundamental discriminants with 2 <= |d| <= 120 listed here: {len(FD)} (the register scan uses 75)')
for k in (3, 2):
    n, ps, po, pm = parse_sets(k)
    say(f'   nz >= {k}: {n} primes; same as L8 {len(ps)}; opposite {len(po)}; mixed {pm}')

    def agree(d):
        a1 = sum(1 for l in ps if jacobi(d, l) == 1) + sum(1 for l in po if jacobi(d, l) == -1)
        a2 = sum(1 for l in ps if jacobi(d, l) == -1) + sum(1 for l in po if jacobi(d, l) == 1)
        return max(a1, a2)
    allag = sorted(((agree(d), d) for d in FD), reverse=True)
    mine = [(d, a) for a, d in allag[:3]]
    say(f'      best three recomputed here {mine}; in d3_nodes_log.txt {nodes_best(k)}; equal: {mine == nodes_best(k)}')
    for d in (-104, 12, 21, 88):
        say(f'      register character d = {d:>4d}: agreement over the {n} pure primes: {agree(d)}')
old_same, old_opp = [19, 53, 199], [109, 251]
say('   the register\'s own nz >= 3 order-7 primes (same as L8: 19, 53, 199; opposite: 109, 251):')
for d in (-104, 12, 21, 88):
    s = {jacobi(d, l) for l in old_same}
    o = {jacobi(d, l) for l in old_opp}
    say(f'      d = {d:>4d}: symbols at the same-primes {sorted(s)}, at the opposite-primes {sorted(o)}; separates them: {len(s) == 1 and len(o) == 1 and s != o}')
n3, ps3, po3, pm3 = parse_sets(3)
new_same = [l for l in ps3 if l not in old_same]
new_opp = [l for l in po3 if l not in old_opp]
say(f'   nz >= 3 primes beyond the register\'s five: same {len(new_same)} {new_same}; opposite {len(new_opp)} {new_opp}')
for d in (-104, 12, 21, 88):
    a1 = sum(1 for l in new_same if jacobi(d, l) == 1) + sum(1 for l in new_opp if jacobi(d, l) == -1)
    a2 = sum(1 for l in new_same if jacobi(d, l) == -1) + sum(1 for l in new_opp if jacobi(d, l) == 1)
    say(f'      d = {d:>4d} on those {len(new_same) + len(new_opp)} new primes: agreement (best orientation) {max(a1, a2)}')

with open(os.path.join(DIR, 'post_checks_log.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LOG) + '\n')
