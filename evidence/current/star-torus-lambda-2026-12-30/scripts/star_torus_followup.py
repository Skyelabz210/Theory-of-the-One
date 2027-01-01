#!/usr/bin/env python3
"""Follow-up to part B: why the phi-against-G gap differs between the axes, and why it rises from r = 0 to 1 on the long one."""
import hashlib, pickle, time, re
from fractions import Fraction as Fr
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). FOLLOW-UP TO PART B. B3b and B3c failed as written; this tests the reason.
gap = pull of G - pull of phi. L(psi - G) = lambda psi, so exchanging two axes gives L(difference) = lambda x (the first tide): near the source
the gap carries a tide of its own, and by A5's argument its first term is a multiple of 2r + 1 along an axis.
F1. (gap73 - gap36)/(2r + 1) and (gap73 - gap37)/(2r + 1) stay within 3 per cent of their r = 0 values for r = 1..8.
F2. The first pull obeys the same: (F73 - F36)/(2r + 1) within 3 per cent of its r = 0 value for r = 1..8.
F3 (the rise from r = 0 to 1 is the lattice, not the shape). On the cube 37 x 37 x 37, where all axes agree and there is no tide, gap x V
    also rises from r = 0 to r = 1 and falls from r = 1 on.
F4. The mean of the three gaps rises from r = 0 to 1 and falls from r = 1 on, to r = 16.
Fields: the certified tables of part B, and for F3 the same solver and the same certificate."""
print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time()
src_txt = open("star_torus_sizes.py").read()
fl = pickle.load(open("fields.pkl", "rb")); UN = fl["V"] << fl["S"]; N = (36, 37, 73)
ax = lambda f, a, r: int(f[tuple(min(r, N[a] - r) if i == a else 0 for i in range(3))]); F = lambda f, a, r: Fr(ax(f, a, r + 1) - ax(f, a, r), UN)
def show(fr, p):
    q = (2 * fr.numerator * 10**p + fr.denominator) // (2 * fr.denominator); s = "-" if q < 0 else ""; q = abs(q); return f"{s}{q // 10**p}.{q % 10**p:0{p}d}"
g = lambda a, r: (F(fl["G"], a, r) - F(fl["phi"], a, r)) * fl["V"]; failed = []
def say(n, o): print(n + ":", o); failed.extend([] if o else [n])
print("  r | (gap73-gap36)V/(2r+1) | (gap73-gap37)V/(2r+1) | (F73-F36)V/(2r+1) | (F73-F37)V/(2r+1) | mean gap x V")
rows = [((g(2, r) - g(0, r)) / (2*r+1), (g(2, r) - g(1, r)) / (2*r+1), (F(fl["G"], 2, r) - F(fl["G"], 0, r)) * fl["V"] / (2*r+1), (F(fl["G"], 2, r) - F(fl["G"], 1, r)) * fl["V"] / (2*r+1), sum(g(a, r) for a in range(3)) / 3) for r in range(17)]
for r, x in enumerate(rows): print(f" {r:2d} | " + " | ".join(show(v, 7) for v in x))
near = lambda j: all(abs(rows[r][j] - rows[0][j]) <= Fr(3, 100) * abs(rows[0][j]) for r in range(1, 9))
say("F1 the gap's own tide", near(0) and near(1)); say("F2 the first tide on the axis", near(2) and near(3))
cut = src_txt[src_txt.index("N = (36, 37, 73); V = 97236; S = 150"):src_txt.index('print(f"distinct sites')].replace("N = (36, 37, 73); V = 97236", "N = (37, 37, 37); V = 50653").replace("444", "114")
ns = {"np": np, "Fr": Fr, "isqrt": __import__("math").isqrt}; exec(cut, ns)      # (37^2 - 1)/12 = 114
U2 = ns["UNIT"]; c = [Fr(int(ns["fg"][0, 0, min(r+1, 36-r)]) - int(ns["fg"][0, 0, r]) - int(ns["fp"][0, 0, min(r+1, 36-r)]) + int(ns["fp"][0, 0, r]), U2) * 50653 for r in range(17)]
print("cube of 37: certificates", ns["eP"] < Fr(1, 10**20), ns["eG"] < Fr(1, 10**20), "; gap x V, r = 0..16:", [show(x, 6) for x in c])
say("F3 same rise and fall on the cube", c[0] < c[1] and all(c[r+1] < c[r] for r in range(1, 16)))
m = [x[4] for x in rows]; say("F4 mean gap rises once, then falls", m[0] < m[1] and all(m[r+1] < m[r] for r in range(1, 16)))
print("\nclaims failed as written:", failed or "none", f"  ({int(time.time()-t0)} s)")
