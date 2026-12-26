"""Unfinished checks (a) and (c), carried through CRAM.
(c) Adversarial: every result above must fail where it should. Mutants:
    M1 one coefficient moved by +1 (an honest integer, so the gates admit it): the law must flag exactly that point;
    M2 one lane reading of a formed state moved by +1 (a dishonest state): admit() must refuse it;
    M3 the multiplier m replaced by -m or by m +- 2 at every split-part-1 point: the law must fail at every point;
    M4 the cone weight w replaced by (X/7) alone or (-1)^y alone: the lattice formula must fail.
    M5 the four contract controls on the index tray (36 sisters).
(a) Broad scan: D of the l = 53 cell against +- Q:Z(a n + b), every series Z of the 17 (1.4M window), a <= 30, 0 <= b < 2a,
    compared lanewise (zero() of D -/+ the candidate). Recorded: the best agreement prefix per series."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import lift, CG, REPO, P1, P2, DSH
import trays as T
from configs import cfg_coef, cfg_index, locus_primes
import lattice as LT
import mul as MU

out = {}
cfg = cfg_coef()
rng = np.random.default_rng(20261226)

# ---- M1 / M2 on the parity law and the lattice formula ----
Z = 'G0'
a = lift(Z).copy(); n = np.arange(len(a), dtype=np.int64)
k = int(rng.integers(1000, len(a) - 1)); a[k] += 1
st = T.Trays.ingest(cfg, a, Z, n)
N = 28 * n + CG[Z]
odd = st.transduce(2) == 1
from math import isqrt
sqk = isqrt(int(N[k])) ** 2 == int(N[k])
out["M1_parity"] = dict(point=k, parity_now=bool(odd[k]), N_square=sqk, law_flags_the_point=bool(odd[k] != sqk),
                        other_points_unchanged=bool(((odd != (lift(Z) % 2 != 0))).sum() == 1))
bad = T.Trays(cfg, {**st.read, 7: np.mod(st.read[7] + (np.arange(len(a)) == k), 7)}, st.source, st.event)
v = bad.violations()
out["M2_lane_corruption"] = dict(point=k, refused_by={t: int(m[k]) for t, m in v.items()}, others_clean=bool(sum(int(m.sum()) for m in v.values()) == sum(int(m[k]) for m in v.values())))

# lattice formula with one coefficient moved, and with the weight halves
mm = 200000
c = CG[Z]; X, y = LT.points(c, mm)
pid = np.arange(len(X), dtype=np.int64)
sX = T.Trays.ingest(cfg, X, "X", pid); sy = T.Trays.ingest(cfg, y, "y", pid)
addr = (X * X - 7 * y * y - c) // 28
par = sy.transduce(2); chi = LT.sq7()[sX.read[7]]


def lattice_mism(w, coefs):
    sw = T.Trays.ingest(cfg, w, "w", pid)
    acc = {}
    for m_, r in sw.read.items():
        s = np.zeros(mm + 1, dtype=np.int64); np.add.at(s, addr, r); acc[m_] = np.mod(s, m_)
    S = T.Trays(cfg, acc, {m_: "sum" for m_ in acc}, {m_: np.arange(mm + 1) for m_ in acc}); S.admit()
    C = T.Trays.ingest(cfg, coefs, "c", np.arange(mm + 1))
    return int((~C.combine(S, -1, "d").zero()).sum())


a0 = lift(Z)[:mm + 1].copy()
w_full = (1 - 2 * par) * chi
a1 = a0.copy(); k2 = int(rng.integers(10, mm)); a1[k2] -= 1
out["M1_lattice"] = dict(true_formula=lattice_mism(w_full, a0), one_coefficient_moved=lattice_mism(w_full, a1), point=k2)
out["M4_lattice_weight_halves"] = dict(only_X_over_7=lattice_mism(chi, a0), only_parity_of_y=lattice_mism(1 - 2 * par, a0),
                                      addresses=mm + 1)

# ---- M3 on the mu law: wrong multipliers must fail at every split-part-1 point ----
res = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mul_out.json")))
tr = {Zz: T.Trays.ingest(cfg, lift(Zz), Zz, np.arange(len(lift(Zz)), dtype=np.int64)) for Zz in ('G0', 'G1', 'G2')}
spf = MU.sieve(28 * 444446 + 20); L = len(lift('G0'))
ci = cfg_index(locus_primes('G'))
m3 = dict(cells=0, points=0, fail_minus_m=0, fail_m_plus2=0, fail_m_minus2=0)
for cell in res["cells"]:
    l, Xn, Yn, r, K, m = cell["l"], cell["X"], cell["Y"], cell["r"], cell["K"], cell["m"]
    nn = np.arange(K, dtype=np.int64)
    A = tr[Xn].take(l * l * nn + r); B = tr[Yn].take(nn + 1)
    Nn = 28 * (nn + 1) + CG[Yn]
    sN = T.Trays.ingest(ci, Nn, "N", nn); off = sN.transduce(l) != 0
    act = off & ~(A.zero() & B.zero())
    sel = np.array([bool(act[j]) and MU.split_part_is_one(int(Nn[j]), l, spf) for j in range(K)])
    if not sel.any():
        continue
    m3["cells"] += 1; m3["points"] += int(sel.sum())
    for key, mw in (("fail_minus_m", -m), ("fail_m_plus2", m + 2), ("fail_m_minus2", m - 2)):
        m3[key] += int((sel & ~A.combine(B, -mw, "D").zero()).sum())
out["M3_mu_wrong_multiplier"] = m3

# ---- M5 the four controls on the index tray ----
out["M5_index_tray_controls"] = T.controls(ci)

# ---- (a) broad scan of the l = 53 cell's D against +- Q:Z(a n + b) ----
G0, G1 = lift('G0'), lift('G1'); Kc = 1424; nc = np.arange(Kc, dtype=np.int64)
Dt = tr['G0'].take(2809 * nc + 2508).combine(tr['G1'].take(nc + 1), 1, "D53", event=nc)
GEN = os.path.join(REPO, "evidence", "current", "working-laws-2026-12-22", "agents", "gen", "data1400k")
SER = ['f', 'phi', 'psi', 'chi', 'f0', 'f1', 'F0', 'F1', 'phi0', 'phi1', 'psi0', 'psi1', 'chi0', 'chi1', 'G0', 'G1', 'G2']
scan = {}
for s_ in SER:
    p1 = np.fromfile(os.path.join(GEN, f"{s_}.P1.u32"), dtype='<u4').astype(np.int64)
    p2 = np.fromfile(os.path.join(GEN, f"{s_}.P2.u32"), dtype='<u4').astype(np.int64)
    v1 = np.where(p1 > P1 // 2, p1 - P1, p1); v2 = np.where(p2 > P2 // 2, p2 - P2, p2)
    if not (v1 == v2).all():
        raise SystemExit("STOP: storage lanes disagree " + s_)
    tz = T.Trays.ingest(cfg, v1, s_, np.arange(len(v1), dtype=np.int64))
    best = (0, None)
    for aa in range(1, 31):
        for bb in range(0, 2 * aa):
            idx = aa * nc + bb
            if idx[-1] >= len(v1):
                continue
            cand = tz.take(idx)
            for sg in (1, -1):
                z = Dt.combine(cand, -sg, "chk").zero()
                pref = int(np.argmin(z)) if not z.all() else Kc
                if pref > best[0]:
                    best = (pref, dict(a=aa, b=bb, sign=sg, agree_all=int(z.sum())))
    scan[s_] = dict(best_prefix=best[0], at=best[1])
out["a_broad_scan_D53"] = scan
D_nonzero_first = int(np.argmax(~Dt.zero()))
out["a_note"] = dict(D_first_nonzero_n=D_nonzero_first, D_nonzero=int((~Dt.zero()).sum()))
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "adversarial_out.json"), "w"), indent=1, default=str)
