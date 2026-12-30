"""Exact number-theory helpers for the connection tests. Python integers and Fractions only (no floats, no Fermat inverses).
Offline exact-integer batch tool (not a CRAM run)."""
from fractions import Fraction
from math import comb, gcd, isqrt


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i, v in enumerate(sieve) if v]


def jacobi(a, n):
    """Jacobi symbol (a/n), n odd positive, by the reciprocity algorithm (no exponentiation)."""
    if n <= 0 or n % 2 == 0:
        raise ValueError("n must be odd and positive")
    a %= n
    s = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                s = -s
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            s = -s
        a %= n
    return s if n == 1 else 0


def kronecker(a, n):
    """Kronecker symbol (a/n) for any integer n."""
    if n == 0:
        return 1 if abs(a) == 1 else 0
    s = 1
    if n < 0:
        n = -n
        if a < 0:
            s = -s
    v = 0
    while n % 2 == 0:
        n //= 2
        v += 1
    if v:
        if a % 2 == 0:
            return 0
        if v % 2 == 1 and a % 8 in (3, 5):
            s = -s
    return s * (jacobi(a, n) if n > 1 else 1)


def star(n):
    """Centered hexagonal (star) number S_n = 6n(n-1) + 1."""
    return 6 * n * (n - 1) + 1


def divides_some_star(p):
    """p | S_n for some n  (decided exactly by scanning n = 0..p-1)."""
    return any(star(n) % p == 0 for n in range(p))


def family_flags(p, pset):
    """Prime-family attributes of a prime p relative to the set pset of primes (must cover p+-6 and 2p+1)."""
    return {
        "twin_lower": (p + 2) in pset, "twin_upper": (p - 2) in pset,
        "cousin_lower": (p + 4) in pset, "cousin_upper": (p - 4) in pset,
        "sexy_lower": (p + 6) in pset, "sexy_upper": (p - 6) in pset,
        "sophie_germain": (2 * p + 1) in pset, "safe": p > 2 and ((p - 1) // 2) in pset,
        "mod4": p % 4, "mod3": p % 3, "mod5": p % 5, "mod8": p % 8, "mod12": p % 12, "mod24": p % 24,
    }


def hypergeom_pmf(k, K, n, N):
    """P(X = k) for X ~ Hypergeometric(N total, K marked, n drawn), exact."""
    if k < max(0, n - (N - K)) or k > min(n, K):
        return Fraction(0)
    return Fraction(comb(K, k) * comb(N - K, n - k), comb(N, n))


def fisher_two_sided(a, b, c, d):
    """Exact two-sided Fisher p-value of the 2x2 table [[a, b], [c, d]] (sum of tables no more probable than the observed one)."""
    r1, r2, c1, N = a + b, c + d, a + c, a + b + c + d
    obs = hypergeom_pmf(a, c1, r1, N)
    lo, hi = max(0, r1 - (N - c1)), min(r1, c1)
    return sum((p for k in range(lo, hi + 1) for p in [hypergeom_pmf(k, c1, r1, N)] if p <= obs), Fraction(0))


def frac_str(x):
    return "%d/%d" % (x.numerator, x.denominator)


def decimal_str(x, places=6):
    """Exact decimal expansion of a Fraction, truncated (display only)."""
    sign = "-" if x < 0 else ""
    x = abs(x)
    ip = x.numerator // x.denominator
    rem = x - ip
    digits = []
    for _ in range(places):
        rem *= 10
        d = rem.numerator // rem.denominator
        digits.append(str(d))
        rem -= d
    return "%s%d.%s" % (sign, ip, "".join(digits))
