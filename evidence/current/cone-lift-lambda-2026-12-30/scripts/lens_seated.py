#!/usr/bin/env python3
"""The control's beam, seated: every site a phase address, every delay a winding read off that site's own shell through both composite flanks."""
import hashlib, subprocess, time, os
from concurrent.futures import ThreadPoolExecutor
from lens_lib import *
import lens_lib
PRE = """PREREGISTERED (30 Dec 2026). THE BEAM SEATED ON THE CONE LIFT.
Control: the beam of the star-torus record (record section 26.5's set-up; its site multiples and windings were plain grid numbers).
Here a site is the phase address g = x*141 + y < 30030, and a time index is a winding: the source is X = g + M(K+1). A site whose multiple is c
reads on the shell cM: trays g, 5(cM-1), 13(cM+1). The law looks back c and 2c windings; those two sources are made by stepping all trays, and
the history is looked up at the winding READ from them, by both flanks, never at a loop count.
WHERE THE MULTIPLE COMES FROM. An edge step of shell cM costs c windings, and c + 1 when it crosses the wrap (record G5: 8 and 9). So a site that
holds one carry is a site of multiple c + 1, and the size of the change is not set by hand: 1 -> 2 on shell 1, 27 -> 28 on shell 27.
S1 every read exact, both flanks agree, no lane lock broken; the displacements and intensities are the same exact fractions as the control's for
   1 -> 2, 2 -> 3, 8 -> 9, 27 -> 28, 27 -> 26 and for the mirrored 27 -> 28.
S2 the edge step: on 30030 phases, c = 1, 2, 8, 27, the winding read gains c away from the wrap and c + 1 at it.
S0 the instance contract (AGENTS.md), before any data: on every shell multiple the beams use and the reader shell 64, the standard sisters 260,
   365, 584, 819, 242 beside the two seated flanks pass the coverage gate, and T05, T08b, O8 and T03f pass.
S3 mutant: the read with multiplier c + 1 in place of c is refused. A winding read that names no time in the history moves nothing and is counted;
   with the true multiplier there are none. Mutant 2: both flanks spliced in from the same site one event later (equal residue agreement) are
   refused at the binding gate: every reading carries its source and event, and the read checks them before the numbers.
KILL: any of them fails."""
print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); kill = []
M = 30030; here = os.path.dirname(os.path.abspath(__file__)); real = subprocess.run
def seated(cm, c0):
    log = []
    p = pulse(c0); cs = min(cm(x, y - NY // 2) for x in range(NX) for y in range(NY))
    inp = f"{NX} {NY} {cs} {200*c0} {len(SCREENS)} {' '.join(map(str, SCREENS))}\n" + " ".join(str(cm(x, y - NY // 2)) for x in range(NX) for y in range(NY)) + f"\n{XS} {WB} {len(p)} " + " ".join(map(str, p)) + "\n"
    r = subprocess.run([os.path.join(here, "lens_seat")], input=inp, capture_output=True, text=True, check=True); return r.stdout, tuple(map(int, r.stderr.split())), inp
def parse(txt):
    out = txt.split("\n"); over, nm = map(int, out[0].split()); assert over == 0; res = []; it = iter(out[1:])
    for _ in SCREENS:
        s0 = s1 = 0
        for n in range(nm + 1): a, b = next(it).split(); b = int(b, 16); b -= (b >> 1279) << 1280; w = 16**(nm - n); s0 += int(a, 16) * w; s1 += b * w
        res.append((Fr(s1, s0), Fr(s0, 16**nm)))
    return res
J = [(1, 2, 9), (2, 3, 9), (8, 9, 9), (27, 28, 9), (27, 26, 9), (27, 28, -9)]
from contract_preflight import Contract
shells = sorted({disc(*j)(x, y - NY // 2) for j in J for x in range(NX) for y in range(NY)} | {64})
CT = Contract("the seated beams, every shell multiple they use", shells)
def job(j): cm = disc(*j); a = run(cm, j[0]); o, (n, bad, _, _, skip, nb), _ = seated(cm, j[0]); return a == parse(o), a, n, bad + skip + nb
with ThreadPoolExecutor(4) as ex: R = list(ex.map(job, J))
print("outside -> inside, offset | displacement at x = 70, 85, 100 | same exact fractions as the control | winding reads | refused"); tot = 0
for j, (eq, a, n, bad) in zip(J, R):
    print(f"  {j[0]:2d} -> {j[1]:2d}, {j[2]:3d} | {', '.join(mil(x[0], 6) for x in a)} | {eq} | {n:,} | {bad}"); tot += n
    if not eq or bad: kill.append(("S1", j))
print("reads in all:", f"{tot:,}")
ok = 0
for c in (1, 2, 8, 27):
    lo, up = 64 * M - 1, 64 * M + 1
    for g in range(M):
        X = g + M * 5; t = [X % M, X % (5 * lo), X % (13 * up)]; s = c * M + 1; u = [(t[0] + s) % M, (t[1] + s) % (5 * lo), (t[2] + s) % (13 * up)]
        rd = lambda v: (64 * (v[1] - v[0]) % lo, 64 * (v[0] - v[2]) % up); a, b = rd(t), rd(u); ok += a[0] == a[1] and b[0] == b[1] and b[0] - a[0] == c + (g == M - 1)
print("S2 edge step gains c, and c + 1 at the wrap:", ok, "of", 4 * M); kill += [] if ok == 4 * M else ["S2"]
for j in ((1, 2, 9), (27, 28, 9)):
    _, _, inp = seated(disc(*j), j[0]); r = real([os.path.join(here, "lens_seat"), "1"], input=inp, capture_output=True, text=True); n, bad, cur, wrong, skip, nb = map(int, r.stderr.split())
    print(f"S3 mutant multiplier c + 1 on {j[0]} -> {j[1]}: the site's own winding misread or refused at {wrong:,} of {cur:,}; delayed reads naming no time in the history, moved nothing: {skip:,}"); kill += [] if wrong == cur else ["S3"]
    r = real([os.path.join(here, "lens_seat"), "2"], input=inp, capture_output=True, text=True); n, bad, cur, wrong, skip, nb = map(int, r.stderr.split())
    print(f"S3 mutant 2 on {j[0]} -> {j[1]}: flanks from one event later refused at the binding gate {nb:,} times; the site's own winding refused at {wrong:,} of {cur:,}"); kill += [] if wrong == cur == nb else ["S3 binding"]
print(f"\nKILL conditions hit: {len(kill)} {kill}   ({int(time.time()-t0)} s)")
raise SystemExit(1 if kill else 0)
