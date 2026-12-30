"""Supplemental exact checks tying Compendium sentences to Theory-of-the-One sources.
Integers only."""
from math import gcd

def parts(n, maxp=None):
    if maxp is None: maxp = n
    if n == 0:
        yield []; return
    for k in range(min(n, maxp), 0, -1):
        for rest in parts(n - k, k):
            yield [k] + rest

def crank(lam):
    w = lam.count(1)
    if w == 0: return max(lam)
    return sum(1 for x in lam if x > w) - w

# [N]/[B] 11-lane: crank equidistributes p(11n+6) into 11 classes (Garvan, Andrews-Garvan 1988)
for N in (6, 17, 28, 39):
    cls = [0] * 11; tot = 0
    for lam in parts(N):
        cls[crank(lam) % 11] += 1; tot += 1
    print(f"[G/crank] N={N} p(N)={tot} crank classes mod 11={cls} flat={len(set(cls))==1}")

# [G] third-order analytic shadow table: m = 1 mod 6, m^2 = -r mod 11, coefficient 4m
table = {0: (-11, -44), 2: (19, 76), 6: (7, 28), 7: (13, 52), 8: (-5, -20), 10: (1, 4)}
ok = all(m % 6 == 1 and (m * m + r) % 11 == 0 and 4 * m == c for r, (m, c) in table.items())
zero = sorted(r for r in range(11) if not any((m*m + r) % 11 == 0 for m in range(-200, 201) if m % 6 == 1))
print(f"[G] table rows satisfy m=1 mod 6, m^2=-r mod 11, coef 4m: {ok}; zero-shadow classes r: {zero}")

# [F] StarLift: positive (r-s) mod (M+1) = (X div M) mod (M+1); negative = -(X div M) mod (M+1), signed X
bad = 0
for M in (36, 2730, 30030):
    for X in range(-5000, 5001, 7):
        r, s, K = X % M, X % (M + 1), X // M
        if (r - s) % (M + 1) != K % (M + 1) or (s - r) % (M + 1) != (-K) % (M + 1): bad += 1
print(f"[F] StarLift both orientations, signed X in [-5000,5000] step 7, M in 36,2730,30030: mismatches {bad}")

# [R] tower: 0 and M agree mod M, differ mod M^2; tower M^n never refines 17
M = 30030
print(f"[R] 0,M mod M: {0%M},{M%M}; mod M^2: {0%(M*M)},{M%(M*M)}; any n<=6 with 17 | M^n: {any(pow(M,n)%17==0 for n in range(7))}")

# [Q] 77/143 one-lane increment: repo uses +1 on 77 -> (1,0); compendium +1 on 143 -> (0,1); both incompatible
print(f"[Q] (1,0) compatible: {1%11==0%11}; (0,1) compatible: {0%11==1%11}")

# [White paper] 2730 = 30030/11 and B12 denominator
print(f"[WP] 30030/11 = {30030//11} rem {30030%11}")
