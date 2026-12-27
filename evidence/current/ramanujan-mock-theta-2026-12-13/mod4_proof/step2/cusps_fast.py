"""Cusps of Gamma1(N) as classes +-(a mod gcd(c,N), c mod N), gcd(a, c, N) = 1; width = least h with the parabolic stabilizer in +-Gamma1(N).
Exact integers only. Cross-checked against geneta.cusps_gamma1 (brute force) at small N."""
from math import gcd
def cusps_fast(N):
    seen = set(); reps = []
    for c in range(N):
        g = gcd(c, N)
        for a in range(g if c else N):
            if gcd(a, g if c else N) != 1: continue
            m = g if c else N
            k1 = (a % m, c); k2 = ((-a) % m, (-c) % N)
            k = min(k1, k2)
            if k in seen: continue
            seen.add(k)
            c0 = c if c else N
            a0 = a if a else m
            while gcd(a0, c0) != 1: a0 += m
            h0 = N // gcd(c0*c0, N); h = h0
            while True:
                A_, D_ = 1 - a0*c0*h, 1 + a0*c0*h
                if (A_ % N == 1 % N and D_ % N == 1 % N) or (A_ % N == (-1) % N and D_ % N == (-1) % N): break
                h += h0
            reps.append((a0, c0, h))
    return reps
if __name__ == "__main__":
    from geneta import cusps_gamma1
    for N in (12, 20, 30, 60):
        A = cusps_fast(N); B = cusps_gamma1(N)
        print(N, len(A), len(B), sum(h for a, c, h in A), sum(h for a, c, h in B), sorted((c % N, h) for a, c, h in A) == sorted((c % N, h) for a, c, h in B))
    for N in (960, 1920):
        A = cusps_fast(N); print(N, "cusps", len(A), "width sum", sum(h for a, c, h in A))
