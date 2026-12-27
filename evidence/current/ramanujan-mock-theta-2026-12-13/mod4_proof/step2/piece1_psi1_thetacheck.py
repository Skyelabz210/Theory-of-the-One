"""Check Psi1 - AL1 == Y1 (Hickerson-Mortenson theta part, as PF terms) to q^150, exact."""
import sys; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from piece1_defs import build
from pf import series
import stageA1 as A
Y, T, sgn = build(1)
T_ = 150; tot = {}
for t in Y:
    s = series(t, T_ + 10)
    for i, x in enumerate(s):
        k = int(t.e) + i
        if k <= T_ and x: tot[k] = tot.get(k, 0) + x
print("Psi1 - AL1 == Y1 through q^150:", all(A.D1.coef(k) == tot.get(k, 0) for k in range(-4, T_ + 1)))
