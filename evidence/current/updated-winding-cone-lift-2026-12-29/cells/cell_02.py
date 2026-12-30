# Cell 2 of the session notebook (notebook.ipynb in this folder).
# 36/37/73 as sister trays of the Safe Basis: winding observables, clock/shift and Bloch checks, attached GMI proof set, six-lane 3-SAT gates, Atlas table
# Run run_ea8npxf3gp3bq6f0hz39xkt9xc, admitted 2026-12-28 17:46:29 UTC, 16.3 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import math, time, itertools, os
from math import gcd
import numpy as np
t0 = time.time()
LOG = []
def P(*a):
    s = " ".join(str(v) for v in a); print(s); LOG.append(s)

def egcd(a, b):
    if b == 0: return (abs(a), (1 if a >= 0 else -1), 0)
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y
def inv_mod(m, a):                       # extended Euclid only
    g, x, _ = egcd(m % a, a)
    if g != 1: raise ValueError("no inverse")
    return x % a
def kread(Msh, b, r, s):                 # winding K = floor(X/Msh) from r = X mod Msh and s = X mod b
    d = gcd(Msh, b); B = s - r
    if B % d: return None                # refusal: the two readings are not of one source
    a = b // d
    if a == 1: return (0, 1)
    return (((B // d) % a) * inv_mod(Msh // d, a) % a, a)
def vread(Msh, b, X):
    d = gcd(Msh, b); a = b // d
    B = (X % b) - (X % Msh); ok = (B % d == 0)
    if a == 1: return np.zeros_like(X), a, ok
    return ((B // d) % a) * inv_mod(Msh // d, a) % a, a, ok
def star_index(m, a): return next(c for c in range(1, a + 1) if (c * m + 1) % a == 0)

M = 30030
rng = np.random.default_rng(20261228)
Xw = np.arange(-2_000_000, 2_000_000, dtype=np.int64)
Xr = rng.integers(-10**12, 10**12, size=2_000_000, dtype=np.int64)
big = 36 * 37 * 73

P("== A. The 36/37/73 star lift dropped onto the Safe Basis as sister trays ==")
S = lambda n: 6 * n * (n - 1) + 1
P(f"S_3 = {S(3)}, S_4 = {S(4)}, S_3 - 1 = {S(3) - 1}, S_4 - S_3 = {S(4) - S(3)}, 6^2 = {6**2}, 8 + C(8,2) = {8 + math.comb(8, 2)}, 2 x 36 + 1 = {2 * 36 + 1}")
def tray_report(Msh, b, label):
    d = gcd(Msh, b); a = b // d; m = Msh // d
    c = star_index(m % a, a)
    k1, _, ok1 = vread(Msh, b, Xw); k2, _, ok2 = vread(Msh, b, Xr)
    e1 = int(np.sum(ok1 & (k1 == (Xw // Msh) % a))); e2 = int(np.sum(ok2 & (k2 == (Xr // Msh) % a)))
    flip = int(np.sum((-k1) % a == (Xw // Msh) % a))
    Bl = ((Xw - 1) % b) - (Xw % Msh)
    refl = int(np.sum(Bl % d != 0))
    kl = ((Bl // d) % a) * inv_mod(m, a) % a
    late = int(np.sum((Bl % d == 0) & (kl == (Xw // Msh) % a)))
    anchor = f"; star anchor {c} x {Msh} + 1 = {c * Msh + 1} = {a} x {(c * Msh + 1) // a}" if d == 1 else ""
    P(f"{label} tray {b}: shared factor {d}, reads K mod {a}; inverse of {m} mod {a} is -{c} = {(-c) % a}{anchor}")
    P(f"     exact on the window [-2000000, 2000000): {e1} of {len(Xw)}; exact on {len(Xr)} random X in +-10^12: {e2}; mutant inverse sign flipped: {flip} exact; mutant tray read one step late: {refl} refused, {late} exact")
for b in (17, 36, 37, 73, big): tray_report(M, b, "shell 30030,")
X0 = 123456789012
for b in (36, 37, 73, big):
    a = b // gcd(M, b); X1 = X0 + M * a
    P(f"limit of tray {b}: X0 = {X0} and X0 + 30030 x {a} have the same readings: {X0 % M == X1 % M and X0 % b == X1 % b}; their windings differ by {X1 // M - X0 // M}")
kb = vread(M, big, Xr)[0]
cons = all(bool(np.all(kb % (t // gcd(M, t)) == vread(M, t, Xr)[0])) for t in (36, 37, 73))
L3 = math.lcm(6, 37, 73); L4 = math.lcm(L3, 17)
P(f"the one composite tray {big} = 36 x 37 x 73 gives the same classes as trays 36, 37, 73 read separately: {cons}")
P(f"winding classes visible: Safe Basis alone K mod 1; with lane 17: K mod 17; with 36, 37, 73: K mod {L3}; all four: K mod {L4}; number-line window 30030 x {L4} = {M * L4}")
P("-- the other shell: K36 = floor(X/36), read by the Safe Basis itself and by the anchors --")
for b in (30030, 37, 73, 17): tray_report(36, b, "shell 36,")
Lk = math.lcm(5005, 37, 73, 17)
P(f"K36 mod lcm(5005, 37, 73, 17) = {Lk}; 36 x {Lk} = {36 * Lk}; same window as above: {36 * Lk == M * L4}")
refused = passed_wrong = caught = 0
for Xv in rng.integers(-10**9, 10**9, size=2000):
    Xv = int(Xv); r = Xv % M; K = Xv // M
    k2 = kread(M, 260, r, Xv % 260)[0]; k3 = kread(M, 819, r, Xv % 819)[0]
    for e in range(1, 36):
        out = kread(M, 36, r, (Xv % 36 + e) % 36)
        if out is None: refused += 1; continue
        if out[0] != K % 6:
            passed_wrong += 1; caught += (out[0] % 2 != k2 or out[0] % 3 != k3)
P(f"tray 36 corrupted by e = 1..35 on 2000 sources (70000 faults): refused by the shared factor 6: {refused}; pass the check with a wrong K mod 6: {passed_wrong}; of those caught by trays 260 (K mod 2) and 819 (K mod 3): {caught}")

P("")
P("== B. K-read and eigenvectors: sister clock against shell step ==")
Xc = rng.integers(-10**7, 10**7, size=100000, dtype=np.int64) * M + (M - 1)
for b in (17, 36, 37, 73, big):
    a = b // gcd(M, b)
    k0 = vread(M, b, Xr)[0]; kM = vread(M, b, Xr + M)[0]; k1 = vread(M, b, Xr + 1)[0]
    carry = (Xr % M == M - 1)
    stepM = int(np.sum((kM - k0) % a == 1))
    step1 = int(np.sum(np.where(carry, (k1 - k0) % a == 1, (k1 - k0) % a == 0)))
    edge = int(np.sum((vread(M, b, Xc + 1)[0] - vread(M, b, Xc)[0]) % a == 1))
    P(f"tray {b} (clock mod {a}): shell step X -> X + 30030 moves the clock by exactly 1 on {stepM} of {len(Xr)}; engine step X -> X + 1 moves it only on the carry edge r = 30029: {step1} of {len(Xr)} ({int(carry.sum())} edge states in the sample); on 100000 edge states it moves by 1: {edge}")

def det_mod(Mx, q):
    n = len(Mx); A = [row[:] for row in Mx]; det = 1
    for c in range(n):
        piv = next((i for i in range(c, n) if A[i][c] % q), None)
        if piv is None: return 0
        if piv != c: A[c], A[piv] = A[piv], A[c]; det = -det
        pv = A[c][c] % q; det = det * pv % q; iv = inv_mod(pv, q); rc = A[c]
        for i in range(c + 1, n):
            f = A[i][c] * iv % q
            if f:
                ri = A[i]
                for j in range(c, n): ri[j] = (ri[j] - f * rc[j]) % q
    return det % q
def bloch_mod(Msh, L, q, edge=None):
    edge = Msh - 1 if edge is None else edge; N = Msh * L
    def pw(v, e):
        r = 1
        for _ in range(e): r = r * v % q
        return r
    w = next(v for v in range(2, q) if pw(v, L) == 1)
    ok = True; perk = []
    for xv in range(q):
        R = [[0] * N for _ in range(N)]
        for i in range(N):
            R[i][i] = (xv - 2) % q; j = (i + 1) % N
            R[j][i] = (R[j][i] + 1) % q; R[i][j] = (R[i][j] + 1) % q
        dr = det_mod(R, q); pr = 1; row = []
        for kap in range(L):
            H = [[0] * Msh for _ in range(Msh)]
            for r in range(Msh):
                H[r][r] = (xv - 2) % q; r2 = (r + 1) % Msh
                ph = pw(w, kap) if r == edge else 1; phc = pw(w, (L - kap) % L) if r == edge else 1
                H[r2][r] = (H[r2][r] + ph) % q; H[r][r2] = (H[r][r2] + phc) % q
            dk = det_mod(H, q); row.append(dk); pr = pr * dk % q
        perk.append(row); ok &= (dr == pr)
    return ok, perk, w
ok43, pk43, w43 = bloch_mod(6, 7, 43); ok127, pk127, w127 = bloch_mod(6, 7, 127)
okg, pkg, _ = bloch_mod(6, 7, 43, edge=2)
P(f"star pair (6, 7), ring Z_42: det(x - H_ring) = product over the 7 winding momenta of det(x - H_shell(kappa)), H_shell = the 6-ring with phase w^kappa on the carry edge; at every x mod 43 (w = {w43}): {ok43}; at every x mod 127 (w = {w127}): {ok127}")
P(f"same with the phase moved from the carry edge to the edge 2 -> 3: product equal: {okg}; each of the 7 x 43 shell determinants unchanged: {pkg == pk43}")

P("")
P("== C. The attached generalized-modular-inverse proof set ==")
def gmi(Mm, A, r, s, mut=None):
    d = gcd(Mm, A); B = s - r
    if mut != "norefuse" and B % d: return None
    a = A if mut == "badperiod" else A // d
    if a == 1: return (0, 1)
    if mut == "nodiv": m, b = Mm % a, B % a
    else: m, b = (Mm // d) % a, (B // d) % a
    g, x, _ = egcd(m, a)
    if g != 1: return (-1, a)
    return ((b * (x % a)) % a, a)
def run(mut):
    n = bad = solv_bad = cnt_bad = 0
    for Mm in range(-24, 25):
        for A in range(1, 31):
            d = gcd(Mm, A)
            for B in range(-16, 17):
                n += 1
                brute = [K for K in range(A) if (Mm * K - B) % A == 0]
                solv_bad += ((len(brute) > 0) != (B % d == 0)); cnt_bad += (len(brute) > 0 and len(brute) != d)
                out = gmi(Mm, A, 0, B, mut)
                if out is None: ok = (len(brute) == 0)
                else:
                    K0, a = out
                    ok = (K0 >= 0 and A % a == 0 and sorted((K0 + t * a) % A for t in range(A // a)) == brute)
                bad += (not ok)
    return n, bad, solv_bad, cnt_bad
n, bad, sb, cb = run(None)
P(f"M K = B (mod A), M in [-24, 24], A in [1, 30], B in [-16, 16]: {n} cases; solvable iff gcd divides B, failures: {sb}; number of solutions mod A equals the gcd, failures: {cb}; formula's full solution set equals brute force, failures: {bad}")
for mut in ("nodiv", "badperiod", "norefuse"):
    P(f"   mutant {mut}: {run(mut)[1]} of {n} cases wrong")
n2 = bad2 = 0
for Mm in range(-12, 13):
    for A in range(1, 21):
        for r in range(-7, 8):
            for s in range(-7, 8):
                n2 += 1
                brute = [K for K in range(A) if (r + Mm * K - s) % A == 0]
                out = gmi(Mm, A, r, s)
                ok = (not brute) if out is None else (sorted((out[0] + t * out[1]) % A for t in range(A // out[1])) == brute)
                bad2 += (not ok)
P(f"winding form r + M K = s (mod A) with signed r, s in [-7, 7], M in [-12, 12], A in [1, 20]: {n2} cases, failures: {bad2}")
nb = pb = 0
for Mm in range(-60, 61):
    for A in range(1, 61):
        nb += 1; pb += (next(t for t in range(1, A + 1) if (Mm * t) % A == 0) != A // gcd(Mm, A))
P(f"exact period of K -> M K mod A equals A / gcd(M, A): {nb} cases, failures: {pb}")
tot = dict(sets=0, image_differs=0, target_count_wrong=0, detection_checks=0, detection_wrong=0)
for size in (2, 3):
    for qs in itertools.combinations_with_replacement(range(1, 9), size):
        L = math.lcm(*qs)
        image = set(tuple(K % q for q in qs) for K in range(L))
        compat = set(c for c in itertools.product(*[range(q) for q in qs]) if all((c[i] - c[j]) % gcd(qs[i], qs[j]) == 0 for i in range(size) for j in range(size)))
        tot["sets"] += 1; tot["image_differs"] += (image != compat or len(image) != L)
        for Q in range(1, 13): tot["target_count_wrong"] += (len(set((5 + L * t) % Q for t in range(Q))) != Q // gcd(Q, L))
        for c in compat:
            for i in range(size):
                for e in range(qs[i]):
                    for j in range(size):
                        if j != i:
                            g = gcd(qs[i], qs[j]); tot["detection_checks"] += 1
                            tot["detection_wrong"] += (((c[i] + e - c[j]) % g != 0) != (e % g != 0))
P("several trays, moduli from 1..8 in sets of 2 and 3 (image = compatible tuples, one per class mod lcm; residues mod Q left open = Q/gcd(Q, lcm); one corrupted tray seen iff the error is nonzero mod the shared gcd):", tot)
P("the paper's six examples: 6K=3 mod 10 ->", gmi(6, 10, 0, 3), "| 6K=2 mod 10 ->", gmi(6, 10, 0, 2), [K for K in range(10) if (6 * K - 2) % 10 == 0],
  "| K=1 mod 4 and K=2 mod 6:", [K for K in range(12) if K % 4 == 1 and K % 6 == 2], "| K=5 mod 12 seen mod 24:", sorted(set((5 + 12 * t) % 24 for t in range(2))),
  "| {4,9,25} one-to-one on 900:", len(set((v % 4, v % 9, v % 25) for v in range(900))) == 900, "| {6,10,15} distinct tuples on 0..899:", len(set((v % 6, v % 10, v % 15) for v in range(900))))
def fibre(sisters, Qs):
    Lt = math.lcm(M, *sisters); X = np.arange(0, 2 * Lt, dtype=np.int64); key = X % M
    for b in sisters: key = key * b + (X % b)
    order = np.argsort(key, kind="stable"); ks = key[order]
    starts = np.flatnonzero(np.concatenate(([True], ks[1:] != ks[:-1]))); K = (X // M)[order]
    res = [Q for Q in Qs if bool(np.all(np.maximum.reduceat(K % Q, starts) == np.minimum.reduceat(K % Q, starts)))]
    Lr = math.lcm(*[b // gcd(M, b) for b in sisters])
    return res, [Q for Q in Qs if Lr % Q == 0], Lr
Qs = [2, 3, 4, 5, 6, 9, 12, 17, 34, 37, 51, 59, 68, 102, 222]
for sis in ([17], [59], [36], [37], [260], [34, 819], [36, 37]):
    seen, pred, Lr = fibre(sis, Qs)
    P(f"brute force over every state: sisters {sis} beside the Safe Basis fix K mod Q exactly for Q in {seen}; predicted (Q divides lcm of reduced periods = {Lr}): {pred}; agree: {seen == pred}")

P("")
P("== D. Six-lane 3-SAT paper: the gate algebra rebuilt from its section 3 ==")
LANES = [2, 3, 5, 7, 11, 13]
def tray(v): return [v % p for p in LANES]
ONE = tray(1)
def NOT(a): return [(1 - v) % p for v, p in zip(a, LANES)]
def ADD(a, b): return [(u + v) % p for u, v, p in zip(a, b, LANES)]
def SUB2(s): return [(v - s[0]) % p for v, p in zip(s, LANES)]
def Q2(d, sign=-1):
    out = [0] * 6
    for i in range(1, 6):
        p = LANES[i]; out[i] = (d[i] * sign * ((p - 1) // 2)) % p
    out[0] = out[1] % 2
    return out
def gates(mut=None):
    def q(s): return Q2(s if mut == "nosub" else SUB2(s), +1 if mut == "signflip" else -1)
    return (lambda a, b: q(ADD(a, b))), (lambda a, b: q(ADD(ADD(a, b), ONE)))
svs = list(itertools.product((0, 1), repeat=3)); asg = list(itertools.product((0, 1), repeat=3))
def census(mut=None):
    AND, OR = gates(mut); cv = {}
    for ci, sv in enumerate(svs):
        for ai, a in enumerate(asg):
            lits = [tray(a[i]) if sv[i] else NOT(tray(a[i])) for i in range(3)]
            cv[(ci, ai)] = OR(OR(lits[0], lits[1]), lits[2])
    mism = viol = foldbad = sat = unsat = 0; fixture = None
    for mask in range(256):
        cls = [ci for ci in range(8) if mask >> ci & 1]; F = []; truth = []
        for ai, a in enumerate(asg):
            acc = None
            for ci in cls: acc = cv[(ci, ai)] if acc is None else AND(acc, cv[(ci, ai)])
            if acc is None: acc = ONE
            t = int(all(any((a[i] == 1) if svs[ci][i] else (a[i] == 0) for i in range(3)) for ci in cls))
            okb = (len(set(acc)) == 1 and acc[0] in (0, 1))
            truth.append(t); F.append(acc); viol += (not okb); mism += ((not okb) or acc[0] != t)
        if set(svs[ci] for ci in cls) == {(1, 0, 1), (0, 1, 1)}:
            fixture = ["".join(map(str, a)) for a, f in zip(asg, F) if f == ONE]
        lvl = F
        while len(lvl) > 1: lvl = [OR(lvl[i], lvl[i + 1]) for i in range(0, len(lvl), 2)]
        okS = (len(set(lvl[0])) == 1 and lvl[0][0] in (0, 1))
        foldbad += ((not okS) or lvl[0][0] != int(any(truth)))
        sat += (okS and lvl[0][0] == 1); unsat += (okS and lvl[0][0] == 0)
    return dict(pairs=256 * 8, mismatches=mism, lane_violations=viol, fold_mismatches=foldbad, SAT=sat, UNSAT=unsat), fixture
res, fixture = census()
P("census of the 256 formulas on 8 assignments:", res)
P("fixture (x or not y or z) and (not x or y or z): satisfying assignments xyz =", fixture)
for mut in ("nosub", "signflip"): P(f"   mutant {mut}:", census(mut)[0])
outs = {}; rec_bad = 0; l32 = set(); lanecount = {p: {} for p in LANES[1:]}
for Xv in range(30030):
    s = tray(Xv); o = Q2(SUB2(s)); outs.setdefault(tuple(o), []).append(Xv % 2); l32.add((o[1], o[0]))
    for i in range(1, 6):
        rec_bad += ((2 * o[i] + s[0]) % LANES[i] != s[i]); lanecount[LANES[i]][o[i]] = lanecount[LANES[i]].get(o[i], 0) + 1
P(f"quotient stage on all 30030 six-tuples: distinct outputs {len(outs)}; each from exactly two inputs: {all(len(v) == 2 for v in outs.values())}; distinct (output, remainder digit) pairs {sum(len(set(v)) for v in outs.values())}; odd lanes recovered as 2q + r, failures: {rec_bad}; each odd output lane uniform: {all(len(set(c.values())) == 1 for c in lanecount.values())}; lane 2 as a function of output lane 3: {sorted(l32)}")
wide = all(((Xv % 2) - (Xv % 3)) % 3 == (Xv // 2) % 3 for Xv in range(-3000, 3000))
oddall = all((((Xv % p) - (Xv % 2)) * (-((p - 1) // 2))) % p == (Xv // 2) % p for p in LANES[1:] for Xv in range(-3000, 3000))
P(f"beyond the paper's windows: (r_2 - r_3) mod 3 = floor(X/2) mod 3 for every X in [-3000, 3000): {wide}; odd-lane quotient = floor(X/2) mod p for every X in [-3000, 3000) and p in 3,5,7,11,13: {oddall}")

P("")
P("== E. Operator Atlas paper: its table of ten named schemas, a = 100, b = 7 on lanes 3,5,7,11,13 ==")
B5 = [3, 5, 7, 11, 13]
def op(o, a, b, p):
    return {'A': [(a + b) % p], 'S': [(a - b) % p], 'M': [(a * b) % p], 'Q': [(a * a) % p], 'N': [(p - a) % p], 'X': [max(a, b)], 'Y': [min(a, b)],
            'C': [1 if 2 * a >= p else 0], '_': [a], 'R': [v for v in range(p) if (v * v - a) % p == 0]}[o]
table = [("XXXXX", [1, 2, 2, 7, 9], 5287), ("YYYYY", [1, 0, 0, 1, 7], 9835), ("AAXXX", [2, 2, 2, 7, 9], 10292), ("XXMMM", [1, 2, 0, 7, 11], 12712), ("RRRRR", [1, 0, 4, 1, 3], 10000),
         ("AARRR", [2, 2, 4, 1, 3], 12002), ("QQXXX", [1, 0, 2, 7, 9], 8290), ("XYXYX", [1, 0, 2, 1, 9], 100), ("CXCXC", [0, 2, 0, 7, 1], 13482), ("XAYMX", [1, 2, 0, 7, 9], 13867)]
okl = oki = 0
for code, resd, recon in table:
    cand = [op(o, 100 % p, 7 % p, p) for o, p in zip(code, B5)]
    lanes_ok = all(resd[i] in cand[i] for i in range(5))
    Xs = [v for v in range(15015) if all(v % p == r for p, r in zip(B5, resd))]
    okl += lanes_ok; oki += (Xs == [recon])
    P(f"{code}: lane results {cand} ; paper {resd} : {lanes_ok} ; integer with those readings below 15015: {Xs} ; paper {recon} : {Xs == [recon]}")
P(f"lane rows matching: {okl} of 10; integers matching: {oki} of 10; 12^5 = {12**5}")

cache = os.path.join(os.environ.get("CS_WORKDIR", os.getcwd()), ".cache"); os.makedirs(cache, exist_ok=True)
open(os.path.join(cache, "log_star.txt"), "w").write("\n".join(LOG))
g = open(os.path.join(cache, "log_gravity.txt")).read().split("\n")
print("\n-- lines of the gravity log cut from the earlier display --")
for line in g:
    if "(5, 7, 11)" in line or ("box half-side" in line and "open lanes [5, 7, 11]" in line) or ("open lanes [7, 11]" in line): print(line[:400])
print("elapsed s", int(time.time() - t0))
