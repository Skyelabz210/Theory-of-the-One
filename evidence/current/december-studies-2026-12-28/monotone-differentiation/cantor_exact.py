#!/usr/bin/env python3
"""Reading note: status words here are not verdicts. Every result stays active.
Exact-rational companion to the monotone-differentiation answer (no floats).
Cantor function F on [0,1], extended by F = 1 on (1, 2]. For h = 3^-m:
  (1) int_0^1 g_h = 1 - 2^-(m+1),  g_h(x) = (F(x+h) - F(x)) / h
  (2) m{x in [0,1] : g_h(x) > 0} = 2(2/3)^m - 3^-m
Check (1) by independent Darboux brackets of int F(x+h) and int F(x) on a finer
ternary grid (F monotone, so left/right endpoint sums bracket each integral),
and (2) by listing the level-m Cantor intervals exactly."""
from fractions import Fraction as Fr

def F(x):
    """Cantor function at an exact rational x with terminating ternary expansion."""
    if x >= 1: return Fr(1)
    if x <= 0: return Fr(0)
    val, scale = Fr(0), Fr(1, 2)
    num, den = x.numerator, x.denominator
    while num:
        num *= 3
        d, num = divmod(num, den)
        if d == 1:
            return val + scale
        val += scale * (d // 2)
        scale /= 2
    return val

def level_intervals(m):
    ivs = [(Fr(0), Fr(1))]
    for _ in range(m):
        nxt = []
        for c, L in ivs:
            nxt += [(c, L / 3), (c + 2 * L / 3, L / 3)]
        ivs = nxt
    return ivs

def dec(q, up=False):
    """Exact 6-digit display without floats: floor (or ceil) of q * 10^6 as an integer."""
    n = -((-q.numerator * 10 ** 6) // q.denominator) if up else (q.numerator * 10 ** 6) // q.denominator
    return f"{n // 10**6}.{n % 10**6:06d}"

out = []; P = out.append
P("Reading note: status words here are not verdicts. Every result stays active.")
P(" m | claimed int g_h   | Darboux bracket (grid 3^-(m+6))         | in bracket | support measure (exact) | claimed 2(2/3)^m-3^-m")
for m in range(0, 9):
    h = Fr(1, 3 ** m)
    M = m + 6
    step = Fr(1, 3 ** M)
    pts = [step * i for i in range(3 ** M + 1)]
    Fv = [F(x) for x in pts]
    Fs = [F(x + h) for x in pts]
    lo = (sum(Fs[:-1]) - sum(Fv[1:])) * step / h       # lower bound of int (F(x+h)-F(x))/h
    hi = (sum(Fs[1:]) - sum(Fv[:-1])) * step / h
    claim = 1 - Fr(1, 2 ** (m + 1))
    # support: union over level-m intervals [c, c+h] of (c-h, c+h), clipped to [0,1]
    segs = sorted((max(Fr(0), c - h), min(Fr(1), c + L)) for c, L in level_intervals(m))
    meas, cur_s, cur_e = Fr(0), None, None
    for s, e in segs:
        if cur_e is None or s > cur_e:
            if cur_e is not None: meas += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    meas += cur_e - cur_s
    sclaim = 2 * Fr(2, 3) ** m - h
    P(f"{m:>2} | {str(claim):>15} | [{dec(lo)}, {dec(hi, up=True)}] (6-digit display of exact rationals) | {lo <= claim <= hi!s:>10} | {str(meas):>23} | {meas == sclaim}")
P("(lower end printed by integer floor, upper end by integer ceil, to 6 digits; every comparison is between exact rationals)")
P("Self-similarity used in the proof: F(x/3) = F(x)/2 on ternary grid 3^-6: " +
  str(all(F(Fr(i, 3 ** 7)) == F(Fr(i, 3 ** 6)) / 2 for i in range(3 ** 6 + 1))))
P("Symmetry F(1-x) = 1 - F(x) on grid 3^-6: " + str(all(F(1 - Fr(i, 3 ** 6)) == 1 - F(Fr(i, 3 ** 6)) for i in range(3 ** 6 + 1))))
print("\n".join(out))
