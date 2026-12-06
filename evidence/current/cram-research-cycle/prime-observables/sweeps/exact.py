"""Exact rational forward map (no truncation at all) for short horizons. Integers/Fractions only."""
from fractions import Fraction


def vp(x, p):
    if x == 0:
        return None
    n, d = x.numerator, x.denominator
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    while d % p == 0:
        d //= p
        k -= 1
    return k


def run(p, seed, steps, base=10000):
    d = [Fraction(seed[0]), Fraction(seed[1]), Fraction(-seed[0] - seed[1])]
    j = [Fraction(seed[2]), Fraction(seed[3]), Fraction(-seed[2] - seed[3])]
    e = 0
    out = [(e, d + j)]
    for _ in range(steps):
        rho = [base * Fraction(p) ** e + x for x in d]
        v = [vp(x, p) for x in rho]
        u = [vp(x, p) for x in j]
        beta = max([0] + [a - 2 * b for a, b in zip(v, u) if b is not None])
        bump = Fraction(p) ** beta
        g = [bump * ji * ji / (2 * ri) for ri, ji in zip(rho, j)]
        nd, nj = [], []
        for i in range(3):
            l, r = (i - 1) % 3, (i + 1) % 3
            nd.append(bump * (d[i] + j[l] - j[r]) / 2 + g[l] + g[r] - 2 * g[i])
            nj.append(bump * ((d[l] - d[r]) / 6 - j[i] / 2) + g[l] - g[r])
        d, j = nd, nj
        e += beta
        out.append((e, d + j))
    return out


def modp(x, p, w):
    M = p ** w
    assert x.denominator % p
    return x.numerator * pow(x.denominator, -1, M) % M
