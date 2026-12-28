"""Result (1) through CRAM: Q:G_i(n) is odd exactly when N = 28 n + c_i is a perfect square (c = 1, -3, 9).
Two paths, same reads:
  trays  - each coefficient ingested once (cfg_coef), parity read as transduce(2) (h_2 = 1: lane 2 itself);
           each index N ingested once as its own source; the square test is read on the lanes first (a square must sit
           in the square set of every lane and of every K-read target), and decided at the boundary read of N by isqrt.
  kernel - the same, per coefficient, through the signed v3.2 kernel (State.ingest -> admit -> transduce(2), boundary_X).
Usage: python3 -I parity.py [--kernel-rows R]  (R limits kernel rows per series; default all)"""
import sys, os, time, json
from math import isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import lift, CG, KERNEL, path, sha
import trays as T
from configs import cfg_coef, SIS_COEF

KROWS = int(sys.argv[sys.argv.index("--kernel-rows") + 1]) if "--kernel-rows" in sys.argv else None


def sqset(m):
    s = np.zeros(m, dtype=bool)
    s[np.mod(np.arange(m, dtype=np.int64) ** 2, m)] = True
    return s


def tray_run(Z):
    cfg = cfg_coef()
    a = lift(Z); n = np.arange(len(a), dtype=np.int64)
    st = T.Trays.ingest(cfg, a, Z, n)
    odd = st.transduce(2) == 1
    N = 28 * n + CG[Z]
    sN = T.Trays.ingest(cfg, N, "N:" + Z, n)
    screen = np.ones(len(n), dtype=bool)
    for p in T.S6 + T.EXT:
        screen &= sqset(p)[sN.read[p]]
    for b in (53, 17, 4, 9, 25, 49, 121, 169):
        if cfg.readable(b):
            screen &= sqset(b)[sN.transduce(b)]
    Xn = sN.boundary_X()
    idx = np.nonzero(screen)[0]
    sq = np.zeros(len(n), dtype=bool)
    for i in idx.tolist():
        x = int(Xn[i])
        if x >= 0 and isqrt(x) ** 2 == x:
            sq[i] = True
    bx = st.boundary_X()
    # the same screen with the index tray carrying one 22*l sister per split prime l < 400 (35 sisters, K mod l each)
    from configs import cfg_index, locus_primes
    ci = cfg_index(locus_primes('G'))
    sNi = T.Trays.ingest(ci, N, "N:" + Z, n)
    scr2 = np.ones(len(n), dtype=bool)
    for p in T.S6 + T.EXT:
        scr2 &= sqset(p)[sNi.read[p]]
    for l in locus_primes('G'):
        scr2 &= sqset(l)[sNi.transduce(l)]
    scr2 &= sqset(59)[sNi.transduce(59)] & sqset(509)[sNi.transduce(509)]
    extra = dict(index_tray_sisters=len(ci.sisters), index_tray_screen_pass=int(scr2.sum()),
                 index_tray_screen_contains_every_square=bool((sq <= scr2).all()))
    del sNi
    return dict(**extra, series=Z, rows=len(n), odd=int(odd.sum()), square_N=int(sq.sum()), lane_screen_pass=int(screen.sum()),
                agree_every_n=bool((odd == sq).all()), boundary_equals_source=bool((bx == a).all()),
                Nboundary_equals_index=bool((Xn == N).all()),
                values_at_squares=sorted(set(int(v) for v in bx[sq])),
                readable_square_targets=[b for b in (53, 17, 4, 9, 25, 49, 121, 169) if cfg.readable(b)])


def kernel_run(Z):
    sys.path.insert(0, KERNEL)
    import cram_contract_v3_2_signed as KS
    cfg = KS.Config(sisters=SIS_COEF, extension=(17, 19), signed=True)
    a = lift(Z).tolist()
    rows = len(a) if KROWS is None else min(KROWS, len(a))
    c = CG[Z]; odd = sq = mism = refused = 0
    t0 = time.time()
    for n in range(rows):
        try:
            st = KS.State.ingest(cfg, a[n], Z, n)
            sN = KS.State.ingest(cfg, 28 * n + c, "N:" + Z, n)
        except KS.ContractViolation:
            refused += 1
            continue
        o = st.transduce(2) == 1
        x = sN.boundary_X()
        s = x >= 0 and isqrt(x) ** 2 == x
        odd += o; sq += s; mism += (o != s) + (st.boundary_X() != a[n])
    return dict(series=Z, rows=rows, refused=refused, odd=odd, square_N=sq, mismatches=mism, seconds=int(time.time() - t0))


if __name__ == "__main__":
    out = {"config": {"sisters": SIS_COEF, "extension": [17, 19], "signed_window": True},
           "controls": T.controls(cfg_coef())}
    print("tray controls on cfg_coef:", out["controls"], flush=True)
    out["data_sha256"] = {Z: [sha(path(Z, "P1")), sha(path(Z, "P2"))] for Z in CG}
    out["trays"] = []
    for Z in CG:
        r = tray_run(Z); out["trays"].append(r); print("trays ", r, flush=True)
    from multiprocessing import Pool
    with Pool(3) as pool:
        out["kernel"] = pool.map(kernel_run, list(CG))
    for r in out["kernel"]:
        print("kernel", r, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "parity_out.json"), "w"), indent=1)
