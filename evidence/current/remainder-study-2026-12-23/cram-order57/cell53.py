"""Result (2b) through CRAM: the l = 53 cell (X = G0, Y = G1, s = -1, t = 1, r = 2508), K = 1424 terms,
    D(n) = Q:G0(2809 n + 2508) + Q:G1(n + 1),  N = 28 (n + 1) - 3,
and its decomposition: D(n) is the sum over representations X + y sqrt7 of norm 2809 N (X > 7|y|) that are NOT
divisible by 53, of (-1)^y (X/7); the 53-divisible ones sum to -Q:G1(n + 1).
Through the machine: both coefficients are read from trays that ingested every coefficient once; D is formed lanewise
(A operator on every tray) as its own written state and admitted; zero / nonzero and values are read from D's trays.
Each representation is a written state (X and y ingested once each); 53 | X and 53 | y are read by transduce(53)
off the 22*53 sister; the weight is read off lane 2 of y and lane 7 of X; weights are summed lanewise per n, split into
the 53-divisible and not-divisible parts, and both sums are compared with D and with -Q:G1(n+1) on every modulus.
The same cell then runs per term through the signed v3.2 kernel (State.ingest, a kernel State built lanewise for D,
admit, boundary_X, transduce(53), transduce(2))."""
import sys, os, json
from math import isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import lift, KERNEL, factor, leg
import trays as T
from configs import cfg_coef, SIS_COEF

l, r, s, t = 53, 2508, -1, 1
SQ7 = np.array([0, 1, 1, -1, 1, -1, -1], dtype=np.int64)


def reps(Nt):
    out = []
    y = 0
    while 42 * y * y < Nt:
        X2 = Nt + 7 * y * y; X = isqrt(X2)
        if X * X == X2:
            for yy in ((y, -y) if y else (0,)):
                out.append((X, yy))
        y += 1
    return out


def vp(X, y, a, b):
    v = 0
    while True:
        u = X * a - 7 * y * b; w = y * a - X * b
        if u % 53 or w % 53 or (X == 0 and y == 0):
            return v
        X, y = u // 53, w // 53; v += 1


