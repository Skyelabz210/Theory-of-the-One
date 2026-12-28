"""Do the series in mock.py match the letter's text, term for term?

Each function is written below exactly as the typed copy of the 12 Jan 1920 letter shows it
(only the terms shown), and compared with mock.py up to the degree where the first term the copy
leaves out would begin. Exact integers only.
Term = (power of q, denominator factors, numerator factors); a factor (k, s) means (1 + s q^k);
(k, 'c-') means (1 - q^k + q^2k).
"""
from qseries import one, shift, mul_1pm, div_1pm, div_cyc3, add, zero
import mock

N = 40


def build(terms):
    tot = zero(N)
    for p, den, num in terms:
        a = shift(one(N), p)
        for k, s in num:
            a = mul_1pm(a, k, s)
        for k, s in den:
            a = div_cyc3(a, k, -1) if s == 'c-' else div_1pm(a, k, s)
        tot = add(tot, a)
    return tot


P, M = +1, -1
LETTER = {
 "3rd f":  ("f3",  8, [(0, [], []), (1, [(1,P)]*2, []), (4, [(1,P)]*2 + [(2,P)]*2, [])]),
 "3rd phi": ("phi3", 8, [(0, [], []), (1, [(2,P)], []), (4, [(2,P),(4,P)], [])]),
 "3rd psi": ("psi3", 15, [(1, [(1,M)], []), (4, [(1,M),(3,M)], []), (9, [(1,M),(3,M),(5,M)], [])]),
 "3rd chi": ("chi3", 8, [(0, [], []), (1, [(1,'c-')], []), (4, [(1,'c-'),(2,'c-')], [])]),
 "5th f (copy: q/(1+q^2))": ("f0", 15, [(0, [], []), (1, [(2,P)], []), (4, [(1,P),(2,P)], []), (9, [(1,P),(2,P),(3,P)], [])]),
 "5th f (first term q/(1+q))": ("f0", 15, [(0, [], []), (1, [(1,P)], []), (4, [(1,P),(2,P)], []), (9, [(1,P),(2,P),(3,P)], [])]),
 "5th phi": ("phi0", 15, [(0, [], []), (1, [], [(1,P)]), (4, [], [(1,P),(3,P)]), (9, [], [(1,P),(3,P),(5,P)])]),
 "5th psi": ("psi0", 14, [(1, [], []), (3, [], [(1,P)]), (6, [], [(1,P),(2,P)]), (10, [], [(1,P),(2,P),(3,P)])]),
 "5th chi, first form": ("chi0", 3, [(0, [], []), (1, [(2,M)], []), (2, [(3,M),(4,M)], []), (3, [(4,M),(5,M),(6,M)], [])]),
 "5th chi, second form": ("chi0", 6, [(0, [], []), (1, [(1,M)], []), (3, [(2,M),(3,M)], []), (5, [(3,M),(4,M),(5,M)], [])]),
 "5th F": ("F0", 17, [(0, [], []), (2, [(1,M)], []), (8, [(1,M),(3,M)], [])]),
 "5th (2nd) f": ("f1", 19, [(0, [], []), (2, [(1,P)], []), (6, [(1,P),(2,P)], []), (12, [(1,P),(2,P),(3,P)], [])]),
 "5th (2nd) phi": ("phi1", 15, [(1, [], []), (4, [], [(1,P)]), (9, [], [(1,P),(3,P)])]),
 "5th (2nd) psi": ("psi1", 9, [(0, [], []), (1, [], [(1,P)]), (3, [], [(1,P),(2,P)]), (6, [], [(1,P),(2,P),(3,P)])]),
 "5th (2nd) chi": ("chi1", 3, [(0, [(1,M)], []), (1, [(2,M),(3,M)], []), (2, [(3,M),(4,M),(5,M)], []), (3, [(4,M),(5,M),(6,M),(7,M)], [])]),
 "5th (2nd) F": ("F1", 23, [(0, [(1,M)], []), (4, [(1,M),(3,M)], []), (12, [(1,M),(3,M),(5,M)], [])]),
 "7th (i)": ("F7_0", 15, [(0, [], []), (1, [(2,M)], []), (4, [(3,M),(4,M)], []), (9, [(4,M),(5,M),(6,M)], [])]),
 "7th (ii)": ("F7_1", 15, [(1, [(1,M)], []), (4, [(2,M),(3,M)], []), (9, [(3,M),(4,M),(5,M)], [])]),
 "7th (iii)": ("F7_2", 11, [(0, [(1,M)], []), (2, [(2,M),(3,M)], []), (6, [(3,M),(4,M),(5,M)], [])]),
 "(A)": ("ex_A", 15, [(0, [], []), (1, [(1,M)]*2, []), (4, [(1,M)]*2 + [(2,M)]*2, []), (9, [(1,M)]*2 + [(2,M)]*2 + [(3,M)]*2, [])]),
 "(B)": ("ex_B", 15, [(0, [], []), (1, [(1,M)], []), (4, [(1,M),(2,M)], []), (9, [(1,M),(2,M),(3,M)], [])]),
 "(C)": ("ex_C", 9, [(0, [], []), (1, [(1,M)]*2, []), (3, [(1,M)]*2 + [(2,M)]*2, []), (6, [(1,M)]*2 + [(2,M)]*2 + [(3,M)]*2, [])]),
}

lines = []
for name, (fn, D, terms) in LETTER.items():
    mine = getattr(mock, fn)(N)
    his = build(terms)
    bad = [i for i in range(D + 1) if mine[i] != his[i]]
    lines.append(f"{name:30s} vs mock.{fn:6s} degrees 0..{D:2d}: " + ("match" if not bad else f"differ first at q^{bad[0]} (letter {his[bad[0]]}, mine {mine[bad[0]]})"))
print("\n".join(lines))
open("results_against_letter_text.txt", "w").write("\n".join(lines) + "\n")
