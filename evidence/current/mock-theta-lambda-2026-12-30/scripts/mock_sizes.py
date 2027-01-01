#!/usr/bin/env python3
"""Sizes of the field under the mock theta on the six lanes: Gam = F * G, from the certified G (whole-number certificate, as in cone_lambda.py)."""
import hashlib, time
from fractions import Fraction as Fr
from math import isqrt
import numpy as np
PRE = """PREREGISTERED (30 Dec 2026). SIZES UNDER THE MOCK THETA, SIX LANES.
Gam(x) = sum_X F_X G(x - X), G the certified potential of the unit source (certificate below 1 part in 10^30). Reported, not predicted: Gam at the
source, the pull of Gam along each lane, and the same for G. One prediction (mine): since the lanes see F's whole charge only once a box is full
(P1: the charge inside is 20/9, -8, -4, -4, -4/3, 0, 4/3 for r = 0..6), Gam's pull along a lane does not keep one sign over r, where G's does.
KILL: certificate wider than 10^-20."""
print(PRE); print("sha256 of preregistration:", hashlib.sha256(PRE.encode()).hexdigest(), "\n"); t0 = time.time()
S6 = (2, 3, 5, 7, 11, 13); M = V = 30030; SB = 150; U = V << SB; H = tuple(p // 2 + 1 for p in S6); W = np.ones(H, dtype=object)
for ax, n in enumerate(S6):
    sh = [1] * 6; sh[ax] = H[ax]; W = W * np.array([1 if (t == 0 or 2 * t == n) else 2 for t in range(H[ax])], dtype=object).reshape(sh)
def nb(f):
    o = 0
    for ax, n in enumerate(S6):
        i = [min((t + 1) % n, n - (t + 1) % n) for t in range(H[ax])]; j = [min((t - 1) % n, n - (t - 1) % n) for t in range(H[ax])]; o = o + f.take(i, ax) + f.take(j, ax)
    return o
dot = lambda a, b: int((W * a * b).sum()); src = np.zeros(H, dtype=object); src[(0,) * 6] = 1
x = src * 0; r = (1 << SB) - U * src; p = r.copy(); rr = dot(r, r)
for it in range(400):
    Ap = 12 * p - nb(p); d = dot(p, Ap); x = x + p * rr // d; r = r - Ap * rr // d; r2 = dot(r, r)
    if max(abs(int(r.max())), abs(int(r.min()))) < 1 << 40: break
    p = r + p * r2 // rr; rr = r2
fg = x - int((W * x).sum()) // V; res = nb(fg) - 12 * fg - U * src + (1 << SB); eG = Fr(14 * (isqrt(V) + 1) * max(abs(int(res.max())), abs(int(res.min()))), U) + Fr(abs(int((W * fg).sum())), V * U)
print("certificate: 1 part in 10^%d" % (len(str(eG.denominator // eG.numerator)) - 1)); assert eG < Fr(1, 10**20)
chi = lambda m: 1 if m % 6 == 1 else (-1 if m % 6 == 5 else 0); N6 = {}
for m in range(1, 12 * M + 1):
    c = chi(m)
    if c: X = (-((m * m - 1) // 24)) % M; N6[X] = N6.get(X, 0) + c * (6 * M - m)
N6 = {X: v for X, v in N6.items() if v}
def3 = {p: M // p * pow(M // p, -1, p) for p in S6}
G = lambda X: Fr(int(fg[tuple(min(X % q, q - X % q) for q in S6)]), U)
Gam = lambda X: Fr(sum(v * int(fg[tuple(min((X - Y) % q, q - (X - Y) % q) for q in S6)]) for Y, v in N6.items()), 6 * M * U)
show = lambda f, p=9: (lambda v: ("-" if v < 0 else "") + f"{abs(v) // 10**p}.{abs(v) % 10**p:0{p}d}")(round(Fr(f) * 10**p))
print("at the source: G =", show(G(0)), "; Gam =", show(Gam(0)))
print("  lane | pull of G at r = 0, 1, ... | pull of Gam at r = 0, 1, ...")
flip = 0
for p in S6:
    e = def3[p]; g = [G((r + 1) * e) - G(r * e) for r in range(p // 2)]; m = [Gam((r + 1) * e) - Gam(r * e) for r in range(p // 2)]
    flip += len({x > 0 for x in m}) > 1; print(f"  {p:2d} | " + ", ".join(show(x) for x in g) + " | " + ", ".join(show(x) for x in m))
print("lanes on which the pull of Gam changes sign:", flip, "; of G:", 0)
print(f"({int(time.time()-t0)} s)")
