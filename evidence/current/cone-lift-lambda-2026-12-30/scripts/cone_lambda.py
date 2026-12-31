#!/usr/bin/env python3
"""Einstein's lambda on the cone lift: the Safe Basis lanes as directions, both flanks seated as composites, and the carry as the source."""
import hashlib, random, sys, time
from fractions import Fraction as Fr
from math import isqrt, gcd
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). EINSTEIN'S LAMBDA ON THE CONE LIFT.
Object (the researcher's correction of 29 Dec): the shell cM, M = 30030, with BOTH flanks held together, seated as composites 5(cM-1) and
13(cM+1). K = c(s_lo - g) mod (cM-1) = c(g - s_up) mod (cM+1). The control is the run on trays 36, 37, 73 (V = 97236).
Two spaces belong to the object: the six lanes as directions (V = M = 30030; a step of lane p is X -> X + e_p on every tray), and the phase
ring of the shell (V = M; a step is X -> X + 1), where the carry sits at the wrap. L = neighbours - 2d. (L - lambda) phi = delta_0,
L G = delta_0 - 1/V, sum G = 0, lambda = 1/V.
A0 judge: the certified G meets the record's cell 57 (another route): floor(10^9 G(0)) = -96422066, first steps 75808392, 83825572, 85029877,
   85091964, 85111881, 85115661 on lanes 2, 3, 5, 7, 11, 13, and the face-centre fields printed there for r = 1..5 (15 values).
A1 the equation at all 30030 sites in two fresh prime fields, by lane matrices (not the first pass's transform).
A2 flux of phi out of a box = [0 in B] + lambda sum_B phi, of G = [0 in B] - |B|/V, r = 0..6 and 200 random boxes.
A3 phi pulls less than G on every lane at every r, and the loss is below lambda/mu_1 = 146 parts per million everywhere (the control reached
   1152, bound 1389). Reason: mu_1 is lane 13's first level, 30 times the 73 axis's.
A4 L + c has both signs for c = 1..22 and is all positive from c = 23 (control: turn at 12). Null modes at c = 3, 4, 7 with 2, 1, 2 modes and at
   no other whole c: only lanes 2 and 3 have whole levels (4 and 3) besides 0.
A5 the phase ring at lambda = 1/M is another regime: mean phi = -1 again, but the pull of phi falls to half its first value at r = 120 or 121
   (length sqrt(M) = 173), while G's pull is 1/2 - (2r+1)/(2M).
A6 the background 1/V is read off the machine. (a) M null steps of cM+1 close the phase and gain cM+1 windings, M of cM-1 gain cM-1: the
   cone's edges run at c + 1/M and c - 1/M windings per step, c = 1, 2, 27, 28. (b) a loop of lane p gains k_p = p e_p/M windings, and
   sum k_p/p = 3 + 1/M: one step in every lane carries 3 windings and exactly 1/V over.
A7 the carry on the steps is flat: the windings gained round any small square of two lanes are 0 at every site, for all 15 pairs. So by itself it
   bends nothing; only whole loops see it.
A8 two by two. The field at every site is the same number whichever way the site is read (upper neighbour alone, or both flanks as composites),
   on the lanes and on the control's 97236 sites. The seating changes what is refused: a reading that is one winding stale on the upper tray, and a
   wrong lane, pass the old read and are refused by the cone lift, every time.
P0 the instance contract (AGENTS.md), before any data: for the shell 1 and the reader shell 64, the standard sisters 260, 365, 584, 819, 242
   beside the two seated flanks pass the coverage gate, and T05, T08b, O8 and T03f pass. Every source the seated trays read is ingested and
   admitted first (SameSource and event binding, every lock, the defect check); the flank values spliced in from another source are refused at
   O8 at all 30030 sites of A8.
KILL: P0, A0, A1, A2, A6, A7 or A8's equal fields fail; a certificate wider than 10^-20. A failed prediction is listed as failed."""
print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []; kill = []
seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.SystemRandom().randrange(2**32); rng = random.Random(seed); print("seed:", seed)
from contract_preflight import Contract
CT = Contract("Einstein's lambda on the cone lift", (1, 64))
def say(n, o, k=False):
    print(f"{n}: {bool(o)}"); (kill if k else failed).extend([] if o else [n])
def eu(a, m):
    r0, r1, s0, s1 = m, a % m, 0, 1
    while r1: q = r0 // r1; r0, r1, s0, s1 = r1, r0 - q * r1, s1, s0 - q * s1
    assert r0 == 1; return s0 % m
S6 = (2, 3, 5, 7, 11, 13); M = V = 30030; e = {p: M // p * eu(M // p, p) for p in S6}
def show(fr, p=9):
    fr = Fr(fr); v = fr.numerator * 10**p; q = (2 * v + fr.denominator) // (2 * fr.denominator); s = "-" if q < 0 else ""; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
sz = lambda x: f"1 part in 10^{len(str(x.denominator // max(x.numerator, 1))) - 1}"

# ---- sizes: whole-number certificate on reflection classes ----
SB = 150; U = V << SB; H = tuple(p // 2 + 1 for p in S6); W = np.ones(H, dtype=object)
for ax, n in enumerate(S6):
    sh = [1] * 6; sh[ax] = H[ax]; W = W * np.array([1 if (t == 0 or 2 * t == n) else 2 for t in range(H[ax])], dtype=object).reshape(sh)
def nb(f):
    o = 0
    for ax, n in enumerate(S6):
        i = [min((t + 1) % n, n - (t + 1) % n) for t in range(H[ax])]; j = [min((t - 1) % n, n - (t - 1) % n) for t in range(H[ax])]; o = o + f.take(i, ax) + f.take(j, ax)
    return o
dot = lambda a, b: int((W * a * b).sum()); src = np.zeros(H, dtype=object); src[(0,) * 6] = 1
def solve(rhs, lam):
    A = lambda f: 12 * f - nb(f) + (f // V if lam else 0); x = src * 0; r = rhs.copy(); p = r.copy(); rr = dot(r, r)
    for it in range(1, 400):
        Ap = A(p); d = dot(p, Ap); x = x + p * rr // d; r = r - Ap * rr // d; r2 = dot(r, r)
        if max(abs(int(r.max())), abs(int(r.min()))) < 1 << 40: break
        p = r + p * r2 // rr; rr = r2
    return x, it
mx = lambda a: max(abs(int(a.max())), abs(int(a.min())))
fp, i1 = solve(-U * src, True); fg, i2 = solve((1 << SB) - U * src, False); fg = fg - int((W * fg).sum()) // V
eP = Fr(mx(V * (nb(fp) - 12 * fp) - fp - V * U * src), U)                                             # |error| <= V max|residual|
eG = Fr(14 * (isqrt(V) + 1) * mx(nb(fg) - 12 * fg - U * src + (1 << SB)), U) + Fr(abs(int((W * fg).sum())), V * U)   # 1/mu <= (13^2-1)/12 = 14
print(f"{int(np.prod(H))} classes for {int(W.sum())} sites; rounds {i1}, {i2}; certified distance from the true field: phi {sz(eP)}, G {sz(eG)}")
if max(eP, eG) > Fr(1, 10**20): kill.append("certificate")
D = lambda x: Fr(int(x), U); at = lambda f, x: f[tuple(min(a % n, n - a % n) for a, n in zip(x, S6))]
ax1 = lambda f, i, r: at(f, tuple(r if j == i else 0 for j in range(6))); fl = lambda x: x.numerator // x.denominator
print("G(0) =", show(D(fg[(0,) * 6]), 24), "; phi(0) =", show(D(fp[(0,) * 6]), 24))
print("\n== A0 judge ==")
ctr = {1: (9106051, 9381707, 9446073, 9457451), 2: (1298398, 1434406, 1453632), 3: (343612, 371602), 4: (106783, 146273), 5: (59085,)}
ok = [fl(D(fg[(0,) * 6]) * 10**9) == -96422066] + [fl(D(ax1(fg, i, 1) - ax1(fg, i, 0)) * 10**9) == v for i, v in enumerate((75808392, 83825572, 85029877, 85091964, 85111881, 85115661))]
ok += [fl(D(ax1(fg, 6 - len(vs) + j, r + 1) - ax1(fg, 6 - len(vs) + j, r)) * 10**9) == v for r, vs in ctr.items() for j, v in enumerate(vs)]
print("record's printed values met:", sum(ok), "of", len(ok)); say("A0", all(ok), True)

print("\n== A1 the equation at every site, two fresh fields ==")
def isp(n):
    if n % 2 == 0: return False
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
FLD = []
for _ in range(2):
    while True:
        q = rng.randrange(2**14, 2**15) * 2 * M // 2 + 1                                     # below 2^31, 1 mod 30030
        if isp(q): break
    while True:
        w = pow(rng.randrange(2, q), (q - 1) // V, q)
        if all(pow(w, V // p, q) != 1 for p in S6): break
    lam = eu(V, q); mu = np.zeros(S6, dtype=np.int64); F = {}
    for i, p in enumerate(S6):
        z = pow(w, V // p, q); m = np.array([(2 - pow(z, k, q) - pow(z, (p - k) % p, q)) % q for k in range(p)], dtype=np.int64); sh = [1] * 6; sh[i] = p; mu = (mu + m.reshape(sh)) % q
        F[p] = np.array([[pow(z, j * k % p, q) for j in range(p)] for k in range(p)], dtype=np.int64)
    def back(a):
        for i, p in enumerate(S6):
            a = np.moveaxis(a, i, 0); o = np.zeros_like(a)
            for j in range(p): o = (o + F[p][:, j].reshape((p,) + (1,) * 5) * a[j][None]) % q
            a = np.moveaxis(o, 0, i)
        return a
    inv = np.vectorize(lambda x: eu(int(x), q) if x else 0, otypes=[np.int64])
    f = back(inv((-(mu + lam)) % q)) * lam % q; g = back(inv((-mu) % q)) * lam % q; dl = np.zeros(S6, dtype=np.int64); dl[(0,) * 6] = 1
    L = lambda a: (sum(np.roll(a, 1, i) + np.roll(a, -1, i) for i in range(6)) - 12 * a) % q
    r1 = int(((L(f) - lam * f - dl) % q == 0).sum()); r2 = int(((L(g) - dl + lam) % q == 0).sum()); r3 = int(((L(f) - lam * 2 % q * f - dl) % q == 0).sum()); mean = int(f.sum() % q) * lam % q
    print(f"field {q}: Einstein's form at {r1} of {V}; background form at {r2}; mean phi = -1: {mean == q - 1}; mutant lambda = 2/V: {r3}")
    say("A1", r1 == r2 == V and mean == q - 1 and r3 == 0, True); FLD.append((q, f, g, lam))

print("\n== A2, A3 flux and pull ==")
full = np.ix_(*[[min(t, n - t) for t in range(n)] for n in S6]); GF, PF = fg[full], fp[full]
def flux(f, c, r):                                                     # out of the box |x_p - c_p| <= r_p
    ins = np.ones(S6, dtype=bool)
    for i, p in enumerate(S6): ins &= np.array([min((t - c[i]) % p, (c[i] - t) % p) <= r[i] for t in range(p)]).reshape([p if j == i else 1 for j in range(6)])
    tot = 0
    for i in range(6):
        for s in (1, -1): cross = ins & ~np.roll(ins, -s, i); tot += int((np.roll(f, -s, i) - f)[cross].sum()) if cross.any() else 0
    return D(tot), int(ins.sum()), D(int(f[ins].sum())), bool(ins[(0,) * 6])
boxes = [((0,) * 6, (r,) * 6) for r in range(7)] + [(tuple(rng.randrange(p) for p in S6), tuple(rng.randrange(0, p // 2 + 1) for p in S6)) for _ in range(200)]; good = 0; rows = []
for c, r in boxes:
    a, n, _, i0 = flux(GF, c, r); b, _, sm, _ = flux(PF, c, r); tol = 24 * V * (eP + eG)
    good += abs(a - (i0 - Fr(n, V))) < tol and abs(b - (i0 + sm / V)) < tol
    if len(rows) < 7: rows.append((n, a, b))
print("  r | sites in the box | flux of G | flux of phi"); [print(f"  {r} | {n:5d} | {show(a)} | {show(b)}") for r, (n, a, b) in enumerate(rows)]
print("boxes right:", good, "of", len(boxes)); say("A2", good == len(boxes), True)
print("pull along each lane, G; loss of phi against G in parts per million"); big = 0; sg = True
for i, p in enumerate(S6):
    v = [];
    for r in range(p // 2):
        a = D(ax1(fg, i, r + 1) - ax1(fg, i, r)); b = D(ax1(fp, i, r + 1) - ax1(fp, i, r)); x = (a - b) / a * 10**6; big = max(big, x); sg &= a - b > 4 * (eP + eG); v.append(f"{show(a)} ({show(x, 2)})")
    print(f"  lane {p:2d}: " + ", ".join(v))
print("largest loss:", show(big, 2), "parts per million"); say("A3", sg and big < 146)

print("\n== A4 signs of L + c ==")
PREC = 200; one = 1 << PREC
def pi_():
    def at_(n): t = one // n; s = t; k = 1
    s = 0
    for co, n in ((16, 5), (-4, 239)):
        t = one * co // n; k = 0
        while t: s += t // (2 * k + 1) if k % 2 == 0 else -(t // (2 * k + 1)); t = t // (n * n) if t > 0 else -((-t) // (n * n)); k += 1
    return s
PI = pi_()
def cosn(k, n):                                                        # cos(2 pi k/n), whole number over 2^200, error below 2^-180
    x = 2 * PI * k // n; t = one; s = 0; j = 0
    while t: s += t; j += 2; t = -(t * x >> PREC) * x // ((j - 1) * j) >> PREC if t > 0 else ((-t) * x >> PREC) * x // ((j - 1) * j) >> PREC
    return s
lev = [0]
for p in S6: m = [2 * one - 2 * cosn(k, p) for k in range(p)]; lev = [a + b for a in lev for b in m]
eps = one >> 150; row = []
for c in range(0, 26): v = [c * one - l for l in lev]; row.append((c, sum(x > eps for x in v), sum(x < -eps for x in v), sum(abs(x) <= eps for x in v)))
print("highest level:", show(Fr(max(lev), one))); print("  c: positive, negative, null | " + "; ".join(f"{c}: {a}, {b}, {z}" for c, a, b, z in row))
say("A4 both signs to 22, all positive from 23", all(a and b for c, a, b, z in row if 1 <= c <= 22) and all(b == 0 and z == 0 for c, a, b, z in row if c >= 23)); say("A4 null modes at 3, 4, 7 only", [(c, z) for c, a, b, z in row if z and c] == [(3, 2), (4, 1), (7, 2)])

print("\n== A5 the phase ring, the carry at the wrap ==")
s = one; Q = 1 << 400; disc = isqrt((2 * M + 1) ** 2 * Q * Q - 4 * M * M * Q * Q); rho = ((2 * M + 1) * Q - disc) // (2 * M)            # rho + 1/rho = 2 + 1/M
pw = [Q]
for _ in range(M): pw.append(pw[-1] * rho // Q)
raw = [pw[t] + pw[M - t] for t in range(M)]; jump = 2 * raw[1] - 2 * raw[0] - raw[0] // M; ph = [x * Q // jump for x in raw]                              # t = distance past the carry; L phi - phi/M = 1 at t = 0
res = max(abs(M * (ph[(t + 1) % M] + ph[t - 1] - 2 * ph[t]) - ph[t] - (M * Q if t == 0 else 0)) for t in range(M)); eR = Fr(res, Q)
print("certified distance from the true field:", sz(eR), "; mean phi =", show(Fr(sum(ph), M * Q), 12), "; phi at the carry =", show(Fr(ph[0], Q)))
F = [Fr(ph[t + 1] - ph[t], Q) for t in range(0, 1000)]; hg = [Fr(1, 2) - Fr(2 * t + 1, 2 * M) for t in range(1000)]; half = next(t for t in range(1000) if 2 * F[t] < F[0])
for t in (0, 1, 10, 50, 120, 121, 173, 500): print(f"  r = {t:3d}: pull of phi {show(F[t])}, of G {show(hg[t])}, phi over G {show(F[t] / hg[t], 6)}")
print("first r where the pull of phi is below half its first value:", half); say("A5", half in (120, 121) and abs(Fr(sum(ph), M * Q) + 1) < Fr(1, 10**20))
# the background form on the ring, on the machine's own step
h = lambda g: Fr(((g + 1) % M) * (M - (g + 1) % M), 2 * M); okh = sum(h((g + 1) % M) + h((g - 1) % M) - 2 * h(g) == (g == M - 1) - Fr(1, M) for g in range(M))
print("carry's potential h = t(M-t)/(2M): L h = carry - 1/M at", okh, "of", M)

print("\n== the machine: both flanks seated as composites ==")
def trays(X, c): return CT.trays(X, c)                                           # read only through an admitted state (AGENTS.md gate 4)
def read(t, c):
    g, a, b = t; lo, up = c * M - 1, c * M + 1
    if (a - g) % 5 or (b - g) % 13: return None
    k = c * (a - g) % lo; return (g, k) if k == c * (g - b) % up else None
old = lambda X: (X % M, X % (M + 1)); oread = lambda t: (t[0], (t[0] - t[1]) % (M + 1))
C = 64; print("== A6 the background read off the machine ==")                                     # reader shell 64M, wide enough for the gains below
okl = True
for c in (1, 2, 27, 28):
    out = []
    for sgn in (1, -1):
        X = rng.randrange(M * 1000); t = trays(X, C); g0, k0 = read(t, C); st = trays(c * M + sgn, C); mod = (M, 5 * (C * M - 1), 13 * (C * M + 1))
        end = tuple((a + M * b) % m for a, b, m in zip(t, st, mod)); g1, k1 = read(end, C); okl &= g1 == g0 and k1 - k0 == c * M + sgn; out.append(k1 - k0)
    print(f"  c = {c:2d}: M edge steps close the phase and gain {out[0]} and {out[1]} windings, that is c + {Fr(out[0], M) - c} and c - {c - Fr(out[1], M)} per step")
k = {p: Fr(p * e[p], M) for p in S6}; tot = sum(k[p] / p for p in S6); ks = []
for p in S6:
    g, a, b = trays(rng.randrange(M * 1000), 1); g0, k0 = read((g, a, b), 1); s = trays(e[p], 1); z = ((g + p * s[0]) % M, (a + p * s[1]) % (5 * (M - 1)), (b + p * s[2]) % (13 * (M + 1))); g1, k1 = read(z, 1); ks.append(k1 - k0); okl &= g1 == g0 and k1 - k0 == k[p]
print("  windings gained by one loop of lane 2, 3, 5, 7, 11, 13:", ks, "; sum of (gain / lane) =", tot, "= 3 +", tot - 3); say("A6", okl and tot == 3 + Fr(1, V), True)
G_ = np.arange(M); om = {p: (G_ + e[p] >= M).astype(int) for p in S6}; sq = sum(int((om[p] + om[r][(G_ + e[p]) % M] - om[p][(G_ + e[r]) % M] - om[r] == 0).sum()) for i, p in enumerate(S6) for r in S6[i + 1:])
print("\n== A7 the carry on the steps is flat ==\nsmall squares with winding gain 0:", sq, "of", 15 * M, "; steps that carry, per lane:", [int(om[p].sum()) for p in S6]); say("A7", sq == 15 * M, True)

print("\n== A8 two by two: space x seating ==")
q, f, g_, lam = FLD[0]; fv = f.reshape(-1); idx = lambda g: int(np.ravel_multi_index([g % p for p in S6], S6))
same = right = stale_o = stale_n = lane_o = lane_n = o8 = 0
for g in range(M):
    X = g + M * rng.randrange(1, M - 10); a, b = oread(old(X)), read(trays(X, 1), 1); same += a == b == (g, X // M)
    s = 0
    for p in S6:
        for d in (e[p], -e[p]): s += int(fv[idx(read(trays(X + d + M, 1), 1)[0])])
    right += (s - 12 * int(fv[idx(b[0])]) - lam * int(fv[idx(b[0])]) - (g == 0)) % q == 0
    stale_o += oread((X % M, (X - M) % (M + 1))) is None; stale_n += read((X % M, trays(X, 1)[1], (X - M) % (13 * (M + 1))), 1) is None
    o8 += CT.splice_refused(X, 1)
    j = rng.choice(S6); gb = (g + rng.randrange(1, j) * e[j]) % M; lane_o += oread((gb, X % (M + 1))) is None; lane_n += read((gb,) + trays(X, 1)[1:], 1) is None
print(f"lanes, V = {V}: old read = cone read = the source at {same}; the equation through the cone lift's trays at {right}\n  refused, one winding stale on the upper tray: old {stale_o}, cone lift {stale_n}; wrong lane: old {lane_o}, cone lift {lane_n}")
VS = 97236; sm = sum(oread(old(x)) == read(trays(x, 1), 1) == (x % M, x // M) for x in range(VS))
print(f"control, V = {VS}: old read = cone read = the source at {sm}, so every site keeps its address on 36, 37, 73 and its field value")
print(f"P0 the seated flank values from another source, refused at the binding gate: {o8} of {M} sites"); say("P0 foreign splice", o8 == M, True)
say("A8 equal fields", same == right == M and sm == VS, True); say("A8 refusals", stale_o == lane_o == 0 and stale_n == lane_n == M)
print(f"\nclaims failed as written: {failed or 'none'}\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)")
raise SystemExit(1 if kill else 0)
