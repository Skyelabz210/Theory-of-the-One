#!/usr/bin/env python3
"""sq_boundary_check.py (agent squareFiles): pairs with n2 <= N (inclusive) against n2 < N (exclusive) on the four file rows,
and the sha256 of the uploaded files in the shared folder and in uploads_named.  usage: python3 -I sq_boundary_check.py BIN_DIR"""
import sys, subprocess, hashlib, os
BIN = sys.argv[1]
def run(l, N, incl):
    o = subprocess.run(['nice', '-n', '10', f'{BIN}/sq_pairs', str(l), str(N), '-', '0', str(incl), '5'], capture_output=True, text=True).stdout
    cat = {}
    for line in o.splitlines():
        t = line.split()
        if t[0] == 'CAT': cat[int(t[1])] = {t[i]: int(t[i + 1]) for i in range(2, len(t), 2)}
    c0, c1 = cat[0], cat[1]
    return (c0['pairs'] + c1['pairs'], c0['zero'] + c1['zero'], c0['comp'] + c1['comp'], max(c0['largest'], c1['largest']))
print('boundary at N: n2 <= N (inclusive) against n2 < N (exclusive); pairs, zero multiplier, m not prime, largest m')
for l, N in ((5, 30_000_000), (7, 30_000_000), (13, 30_000_000), (5, 300_000_000)):
    a = run(l, N, 1); b = run(l, N, 0)
    print(f'  lane {l:2d} N = {N:>11,}: inclusive {a}  exclusive {b}  {"identical" if a == b else "DIFFERENT"}')
print('shared copy against uploads_named copy (sha256)')
for fn in ('square_law_pairs_checked.csv', 'square_law_ladder_lanes_5_7_13.csv'):
    h = {}
    for d in ('/home/claude/agents/_shared', '/home/claude/agents/_shared/uploads_named'):
        h[os.path.basename(d)] = hashlib.sha256(open(f'{d}/{fn}', 'rb').read()).hexdigest()
    print(' ', fn, 'copies equal' if len(set(h.values())) == 1 else 'COPIES DIFFER', h)
