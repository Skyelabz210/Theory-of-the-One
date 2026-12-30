# Cell 57 of the session notebook (notebook.ipynb in this folder).
# Exact potential on the Safe Basis torus (30030 residue tuples): Gauss's law, lane marginals, the field edge by edge, and the open-lane count with lanes 17 and 19
# Run run_w58zsykztk5b75g2e9st2xjr4p, admitted 2026-12-30 02:23:32 UTC, 43.3 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import hashlib, itertools, json, os, random, time
from fractions import Fraction as Fr
from math import gcd, prod
import numpy as np

T0 = time.time()
WORK = os.environ.get("CS_WORKDIR") or "/root/claude-science-work/claude-042486f3"
CACHE = os.path.join(WORK, ".cache"); os.makedirs(CACHE, exist_ok=True)
OUT, KILL, PRED = [], [], []
def say(s=""):
    OUT.append(s); print(s, flush=True)
def gate(tag, ok):
    if not ok:
        KILL.append(tag)
    return ok

PREREG = """PREREGISTERED (29 Dec 2026, written before the run). The exact potential on the Safe Basis torus and the field at points: the open nodes FX-1, S1, OL-2 and OL-1 of the flank-operator-laws ledger. New code from the equations; nothing imported from that package. Exact integers and fractions; sites are residue tuples.
Setting (the package's reading, kept): the Safe Basis torus T = Z/2 x Z/3 x Z/5 x Z/7 x Z/11 x Z/13, V = 30030 sites, steps +-e_p (lane 2's two steps are two parallel edges); L f(x) = sum over the 12 steps of f(y) - f(x); G is the mean-zero potential with L G = delta_0 - 1/V.
G1 (node FX-1). G is computed exactly and L G = delta_0 - 1/V holds at every one of the 30030 sites, with sum G = 0. Route and proof: delta on lane 2 is (1 + e)/2 with e = (+1, -1) and L_2 e = -4e; delta on lane 3 is (1 + c)/3 with c = (2, -1, -1) and L_3 c = -3c; so G = (1/6) sum over alpha in {1, e}, beta in {1, c} of alpha beta g_mu, where mu = 4[alpha = e] + 3[beta = c] and (L' - mu) g_mu = delta' - [mu = 0]/5005 on the torus of lanes 5, 7, 11, 13. Each g_mu is even in every lane, so it is solved on the 504 classes of the lane reflections by fraction-free elimination, every division exact. Check: the direct residual on all 30030 residue tuples, which does not use the route. Mutant (the mu = 7 part with its sign flipped) must fail.
G2 (Gauss from G itself). The flux of G through the box of radius r round the source is 1 - |B|/V for r = 0..6, and through 20 boxes with centres and radii drawn from the seed it is [0 in B] - |B|/V.
G3 (lane marginal law; Claude's). For every lane p and every t, the sum of G over the sites with x_p = t is the ring potential of that lane, t(p - t)/(2p) - (p^2 - 1)/(12p): the same closed form as the carry's potential t(M - t)/(2M) on the shell. Proof: sum L G = delta_0 - 1/V over the other five lanes; their own differences sum to zero round each lane, which leaves L_p g = delta - 1/p with sum g = 0. Consequence (the wall law): the field through the whole wall between x_p = r and r + 1 is exactly (p - 2r - 1)/(2p). Mutant (the ring potential of the next lane) must fail.
G4 (sub-torus law; Claude's). For any set S of lanes, the sum of G over the other lanes is the mean-zero potential of the torus of S alone (same proof). Checked for S = {7, 11, 13} (1001 sites) and S = {11, 13} (143 sites) against separate exact solves of those tori; and at r = 2 the flux through each lane's faces of the Safe Basis box equals the flux through the faces of the 5 x 5 x 5 box on the torus 7 x 11 x 13. So a box that is full in the wrapped lanes sees, summed over them, exactly the smaller torus: at r = 2 the Safe Basis box problem is the three-direction problem on 7 x 11 x 13.
G5 (nodes S1 and OL-2: the field at points). On the boundary of the box of radius r round the source, for each open lane (p > 2r + 1): the number of edges, the number of distinct field values, least, mean and greatest, and that lane's share of the flux. Predictions (Claude's; a failed prediction is reported as mine and is not a KILL): P5a for r >= 1 the field is not uniform on any open lane's faces, so no law 'edge field = lane factor x (2r + 1)^-(d_u - 1)' fits every edge (OL-2 as written); P5b on every face the greatest field is at the face centre; P5c at each r the mean edge field of an open lane grows with the lane's length.
G6 (node OL-1: the tower). With lanes 17 and 19 on top (9699690 sites), direct counts of |B| and of the boundary edges E for r = 0..9 equal prod l_p and 2 d_u (2r + 1)^(d_u - 1) prod_(p <= 2r + 1) p; exactly three lanes are open at r = 5 only (13, 17, 19), where on the Safe Basis alone it is r = 2 only (7, 11, 13).
KILL: one exact check of G1 to G4 or G6 off its claim; an inexact division in the elimination; a mutant passing."""
seed = int.from_bytes(os.urandom(4), "big")
rng = random.Random(seed)
for line in PREREG.splitlines():
    say(line)
