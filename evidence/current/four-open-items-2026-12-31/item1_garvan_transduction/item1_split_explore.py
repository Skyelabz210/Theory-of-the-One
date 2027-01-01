"""Item 1, split primes, exploratory (written after the G7 run): values of the excess R_p(A) = C(p^2 A) - (p/7) C(A),
and whether R_p(A) is even at every address (a mod-2 closure of the step at every prime). Exact integers."""
from math import isqrt
from collections import Counter
def kron12(n):
    # Kronecker symbol (12/n) for odd n prime to 3: +1 for n = +-1 mod 12, -1 for n = +-5 mod 12
    r = n % 12
    if r in (1, 11): return 1
    if r in (5, 7): return -1
    return 0

def leg7(n):
    r = n % 7
    if r == 0: return 0
    return 1 if r in (1, 2, 4) else -1

def sgn(x): return 1 if x > 0 else (-1 if x < 0 else 0)

S = {1, 13, 5, 19, 11, 17}

def C(A):
    """Master coefficient on the address A, by the representations 7a^2 - b^2 = 6A in the cone 3|b| < 7|a|."""
    if A <= 0: return 0
    T = 6 * A
    tot = 0
    amax = isqrt(27 * A // 7 + 1) + 2      # 3|b| < 7|a| means 7a^2 - b^2 > 14 a^2 / 9
    for a in range(-amax, amax + 1):
        if a % 6 != 1: continue
        b2 = 7 * a * a - T
        if b2 < 0: continue
        b = isqrt(b2)
        if b * b != b2: continue
        for bb in ({b, -b} if b else {0}):
            if bb % 42 not in S: continue
            if not (3 * abs(bb) < 7 * abs(a)): continue
            tot += sgn(bb) * kron12(a) * kron12(bb) * leg7(bb)
    return tot


addrs = [A for A in range(1, 3001) if A % 4 == 1 and A % 7 in (1, 2, 4)]
for p in (3, 19, 29, 31, 37, 47, 53, 59, 83):
    s = leg7(p); vals = Counter(); odd = 0
    for A in addrs:
        R = C(p*p*A) - s*C(A); vals[R] += 1
        if R % 2: odd += 1
    print('p=%d (p mod 28 = %d): excess values %s ; odd excess on %d of %d addresses' % (p, p % 28, dict(sorted(vals.items())), odd, len(addrs)))
