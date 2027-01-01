#!/usr/bin/env python3
"""Lensing by a smooth weight on the star torus 36 x 37 x 73: the weight of every step is read off the exact potential of the unit source."""
import hashlib, pickle, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from math import comb
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). LENSING, PART B: A SMOOTH WEIGHT ON THE STAR TORUS 36 x 37 x 73.
Law: phi(K+1) - 2 phi(K) + phi(K-1) = sum over the six steps of w (phi(neighbour) - phi). With w = 1/4 everywhere this is the flat law of the record
in three directions. Here the step between x and y has w = (1/4)(1 - a (h(x) + h(y))), h = -G the certified potential of the unit source of
part B in units of one source, floored once to 1/2^14 when the weight table is written; everything after that is whole numbers. a is set by hand
(a = 1 unless said), as the record's node H1 says; the shape is the source's own. A wave packet runs along the 73 axis past the source at offset b
on the 36 axis or the 37 axis: binomial envelope of 17 sites in each direction, wavelength 8, from z = -16, for 66 steps.
THE MEASURE. P_e(K) = sum phi(K; x) phi(K+1; x+e) - phi(K+1; x) phi(K; x+e) is the momentum along the step e. On a uniform weight it is conserved
exactly for every step e, since a shifted solution is a solution; it counts all the light, so it does not depend on where a screen stands.
push = -(sign of b) P_e(end)/P_z(start), positive towards the source.
E1 energy: sum (phi(K+1)-phi(K))^2 + sum over steps w (step of phi(K+1)) (step of phi(K)) is the same whole number at every checked K.
E2 controls, exact: a = 0 gives push 0 at every K; b = 0 gives push 0; b -> -b gives the opposite.
E3 the packet is pushed towards the source at b = 5, 7, 9, 11 on the 36 axis and at 7 on the 37 axis.
E4 with the weight's sign reversed (a = -1, faster near the source) it is pushed away.
E5 half the strength gives half the push within 15 per cent (a = 1/2, b = 7).   E6 the push falls with b from 5 to 11.
E7 the push at b = 7 on the 36 axis and on the 37 axis agree to 5 per cent.   E8 the packet's mean position over |x| <= 17 has also moved towards the source at b = 7.
KILL: E1 or E2 fails. A failed prediction is listed as failed."""
N = (36, 37, 73); LG = 14; D = 1 << LG; STEPS = 66; Z0 = -16
def job(a):
    num, den, ax, b = a; t = time.time(); d = pickle.load(open("fields.pkl", "rb")); UN = d["V"] << d["S"]; G = d["G"]
    ix = np.ix_(*[[min(i, n - i) for i in range(n)] for n in N]); h = -G[ix]                           # full torus, units 1/UN
    W = [(D // 4) - (num * (D // 4) * (h + np.roll(h, -1, i))) // (den * UN) for i in range(3)]          # weight x 2^14 on the step x -> x + e_i
    def env(n, c): v = [0] * n; [v.__setitem__((c + j - 8) % n, comb(16, j)) for j in range(17)]; return np.array(v, dtype=object)
    car = [7, 5, 0, -5, -7, -5, 0, 5]; lx = [env(n, 0) for n in N]
    if b: lx[ax] = env(N[ax], b)
    A = np.array([comb(16, j) * car[(j - 8) % 8] if 0 <= j <= 16 else 0 for j in range(N[2])], dtype=object); A = np.roll(A, Z0 - 8); B_ = A + np.roll(A, 1)
    xy = lx[0][:, None] * lx[1][None, :]; s0 = 2 * xy[:, :, None] * A[None, None, :]; s1 = D * (xy[:, :, None] * B_[None, None, :])
    E = []; hist = []; pz0 = None
    for K in range(STEPS + 1):
        if K % 11 == 0:
            dl = s1 - D * s0; e = int((dl * dl).sum()) + sum(int((W[i] * (np.roll(s1, -1, i) - s1) * (np.roll(s0, -1, i) - s0)).sum()) for i in range(3)); E.append(Fr(e, D**(2 * K + 2)))
            p = [Fr(int((s0 * np.roll(s1, -1, i) - s1 * np.roll(s0, -1, i)).sum()), D**(2 * K + 1)) for i in (ax, 2)]; pz0 = pz0 or p[1]; hist.append(p[0] / pz0)
        if K == STEPS: break
        f = 0
        for i in range(3): g = W[i] * (np.roll(s0 * 0 + s1, -1, i) - s1); f = f + g - np.roll(g, 1, i)
        s0, s1 = s1, 2 * D * s1 - D * D * s0 + f
    dens = (s1 * s1).sum(axis=tuple(i for i in range(3) if i != ax)); n = N[ax]; pos = [(i if i <= 17 else i - n) for i in range(n)]
    sel = [(p, int(dens[i])) for i, p in enumerate(pos) if abs(p) <= 17]; mean = Fr(sum(p * v for p, v in sel), sum(v for _, v in sel))
    return a, all(x == E[0] for x in E), hist, mean, p[1] / pz0, (min(int(w.min()) for w in W), max(int(w.max()) for w in W))
def ppm(f, p=2):
    v = f * 10**6 * 10**p; q = v.numerator // v.denominator if f >= 0 else -((-v.numerator) // v.denominator); s = "-" if q < 0 else "+"; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []; kill = []
    J = [(1, 1, 0, 7), (1, 1, 0, 5), (1, 1, 0, 9), (1, 1, 0, 11), (1, 1, 1, 7), (0, 1, 0, 7), (1, 1, 0, 0), (1, 1, 0, -7), (-1, 1, 0, 7), (1, 2, 0, 7)]
    with ProcessPoolExecutor(4) as ex: R = {r[0]: r[1:] for r in ex.map(job, J)}
    def say(n, o, k=False): print(f"{n}: {o}"); (kill if k else failed).extend([] if o else [n])
    push = lambda a: (-1 if a[3] > 0 else 1) * R[a][1][-1]
    print("  a | axis | b | push at steps 0, 11, 22, ..., 66 in millionths of the forward momentum (+ = toward) | mean position | forward momentum kept | least and greatest weight x 2^14")
    for a in J: s = -1 if a[3] >= 0 else 1; print(f"  {Fr(a[0], a[1])} | {N[a[2]]} | {a[3]:3d} | " + ", ".join(ppm(s * x) for x in R[a][1]) + f" | {ppm(R[a][2] / 10**6, 6)} | {ppm(R[a][3] / 10**6, 6)} | {R[a][4]}")
    m = (1, 1, 0, 7); say("E1 energy the same whole number at 7 checks in every run", all(r[0] for r in R.values()), True)
    say("E2 uniform weight: exactly 0", all(x == 0 for x in R[0, 1, 0, 7][1]), True); say("E2 b = 0: exactly 0", all(x == 0 for x in R[1, 1, 0, 0][1]), True); say("E2 mirror: exactly opposite", all(x == -y for x, y in zip(R[m][1], R[1, 1, 0, -7][1])) and R[m][2] == -R[1, 1, 0, -7][2], True)
    say("E3 toward the source in all five", all(push(a) > 0 for a in J[:5])); say("E4 reversed weight: away", push((-1, 1, 0, 7)) < 0)
    q = push((1, 2, 0, 7)) / push(m); say(f"E5 half strength gives {ppm(q / 10**6, 4)} of the push", abs(q - Fr(1, 2)) <= Fr(15, 200)); say("E6 falls with b", push((1, 1, 0, 5)) > push(m) > push((1, 1, 0, 9)) > push((1, 1, 0, 11)))
    q = push((1, 1, 1, 7)) / push(m); say(f"E7 axis 37 over axis 36 = {ppm(q / 10**6, 4)}", abs(q - 1) <= Fr(5, 100)); say("E8 mean position moved toward against the uniform run", R[m][2] < R[0, 1, 0, 7][2])
    print("push x b at b = 5, 7, 9, 11:", [ppm(push((1, 1, 0, b)) * b) for b in (5, 7, 9, 11)])
    print(f"\nclaims failed as written: {failed or 'none'}\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)"); raise SystemExit(1 if kill else 0)
