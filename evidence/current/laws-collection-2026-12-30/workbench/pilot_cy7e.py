# formula-only predictor, second list for CY7.6 (still NO sieve of the pair range; trial division of numbers below 3000 only)
from math import gcd
def isp(n):
    if n < 2: return False
    d = 2
    while d * d <= n:
        if n % d == 0: return False
        d += 1
    return True
def rs(c):
    A36 = [a for a in range(36) if gcd(a, 6) == 1 and gcd(a + c, 6) == 1]
    R = sorted({a * (a + c) % 36 for a in A36})
    S = sorted({b * (b + c) % 37 for b in range(1, 37) if (b + c) % 37})
    return R, S
def exc(c):
    prs = [(p, p + c) for p in (37 - c, 37) if p >= 5 and isp(p) and isp(p + c) and 37 in (p, p + c)]
    return prs, sorted({(p * (p + c)) % 36 for (p, q) in prs})
R2, S2 = rs(2); R4, S4 = rs(4)
for c in (668, 1334, 1336, 2666, 2668):
    R, S = rs(c); prs, E = exc(c)
    print("gap", c, "mod 36", c % 36, "mod 37", c % 37, "mod 1332", c % 1332, "| R", R, "|S|", len(S), "| equals twin (R,S):", (R, S) == (R2, S2), "| equals cousin (R,S):", (R, S) == (R4, S4), "| pairs with 37:", prs, "| E:", E, "| cells", len(R) * len(S) + len(E))
# the map c -> (R_c, S_c) depends only on c mod 1332: exhaustive check over c in 2 .. 2*1332 step 2 against c + 1332
bad = 0
for c in range(2, 2 * 1332 + 1, 2):
    if rs(c) != rs(c + 1332): bad += 1
print("gaps c in 2..2664 (even) with (R,S)(c) != (R,S)(c+1332):", bad)
# number of distinct (R,S) structures over the 666 even residues c mod 1332
print("distinct (R,S) structures over even c mod 1332:", len({(tuple(rs(c)[0]), tuple(rs(c)[1])) for c in range(2, 1334, 2)}))
print("distinct R sets over even c mod 36:", sorted({tuple(rs(c)[0]) for c in range(2, 38, 2)}))
print("distinct |R| over even c mod 36:", sorted({len(rs(c)[0]) for c in range(2, 38, 2)}))
print("c mod 36 -> R:", {c: rs(c)[0] for c in range(2, 38, 2)})
