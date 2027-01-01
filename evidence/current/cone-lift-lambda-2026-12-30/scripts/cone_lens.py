#!/usr/bin/env python3
"""Lensing on the cone lift with no hand-set strength: the multiple at a site is the shell's own plus the carry's field there, in windings."""
import hashlib, pickle, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from math import comb
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). LENSING ON THE CONE LIFT WITH THE STRENGTH READ FROM THE CARRY.
In the control the step between x and y had weight (1/4)(1 - a(h(x) + h(y))), h the source's potential, a = 1 set by hand.
Here: an edge step of shell c0 costs c0 windings, and one carry adds exactly 1 (S2 of the seated run). A winding field obeys L k = source with the
carry as source, one unit per wrap (record 26, T2a), so the carry's field h is already counted in windings. RULE R (mine): the multiple at x is
c(x) = c0 + h(x). The step between x and y then has weight (1/4) c0^2/(c(x) c(y)), exact, and no number is chosen: a is 1/c0, and c0 is the shell seated.
Same packet, same box, same measure as the control (push in millionths of the forward momentum, + = toward).
Fields: 'star' = the control's own; 'long' = the source on the lift's long directions (long_field.py).
R0 the control's +10,756.73 comes back from the control's field and weight.
R1 star field, shell 1, rule R: toward, and within 15 per cent of the control. So a = 1 was one carry on shell 1.
(Second call: the long field's background sign put right; nothing else changed.)
R2 long field, shell 1, b = 5, 7, 9, 11 on the first axis and 7 on the second: toward in all five; larger than R1 at b = 7 by 2 to 15 per cent
   (no background, no tide); the two axes agree to 1 part in 1000 (control: 2.2 per cent apart).
R3 shell 2 with one carry gives half the push of shell 1 within 15 per cent; shell 2 with two carries gives shell 1's push exactly.
R4 without the field: the carry kept at its own site alone (c = 2 there, 1 elsewhere) gives under a tenth of the push at b = 7.
R5 exact controls: energy the same whole number throughout; no carry, exactly 0; b = 0, exactly 0; mirror, exactly opposite.
KILL: R0 or R5 fails."""
N = (36, 37, 73); LG = 14; D = 1 << LG; STEPS = 66; Z0 = -16
def job(a):
    field, c0, q, ax, b = a; ix = np.ix_(*[[min(i, n - i) for i in range(n)] for n in N])
    if field in ("star", "old"): d = pickle.load(open("fields.pkl", "rb")); h = -d["G"][ix]; UN = d["V"] << d["S"]
    elif field == "long": d = pickle.load(open("long.pkl", "rb")); h = d["h"][ix]; UN = 1 << d["LG"]
    else: UN = 1; h = np.zeros(N, dtype=object); h[0, 0, 0] = 1
    if field == "old": W = [(D // 4) - (D // 4 * (h + np.roll(h, -1, i))) // UN for i in range(3)]
    else: c = c0 * UN + q * h; W = [(D // 4 * (c0 * UN) ** 2) // (c * np.roll(c, -1, i)) for i in range(3)]
    def env(n, m): v = [0] * n; [v.__setitem__((m + j - 8) % n, comb(16, j)) for j in range(17)]; return np.array(v, dtype=object)
    car = [7, 5, 0, -5, -7, -5, 0, 5]; lx = [env(n, 0) for n in N]
    if b: lx[ax] = env(N[ax], b)
    A = np.array([comb(16, j) * car[(j - 8) % 8] if 0 <= j <= 16 else 0 for j in range(N[2])], dtype=object); A = np.roll(A, Z0 - 8); B_ = A + np.roll(A, 1)
    xy = lx[0][:, None] * lx[1][None, :]; s0 = 2 * xy[:, :, None] * A[None, None, :]; s1 = D * (xy[:, :, None] * B_[None, None, :]); E = []; pz0 = None
    for K in range(STEPS + 1):
        if K % 11 == 0:
            dl = s1 - D * s0; en = int((dl * dl).sum()) + sum(int((W[i] * (np.roll(s1, -1, i) - s1) * (np.roll(s0, -1, i) - s0)).sum()) for i in range(3)); E.append(Fr(en, D**(2 * K + 2)))
            p = [Fr(int((s0 * np.roll(s1, -1, i) - s1 * np.roll(s0, -1, i)).sum()), D**(2 * K + 1)) for i in (ax, 2)]; pz0 = pz0 or p[1]
        if K == STEPS: break
        f = 0
        for i in range(3): g = W[i] * (np.roll(s1, -1, i) - s1); f = f + g - np.roll(g, 1, i)
        s0, s1 = s1, 2 * D * s1 - D * D * s0 + f
    return a, all(x == E[0] for x in E), (-1 if b >= 0 else 1) * p[0] / pz0, p[0] / pz0, p[1] / pz0
def ppm(f, p=2):
    v = Fr(f) * 10**6 * 10**p; q = v.numerator // v.denominator if f >= 0 else -((-v.numerator) // v.denominator); s = "-" if q < 0 else "+"; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []; kill = []
    J = [("old", 1, 1, 0, 7), ("star", 1, 1, 0, 7), ("star", 1, 1, 1, 7)] + [("long", 1, 1, 0, b) for b in (7, 5, 9, 11)] + [("long", 1, 1, 1, 7), ("long", 2, 1, 0, 7), ("long", 2, 2, 0, 7), ("long", 1, 0, 0, 7), ("long", 1, 1, 0, 0), ("long", 1, 1, 0, -7), ("site", 1, 1, 0, 7)]
    with ProcessPoolExecutor(4) as ex: R = {r[0]: r[1:] for r in ex.map(job, J)}
    def say(n, o, k=False): print(f"{n}: {bool(o)}"); (kill if k else failed).extend([] if o else [n])
    print("field | shell c0 | carries | axis | offset | push in millionths (+ = toward) | forward momentum kept")
    for a in J: print(f"  {a[0]:4s} | {a[1]} | {a[2]} | {N[a[3]]} | {a[4]:3d} | {ppm(R[a][1])} | {ppm(R[a][3] / 10**6, 6)}")
    P = lambda *a: R[a][1]; S1, L1 = P("star", 1, 1, 0, 7), P("long", 1, 1, 0, 7)
    say("R0 control back", ppm(P("old", 1, 1, 0, 7)) == "+10756.73", True)
    say(f"R1 rule R over the control: {ppm(S1 / P('old', 1, 1, 0, 7) / 10**6, 5)}", S1 > 0 and abs(S1 / P("old", 1, 1, 0, 7) - 1) <= Fr(15, 100))
    say("R2 toward in all five", all(R[a][1] > 0 for a in J[3:8])); say(f"R2 long over star: {ppm(L1 / S1 / 10**6, 5)}", Fr(102, 100) <= L1 / S1 <= Fr(115, 100)); x = P("long", 1, 1, 1, 7) / L1; say(f"R2 second axis over first: {ppm(x / 10**6, 6)} (star field: {ppm(P('star', 1, 1, 1, 7) / S1 / 10**6, 6)})", abs(x - 1) <= Fr(1, 1000))
    x = P("long", 2, 1, 0, 7) / L1; say(f"R3 shell 2, one carry, over shell 1: {ppm(x / 10**6, 5)}", abs(x - Fr(1, 2)) <= Fr(15, 200)); say("R3 shell 2, two carries = shell 1 exactly", P("long", 2, 2, 0, 7) == L1)
    x = P("site", 1, 1, 0, 7) / L1; say(f"R4 carry at its own site alone, over the field's push: {ppm(x / 10**6, 5)}", abs(x) < Fr(1, 10))
    say("R5 energy", all(r[0] for r in R.values()), True); say("R5 no carry: exactly 0", R["long", 1, 0, 0, 7][2] == 0, True); say("R5 offset 0: exactly 0", R["long", 1, 1, 0, 0][2] == 0, True); say("R5 mirror", R["long", 1, 1, 0, -7][2] == -R["long", 1, 1, 0, 7][2], True)
    print(f"\nclaims failed as written: {failed or 'none'}\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)")
    raise SystemExit(1 if kill else 0)
