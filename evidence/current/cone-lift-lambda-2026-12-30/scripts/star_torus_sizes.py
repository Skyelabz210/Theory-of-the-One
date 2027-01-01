#!/usr/bin/env python3
"""Einstein's lambda on the star torus 36 x 37 x 73, part B: the sizes, by a whole-number certificate.
No cosine, no pi and no mode sum enter the potentials: a candidate field in whole numbers is judged by its own residual."""
import hashlib, time, sys
from fractions import Fraction as Fr
from math import isqrt
import numpy as np

PRE = """PREREGISTERED (30 Dec 2026). EINSTEIN'S LAMBDA ON THE STAR TORUS 36 x 37 x 73, PART B: THE SIZES.
Setting as in part A: L = neighbours - 6, lambda = 1/V, (L - lambda) phi = delta_0, L G = delta_0 - 1/V, sum G = 0, psi = phi + 1.
The pull at r on an axis is F(r) = field(r+1) - field(r), towards the source when positive.
ROUTE (the judge, outside the CRAM path). A candidate field is a table of whole numbers over a fixed scale. Its residual is
computed exactly in whole numbers. Two bounds turn the residual into a proved distance from the true field:
  phi: at the site where the error is largest L(error) <= 0, so |error| <= V max|residual| (lambda = 1/V).
  G:   the lowest level of the torus is the lowest level of the ring of 73, and 1/level <= sum of 1/levels = (73^2-1)/12 = 444
       (the ring's own closed form at the source). So |error| <= 444 sqrt(V) max|residual| <= 444 x 312 max|residual|.
The candidate comes from conjugate gradients in whole numbers; how it was found does not matter to the certificate.
The same 444 gives 1/V < 1/444 <= lowest level, so L_+ - 1/V has exactly one negative direction (the constant) on this torus.
B0 (judge first). The record's printed pulls of 29 Dec (section 32.5, another route: sums over modes) for r = 0..16 on the three axes
   lie within one unit of the ninth decimal of these; the certified face pulls add up to 1 - (2r+1)^3/V within the certificate, r = 1..17.
B1 (directional pull, could fail; the numbers are mine, from one record value). Let S36, S37, S73 be the flux through the two faces of the
   cube of half-side r across each axis. The two fields of exchanged axes share the source, so their difference is a source-free tide:
   near the source it is a multiple of x^2 - y^2 and its flux grows with the box's volume. From the record's first step alone,
   t = F73(0) - F36(0) = 0.000006158, so (S73 - S36)/(|B|/V) should be 2 t V = 1.198 at small r.
   B1a S36 < S37 < S73 at every r = 1..17.   B1b (S73 - S36)/(|B|/V) stays within 3 per cent of its r = 1 value for r = 1..8.
   B1c the long axis first carries more than half of the pull at r = 13.   B1d S36 is still positive at r = 17.
B2 (isotropy). On all sites of the cube 0..17 with the same distance squared d^2, spread = (largest - smallest potential) x 4 pi d.
   B2a at d = 3, 5, 7, 9 it is below 6 per cent; B2b it falls from d = 3 to d = 5 (the lattice) and rises from d = 9 to d = 15 (the tide).
B3 (phi against G by distance, mine). gap(r) = F of G - F of phi. B3a gap(r) > 0 on all three axes for r = 0..16.
   B3b gap(0) is within 10 per cent of lambda/(8 pi) and gap(r) falls with r on every axis.  B3c the gap is the same on the three axes to
   5 per cent at r = 0..3. Reported: gap as parts per million of the pull, and phi - psi's flux defect lambda sum_B psi.
B4 (which sign of c is one-signed here). The number of positive and negative levels of L + c for c = 1..13, by cosines enclosed in
   whole numbers. Prediction: both signs for c = 1..11, all positive from c = 12 on, where the ring turned at c = 4.
MUTANTS: the candidate with one whole-number unit x 10^12 added at one site must lose its certificate; the exchange 36 <-> 73 of the
   record's pulls must miss B0. KILL: B0 fails, a certificate wider than 10^-20, or a passing mutant. A failed B-claim is listed as failed."""
