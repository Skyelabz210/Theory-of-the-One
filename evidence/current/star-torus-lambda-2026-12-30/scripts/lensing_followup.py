#!/usr/bin/env python3
"""Lensing part B, follow-up: why the push peaks at b = 7, and what the hill of part A does to all of the light."""
import hashlib, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from math import comb, isqrt
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). LENSING, FOLLOW-UP TO PART B.
Two failures to explain: E6 (the push did not fall from b = 5 to 7) and C5 (the hill at b = 24 and 30 moved the beam away on the screen x = 100).
H1 (E6, mine): the packet is as wide as the offset when it passes, so part of it goes by on the far side of the source and is pushed back. Let far(b) be the share of
   the packet's square on the other side of the source at step 33, on the uniform weight. Then push/(1 - 2 far) falls with b over b = 5, 7, 9, 11.
H2 (C5, mine): a screen counts only the light that reaches it. In the same two open directions, 121 x 141 sites closed into a torus, with the hill
   c = 27 + floor(27/r) read as the weight (1/4)(27/c)^2 (its index by the exact frequency form), a packet of wavelength 8 sent from x = 22 for 160 steps is pushed
   towards the hill at every b = 9, 14, 18, 24, 30, counted by the exact momentum of all its light. Energy exact; b = 0 exactly 0."""
D = 1 << 14
def hill(b):
    NX, NY = 121, 141; YC = 70
    w = np.array([[int((D // 4) * 27 * 27 // (27 + isqrt(729 // max(1, (x - 55)**2 + (y - YC - b)**2)))**2) for y in range(NY)] for x in range(NX)], dtype=object)
    W = [(w + np.roll(w, -1, i)) // 2 for i in range(2)]; car = [7, 5, 0, -5, -7, -5, 0, 5]
    A = np.array([comb(16, j) * car[(j - 8) % 8] if j <= 16 else 0 for j in range(NX)], dtype=object); A = np.roll(A, 22 - 8); Y = np.array([comb(16, y - YC + 8) if abs(y - YC) <= 8 else 0 for y in range(NY)], dtype=object)
    s0 = 2 * A[:, None] * Y[None, :]; s1 = D * (A + np.roll(A, 1))[:, None] * Y[None, :]; E = []; h = []; pz = None
    for K in range(161):
        if K % 40 == 0:
            dl = s1 - D * s0; e = int((dl * dl).sum()) + sum(int((W[i] * (np.roll(s1, -1, i) - s1) * (np.roll(s0, -1, i) - s0)).sum()) for i in range(2)); E.append(Fr(e, D**(2*K+2)))
            p = [Fr(int((s0 * np.roll(s1, -1, i) - s1 * np.roll(s0, -1, i)).sum()), D**(2*K+1)) for i in (1, 0)]; pz = pz or p[1]; h.append(p[0] / pz)
        f = 0
        for i in range(2): g = W[i] * (np.roll(s1, -1, i) - s1); f = f + g - np.roll(g, 1, i)
        s0, s1 = s1, 2 * D * s1 - D * D * s0 + f
    return b, all(x == E[0] for x in E), h
def far(b):
    n = 36; N = (36, 37, 73); car = [7, 5, 0, -5, -7, -5, 0, 5]
    env = lambda n, c: np.array([comb(16, (j - c + 8) % n) if (j - c + 8) % n <= 16 else 0 for j in range(n)], dtype=object)
    A = np.roll(np.array([comb(16, j) * car[(j - 8) % 8] if j <= 16 else 0 for j in range(73)], dtype=object), -24); xy = env(36, b)[:, None] * env(37, 0)[None, :]
    s0 = 2 * xy[:, :, None] * A[None, None, :]; s1 = 4 * xy[:, :, None] * (A + np.roll(A, 1))[None, None, :]
    for K in range(33):
        f = -6 * s1
        for i in range(3): f = f + np.roll(s1, 1, i) + np.roll(s1, -1, i)
        s0, s1 = s1, 8 * s1 - 16 * s0 + f
    d = (s1 * s1).sum(axis=(1, 2)); return Fr(sum(int(d[i]) for i in range(19, 36)), sum(int(x) for x in d) - int(d[0]) - int(d[18]))
def job(a): return a, (hill if a[0] == "hill" else far)(a[1])
def ppm(f, p=2):
    v = f * 10**6 * 10**p; q = v.numerator // v.denominator if f >= 0 else -((-v.numerator) // v.denominator); s = "-" if q < 0 else "+"; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []
    J = [("hill", b) for b in (9, 14, 18, 24, 30, 0)] + [("far", b) for b in (5, 7, 9, 11)]
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(job, J))
    push = {5: 953442, 7: 1075673, 9: 1043591, 11: 893907}         # hundredths of a millionth, the printed exact floors of part B
    line = {b: Fr(push[b], 10**8) / (1 - 2 * R["far", b]) for b in push}
    for b in push: print(f"H1 b = {b:2d}: far side {ppm(R['far', b] / 10**6, 4)}; push {push[b] // 100}; push/(1 - 2 far) {ppm(line[b])}")
    o = line[5] > line[7] > line[9] > line[11]; print("H1:", o); failed += [] if o else ["H1"]
    for b in (9, 14, 18, 24, 30): print(f"H2 b = {b:2d}: push toward the hill at steps 0, 40, 80, 120, 160 in millionths: {', '.join(ppm(x) for x in R['hill', b][2])}; energy exact {R['hill', b][1]}")
    print("H2 b = 0 exactly 0:", all(x == 0 for x in R["hill", 0][2])); o = all(R["hill", b][2][-1] > 0 and R["hill", b][1] for b in (9, 14, 18, 24, 30)) and all(x == 0 for x in R["hill", 0][2]); print("H2:", o); failed += [] if o else ["H2"]
    print("\nclaims failed as written:", failed or "none", f"  ({int(time.time()-t0)} s)")
