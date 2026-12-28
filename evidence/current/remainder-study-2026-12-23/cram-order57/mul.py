"""Result (3) through CRAM: the square-locus law a_X(l^2 N) = mu_l P(X,Y) a_Y(N) at every split prime l < 400
(cells X <- Y in {G0, G1, G2} with integer shift r = l^2 (1 + d_Y) - d_X, t = 1), off the locus l | N, at N whose
only split prime factor is l (the record's selection, h2verify.py).
Through the machine: each coefficient ingested once (cfg_coef); the cell's two coefficients are taken off those trays;
N is its own index source on the index tray (one 22*l sister per split prime) and the locus l | N is read by
transduce(l); the cell multiplier m = mu_l P is read lanewise (unit inversion on every prime lane where a_Y is a unit,
the D operator), and must agree on every lane and every point; the law is then the lanewise state a - m b, admitted,
read zero. The selection "split part of N = 1" is made on the boundary read of N (number-line factorisation by a
smallest-prime-factor sieve), as the record's own selection is.
Also tested (Claude's derivation, see REPORT.md section 4): m = (d_X/7)(d_Y/7) [ (l/7) + kappa(pi^2) + kappa(pibar^2) ],
kappa(gamma) = the weight w(eps^k gamma) of the unit translate of gamma that lies in the cone X > 7|y| (0 if none),
pi a generator of the prime of Z[sqrt7] over l, eps = 8 + 3 sqrt7, w(X + y sqrt7) = (-1)^y (X/7)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import isqrt
from fractions import Fraction as Fr
from common import lift, CG, DSH, leg, split_primes_G, KERNEL
import trays as T
from configs import cfg_coef, cfg_index, locus_primes, SIS_COEF

DZ = {'G0': 1, 'G1': 5, 'G2': 3}
NAMES = ['G0', 'G1', 'G2']
LANES = (5, 11, 13, 17, 19)
SQ7 = np.array([0, 1, 1, -1, 1, -1, -1], dtype=np.int64)


def sieve(n):
    spf = np.zeros(n + 1, dtype=np.int64)
    for p in range(2, isqrt(n) + 1):
        if spf[p] == 0:
            blk = spf[p * p::p]
            blk[blk == 0] = p
            spf[p * p::p] = blk
    z = np.nonzero(spf == 0)[0]
    spf[z] = z
    return spf


def is_split(p):
    """p splits in Z[sqrt7] iff (7/p) = 1; by quadratic reciprocity (7/p) = (p/7) for p = 1 mod 4, -(p/7) for p = 3 mod 4."""
    if p in (2, 7):
        return False
    return int(SQ7[p % 7]) * (1 if p % 4 == 1 else -1) == 1


def split_part_is_one(N, l, spf, splitset=None):
    while N > 1:
        p = int(spf[N])
        if p != l and is_split(p):
            return False
        while N % p == 0:
            N //= p
    return True


# ---- the cone prediction (exact integers in Z[sqrt 7]) ----
def mul(a, b):
    return (a[0] * b[0] + 7 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])


EPS, EPSI = (8, 3), (8, -3)


def gen_pi(l):
    y = 0
    while True:
        for sgn in (1, -1):
            x2 = 7 * y * y + sgn * l
            if x2 >= 0 and isqrt(x2) ** 2 == x2:
                return (isqrt(x2), y)
        y += 1


def in_cone(g):
    return g[0] > 7 * abs(g[1])


def kappa(g, cfg):
    cands = [g]
    a = g
    for _ in range(40):
        a = mul(a, EPSI); cands.append(a)
    a = g
    for _ in range(40):
        a = mul(a, EPS); cands.append(a)
    hits = [c for c in cands if in_cone(c)]
    if not hits:
        return 0, None
    if len(hits) > 1:
        raise SystemExit("STOP: two unit translates in the cone")
    c = hits[0]
    sX = T.Trays.ingest(cfg, [c[0]], "kX", [0]); sy = T.Trays.ingest(cfg, [c[1]], "ky", [0])
    return int((1 - 2 * sy.transduce(2)[0]) * SQ7[sX.read[7][0]]), c


def prediction(X, Y, l, cfg):
    p = gen_pi(l)
    p2 = mul(p, p); pb2 = (p2[0], -p2[1])
    k1, c1 = kappa(p2, cfg); k2, c2 = kappa(pb2, cfg)
    return int(SQ7[DZ[X] % 7] * SQ7[DZ[Y] % 7] * (SQ7[l % 7] + k1 + k2)), dict(pi=p, pi2=p2, kappa=k1, kappa_bar=k2,
                                                                          cone_rep=c1, l_over_7=int(SQ7[l % 7]))


def main():
    t0 = time.time()
    cfg = cfg_coef()
    tr = {Z: T.Trays.ingest(cfg, lift(Z), Z, np.arange(len(lift(Z)), dtype=np.int64)) for Z in NAMES}
    L = len(lift('G0'))
    primes = split_primes_G(3, 400)
    ci = cfg_index(locus_primes('G'))
    assert all(is_split(p) == (leg(7, p) == 1) for p in range(3, 2000) if __import__('common').isp(p) and p != 7)
    splitset = None
    spf = sieve(28 * ((L - 1 - 0) // 9 + 2) + 20)
    rows = []; tot_viol = 0; tot_pts = 0; pred_mism = 0; kernel_pts = []
    for l in primes:
        l2 = l * l
        for X in NAMES:
            for Y in NAMES:
                r = l2 * (1 + DSH[Y]) - DSH[X]
                if r.denominator != 1:
                    continue
                r = int(r); K = min((L - 1 - r) // l2 + 1, L - 1); n = np.arange(K, dtype=np.int64)
                A = tr[X].take(l2 * n + r); B = tr[Y].take(n + 1)
                Nn = 28 * (n + 1) + CG[Y]
                sN = T.Trays.ingest(ci, Nn, "N", n)
                off = sN.transduce(l) != 0
                Nb = sN.boundary_X()
                act = off & ~(A.zero() & B.zero())
                sel = np.array([bool(act[k]) and split_part_is_one(int(Nb[k]), l, spf, splitset) for k in range(K)])
                # lanewise multiplier
                lane_mu = {}
                ok_lanes = True
                for p in LANES:
                    rb, ra = B.read[p][sel], A.read[p][sel]
                    u = rb != 0
                    if (sel.sum() > 0) and (~u).any() and (ra[~u] != 0).any():
                        ok_lanes = False           # a_Y = 0 on lane p but a_X not: no multiplier fits
                    inv = np.array([0] + [pow(x, -1, p) for x in range(1, p)], dtype=np.int64)
                    vals = set(np.mod(ra[u] * inv[rb[u]], p).tolist())
                    lane_mu[p] = sorted(vals)
                cand = [m for m in range(-12, 13) if all(len(v) == 1 and m % p == v[0] for p, v in lane_mu.items() if v)]
                m = cand[0] if len(cand) == 1 and ok_lanes else None
                pred, info = prediction(X, Y, l, cfg)
                if m is None:
                    viol = int(sel.sum())
                else:
                    Dm = A.combine(B, -m, "Dmu", event=n)
                    viol = int((sel & ~Dm.zero()).sum())
                    offnz = int((off & ~Dm.zero()).sum())
                tot_viol += viol; tot_pts += int(sel.sum())
                pred_mism += (m != pred)
                rows.append(dict(l=l, X=X, Y=Y, r=r, K=K, points=int(sel.sum()), lane_mu=lane_mu, m=m, violations=viol,
                                 off_locus_nonzero_D=offnz if m is not None else None, predicted_m=pred,
                                 prediction_matches=(m == pred), **{"cone": info}))
                kernel_pts += [(X, Y, l, r, int(k), m) for k in np.nonzero(sel)[0]]
                print(f"l={l:3d} {X}<-{Y} K={K:6d} pts={int(sel.sum()):4d} m={m} pred={pred} viol={viol} lanes={lane_mu}", flush=True)
    return rows, tot_viol, tot_pts, pred_mism, kernel_pts, int(time.time() - t0)


def kernel_check(pts):
    sys.path.insert(0, KERNEL)
    import cram_contract_v3_2_signed as KS
    cfg = KS.Config(sisters=SIS_COEF, extension=(17, 19), signed=True)
    A = {Z: lift(Z).tolist() for Z in NAMES}
    bad = 0
    R = KS.Reading
    for X, Y, l, r, k, m in pts:
        a = KS.State.ingest(cfg, A[X][l * l * k + r], X, l * l * k + r)
        b = KS.State.ingest(cfg, A[Y][k + 1], Y, k + 1)
        src = "Dmu"
        st = KS.State(cfg, {p: R(p, a.lanes[p].val - m * b.lanes[p].val, src, k) for p in a.lanes},
                      R(KS.M, a.g.val - m * b.g.val, src, k),
                      {s: R(s, a.sis[s].val - m * b.sis[s].val, src, k) for s in a.sis}, {},
                      R(KS.A_ADJ, a.adj.val - m * b.adj.val, src, k), {}, src, k)
        st.admit()
        bad += st.boundary_X() != 0
    return dict(points=len(pts), nonzero_after_law=bad)


if __name__ == "__main__":
    rows, tv, tp, pm, kp, secs = main()
    kc = kernel_check(kp)
    summ = dict(cells=len(rows), primes=len(split_primes_G(3, 400)), split_part_one_points=tp, violations=tv,
                cells_where_lanes_give_one_multiplier=sum(1 for r in rows if r['m'] is not None),
                cells_where_prediction_differs=pm, kernel=kc, seconds=secs)
    print(summ)
    json.dump(dict(summary=summ, cells=rows), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mul_out.json"), "w"), indent=1, default=str)
