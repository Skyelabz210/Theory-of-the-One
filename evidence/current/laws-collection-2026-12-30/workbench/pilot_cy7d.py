# formula-only predictor for CY7.6 -- NO sieve of the pair range is built here; only class maps and trial division of numbers below 200
from math import gcd
def isp(n):
    if n < 2: return False
    d = 2
    while d * d <= n:
        if n % d == 0: return False
        d += 1
    return True
GAPS = [8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 74, 76]
print("gap | |A36| |R| R | |S| | pairs with 37 (p>=5) | exception cells (r,0) | predicted cells | twin rule equal?")
tot_cells = 0
for c in GAPS:
    A36 = [a for a in range(36) if gcd(a, 6) == 1 and gcd(a + c, 6) == 1]
    R = sorted({a * (a + c) % 36 for a in A36})
    S = sorted({b * (b + c) % 37 for b in range(1, 37) if (b + c) % 37})
    pairs37 = [(p, p + c) for p in (37 - c, 37) if p >= 5 and isp(p) and isp(p + c) and 37 in (p, p + c)]
    E = sorted({(p * (p + c) % 36) for (p, q) in pairs37})
    cells = len(R) * len(S) + len(E)
    assert all(r in R for r in E)
    tot_cells += cells
    tw = (R == [35])
    print(c, "|", len(A36), len(R), R, "|", len(S), "|", pairs37, "|", E, "|", cells, "|", tw)
print("total predicted cells over the %d gaps:" % len(GAPS), tot_cells)
print("gaps with exception pairs:", [c for c in GAPS if [1 for p in (37 - c, 37) if p >= 5 and isp(p) and isp(p + c) and 37 in (p, p + c)]])
print("gaps where R == [35] (the twin spoke):", [c for c in GAPS if sorted({a * (a + c) % 36 for a in range(36) if gcd(a, 6) == 1 and gcd(a + c, 6) == 1}) == [35]])
# S for the twin gap 2 versus each gap: do the S sets coincide?
S2 = sorted({b * (b + 2) % 37 for b in range(1, 37) if (b + 2) % 37})
print("gaps whose S equals the twin S:", [c for c in GAPS if sorted({b * (b + c) % 37 for b in range(1, 37) if (b + c) % 37}) == S2])
