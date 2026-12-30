#!/usr/bin/env python3
"""Second follow-up to part B: the missing term in the gap's tide, and where the gap's first step comes from; on tori not used to find them."""
import hashlib, time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from math import isqrt
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). SECOND FOLLOW-UP TO PART B. F1 and F3 failed as written; each left out one term. Found on 36 x 37 x 73, tested on others.
Let b1 = F_long(0) - F_short(0), the first tide's strength. L(psi - G) = lambda psi, and L of (x^4 - z^4)/12 is exactly x^2 - z^2, so the gap's tide is not source-free:
F5. [ (gap_long - gap_short)(r) V + b1 ((r+1)^4 - r^4)/12 ] / (2r + 1) stays within 2 per cent of its r = 0 value for r up to 2/9 of the short side.
    Without the added term it leaves 3 per cent (that was F1).
F6. The step of the axis-averaged gap from r = 0 to 1 is a constant of the lattice minus a third of the torus's offset at the source:
    rise_A - rise_B = -(G_A(0) - G_B(0))/3 for any two tori, within 3 per cent of the largest difference.
Tori: 36 x 37 x 73, 24 x 25 x 49, 18 x 37 x 61, 37 x 37 x 37, 31 x 31 x 31 (the first and fourth were seen before). Certificates as in part B."""
def job(N):
    s = open("star_torus_sizes.py").read(); V = N[0] * N[1] * N[2]; c = (N[2]**2 + 11) // 12
    cut = s[s.index("N = (36, 37, 73); V = 97236; S = 150"):s.index('print(f"distinct sites')].replace("N = (36, 37, 73); V = 97236", f"N = {N}; V = {V}").replace("444", str(c))
    ns = {"np": np, "Fr": Fr, "isqrt": isqrt}; exec(cut, ns); U = ns["UNIT"]
    ax = lambda f, a, r: int(f[tuple(min(r, N[a] - r) if i == a else 0 for i in range(3))]); F = lambda f, a, r: Fr(ax(f, a, r + 1) - ax(f, a, r), U)
    R = range(N[0] * 2 // 9 + 1); return N, V, max(ns["eP"], ns["eG"]) < Fr(1, 10**20), Fr(int(ns["fg"][0, 0, 0]), U), [[F(ns["fg"], a, r) for a in range(3)] for r in R], [[(F(ns["fg"], a, r) - F(ns["fp"], a, r)) * V for a in range(3)] for r in R]
def show(fr, p):
    q = (2 * fr.numerator * 10**p + fr.denominator) // (2 * fr.denominator); s = "-" if q < 0 else ""; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
if __name__ == "__main__":
    print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time(); failed = []
    T = [(36, 37, 73), (24, 25, 49), (18, 37, 61), (37, 37, 37), (31, 31, 31)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, T))
    print("certificates below 10^-20:", [r[2] for r in R]); ok5 = True
    for N, V, _, g0, F, g in R[:3]:
        b1 = F[0][2] - F[0][0]; raw = [(x[2] - x[0]) / (2*r+1) for r, x in enumerate(g)]; fix = [(x[2] - x[0] + b1 * ((r+1)**4 - r**4) / 12) / (2*r+1) for r, x in enumerate(g)]
        dev = [max(abs(x / l[0] - 1) for x in l) for l in (raw, fix)]; ok5 &= dev[1] <= Fr(2, 100)
        print(f"F5 {N}: r = 0..{len(g)-1}; with the term {[show(x, 7) for x in fix]}; largest departure {show(dev[1]*100, 3)} per cent (without the term {show(dev[0]*100, 3)})")
    print("F5:", ok5); rise = [sum(r[5][1]) / 3 - sum(r[5][0]) / 3 for r in R]; g0 = [r[3] for r in R]
    for r, x in zip(R, rise): print(f"F6 {r[0]}: G(0) = {show(r[3], 9)}, rise = {show(x, 7)}, rise + G(0)/3 = {show(x + r[3]/3, 7)}")
    diffs = [((rise[i] - rise[j]), -(g0[i] - g0[j]) / 3) for i in range(5) for j in range(i)]; top = max(abs(d[1]) for d in diffs); w = max(abs(a - b) for a, b in diffs) / top; o6 = w <= Fr(3, 100)
    print(f"F6: {o6}; largest mismatch {show(w*100, 3)} per cent"); failed += ([] if ok5 else ["F5"]) + ([] if o6 else ["F6"]); print("\nclaims failed as written:", failed or "none", f"  ({int(time.time()-t0)} s)")
