#!/usr/bin/env python3
# shadowD6D7  scan_prefix.py
# Exact-integer scan of every lattice-admissible closure combination  Q:X(l^2 n + r) = sign * Q:Y(n + t)  for the thirteen order-5 and order-7 series
# (f0 f1 psi0 psi1 F0 F1 chi0 chi1 phi0 phi1 G0 G1 G2), primes l = 5..337, both signs, both lanes, window q^0 .. q^4,000,000.
# Offsets d (register item L1): r = l^2 (t + d_Y) - d_X must be an integer with 0 <= r < l^2, t in {0, 1}.
# Inputs (read only): /home/claude/agents/_shared/arrays/ser_<P>_4000000.bin  (23 rows x 4,000,001 little-endian uint32; rows 1..11 = Q:f0 f1 psi0 psi1 F0 F1 chi0 chi1 G0 G1 G2)
#                     /home/claude/agents/shadowD6D7/work/phi_<P>_4000000.bin (2 rows: Q:phi0, Q:phi1; made by gen_phi.c)
# Output: shadowD6D7/prefix_scan_all.csv   (run from /home/claude/results/ ; no floating point is used for any decision)
# Usage: executed inside a compute cell:  exec(open('/home/claude/results/shadowD6D7/scan_prefix.py').read())
import numpy as np, os, csv, time
from math import isqrt
from fractions import Fraction as Fr

LANES = [2147145001, 2147024881]
N = 4000000
FUN = ['f0', 'f1', 'psi0', 'psi1', 'F0', 'F1', 'chi0', 'chi1', 'phi0', 'phi1', 'G0', 'G1', 'G2']
ROW = {'f0': 1, 'f1': 2, 'psi0': 3, 'psi1': 4, 'F0': 5, 'F1': 6, 'chi0': 7, 'chi1': 8, 'G0': 9, 'G1': 10, 'G2': 11}
DOFF = {'f0': Fr(1, 40), 'f1': Fr(9, 40), 'psi0': Fr(1, 40), 'psi1': Fr(9, 40), 'F0': Fr(1, 30), 'F1': Fr(19, 30), 'chi0': Fr(1, 30), 'chi1': Fr(19, 30),
        'phi0': Fr(1, 30), 'phi1': Fr(-11, 30), 'G0': Fr(1, 28), 'G1': Fr(-3, 28), 'G2': Fr(9, 28)}
ORDER = {x: (7 if x.startswith('G') else 5) for x in FUN}
GROUP = {'f0': 'A', 'f1': 'A', 'psi0': 'A', 'psi1': 'A', 'F0': 'B', 'F1': 'B', 'chi0': 'B', 'chi1': 'B', 'phi0': 'C', 'phi1': 'C', 'G0': 'G', 'G1': 'G', 'G2': 'G'}

def primes_upto(m):
    s = [True] * (m + 1); s[0] = s[1] = False
    for i in range(2, isqrt(m) + 1):
        if s[i]:
            for j in range(i * i, m + 1, i): s[j] = False
    return [i for i in range(m + 1) if s[i]]
PRIMES = [p for p in primes_upto(337) if p >= 5]

def load_lane(P):
    a = np.memmap('/home/claude/agents/_shared/arrays/ser_%d_%d.bin' % (P, N), dtype='<u4', mode='r').reshape(23, N + 1)
    ph = np.memmap('/home/claude/agents/shadowD6D7/work/phi_%d_%d.bin' % (P, N), dtype='<u4', mode='r').reshape(2, N + 1)
    rows = {}
    for x in FUN:
        if x == 'phi0': rows[x] = ph[0]
        elif x == 'phi1': rows[x] = ph[1]
        else: rows[x] = a[ROW[x]]
    return rows

def combos(l):
    """all (X, Y, t, r) with r integer, 0 <= r < l^2, t in {0,1}, same order (5 or 7)"""
    out = []
    l2 = l * l
    for X in FUN:
        for Y in FUN:
            if ORDER[X] != ORDER[Y]: continue
            for t in (0, 1):
                r = l2 * (t + DOFF[Y]) - DOFF[X]
                if r.denominator == 1 and 0 <= r < l2:
                    out.append((X, Y, t, int(r)))
    return out

def test_pair(rows, P, l, X, Y, t, r, sgn):
    l2 = l * l
    K = min((N - r) // l2 + 1, N - t + 1)
    src = np.asarray(rows[X][r: r + l2 * (K - 1) + 1: l2], dtype=np.int64)
    tgt = np.asarray(rows[Y][t: t + K], dtype=np.int64)
    d = (src - tgt) % P if sgn > 0 else (src + tgt) % P
    nz = np.flatnonzero(d)
    if nz.size == 0:
        first = -1; defect = 0
        nzp = int(np.count_nonzero(src))
    else:
        first = int(nz[0]); v = int(d[first]); defect = v - P if v > P // 2 else v
        nzp = int(np.count_nonzero(src[:first]))
    return K, first, nzp, defect

def run():
    t0 = time.time()
    res = {}                                                    # (l, X, Y, t, r, sgn) -> [lane results]
    for P in LANES:
        rows = load_lane(P)
        for l in PRIMES:
            for (X, Y, t, r) in combos(l):
                for sgn in (+1, -1):
                    res.setdefault((l, X, Y, t, r, sgn), []).append(test_pair(rows, P, l, X, Y, t, r, sgn))
        print('lane', P, 'done', round(time.time() - t0, 1), 's')
    return res

RES = run()
keys = sorted(RES.keys(), key=lambda k: (k[0], GROUP[k[1]], k[1], k[2 - 1 + 1], k[5]))
os.makedirs('shadowD6D7', exist_ok=True)
nl = 0
with open('shadowD6D7/prefix_scan_all.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['l', 'group', 'source', 'target', 't', 'r', 'sign', 'K_terms', 'first_failing_n(-1=holds on whole window)', 'nonzero_terms_before_first_failure', 'defect_lane1', 'defect_lane2', 'lanes_agree'])
    for k in keys:
        l, X, Y, t, r, sgn = k
        (K1, f1, z1, d1), (K2, f2, z2, d2) = RES[k]
        agree = (K1 == K2 and f1 == f2 and z1 == z2 and d1 == d2)
        if not agree: nl += 1
        w.writerow([l, GROUP[X], X, Y, t, r, '+' if sgn > 0 else '-', K1, f1, z1, d1, d2, int(agree)])
print('combinations (prime, source, target, t, r):', len({k[:5] for k in RES}), '; rows written (x2 signs):', len(RES), '; lane disagreements:', nl)
