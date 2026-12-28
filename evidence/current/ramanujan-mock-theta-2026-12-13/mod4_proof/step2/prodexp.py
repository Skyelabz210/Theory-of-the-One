"""Write a series with constant term +-1 as c * prod_{n>=1} (1 - q^n)^(-b_n) (exact; b_n integers if the series
has integer coefficients). Periodic b_n means a theta/eta quotient (generalized eta quotient)."""
from fractions import Fraction
def prod_exponents(a, K):
    a = [Fraction(x) for x in a[:K+1]]
    c0 = a[0]; a = [x / c0 for x in a]
    # log-derivative: q f'/f = sum_n n b_n q^n/(1-q^n) = sum_m (sum_{d|m} d b_d) q^m
    # compute g = q f'/f
    g = [Fraction(0)]*(K+1)
    for m in range(1, K+1):
        s = m*a[m] - sum(a[i]*g[m-i] for i in range(1, m))
        g[m] = s
    b = [Fraction(0)]*(K+1)
    for m in range(1, K+1):
        s = g[m] - sum(d*b[d] for d in range(1, m) if m % d == 0)
        b[m] = s / m
    return c0, b[1:]
def period(b, maxp=480):
    for p in range(1, maxp+1):
        if len(b) > 2*p and all(b[i] == b[i % p] for i in range(len(b))): return p
    return None