def tray_part():
    cfg = cfg_coef()
    G0, G1 = lift('G0'), lift('G1')
    K = min((len(G0) - 1 - r) // (l * l) + 1, len(G1) - t)
    n = np.arange(K, dtype=np.int64)
    A = T.Trays.ingest(cfg, G0, 'G0', np.arange(len(G0), dtype=np.int64)).take(l * l * n + r)
    B = T.Trays.ingest(cfg, G1, 'G1', np.arange(len(G1), dtype=np.int64)).take(n + t)
    Dt = A.combine(B, -s, "D53", event=n)
    Dv = Dt.boundary_X(); nz = ~Dt.zero()
    plain = G0[l * l * n + r] - s * G1[n + t]
    # representations as written states
    pts, owner = [], []
    for k in range(K):
        for X, yy in reps(2809 * (28 * (k + 1) - 3)):
            pts.append((X, yy)); owner.append(k)
    X = np.array([p[0] for p in pts], dtype=np.int64); y = np.array([p[1] for p in pts], dtype=np.int64)
    owner = np.array(owner, dtype=np.int64); pid = np.arange(len(X), dtype=np.int64)
    sX = T.Trays.ingest(cfg, X, "X53", pid); sy = T.Trays.ingest(cfg, y, "y53", pid)
    div = (sX.transduce(53) == 0) & (sy.transduce(53) == 0)
    w = (1 - 2 * sy.transduce(2)) * SQ7[sX.read[7]]
    sw = T.Trays.ingest(cfg, w, "w53", pid)
    acc_nd, acc_d = {}, {}
    for m, rd in sw.read.items():
        a1 = np.zeros(K, dtype=np.int64); a2 = np.zeros(K, dtype=np.int64)
        np.add.at(a1, owner[~div], rd[~div]); np.add.at(a2, owner[div], rd[div])
        acc_nd[m] = np.mod(a1, m); acc_d[m] = np.mod(a2, m)
    S_nd = T.Trays(cfg, acc_nd, {m: "sum_nd" for m in acc_nd}, {m: n for m in acc_nd}); S_nd.admit()
    S_d = T.Trays(cfg, acc_d, {m: "sum_d" for m in acc_d}, {m: n for m in acc_d}); S_d.admit()
    eq_nd = Dt.combine(S_nd, -1, "chk_nd").zero()
    Bn = B.take(np.arange(K), source="G1b", event=n)
    eq_d = S_d.combine(Bn, 1, "chk_d").zero()            # sum over 53-divisible reps + Q:G1(n+1) == 0
    nz_idx = np.nonzero(nz)[0]
    Nn = 28 * (n + 1) - 3
    off = [int(k) for k in nz_idx if Nn[k] % 53]
    sN = T.Trays.ingest(cfg, Nn, "N53", n)
    on_locus_lane = sN.transduce(53) == 0
    from collections import Counter
    types = Counter((vp(int(X[i]), int(y[i]), 9, 2), vp(int(X[i]), int(y[i]), 9, -2)) for i in np.nonzero(~div)[0])
    cnt = Counter(Counter(owner[~div].tolist()).get(k, 0) for k in range(K))
    adj = [(int(k), int(Dv[k])) for k in nz_idx if k + 1 < K and Dv[k + 1] == -Dv[k] and Dv[k] != 0]
    return dict(K=K, D_from_trays_equals_plain=bool((Dv == plain).all()), nonzero=int(nz.sum()),
                values=dict(Counter(int(v) for v in Dv[nz])), first_nonzero_n=int(nz_idx[0]),
                first_off_locus_nonzero=dict(n=off[0], N=int(Nn[off[0]]), factors=factor(int(Nn[off[0]]))),
                off_locus_nonzero=len(off), on_locus_count_from_lane=int(on_locus_lane.sum()),
                representations=int(len(X)), rep_states_admitted=3 * int(len(X)),
                decomposition_nondiv_equals_D_every_n=bool(eq_nd.all()), mismatches_nondiv=int((~eq_nd).sum()),
                decomposition_div_equals_minus_G1_every_n=bool(eq_d.all()), mismatches_div=int((~eq_d).sum()),
                nondiv_counts_per_n=dict(sorted(cnt.items())), valuation_types=dict(sorted((str(k), v) for k, v in types.items())),
                adjacent_sign_flip_pairs=adj)


def kernel_part():
    sys.path.insert(0, KERNEL)
    import cram_contract_v3_2_signed as KS
    cfg = KS.Config(sisters=SIS_COEF, extension=(17, 19), signed=True)
    G0, G1 = lift('G0').tolist(), lift('G1').tolist()
    K = min((len(G0) - 1 - r) // (l * l) + 1, len(G1) - t)

    def lanewise(states, coeffs, source, event):
        """A kernel State whose every reading is sum c_i * reading_i (the same A / M map on every tray), then admit."""
        b = states[0]
        def comb(get):
            return sum(c * get(st).val for st, c in zip(states, coeffs))
        R = KS.Reading
        st = KS.State(cfg,
                      {p: R(p, comb(lambda z, p=p: z.lanes[p]), source, event) for p in b.lanes},
                      R(KS.M, comb(lambda z: z.g), source, event),
                      {a: R(a, comb(lambda z, a=a: z.sis[a]), source, event) for a in b.sis}, {},
                      R(KS.A_ADJ, comb(lambda z: z.adj), source, event), {}, source, event)
        st.admit()
        return st
    mism = 0; nz = 0; dec_mism = 0; div_mism = 0
    for n in range(K):
        a = KS.State.ingest(cfg, G0[l * l * n + r], 'G0', l * l * n + r)
        b = KS.State.ingest(cfg, G1[n + t], 'G1', n + t)
        D = lanewise([a, b], [1, -s], "D53", n)
        Dv = D.boundary_X()
        mism += Dv != G0[l * l * n + r] - s * G1[n + t]
        nz += Dv != 0
        nd, dv = [], []
        for X, yy in reps(2809 * (28 * (n + 1) - 3)):
            sx = KS.State.ingest(cfg, X, "X53", n); sy = KS.State.ingest(cfg, yy, "y53", n)
            wv = (1 - 2 * sy.transduce(2)) * (1 if sx.lanes[7].val in (1, 2, 4) else -1)
            sw = KS.State.ingest(cfg, wv, "w53", n)
            (dv if (sx.transduce(53) == 0 and sy.transduce(53) == 0) else nd).append(sw)
        zero = KS.State.ingest(cfg, 0, "w53", n)
        Snd = lanewise([zero] + nd, [1] * (len(nd) + 1), "sum_nd", n)
        Sd = lanewise([zero] + dv, [1] * (len(dv) + 1), "sum_d", n)
        dec_mism += Snd.boundary_X() != Dv
        bb = KS.State.ingest(cfg, G1[n + t], 'G1', n)
        div_mism += lanewise([Sd, bb], [1, 1], "chk_d", n).boundary_X() != 0
    return dict(K=K, D_mismatch_vs_plain=mism, nonzero=nz, decomposition_mismatch=dec_mism, div_part_mismatch=div_mism)


if __name__ == "__main__":
    out = dict(cell=dict(X='G0', Y='G1', l=l, r=r, s=s, t=t), trays=tray_part())
    print("trays ", json.dumps(out["trays"]), flush=True)
    out["kernel"] = kernel_part()
    print("kernel", out["kernel"], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cell53_out.json"), "w"), indent=1)
