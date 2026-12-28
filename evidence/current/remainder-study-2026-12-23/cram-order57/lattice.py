"""Result (2a) through CRAM: the Z[sqrt 7] lattice formula for the three seventh-order series,
    Q:Z(m) = (d_Z/7) * sum_{y in Z, 42 y^2 < N, X^2 - 7 y^2 = N, X > 0} (-1)^y (X/7),   N = 28 m + c_Z.
Each lattice point (X, y) is a written state: X and y are ingested once each as their own sources (event = point id).
On the lanes: N = X^2 - 7 y^2 is formed lanewise (Q, M, S operators) on every tray and admitted as a new state;
the weight is read off the lanes, (-1)^y from lane 2 of y (h_2 = 1) and (X/7) from lane 7 of X through the lane's
square set; the weight is ingested as its own source and summed lanewise, per address m, on every modulus.
The summed tray is admitted and compared, modulus by modulus, with the tray holding the ingested coefficients.
Usage: python3 -I lattice.py [mmax]"""
import sys, os, json, time
from math import isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import lift, CG
import trays as T
from configs import cfg_coef

DZ = {'G0': 1, 'G1': 5, 'G2': 3}
MMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 4000000


def sq7():
    s = np.full(7, -1, dtype=np.int64); s[0] = 0
    for x in range(1, 7):
        s[(x * x) % 7] = 1
    return s


def points(c, mmax):
    """All lattice points X > 7|y| (the cone 42 y^2 < N with N = X^2 - 7y^2) of norm N = 28 m + c, 0 <= m <= mmax.
    Enumeration of the source set on the index side; y >= 0 with the pair (y, -y) kept as two points."""
    Nmax = 28 * mmax + c
    Xs, ys = [], []
    y = 0
    while 42 * y * y < Nmax:
        X = np.arange(7 * y + 1, isqrt(Nmax + 7 * y * y) + 1, dtype=np.int64)
        N = X * X - 7 * y * y
        ok = (N > 0) & (N <= Nmax) & (np.mod(N - c, 28) == 0)
        X = X[ok]
        Xs.append(X); ys.append(np.full(len(X), y, dtype=np.int64))
        if y:
            Xs.append(X); ys.append(np.full(len(X), -y, dtype=np.int64))
        y += 1
    return np.concatenate(Xs), np.concatenate(ys)


def run(Z):
    t0 = time.time()
    cfg = cfg_coef(); c = CG[Z]
    a = lift(Z)[:MMAX + 1]
    coef = T.Trays.ingest(cfg, a, Z, np.arange(len(a), dtype=np.int64))
    X, y = points(c, MMAX)
    pid = np.arange(len(X), dtype=np.int64)
    sX = T.Trays.ingest(cfg, X, "X:" + Z, pid)
    sy = T.Trays.ingest(cfg, y, "y:" + Z, pid)
    # N = X^2 - 7 y^2 on every modulus (Q on X, Q then M by 7 on y, S between them)
    readN = {m: np.mod(sX.read[m] * sX.read[m] - 7 * sy.read[m] * sy.read[m], m) for m in sX.read}
    sN = T.Trays(cfg, readN, {m: "N:" + Z for m in readN}, {m: pid for m in readN}); sN.admit()
    Nb = sN.boundary_X()                                    # address read at the boundary
    if not (Nb == X * X - 7 * y * y).all():
        raise SystemExit("STOP: lanewise N disagrees with the point")
    if not (np.mod(sN.transduce(2), 2) == 1).all():
        raise SystemExit("STOP: N even at some point")
    addr = (Nb - c) // 28
    # weight from the lanes
    par = sy.transduce(2)                                   # lane 2 of y
    chi = sq7()[sX.read[7]]                                 # lane 7 of X through the square set
    w = (1 - 2 * par) * chi * sq7()[DZ[Z] % 7]
    sw = T.Trays.ingest(cfg, w, "w:" + Z, pid)
    # lanewise sum per address on every modulus
    acc = {}
    for m, r in sw.read.items():
        s = np.zeros(len(a), dtype=np.int64)
        np.add.at(s, addr, r)
        acc[m] = np.mod(s, m)
    sum_tray = T.Trays(cfg, acc, {m: "sum:" + Z for m in acc}, {m: np.arange(len(a), dtype=np.int64) for m in acc})
    sum_tray.admit()
    per_mod_mism = {str(m): int((acc[m] != coef.read[m]).sum()) for m in acc}
    zero_diff = coef.combine(sum_tray, -1, "diff:" + Z).zero()
    return dict(series=Z, mmax=MMAX, points=int(len(X)), admitted_point_states=3 * int(len(X)),
                mismatched_addresses_any_modulus=int((~zero_diff).sum()),
                per_modulus_mismatch=per_mod_mism, boundary_of_sum_equals_coefficients=bool((sum_tray.boundary_X() == a).all()),
                seconds=int(time.time() - t0))


if __name__ == "__main__":
    res = [run(Z) for Z in CG]
    for r in res:
        print(r, flush=True)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"lattice_out_{MMAX}.json"), "w"), indent=1)
