"""Unfinished check (b) through CRAM: the n = 153 onset of the l = 53 cell and its adjacent sign-flip pairs, read off the
representations. Every representation is a written state (X, y ingested; weight read off lane 2 of y and lane 7 of X;
53 | X, 53 | y read by transduce(53)). For each n: the representations of 2809 N not divisible by 53, their valuation
type at pi = 9 + 2 sqrt7 and pibar, their weights, and the lanewise weight sum."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import factor
import trays as T
from configs import cfg_coef
from cell53 import reps, vp, SQ7
cfg = cfg_coef()
rows = []
for n in range(0, 1424):
    N = 28 * (n + 1) - 3
    R = reps(2809 * N)
    if not R:
        continue
    X = np.array([a for a, b in R], dtype=np.int64); y = np.array([b for a, b in R], dtype=np.int64)
    sX = T.Trays.ingest(cfg, X, "X", np.arange(len(R))); sy = T.Trays.ingest(cfg, y, "y", np.arange(len(R)))
    div = (sX.transduce(53) == 0) & (sy.transduce(53) == 0)
    w = (1 - 2 * sy.transduce(2)) * SQ7[sX.read[7]]
    nd = [(int(X[i]), int(y[i]), int(w[i]), (vp(int(X[i]), int(y[i]), 9, 2), vp(int(X[i]), int(y[i]), 9, -2))) for i in np.nonzero(~div)[0]]
    if nd:
        rows.append(dict(n=n, N=N, on_locus=N % 53 == 0, factors=factor(N), nondiv=nd, D=sum(t[2] for t in nd)))
first_nd = rows[0]
first_off_nd = next(r for r in rows if not r['on_locus'])
first_off_nz = next(r for r in rows if not r['on_locus'] and r['D'])
cancel_before = [r for r in rows if not r['on_locus'] and r['n'] < first_off_nz['n']]
print("first n with any non-53-divisible representation:", first_nd)
print("first off-locus n with one:", first_off_nd)
print("off-locus n before 153 that carry such representations (their weights cancel):", [(r['n'], r['N'], r['factors'], [t[2] for t in r['nondiv']]) for r in cancel_before])
print("first off-locus nonzero:", first_off_nz)
pairs = [(988, 989), (1062, 1063), (1100, 1101), (1178, 1179), (1218, 1219), (1300, 1301), (1342, 1343)]
idx = {r['n']: r for r in rows}
for a, b in pairs:
    print("pair", a, b, {k: idx[a][k] for k in ('N', 'factors', 'D')}, [t[1:] for t in idx[a]['nondiv']], "|", {k: idx[b][k] for k in ('N', 'factors', 'D')}, [t[1:] for t in idx[b]['nondiv']])
json.dump(rows, open("onset53_out.json", "w"), indent=0, default=str)
