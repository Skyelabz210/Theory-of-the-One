"""Item 3: the exact cell sums of each of the four cone pieces separately (F0's weight and the control weight without (12/a)), at z = 1,
period 84. Shows that each piece is nonzero and that the pieces cancel in pairs. Exact rationals. Run: python3 -I item3_piece_sums.py"""
exec(open('item3_control_exact.py').read().split('CONTROL = True\nfor Pd')[0])
from fractions import Fraction
allp = PIECES[:]
for CONTROL in (False, True):
    for k in range(4):
        PIECES[:] = [allp[k]]
        S0 = 0; S1 = Fraction(0); S2 = Fraction(0); Z = Fraction(0); cnt = 0
        for w, n, X1, X2, D in cells(1, 0, 84):
            cnt += 1; S0 += w; S1 += Fraction(w * (2 * X1 - D), 2 * D); S2 += Fraction(w * (2 * X2 - D), 2 * D); Z += Fraction(w * Z0N(X1, X2, D), 8 * D * D)
        print('control (no (12/a))' if CONTROL else 'F0 weight', '| piece v1, v2 =', allp[k], '| cells', cnt, '| sum w', S0, '| sum w B1(x1)', S1, '| sum w B1(x2)', S2, '| sum w Z0', Z)
PIECES[:] = allp
