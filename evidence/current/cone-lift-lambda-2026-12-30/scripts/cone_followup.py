#!/usr/bin/env python3
"""Follow-up to the misses F2, F3 and R2: the cube's own next image term, and a box whose walls the packet does not feel."""
import hashlib, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from math import comb
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). FOLLOW-UP TO THE FIRST CALLS.
What the first calls showed. (1) The background's own field in a cube is -|x|^2/(6 N^3); it had been taken off with the wrong sign, which doubled it.
A third cube gave it away: differences between cubes went as 1/N^3.7 where the next image term goes as 1/N^5. The sign is put right here and in
long_field.py. (2) The packet's two axes differed by 1 per cent because the box was 36 wide one way and 37 the other, and the packet, 17 wide at
offset 7, reaches the wall at 18, where the field folds back.
F5 with the next image term, order 4, taken off by its exact 1/N^5 scaling between cubes 73 and 97, a third cube not used to find it (side 61)
   has (61 minus result)/(73 minus result) = (73/61)^5 = 2.455 within 5 per cent at r = 4..10.
F6 the pull is an inverse square: 4 pi (r + 1/2)^2 x pull is within 3 per cent of 1 for r = 6..16 and the excess falls as 1/(r + 1/2)^2.
F7 in a box 60 x 62 x 73 the push at offset 7 is the same on the two axes to 1 part in 1000, and toward the source at 5, 7, 9, 11.
F8 the wide box's push at offset 7 is above the narrow box's: the wall held some back.
F9 push x offset / one-sided share at 5, 7, 9, 11: reported, not predicted.
KILL: energy or an exact control fails."""
S = 90; one = 1 << S; BIG = (60, 62, 73); LG = 40; D = 1 << 14
def cube(n):
    h = n // 2 + 1; w = np.array([1] + [2] * (h - 1), dtype=object); W = w[:, None, None] * w[None, :, None] * w[None, None, :]; V = n**3; up = list(range(1, h)) + [h - 1]; dn = [1] + list(range(h - 1))
    nb = lambda f: sum(f.take(up, a) + f.take(dn, a) for a in range(3)); dot = lambda a, b: int((W * a * b).sum()); x = np.zeros((h,) * 3, dtype=object); r = x + one; r[0, 0, 0] -= V * one; p = r.copy(); rr = dot(r, r)
    while True:
        Ap = 6 * p - nb(p); d = dot(p, Ap); x = x + p * rr // d; r = r - Ap * rr // d; r2 = dot(r, r)
        if max(abs(int(r.max())), abs(int(r.min()))) < 1 << 36: break
        p = r + p * r2 // rr; rr = r2
    return x - int((W * x).sum()) // V, V, n
def job(a):
    N, q, ax, b = a; h = pickle.load(open("wide.pkl", "rb"))[np.ix_(*[[min(i, n - i) for i in range(n)] for n in N])]; UN = 1 << LG; c = UN + q * h; W = [(D // 4 * UN ** 2) // (c * np.roll(c, -1, i)) for i in range(3)]
    def env(n, m): v = [0] * n; [v.__setitem__((m + j - 8) % n, comb(16, j)) for j in range(17)]; return np.array(v, dtype=object)
    car = [7, 5, 0, -5, -7, -5, 0, 5]; lx = [env(n, 0) for n in N]; lx[ax] = env(N[ax], b)
    A = np.array([comb(16, j) * car[(j - 8) % 8] if 0 <= j <= 16 else 0 for j in range(N[2])], dtype=object); A = np.roll(A, -24); B_ = A + np.roll(A, 1)
    xy = lx[0][:, None] * lx[1][None, :]; s0 = 2 * xy[:, :, None] * A[None, None, :]; s1 = D * (xy[:, :, None] * B_[None, None, :]); E = []; pz = None
    for K in range(67):
        if K % 33 == 0:
            dl = s1 - D * s0; E.append(Fr(int((dl * dl).sum()) + sum(int((W[i] * (np.roll(s1, -1, i) - s1) * (np.roll(s0, -1, i) - s0)).sum()) for i in range(3)), D**(2 * K + 2)))
            p = [Fr(int((s0 * np.roll(s1, -1, i) - s1 * np.roll(s0, -1, i)).sum()), D**(2 * K + 1)) for i in (ax, 2)]; pz = pz or p[1]
        if K == 66: break
        f = 0
        for i in range(3): g = W[i] * (np.roll(s1, -1, i) - s1); f = f + g - np.roll(g, 1, i)
        s0, s1 = s1, 2 * D * s1 - D * D * s0 + f
    return a, all(x == E[0] for x in E), (-1 if b >= 0 else 1) * p[0] / pz
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []; kill = []
    def say(n, o, k=False): print(f"{n}: {bool(o)}"); (kill if k else failed).extend([] if o else [n])
    show = lambda f, p=9: (lambda q: ("-" if q < 0 else "") + f"{abs(q) // 10**p}.{abs(q) % 10**p:0{p}d}")(round(Fr(f) * 10**p))
    with ProcessPoolExecutor(3) as ex: C = {c[2]: c for c in ex.map(cube, (97, 73, 61))}
    def G(n): g, V, _ = C[n]; return lambda x, y, z: Fr(int(g[x, y, z]), V * one) + Fr(x*x + y*y + z*z, 6 * V)
    G6, G7, G9 = G(61), G(73), G(97); k0 = (G9(0, 0, 0) - G7(0, 0, 0)) / (Fr(1, 97) - Fr(1, 73)); u = Fr(73**5, 97**5 - 73**5)
    def lim(x, y, z): a = G9(x, y, z) - k0 / 97; b = G7(x, y, z) - k0 / 73; return a + (a - b) * u
    pu = lambda g, r: g(r + 1, 0, 0) - g(r, 0, 0); PL = {r: pu(lim, r) for r in range(17)}; rat = {r: (pu(G6, r) - PL[r]) / (pu(G7, r) - PL[r]) for r in range(4, 11)}
    print("F5 (61 minus result)/(73 minus result), r = 4..10:", [show(v, 3) for v in rat.values()]); say("F5", all(abs(v / Fr(73**5, 61**5) - 1) <= Fr(5, 100) for v in rat.values()))
    d = pickle.load(open("fields.pkl", "rb")); UN = d["V"] << d["S"]; cp = lambda a, r: Fr(int(d["G"][tuple((r + 1) * (i == a) for i in range(3))]) - int(d["G"][tuple(r * (i == a) for i in range(3))]), UN); PI = Fr(103993, 33102); inv = {r: 4 * PI * Fr(2 * r + 1, 2)**2 for r in range(17)}
    print("  r | pull, long directions | x 4 pi (r+1/2)^2 | control's three axes x the same"); [print(f" {r:2d} | {show(PL[r])} | {show(inv[r] * PL[r], 5)} | " + ", ".join(show(inv[r] * cp(a, r), 5) for a in range(3))) for r in range(17)]
    ex_ = {r: (inv[r] * PL[r] - 1) * Fr(2 * r + 1, 2)**2 for r in range(6, 17)}; print("excess x (r+1/2)^2, r = 6..16:", [show(v, 4) for v in ex_.values()]); say("F6", all(abs(inv[r] * PL[r] - 1) <= Fr(3, 100) for r in range(6, 17)) and max(ex_.values()) <= Fr(12, 10) * min(ex_.values()))
    H = np.empty((31, 32, 37), dtype=object)
    for i in np.ndindex(H.shape): v = -lim(*i) * (1 << LG); H[i] = v.numerator // v.denominator
    pickle.dump(H, open("wide.pkl", "wb")); NAR = (36, 37, 73)
    J = [(BIG, 1, 0, 7), (BIG, 1, 1, 7), (BIG, 1, 0, 5), (BIG, 1, 0, 9), (BIG, 1, 0, 11), (BIG, 1, 0, -7), (BIG, 0, 0, 7), (NAR, 1, 0, 7)]
    with ProcessPoolExecutor(4) as ex: R = {r[0]: r[1:] for r in ex.map(job, J)}
    print("box | carries | axis | offset | push in millionths"); [print(f"  {a[0]} | {a[1]} | {a[2] + 1} | {a[3]:3d} | {show(R[a][1] * 10**6, 2)}") for a in J]
    L = R[J[0]][1]; x = R[J[1]][1] / L; say(f"F7 second axis over first {show(x, 6)}", abs(x - 1) <= Fr(1, 1000)); say("F7 toward", all(R[a][1] > 0 for a in J[:5])); x = L / R[J[7]][1]; say(f"F8 wide over narrow {show(x, 5)}", x > 1)
    sh = lambda b: Fr(sum(comb(16, j) ** 2 * ((b + j - 8 > 0) - (b + j - 8 < 0)) for j in range(17)), comb(32, 16)); print("F9 push / one-sided share, and that x offset, at 5, 7, 9, 11:", [(show(R[(BIG, 1, 0, b)][1] / sh(b) * 10**6, 0)[:-1], show(R[(BIG, 1, 0, b)][1] / sh(b) * b * 10**6, 0)[:-1]) for b in (5, 7, 9, 11)])
    say("exact controls", all(r[0] for r in R.values()) and R[J[6]][1] == 0 and R[J[5]][1] == L, True)
    print(f"\nclaims failed as written: {failed or 'none'}\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)")
    raise SystemExit(1 if kill else 0)
