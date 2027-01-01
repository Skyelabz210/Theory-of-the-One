#!/usr/bin/env python3
"""Lensing by the shell multiple, from the abrupt doubling to a gradual change: the sign of the displacement."""
import hashlib, sys, time
from concurrent.futures import ProcessPoolExecutor
from lens_lib import *
PRE = """PREREGISTERED (30 Dec 2026). LENSING, PART A: THE RECORD'S BEAM WITH A GRADUAL SHELL MULTIPLE.
Set-up of the record's section 26.5, unchanged: two open directions, weight 1/4, 121 x 141 sites, a beam sent along +x from x = 22, disc or
hill centred at x = 55 a distance b above the axis, intensity summed over windings on the screens x = 70, 85, 100. Only the multiples change.
phi(x,K) = (1/4)(four neighbours at K-c) + phi(x,K-c) - phi(x,K-2c), c = c(x). With an outer multiple c0 the run is c0 times longer in
windings and the pulse is the record's (1+z)^8 read at c0 samples per step, ((1-z^(2c0))/(1-z))^8. Positive = toward the region.
WHY THE SIGN SHOULD TURN (mine; written before the ladder). At a fixed frequency w the law is, exactly,
(four neighbours) - 4 phi = -16 sin^2(c w/2) phi: a still medium of index sin(c w/2)/sin(c0 w/2), about c/c0. Doubling is index 2: a disc of
index 2 is a strong lens, the light it takes in crosses over and is thrown wide, and what is left on the axis side is the shadow's edge.
A step 27 -> 28 is index 28/27: a weak push toward the slower side.
JUDGE. c0 = 1 with multiple 2 gives the record's -0.090, -0.451, -2.606 (seen in a first call of this program, before this text).
C1 (ladder). Disc of radius 7 at b = 9, multiple c0 + 1, for c0 = 1, 2, 3, 4, 6, 8, 12, 18, 27. Prediction: toward the disc on all three
   screens for every c0 >= 8. The c0 where the sign turns is reported, not predicted.
C2 (weak limit). displacement x c0 at 18 and at 27 agree to 15 per cent on every screen.
C3 (controls, exact). c = c0 everywhere: exactly 0. The disc mirrored below the axis: exactly the opposite.
C4 (opposite sign). A disc with multiple 26 in 27 moves the beam away on all three screens.
C5 (gradual hill, node P-index-1). c = 27 + floor(27/r), r the distance to the centre, at b = 9, 14, 18, 24, 30: toward on all three screens,
   and at x = 100 the displacement falls as b grows from 14 on. Reported: displacement x b.
C6 (pulse without its steady part, factor (1-z^c0)^2): the same signs as C1 at c0 = 1 and at c0 = 27.
KILL: the judge or C3 fails. A failed prediction is listed as failed."""
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time()
    LAD = (1, 2, 3, 4, 6, 8, 12, 18, 27); jobs = {}
    ex = ProcessPoolExecutor(4)
    import lensing_beam as me
    for c in reversed(LAD): jobs["lad", c] = ex.submit(me.job, "disc", c, c + 1, 9, "record")
    for b in (9, 14, 18, 24, 30): jobs["hill", b] = ex.submit(me.job, "hill", 27, 27, b, "record")
    jobs["ctl"] = ex.submit(me.job, "disc", 27, 27, 9, "record"); jobs["mir"] = ex.submit(me.job, "disc", 27, 28, -9, "record"); jobs["hmir"] = ex.submit(me.job, "hill", 27, 27, -14, "record"); jobs["fast"] = ex.submit(me.job, "disc", 27, 26, 9, "record")
    for c in (1, 27): jobs["dc", c] = ex.submit(me.job, "disc", c, c + 1, 9, "no steady part")
    R = {k: v.result() for k, v in jobs.items()}; row = lambda r, p=6: ", ".join(mil(x[0], p) for x in r); failed = []; kill = []
    def say(n, o, k=False):
        print(f"{n}: {o}"); 
        if not o: (kill if k else failed).append(n)
    say("judge: the record's three numbers", [mil(x[0]) for x in R["lad", 1]] == ["-0.090", "-0.451", "-2.606"], True)
    print("\n  c0 -> c0+1 | displacement at x = 70, 85, 100 (steps; + = toward)")
    for c in LAD: print(f"  {c:2d} -> {c+1:2d}   | {row(R['lad', c])}")
    say("C1 toward on all screens for c0 >= 8", all(x[0] > 0 for c in LAD if c >= 8 for x in R["lad", c]))
    print("displacement x c0 at 12, 18, 27:", [[mil(x[0] * c, 4) for x in R["lad", c]] for c in (12, 18, 27)])
    say("C2 weak limit to 15 per cent", all(abs(a[0] * 18 - b[0] * 27) <= Fr(15, 100) * abs(b[0] * 27) for a, b in zip(R["lad", 18], R["lad", 27])))
    say("C3 no disc: exactly zero", all(x[0] == 0 for x in R["ctl"]), True); say("C3 mirrored disc: exactly opposite", all(a[0] == -b[0] and a[1] == b[1] for a, b in zip(R["mir"], R["lad", 27])), True); say("C3 mirrored hill: exactly opposite", all(a[0] == -b[0] for a, b in zip(R["hmir"], R["hill", 14])), True)
    print("27 -> 26:", row(R["fast"])); say("C4 faster disc: away on all screens", all(x[0] < 0 for x in R["fast"]))
    print("\n  hill 27 + floor(27/r), b | displacement at x = 70, 85, 100 | displacement x b at x = 100 | intensity over no hill")
    for b in (9, 14, 18, 24, 30): print(f"  {b:2d} | {row(R['hill', b])} | {mil(R['hill', b][2][0] * b, 4)} | {[mil(x[1] / y[1]) for x, y in zip(R['hill', b], R['ctl'])]}")
    say("C5 hill: toward on all screens at every b", all(x[0] > 0 for b in (9, 14, 18, 24, 30) for x in R["hill", b])); say("C5 falls with b from 14 on at x = 100", R["hill", 14][2][0] > R["hill", 18][2][0] > R["hill", 24][2][0] > R["hill", 30][2][0])
    print("\nno steady part, 1 -> 2:", row(R["dc", 1]), "; 27 -> 28:", row(R["dc", 27])); say("C6 same signs as the record's pulse", all((a[0] > 0) == (b[0] > 0) for c in (1, 27) for a, b in zip(R["dc", c], R["lad", c])))
    print(f"\nclaims failed as written: {failed or 'none'}\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)"); raise SystemExit(1 if kill else 0)
def job(kind, c0, k, b, pk): return run((disc if kind == "disc" else hill)(c0, k, b), c0, kind=pk)
