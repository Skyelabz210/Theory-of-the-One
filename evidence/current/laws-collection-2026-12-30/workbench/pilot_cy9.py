# pilot for CY9 (cubic closure and Mordell): exact integers only
import time
from math import isqrt, gcd
from fractions import Fraction
t0 = time.time()
# 1. reduction identity on a grid
bad = 0
for H in range(-200, 201):
    for c in range(-200, 201):
        x, y = 4*c, 4*(2*H+1)
        if y*y - x**3 - 80 != 64*(H*(H+1) - c**3 - 1): bad += 1
print("identity y^2 - x^3 - 80 = 64 (H(H+1) - c^3 - 1) on 401x401 grid: failures", bad)
# mutants
badm1 = sum(1 for H in range(-20, 21) for c in range(-20, 21) if (4*c+1)**2 * 0 + (4*(2*H+1))**2 - (4*c+1)**3 - 80 != 64*(H*(H+1) - c**3 - 1))
print("mutant x=4c+1 mismatches (of 1681):", badm1)
badm2 = sum(1 for H in range(-20, 21) for c in range(-20, 21) if (4*(2*H+1)+4)**2 - (4*c)**3 - 80 != 64*(H*(H+1) - c**3 - 1))
print("mutant y=4(2H+1)+4 mismatches (of 1681):", badm2)
# 2. eight points
pts = [(x, y) for x in range(-4, 60) for y in range(-400, 401) if y*y == x**3 + 80]
print("integral points x in [-4,59], |y|<=400:", pts, len(pts))
for x, y in pts:
    c = Fraction(x, 4); H = Fraction(y - 4, 8)
    print((x, y), "c =", c, "H =", H, "H(H+1) =", H*(H+1), "c^3+1 =", c**3 + 1, H*(H+1) == c**3 + 1)
print("73^2 =", 73**2, "4*11^3+5 =", 4*11**3 + 5, "36*37 mod 1331 =", 36*37 % 1331, "1331 mod 36, mod 37:", 1331 % 36, 1331 % 37, "1332 mod 11:", 1332 % 11)
# 3. scans
t1 = time.time()
sol = []
for c in range(1, 10**6 + 1):
    d = 4*(c**3 + 1) + 1
    r = isqrt(d)
    if r*r == d:
        sol.append((c, (r - 1)//2, r % 2))
print("c<=1e6 solutions:", sol, round(time.time() - t1, 1), "s")
print("(1e6+1)^3 + 1 > 1e9*(1e9+1):", (10**6 + 1)**3 + 1 > 10**9 * (10**9 + 1), " ; 1e6^3+1 =", 10**18 + 1, " vs H(H+1) at 1e9 =", 10**9*(10**9+1))
t1 = time.time()
sol7 = []
for c in range(1, 10**7 + 1):
    d = 4*c**3 + 5
    r = isqrt(d)
    if r*r == d: sol7.append(c)
print("c<=1e7 solutions:", sol7, round(time.time() - t1, 1), "s")
t1 = time.time()
solx = []
for x in range(-4, 10**7 + 1):
    d = x**3 + 80
    r = isqrt(d)
    if r*r == d: solx.append((x, r))
print("x in [-4, 1e7]: x values with a square:", solx, round(time.time() - t1, 1), "s")
# mutants
m1 = [c for c in range(1, 2001) if isqrt(4*(c**3 + 1))**2 == 4*(c**3 + 1)]
print("mutant (forgot +1): c<=2000 solutions", m1)
m2 = [x for x in range(-4, 5000) if x**3 + 81 >= 0 and isqrt(x**3 + 81)**2 == x**3 + 81]
print("mutant constant 81: x<=5000", m2[:12], len(m2))
# 4. all exponents
def iroot(n, e):
    lo, hi = 1, 1
    while hi**e <= n: hi *= 2
    while lo < hi:
        mid = (lo + hi + 1)//2
        if mid**e <= n: lo = mid
        else: hi = mid - 1
    return lo
LIMH = 10**9
NMAX = LIMH*(LIMH + 1) - 1   # largest c^e is H(H+1)-1 for H = 1e9
res = []
for e in range(2, 61):
    cmax = iroot(NMAX, e)
    cap = min(cmax, 10**6) if e % 2 == 0 else cmax
    for c in range(2, cap + 1):
        n = c**e
        d = 4*n + 5
        r = isqrt(d)
        if r*r == d: res.append((c, e, (r - 1)//2))
    if e <= 12 or e % 10 == 0: print("e", e, "cmax", cmax, "scanned to", cap)
print("solutions c>=2, e in 2..60, H<=1e9 (even e scanned to c<=1e6 only):", res)
# 5. non-closure of the Safe Basis star and the first lifts
def powers_check(n):
    out = []
    for e in range(2, 70):
        r = iroot(n, e)
        if r > 1 and r**e == n: out.append((r, e))
    return out
for P in (36, 1332, 30030, 30030*30031):
    n = P*(P + 1) - 1
    print("P", P, "P(P+1)-1 =", n, "perfect power?", powers_check(n))
for H in (1, 36):
    print("H", H, "H(H+1)-1 =", H*(H+1) - 1, powers_check(H*(H+1) - 1))
# the exponents where 4c^e+5 is a square for tiny c (sanity)
print("c=1 all e:", all(isqrt(4+5)**2 == 9 for e in range(2, 10)))
print("total time", round(time.time() - t0, 1))
