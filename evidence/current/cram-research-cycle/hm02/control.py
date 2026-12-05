"""Independent finite HM02 replay. All arithmetic is integral or rational."""
from fractions import Fraction
from math import gcd, isqrt


def chi(n):
    return {1: 1, 5: -1}.get(n % 6, 0)


def stride(d):
    t, p = 1, 2
    while p * p <= d:
        e = 0
        while d % p == 0:
            d //= p
            e += 1
        t *= p ** ((e + 1) // 2)
        p += 1
    return t * d


def theta_coeff(k):
    n = isqrt(k)
    return chi(n) * n if n * n == k else 0


def mock_coefficients(limit):
    # Multiply the Taylor series of (1+q^j)^(-2) in the defining f summands.
    values = [1] + [0] * limit
    for m in range(1, isqrt(limit) + 1):
        width = limit - m * m
        row = [1] + [0] * width
        for j in range(1, m + 1):
            row = [sum(row[k - j*r] * (-1)**r * (r+1)
                       for r in range(k // j + 1)) for k in range(width+1)]
        for k, a in enumerate(row, m * m):
            values[k] += a
    return values


def main():
    selection_tests = 0
    for d in range(1, 1501):
        t = stride(d)
        assert d % t == 0
        for n in range(d):
            assert (n*n % d == 0) == (n % t == 0), (d, n)
            selection_tests += 1
    print(f"Square-divisibility controls: {selection_tests} residues, d=1..1500")

    for d, t, scale in [(11, 11, -11), (13, 13, 13), (121, 11, -11),
                        (1331, 121, 121), (143, 143, -143)]:
        assert stride(d) == t and chi(t) * t == scale
        first = None
        for k in range(50001):
            got = theta_coeff(k) if k % d == 0 else 0
            expected = scale * theta_coeff(k // (t*t)) if k % (t*t) == 0 else 0
            assert got == expected, (d, k)
            if got and first is None:
                first = k, got
        assert first == (t*t, scale)
        print(f"d={d} t={t} scale={scale:+d} first={first} through k=50000")

    # Negative correction modes are signed by chi, while shadow weights include n.
    # Removing the matched negative modes leaves the pole of the dilated H-plus.
    for d in (11, 13, 121, 1331, 143):
        t = stride(d)
        for n in range(501):
            assert (chi(n) if n*n % d == 0 else 0) == (
                chi(t) * chi(n//t) if n % t == 0 else 0)
        print(f"d={d} holomorphic kernel pole: {-chi(t):+d} Q^({-t*t})")

    f = mock_coefficients(6)
    assert f == [1, 1, -2, 3, -3, 3, -5]
    for d in (11, 13):
        retained = [(24*j-1, a) for j, a in enumerate(f) if a and (24*j-1) % d == 0]
        assert retained == [(143, -5)]
    print(f"f[0..6]={f}; first 11 and 13 projected H-plus term: -5 Q^143")

    # Mellin removal with a finite boundary at N. Dilated sums end at floor(N/p).
    N, w = 286, 3
    def partial(bound):
        return sum((Fraction(chi(n), n**w) for n in range(1, bound+1)), Fraction())
    for p in (11, 13):
        filtered = sum(Fraction(chi(n), n**w) for n in range(1, N+1) if n % p)
        assert filtered == partial(N) - Fraction(chi(p), p**w)*partial(N//p)
    joint = sum(Fraction(chi(n), n**w) for n in range(1, N+1) if gcd(n,143)==1)
    assert joint == (partial(N) + partial(N//11)/11**w - partial(N//13)/13**w
                     - partial(N//143)/143**w)
    print("Exact rational Mellin coefficient controls: p=11, p=13, both; w=3, N=286")


if __name__ == "__main__":
    main()