say(f"seed: {seed}")
say("sha256 of preregistration: " + hashlib.sha256((PREREG + f"\nseed: {seed}").encode()).hexdigest())
say()

def folded_solve(lanes, mu):
    """Exact (L - mu) g = delta_0 - [mu == 0]/V on prod Z/p (odd lanes), on the classes of the lane reflections."""
    halves = [(p - 1) // 2 for p in lanes]
    k, Vs = len(lanes), prod(lanes)
    order = [tuple(reversed(t)) for t in itertools.product(*[range(h + 1) for h in reversed(halves)])]
    pos = {t: i for i, t in enumerate(order)}
    n = len(order)
    def fold_step(t, j, e):
        v = t[j] + e
        v = 1 if v < 0 else (halves[j] if v > halves[j] else v)
        return t[:j] + (v,) + t[j + 1:]
    scale = Vs if mu == 0 else 1
    rows = [[0] * (n + 1) for _ in range(n)]
    bw = 0
    zero = tuple([0] * k)
    for t in order:
        i = pos[t]
        rows[i][i] -= 2 * k + mu
        for j in range(k):
            for e in (1, -1):
                q = pos[fold_step(t, j, e)]
                rows[i][q] += 1
                bw = max(bw, abs(q - i))
        rows[i][n] = scale * int(t == zero) - int(mu == 0)
    if mu == 0:                       # the constants are the kernel: put the last class at 0, then take the mean out
        m = n - 1
        A = [rows[i][:m] + [rows[i][n]] for i in range(m)]
    else:
        m, A = n, rows
    prev, bad = 1, 0
    for kk in range(m):               # fraction-free (Bareiss) elimination inside the band; entries enter the band times the last pivot
        piv = A[kk][kk]
        if piv == 0:
            raise ZeroDivisionError("zero pivot")
        hi = min(m, kk + bw + 1)
        rowk = A[kk]
        bk = rowk[m]
        for i in range(kk + 1, hi):
            rowi = A[i]
            aik = rowi[kk]
            for j in range(kk + 1, hi):
                q, r = divmod(rowi[j] * piv - aik * rowk[j], prev)
                bad += r != 0
                rowi[j] = q
            q, r = divmod(rowi[m] * piv - aik * bk, prev)
            bad += r != 0
            rowi[m] = q
            rowi[kk] = 0
        t = kk + 1 + bw
        if t < m:
            rowt = A[t]
            for j in range(kk + 1, t + 1):
                rowt[j] *= piv
            rowt[m] *= piv
            for i in range(kk + 1, t):
                A[i][t] *= piv
        prev = piv
    x = [None] * m
    for kk in range(m - 1, -1, -1):
        rowk = A[kk]
        s = Fr(rowk[m])
        for j in range(kk + 1, min(m, kk + bw + 1)):
            if rowk[j]:
                s -= rowk[j] * x[j]
        x[kk] = s / rowk[kk]
    g = {t: (x[pos[t]] / scale if pos[t] < m else Fr(0)) for t in order}
    if mu == 0:
        w = {t: prod(1 if v == 0 else 2 for v in t) for t in order}
        mean = sum(w[t] * g[t] for t in order) / Vs
        g = {t: v - mean for t, v in g.items()}
    return g, bad, n, bw, prev.bit_length()

LANES = (2, 3, 5, 7, 11, 13)
V = prod(LANES)
def cls(v, p):
    v %= p
    return min(v, p - v)

say("== G1 the exact potential (node FX-1) ==")
t1 = time.time()
g, info = {}, []
for mu in (0, 3, 4, 7):
    g[mu], bad, n, bw, bits = folded_solve((5, 7, 11, 13), mu)
    info.append(f"mu = {mu}: {n} classes, band {bw}, last pivot {bits} bits, inexact divisions {bad}")
    gate("G1 exact division", bad == 0)
say("the four solves on lanes 5, 7, 11, 13: " + "; ".join(info))
print(f"   [solves {time.time() - t1:.0f} s]", flush=True)
vals = {}
for x2 in (0, 1):
    for c3 in (0, 1):
        e, c = (1 if x2 == 0 else -1), (2 if c3 == 0 else -1)
        for t in g[0]:
            vals[(x2, c3) + t] = (g[0][t] + e * g[4][t] + c * g[3][t] + e * c * g[7][t]) / 6
            vals[("mut", x2, c3) + t] = (g[0][t] + e * g[4][t] + c * g[3][t] - e * c * g[7][t]) / 6
D = V
for v in vals.values():
    D = D * v.denominator // gcd(D, v.denominator)
SITES = list(itertools.product(*[range(p) for p in LANES]))
def key(s):
    return (s[0], cls(s[1], 3)) + tuple(cls(s[j], LANES[j]) for j in range(2, 6))
Gs = {s: vals[key(s)].numerator * (D // vals[key(s)].denominator) for s in SITES}
Gm = {s: vals[("mut",) + key(s)].numerator * (D // vals[("mut",) + key(s)].denominator) for s in SITES}
def nbrs(s):
    for j, p in enumerate(LANES):
        for e in (1, -1):
            yield s[:j] + ((s[j] + e) % p,) + s[j + 1:]
ZERO = (0,) * 6
def residual_ok(F):
    return sum(sum(F[y] for y in nbrs(s)) - 12 * F[s] == D * int(s == ZERO) - D // V for s in SITES)
ok_sites, mut_sites = residual_ok(Gs), residual_ok(Gm)
tot = sum(Gs.values())
say(f"common denominator of the {len(g[0]) * 4} distinct values of G: {D.bit_length()} bits; L G = delta_0 - 1/V on {ok_sites} of {V} sites; sum G = {tot}; mutant (mu = 7 part flipped) on {mut_sites} of {V}")
gate("G1 residual", ok_sites == V and tot == 0); gate("G1 mutant", mut_sites < V)
def milli(num, den, scale=10 ** 9):
    return (num * scale) // den
say(f"depth of the well: floor(10^9 G(0)) = {milli(Gs[ZERO], D)}; first step out along each lane, floor(10^9 (G(e_p) - G(0))): " +
    ", ".join(f"lane {p}: {milli(Gs[ZERO[:j] + (1,) + ZERO[j + 1:]] - Gs[ZERO], D)}" for j, p in enumerate(LANES)))
say()

say("== G2 Gauss's law from G itself ==")
def box(c, r):
    return [s for s in SITES if all(cls(s[j] - c[j], p) <= r for j, p in enumerate(LANES))]
def flux_of(B):
    Bs = set(B)
    return sum(Gs[y] - Gs[s] for s in B for y in nbrs(s) if y not in Bs)
boxes0 = {r: box(ZERO, r) for r in range(7)}
rows2 = []
ok2 = 0
for r in range(7):
    f = Fr(flux_of(boxes0[r]), D)
    want = 1 - Fr(len(boxes0[r]), V)
    ok2 += f == want
    rows2.append(f"r = {r}: |B| = {len(boxes0[r])}, flux {f}")
say("round the source: " + "; ".join(rows2) + f"; equal to 1 - |B|/V on {ok2} of 7")
okr = 0
for _ in range(20):
    c = SITES[rng.randrange(V)]; r = rng.randrange(0, 6)
    B = box(c, r)
    okr += Fr(flux_of(B), D) == int(ZERO in set(B)) - Fr(len(B), V)
say(f"20 boxes with centre and radius from the seed: flux = [0 in B] - |B|/V on {okr} of 20")
gate("G2", ok2 == 7 and okr == 20)
say()

say("== G3 the lane marginal law ==")
ok3 = tot3 = mut3 = mtot3 = 0
for j, p in enumerate(LANES):
    sums = [0] * p
    for s in SITES:
        sums[s[j]] += Gs[s]
    pn = LANES[(j + 1) % 6]
    for t in range(p):
        tot3 += 1
        ok3 += Fr(sums[t], D) == Fr(t * (p - t), 2 * p) - Fr(p * p - 1, 12 * p)
        if t < pn:
            mtot3 += 1
            mut3 += Fr(sums[t], D) == Fr(t * (pn - t), 2 * pn) - Fr(pn * pn - 1, 12 * pn)
say(f"sum of G over the sites with x_p = t equals t(p - t)/(2p) - (p^2 - 1)/(12p): {ok3} of {tot3} (every lane, every t); mutant (the next lane's ring potential): {mut3} of {mtot3}")
say("so the field through the whole wall between x_p = r and r + 1 is (p - 2r - 1)/(2p): lane 13 at r = 0..5: " + ", ".join(str(Fr(13 - 2 * r - 1, 26)) for r in range(6)))
gate("G3", ok3 == tot3); gate("G3 mutant", mut3 < mtot3)
say()

say("== G4 the sub-torus law ==")
def marginal(keep):
    out = {}
    for s in SITES:
        kx = tuple(s[j] for j in keep)
        out[kx] = out.get(kx, 0) + Gs[s]
    return out
res4 = []
sub = {}
for keep in ((3, 4, 5), (4, 5)):
    lanes_s = tuple(LANES[j] for j in keep)
    gs, bad, n, bw, bits = folded_solve(lanes_s, 0)
    gate("G4 exact division", bad == 0)
    mg = marginal(keep)
    okm = sum(Fr(v, D) == gs[tuple(cls(a, p) for a, p in zip(kx, lanes_s))] for kx, v in mg.items())
    res4.append(f"lanes {lanes_s}: marginal of G = that torus's own potential (separate solve, {n} classes) on {okm} of {len(mg)} sites")
    gate("G4", okm == len(mg))
    sub[lanes_s] = gs
say("; ".join(res4))
# r = 2: the Safe Basis box against the 5 x 5 x 5 box on 7 x 11 x 13, lane by lane
B2 = boxes0[2]; B2s = set(B2)
face6 = {p: Fr(sum(Gs[y] - Gs[s] for s in B2 for jj, y in ((jj, s[:jj] + ((s[jj] + e) % LANES[jj],) + s[jj + 1:]) for jj in (3, 4, 5) for e in (1, -1)) if LANES[jj] == p and y not in B2s), D) for p in (7, 11, 13)}
L3 = (7, 11, 13)
g3 = sub[L3]
S3 = list(itertools.product(*[range(p) for p in L3]))
G3v = {s: g3[tuple(cls(a, p) for a, p in zip(s, L3))] for s in S3}
B3 = [s for s in S3 if all(cls(s[j], p) <= 2 for j, p in enumerate(L3))]; B3s = set(B3)
face3 = {}
for j, p in enumerate(L3):
    f = Fr(0)
    for s in B3:
        for e in (1, -1):
            y = s[:j] + ((s[j] + e) % p,) + s[j + 1:]
            if y not in B3s:
                f += G3v[y] - G3v[s]
    face3[p] = f
tot3f = sum(face3.values())
say(f"r = 2: flux through each lane's faces, Safe Basis box (3750 sites) against the 5 x 5 x 5 box on 7 x 11 x 13: equal lane by lane: {face6 == face3}; total {tot3f} = 1 - 125/1001: {tot3f == 1 - Fr(125, 1001)}; mean field on that box (150 edges) {tot3f / 150} = 30 x 73/375375: {tot3f / 150 == 30 * Fr(73, 375375)}")
say("shares of that flux, floor(10^6 x): " + ", ".join(f"lane {p}: {milli(face3[p].numerator * tot3f.denominator, face3[p].denominator * tot3f.numerator, 10 ** 6)}" for p in L3))
gate("G4 box", face6 == face3 and tot3f == 1 - Fr(125, 1001))
say()

say("== G5 the field at points (nodes S1, OL-2) ==")
p5a = p5b = p5c = True
for r in range(6):
    B = boxes0[r]; Bs = set(B)
    open_lanes = [(j, p) for j, p in enumerate(LANES) if p > 2 * r + 1]
    total = flux_of(B)
    parts, means = [], []
    for j, p in open_lanes:
        vs, centre = [], None
        for s in B:
            for e in (1, -1):
                y = s[:j] + ((s[j] + e) % p,) + s[j + 1:]
                if y not in Bs:
                    v = Gs[y] - Gs[s]
                    vs.append(v)
                    if all(s[i] == 0 for i in range(6) if i != j):
                        centre = v
        E, sm = len(vs), sum(vs)
        means.append(Fr(sm, E))
        if r >= 1 and len(set(vs)) == 1:
            p5a = False
        if max(vs) != centre:
            p5b = False
        parts.append(f"lane {p}: {E} edges, {len(set(vs))} values, least {milli(min(vs), D)}, mean {milli(sm, E * D)}, greatest {milli(max(vs), D)}, centre is greatest {max(vs) == centre}, share {milli(sm, total, 10 ** 6)}")
    if any(means[i] >= means[i + 1] for i in range(len(means) - 1)):
        p5c = False
    say(f"r = {r} (d_u = {len(open_lanes)}), floor(10^9 x field), share as floor(10^6 x): " + "; ".join(parts))
PRED += [("P5a the field is not uniform on any open lane's faces for r >= 1", p5a), ("P5b the greatest field on every face is at its centre", p5b), ("P5c the mean edge field grows with the lane's length at each r", p5c)]
for name, okp in PRED:
    say(f"prediction {name}: {'held' if okp else 'FAILED (mine)'}")
axis = []
for j, p in enumerate(L3):
    row = []
    for r in range((p - 1) // 2):
        a = tuple(r if i == j else 0 for i in range(3)); b = tuple(r + 1 if i == j else 0 for i in range(3))
        f = G3v[b] - G3v[a]
        row.append(milli(f.numerator * (2 * r + 1) ** 2, f.denominator, 10 ** 6))
    axis.append(f"lane {p}: {row}")
say("on the axis of the three-lane torus 7 x 11 x 13, floor(10^6 x (2r + 1)^2 x field from r to r + 1), r = 0 up: " + "; ".join(axis))
say()

say("== G6 the tower: lanes 17 and 19 on top (node OL-1) ==")
L8 = (2, 3, 5, 7, 11, 13, 17, 19)
ok6, rows6, three6, three8 = 0, [], [], []
for r in range(10):
    inB = np.ones((1,) * 8, dtype=bool)
    for ax, p in enumerate(L8):
        m = np.array([min(t % p, (-t) % p) <= r for t in range(p)])
        shape = [1] * 8; shape[ax] = p
        inB = inB & m.reshape(shape)
    size = int(inB.sum())
    E = sum(int((inB & ~np.roll(inB, sh, axis=ax)).sum()) for ax in range(8) for sh in (1, -1))
    l = [min(2 * r + 1, p) for p in L8]
    opens = [p for p in L8 if p > 2 * r + 1]
    du = len(opens)
    E_pred = 2 * du * (2 * r + 1) ** (du - 1) * prod(p for p in L8 if p <= 2 * r + 1) if du else 0
    ok6 += size == prod(l) and E == E_pred
    rows6.append(f"r = {r}: d_u = {du}, |B| = {size}, E = {E}")
    if du == 3:
        three8.append((r, opens))
    if len([p for p in LANES if p > 2 * r + 1]) == 3:
        three6.append((r, [p for p in LANES if p > 2 * r + 1]))
say("; ".join(rows6))
say(f"direct counts equal prod l_p and 2 d_u (2r + 1)^(d_u - 1) prod_(p <= 2r + 1) p on {ok6} of 10; three open lanes on the tower at {three8}; on the Safe Basis alone at {three6}")
gate("G6", ok6 == 10 and three8 == [(5, [13, 17, 19])] and three6 == [(2, [7, 11, 13])])
say()
say(f"KILL conditions hit: {len(KILL)} {KILL}; predictions of mine that failed: {[n for n, o in PRED if not o]}")
digest = hashlib.sha256("\n".join(OUT).encode()).hexdigest()
print("sha256 of this output (all lines above): " + digest)
keep = {"denominator": str(D), "lanes": list(LANES), "key": "x2, class of x3, classes of x5, x7, x11, x13 under x -> -x", "numerators": {",".join(map(str, k)): str(v.numerator * (D // v.denominator)) for k, v in vals.items() if k[0] != "mut"}}
path = os.path.join(CACHE, "safe_basis_torus_potential.json")
open(path, "w").write(json.dumps(keep))
print(f"potential kept: .cache/safe_basis_torus_potential.json, {os.path.getsize(path)} bytes, sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]}")
open(os.path.join(CACHE, "log_safe_basis_torus_potential.txt"), "w").write("\n".join(OUT) + "\nsha256 of this output (all lines above): " + digest + "\n")
print(f"log written: .cache/log_safe_basis_torus_potential.txt   [{time.time() - T0:.0f} s]")
