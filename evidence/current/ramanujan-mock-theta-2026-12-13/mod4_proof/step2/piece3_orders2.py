"""Pole sums term by term (A side at Gamma1(900) cusps; B side through the U5 bound), to see which pieces dominate."""
import sys, pickle; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from math import gcd
exec(open('piece3_orders.py').read().split("N = 900")[0])
N = 900
cus = cusps_fast(N)
Bnames = ["Theta_m r=%d" % r for r in range(5)] + ["P", "4 E_CG"]
wcache = {}
def U5ord(f, a, c, h):
    g_, x, y = egcd(a, c); muB = None
    for j in range(5):
        top, bot = a + j*c, 5*c
        gg = gcd(top, bot); a2, c2 = top // gg, bot // gg
        key = (a2 % 300, c2 % 300)
        if key not in wcache: wcache[key] = width(a2, c2, 300)
        h2 = wcache[key]
        val = o(f, a2, c2, h2) * Fr(gg * h, (5 // gg) * h2)
        muB = val if muB is None else min(muB, val)
    return muB
tot = [Fr(0)] * len(B); totA = [Fr(0)] * len(A)
for (a, c, h) in cus:
    if c % N == 0: continue
    for i, u in enumerate(B): tot[i] += max(Fr(0), -U5ord(u, a, c, h))
    for i, t in enumerate(A): totA[i] += max(Fr(0), -o(t, a, c, h))
for n, v in zip(Bnames, tot): print("B term", n, ": pole sum through the U5 bound", v)
print("A terms pole sums:", [int(v) for v in totA])