print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n")
t0 = time.time(); kill = []; failed = []
N = (36, 37, 73); V = 97236; S = 150; U = 1 << S; UNIT = V * U            # a field value f is stored as f * V * 2^S
H = tuple(n // 2 + 1 for n in N)
W = np.ones(H, dtype=object)
for ax, n in enumerate(N):
    m = np.array([1 if (t == 0 or 2 * t == n) else 2 for t in range(H[ax])], dtype=object); sh = [1] * 3; sh[ax] = H[ax]; W = W * m.reshape(sh)
def nbsum(f):
    out = np.zeros(H, dtype=object)
    for ax, n in enumerate(N):
        up = np.concatenate([f.take(range(1, H[ax]), ax), f.take([H[ax] - 2 if n % 2 == 0 else H[ax] - 1], ax)], ax)
        dn = np.concatenate([f.take([1], ax), f.take(range(0, H[ax] - 1), ax)], ax); out = out + up + dn
    return out
dot = lambda a, b: int((W * a * b).sum())
def solve(rhs, screened):                 # A = -L + (1/V if screened): A f = rhs, whole-number conjugate gradients
    def A(f): return 6 * f - nbsum(f) + (f // V if screened else 0)
    x = np.zeros(H, dtype=object); r = rhs.copy(); p = r.copy(); rr = dot(r, r); it = 0
    while it < 1600:
        Ap = A(p); den = dot(p, Ap); x = x + (p * rr) // den; r = r - (Ap * rr) // den; r2 = dot(r, r); it += 1
        if it % 25 == 0 and max(abs(int(r.max())), abs(int(r.min()))) < 1 << 45: break
        p = r + (p * r2) // rr; rr = r2
    return x, it
src = np.zeros(H, dtype=object); src[0, 0, 0] = 1
def cert_phi(f):                          # V (L f) - f = V delta, all times UNIT
    res = V * (nbsum(f) - 6 * f) - f - V * UNIT * src; return Fr(max(abs(int(res.max())), abs(int(res.min()))), UNIT)      # = V * max|residual|
def cert_G(f):
    res = nbsum(f) - 6 * f - UNIT * src + U; m = max(abs(int(res.max())), abs(int(res.min())))
    return Fr(444 * (isqrt(V) + 1) * m, UNIT) + Fr(abs(int((W * f).sum())), V * UNIT)
fp, i1 = solve(-UNIT * src, True); 
fg, i2 = solve(U - UNIT * src, False); fg = fg - int((W * fg).sum()) // V
eP, eG = cert_phi(fp), cert_G(fg)
sz = lambda e: f"1 part in 10^{len(str(e.denominator // max(e.numerator, 1))) - 1}"
print(f"distinct sites {H[0]*H[1]*H[2]} standing for {int(W.sum())}; conjugate-gradient rounds {i1} and {i2}; certified distance from the true field: phi {sz(eP)}, G {sz(eG)}   ({int(time.time()-t0)} s)")
if eP > Fr(1, 10**20) or eG > Fr(1, 10**20): kill.append("certificate")
bad = fg.copy(); bad[5, 5, 5] += 10**12 * (1 << 60); mb = cert_G(bad); print("mutant, one site moved by 10^12 x 2^60 units: certificate falls to", sz(mb)); 
if mb < eG * 1000: kill.append("mutant certificate")
D = lambda x: x if isinstance(x, Fr) else Fr(x, UNIT)
def show(fr, p=9):
    v = fr.numerator * 10**p; q = (2 * v + fr.denominator) // (2 * fr.denominator); s = "-" if q < 0 else ""; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
axis = lambda f, ax, r: int(f[tuple(min(r % N[ax], N[ax] - r % N[ax]) if i == ax else 0 for i in range(3))])
pull = lambda f, ax, r: D(axis(f, ax, r + 1) - axis(f, ax, r))
print("G at the source:", show(D(int(fg[0,0,0])), 24), "; phi at the source:", show(D(int(fp[0,0,0])), 24), "; psi at the source:", show(D(int(fp[0,0,0])) + 1, 24))

rec = """0.166662768 0.166663162 0.166668926
0.043163293 0.043164480 0.043181780
0.015324494 0.015326480 0.015355343
0.007228418 0.007231216 0.007271689
0.004151508 0.004155139 0.004207293
0.002691283 0.002695774 0.002759712
0.001879980 0.001885369 0.001961232
0.001378081 0.001384418 0.001472396
0.001042993 0.001050342 0.001150688
0.000805955 0.000814399 0.000927444
0.000630229 0.000639876 0.000766047
0.000494606 0.000505591 0.000645438
0.000386055 0.000398552 0.000552777
0.000296142 0.000310372 0.000479865
0.000219129 0.000235375 0.000421263
0.000150918 0.000169540 0.000373246
0.000088416 0.000109877 0.000333199"""
rec = [[Fr(int(x.replace(".", "")), 10**9) for x in l.split()] for l in rec.split("\n")]
okr = sum(abs(pull(fg, a, r) - rec[r][a]) <= Fr(1, 10**9) for r in range(17) for a in range(3)); mur = sum(abs(pull(fg, 2 - a, r) - rec[r][a]) <= Fr(1, 10**9) for r in range(17) for a in range(3))
def face(f, ax, r):                        # flux through both faces of the cube of half-side r across axis ax, as an exact number over UNIT
    ot = [i for i in range(3) if i != ax]; tot = 0
    for u in range(-r, r + 1):
        for v in range(-r, r + 1):
            a = [0] * 3; a[ot[0]] = abs(u); a[ot[1]] = abs(v); b = list(a); a[ax] = r; b[ax] = min(r + 1, N[ax] - r - 1); tot += int(f[tuple(b)]) - int(f[tuple(a)])
    return 2 * tot
FG = {r: [face(fg, a, r) for a in range(3)] for r in range(0, 18)}; FP = {r: [face(fp, a, r) for a in range(3)] for r in range(0, 18)}
okf = sum(abs(D(sum(FG[r])) - (1 - Fr((2*r+1)**3, V))) <= 12 * (2*r+1)**2 * eG for r in range(1, 18))
print(f"\n== B0 ==\nrecord's printed pulls met to one unit of the ninth decimal: {okr} of 51 (mutant, axes 36 and 73 exchanged: {mur}); face pulls add up to 1 - (2r+1)^3/V: {okf} of 17")
if okr != 51 or okf != 17 or mur > 25: kill.append("B0")

print("\n== B1 directional pull ==\n  r | |B|/V    | S36       | S37       | S73       | share of 73 | (S73-S36)/(|B|/V) | (S73-S37)/(|B|/V) | total")
a1 = a4 = True; base = None; b_ok = True; first = None
for r in range(0, 18):
    s = [D(x) for x in FG[r]]; b = Fr((2*r+1)**3, V); t = sum(s); c = (s[2] - s[0]) / b; c2 = (s[2] - s[1]) / b
    if r == 1: base = c
    if r >= 1: a1 &= s[0] < s[1] < s[2]
    if 1 <= r <= 8: b_ok &= abs(c - base) <= Fr(3, 100) * base
    if first is None and 2 * s[2] > t: first = r
    print(f" {r:2d} | {show(b,6)} | {show(s[0],7)} | {show(s[1],7)} | {show(s[2],7)} | {show(s[2]/t,6)}    | {show(c,6)}          | {show(c2,6)}          | {show(t,7)}")
res = [("B1a S36 < S37 < S73 for r = 1..17", a1), ("B1b within 3 per cent for r = 1..8", b_ok), (f"B1c first r where the 73 axis carries more than half: {first} (predicted 13)", first == 13), ("B1d S36 > 0 at r = 17", FG[17][0] > 0)]
for n, o in res:
    print(n + ":", o); failed += [] if o else [n]

# pi between 333/106 and 355/113 is too coarse only beyond 5 decimals; a tighter pair is used
PIL, PIH = Fr(103993, 33102), Fr(104348, 33215)
print("\n== B2 same distance, different direction ==")
from collections import defaultdict
sh = defaultdict(list)
for x in range(18):
    for y in range(18):
        for z in range(18): sh[x*x + y*y + z*z].append((x, y, z))
sp = {}
for d in (3, 5, 7, 9, 11, 13, 15, 17):
    pts = sh[d*d]; vals = [(int(fg[p]), p) for p in pts]; lo, hi = min(vals), max(vals); s = D(hi[0] - lo[0]) * 4 * PIH * d; sp[d] = s
    trip = defaultdict(list)
    for v, p in vals: trip[tuple(sorted(p))].append(v)
    tide = max(D(max(v) - min(v)) for v in trip.values()) * 4 * PIH * d; mean = [Fr(sum(v), len(v) * UNIT) for v in trip.values()]; lat = (max(mean) - min(mean)) * 4 * PIH * d
    print(f"  d = {d:2d}: {len(pts):2d} sites, {len(trip)} shapes; spread {show(s,6)} (weakest-held at {hi[1]}, deepest at {lo[1]}); from exchanging axes {show(tide,6)}; between shapes {show(lat,6)}")
for n, o in (("B2a below 6 per cent at d = 3, 5, 7, 9", all(sp[d] < Fr(6, 100) for d in (3, 5, 7, 9))), ("B2b falls 3 to 5 and rises 9 to 15", sp[5] < sp[3] and sp[9] < sp[11] < sp[13] < sp[15])):
    print(n + ":", o); failed += [] if o else [n]

print("\n== B3 phi against G by distance ==\n  r | gap x V on 36 | 37 | 73 | gap in parts per million of the pull on 36 | 37 | 73 | flux of phi minus flux of G out of the cube, x V")
g = [[pull(fg, a, r) - pull(fp, a, r) for a in range(3)] for r in range(18)]; tol = 4 * (eP + eG)
for r in range(17): print(f" {r:2d} | " + " | ".join(show(x * V, 6) for x in g[r]) + " | " + " | ".join(show(g[r][a] / pull(fg, a, r) * 10**6, 1) for a in range(3)) + " | " + show((D(sum(FP[r])) - D(sum(FG[r]))) * V, 5))
lim = 1 / (8 * PIL); print("1/(8 pi) =", show(lim, 6))
c1 = all(x > tol for r in range(17) for x in g[r]); c2 = all(abs(x * V - lim) <= lim / 10 for x in g[0]) and all(g[r+1][a] < g[r][a] for r in range(16) for a in range(3)); c3 = all(max(g[r]) - min(g[r]) <= Fr(5, 100) * max(g[r]) for r in range(4))
for n, o in (("B3a gap positive on every axis, r = 0..16", c1), ("B3b gap(0) within 10 per cent of lambda/(8 pi), and falling", c2), ("B3c same on the three axes to 5 per cent, r = 0..3", c3)):
    print(n + ":", o); failed += [] if o else [n]
D0 = [(D(int(fp[p])) + 1 - D(int(fg[p]))) * V for p in ((0,0,0), (0,0,18), (0,0,36), (18,18,36))]; print("(psi - G) x V at the source, 18 and 36 along the long axis, and the far corner:", [show(x, 6) for x in D0])

print("\n== B4 signs of L + c ==")
def pi_iv(P):
    def at(n):
        s = 0; k = 0; t = P * 2**20 // n
        while t: s += (-1)**k * (t // (2*k+1)); t //= n*n; k += 1
        return s
    v = 4 * (4 * at(5) - at(239)); return Fr(v - 10**5, P * 2**20), Fr(v + 10**5, P * 2**20)
pl, ph = pi_iv(2**120)
def lev(n, a):                             # 2 - 2 cos(2 pi a / n) enclosed, a <= n/2
    def c(x, up):
        s = Fr(0); t = Fr(1); k = 0; best = []
        while k < 40: s += t; best.append(s); t = -t * x * x / ((2*k+1)*(2*k+2)); k += 1
        return max(best[-1], best[-2]) if up else min(best[-1], best[-2])
    lo = 2 - 2 * c(2 * pl * a / n, True); hi = 2 - 2 * c(2 * ph * a / n, False); Q = 2**90
    return (lo.numerator * Q // lo.denominator, -((-hi.numerator * Q) // hi.denominator)), Q
T = []
for n in N: T.append([(lev(n, a)[0], 1 if a == 0 or 2*a == n else 2) for a in range(n // 2 + 1)])
Q = 2**90; cnt = {c: [0, 0, 0] for c in range(1, 14)}
for (l1, h1), m1 in T[0]:
    for (l2, h2), m2 in T[1]:
        for (l3, h3), m3 in T[2]:
            lo, hi, m = l1 + l2 + l3, h1 + h2 + h3, m1 * m2 * m3
            for c in cnt: cnt[c][0 if hi < c*Q else 1 if lo > c*Q else 2] += m     # level of L + c is c - mu
print("  c : (positive, negative, enclosure touches zero)", {c: tuple(v) for c, v in cnt.items()})
top = max(h1 + h2 + h3 for (l1, h1), _ in T[0] for (l2, h2), _ in T[1] for (l3, h3), _ in T[2]); low = min(l for t in T for (l, h), _ in t if l > Q // 1000)
print("highest level of -L:", show(Fr(top, Q), 9), "; lowest nonzero level:", show(Fr(low, Q), 9), "; 1/444 =", show(Fr(1, 444), 9), "; 1/V =", show(Fr(1, V), 9))
o = all(cnt[c][0] and cnt[c][1] for c in range(1, 12)) and all(cnt[c][0] == V for c in (12, 13)) and [cnt[c][2] for c in range(1, 14)] == [2, 2, 2, 1] + [0] * 9
print("B4 both signs for c = 1..11, all positive from 12:", o); failed += [] if o else ["B4"]
print("\nclaims failed as written:", failed or "none"); print("KILL conditions hit:", len(kill), kill, f"  ({int(time.time()-t0)} s)")
import pickle; pickle.dump({"S": S, "V": V, "G": fg, "phi": fp}, open("fields.pkl", "wb"))
sys.exit(1 if kill else 0)
