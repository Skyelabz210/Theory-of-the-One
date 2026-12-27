#!/usr/bin/env python3
"""t3_second_route.py -- second route for the T3 test: a separate implementation with raw file reads (seek + 4 bytes), Python integers, laws derived again
from the register's offsets with integer arithmetic over the common denominator 840, and Legendre symbols from the list of squares (no reciprocity code, no powers).
Usage: python3 -I t3_second_route.py OUT_DIR       (reads OUT_DIR/t3_cells_4M.csv and t3_laws_4M.csv written by t3_test_4M.py; arrays as there)
Exact integers only; no floating point.
"""
import sys, os, csv, random
OUT = sys.argv[1]
N = 4000000
PR = (2147145001, 2147024881)
ARR = '/home/claude/agents/_shared/arrays'
QROW = {'f0': 1, 'f1': 2, 'psi0': 3, 'psi1': 4, 'F0': 5, 'F1': 6, 'chi0': 7, 'chi1': 8, 'G0': 9, 'G1': 10, 'G2': 11}   # piece row = Q row + 11; row 0 = (q;q)
CONST = {'F0': 1, 'chi0': 2, 'G0': 2}
NUM = {'f0': 21, 'psi0': 21, 'f1': 189, 'psi1': 189, 'F0': 28, 'chi0': 28, 'F1': 532, 'chi1': 532, 'G0': 30, 'G1': -90, 'G2': 270}   # d = NUM/840
FAM = {'f0': 'A', 'f1': 'A', 'psi0': 'A', 'psi1': 'A', 'F0': 'B', 'F1': 'B', 'chi0': 'B', 'chi1': 'B', 'G0': 'G', 'G1': 'G', 'G2': 'G'}
G7 = {1: (('G0', 'G0'), ('G1', 'G1'), ('G2', 'G2')), 2: (('G0', 'G2'), ('G1', 'G0'), ('G2', 'G1')), 3: (('G0', 'G1'), ('G1', 'G2'), ('G2', 'G0'))}


def symbol(a, l, squares):
    a %= l
    return 0 if a == 0 else (1 if a in squares else -1)


def laws_of(l, fam):
    sq = {(i * i) % l for i in range(1, l)}
    e5 = 1 if l % 5 in (1, 2) else -1
    e7 = 1 if l % 7 in (1, 3, 5) else -1
    out = []
    if fam == 'A' and symbol(10, l, sq) == -1:
        sw = l % 5 in (2, 3)
        for X in ('f0', 'f1', 'psi0', 'psi1'):
            Y = (X[:-1] + ('1' if X[-1] == '0' else '0')) if sw else X
            out.append((X, Y, (-1 if (sw and X in ('f1', 'psi1')) else 1) * e5))
    if fam == 'B' and symbol(5, l, sq) == -1:
        out += [('F0', 'F1', e5), ('chi0', 'chi1', e5)]
    if fam == 'G' and symbol(7, l, sq) == -1:
        for X, Y in G7[min(l % 7, 7 - l % 7)]:
            out.append((X, Y, (-1 if (X, Y) in (('G1', 'G2'), ('G2', 'G1')) else 1) * e7))
    res = []
    for X, Y, s in out:
        for t in (0, 1):
            top = l * l * (840 * t + NUM[Y]) - NUM[X]
            if top % 840 == 0 and 0 <= top // 840 < l * l:
                r = top // 840
                break
        K = 0 if r > N else (N - r) // (l * l) + 1
        res.append((X, Y, s, r, t, K))
    return sorted(res)


class Arr:
    def __init__(self):
        self.f = [open(f'{ARR}/ser_{P}_{N}.bin', 'rb') for P in PR]
    def rd(self, lane, row, pos):
        self.f[lane].seek(4 * (row * (N + 1) + pos))
        return int.from_bytes(self.f[lane].read(4), 'little')
    def Q(self, lane, nm, pos):
        return self.rd(lane, QROW[nm], pos)
    def PK(self, lane, nm, pos):
        v = self.rd(lane, QROW[nm] + 11, pos)
        c = CONST.get(nm, 0)
        return (v + c * self.rd(lane, 0, pos)) % PR[lane] if c else v


cells = list(csv.DictReader(open(os.path.join(OUT, 't3_cells_4M.csv'))))
laws = list(csv.DictReader(open(os.path.join(OUT, 't3_laws_4M.csv'))))
bycell = {}
for r in laws:
    bycell.setdefault((int(r['l']), r['fam']), []).append(r)
rng = random.Random(20261226)
sample = []
for fam in 'ABG':
    for tier in ('T1', 'T2', 'T3'):
        pool = [c for c in cells if c['fam'] == fam and c['tier'] == tier]
        sample += rng.sample(pool, min(14, len(pool)))
A = Arr()
nlaw = same_def = same_whole = same_piece = same_first = 0
cell_ok = 0
for c in sample:
    l, fam = int(c['l']), c['fam']
    mine = laws_of(l, fam)
    csvl = sorted((r['F'], r['G'], int(r['sign']), int(r['r']), int(r['t']), int(r['K'])) for r in bycell[(l, fam)])
    ok_def = (mine == csvl)
    vs = []
    for (X, Y, s, r, t, K), row in zip(mine, sorted(bycell[(l, fam)], key=lambda z: (z['F'], z['G']))):
        nlaw += 1
        same_def += ok_def
        wfirst = pfirst = None
        for n in range(K):
            src, tgt = l * l * n + r, n + t
            wbad = any((A.Q(i, X, src) - s * A.Q(i, Y, tgt)) % PR[i] != 0 for i in (0, 1))
            pbad = any((A.PK(i, X, src) - s * A.PK(i, Y, tgt)) % PR[i] != 0 for i in (0, 1))
            if wbad and wfirst is None:
                wfirst = n
            if pbad and pfirst is None:
                pfirst = n
        same_whole += ((wfirst is None) == (row['whole_ok'] == '1'))
        same_piece += ((pfirst is None) == (row['piece_ok'] == '1'))
        same_first += ((pfirst is None and row['piece_first'] == '') or (pfirst is not None and str(pfirst) == row['piece_first']))
    cell_ok += 1
print(f"second route: {len(sample)} cells (14 per family and tier, seed 20261226), {nlaw} laws read again with raw seeks")
print(f"   laws, signs, r, t, K derived again equal the table: {same_def} of {nlaw}")
print(f"   whole-series law holds / fails the same way: {same_whole} of {nlaw}")
print(f"   piece law holds / fails the same way: {same_piece} of {nlaw}; first failing n the same: {same_first} of {nlaw}")
