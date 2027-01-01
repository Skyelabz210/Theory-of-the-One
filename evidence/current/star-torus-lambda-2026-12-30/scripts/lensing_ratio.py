#!/usr/bin/env python3
"""Lensing part A, follow-up: is it the abruptness or the size of the step that turned the record's beam away?"""
import hashlib, time
from concurrent.futures import ProcessPoolExecutor
from lens_lib import *
PRE = """PREREGISTERED (30 Dec 2026). LENSING, FOLLOW-UP TO PART A. Same beam, same disc (radius 7, b = 9).
Seen before this text: the ladder c0 -> c0+1 turns towards the disc already at 2 -> 3 and stays there to 27 -> 28; only 1 -> 2 goes away.
D1 (the ratio decides, not the step count). By the exact frequency form the disc's index depends on the ratio at low frequency. Prediction: ratio 2
   goes away at 4 -> 8 and 8 -> 16 on every screen, as 1 -> 2 did; ratio 3/2 comes in at 4 -> 6 and 8 -> 12 on every screen, as 2 -> 3 did.
D2 (where it turns). c0 = 12, inner multiple 13..24 and 30, 36: the ratio at which each screen changes sign is reported.
D3 (gradual rise to the same doubling). c = 12 + floor(12 (R - r)/R) inside radius R, 24 at the centre: prediction, toward on every screen at R = 7 and
   at R = 14, although its centre is a full doubling.
Mutant: D3's hill with its centre on the axis (b = 0) must give exactly 0."""
def ramp(c0, R, b, xc=55):
    def f(x, y):                                     # floor(c0 (R - r)/R) with r = sqrt(n), exact: largest j with (c0 R - j R)^2 >= c0^2 n
        n = (x - xc)**2 + (y - b)**2
        if n >= R * R: return c0
        j = 0
        while j < c0 and (c0 - j - 1)**2 * R * R >= c0 * c0 * n: j += 1
        return c0 + j
    return f
def job(a):
    k, c0, z, b = a; return a, run(ramp(c0, z, b) if k == "ramp" else disc(c0, z, b), c0)
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []
    J = [("disc", c, m, 9) for c, m in ((4, 8), (8, 16), (4, 6), (8, 12))] + [("disc", 12, m, 9) for m in list(range(13, 25)) + [30, 36]] + [("ramp", 12, 7, 9), ("ramp", 12, 14, 9), ("ramp", 12, 14, 0)]
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(job, J))
    row = lambda r: ", ".join(mil(x[0], 6) for x in r)
    def say(n, o): print(f"{n}: {o}"); failed.extend([] if o else [n])
    print("disc, outer -> inner | displacement at x = 70, 85, 100 (+ = toward)")
    for a in J:
        if a[0] == "disc": print(f"  {a[1]:2d} -> {a[2]:2d} (ratio {Fr(a[2], a[1])}) | {row(R[a])}")
    say("D1 ratio 2 away on every screen", all(x[0] < 0 for a in J[:2] for x in R[a])); say("D1 ratio 3/2 toward on every screen", all(x[0] > 0 for a in J[2:4] for x in R[a]))
    for i, s in enumerate(SCREENS): print(f"D2 screen x = {s}: toward for inner multiples", [m for m in list(range(13, 25)) + [30, 36] if R["disc", 12, m, 9][i][0] > 0], "; away for", [m for m in list(range(13, 25)) + [30, 36] if R["disc", 12, m, 9][i][0] < 0])
    for z in (7, 14): print(f"gradual rise to 24 inside radius {z}: {row(R['ramp', 12, z, 9])}")
    say("D3 gradual rise toward on every screen", all(x[0] > 0 for z in (7, 14) for x in R["ramp", 12, z, 9])); say("mutant on the axis exactly 0", all(x[0] == 0 for x in R["ramp", 12, 14, 0]))
    print("\nclaims failed as written:", failed or "none", f"  ({int(time.time()-t0)} s)")
