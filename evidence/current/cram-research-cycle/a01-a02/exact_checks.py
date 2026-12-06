#!/usr/bin/env python3
"""Finite controls for A02 and C05. All computations use integers."""


def partitions(n, upper=None):
    if not n:
        yield ()
    else:
        for p in range(min(n, upper if upper is not None else n), 0, -1):
            for rest in partitions(n - p, p):
                yield (p, *rest)


def crank(parts):
    ones = parts.count(1)
    return sum(p > ones for p in parts) - ones if ones else max(parts, default=0)


def sign(k):
    return 1 - 2 * (k % 2)


def convolve(a, b):
    return [sum(a[k] * b[d - k] for k in range(d + 1)) for d in range(len(a))]


def sector_controls():
    first = {}
    for absolute in range(1, 132):
        for m in (absolute, -absolute):
            if m % 6 == 1:
                first.setdefault((-m * m) % 11, (m, m * m, 4 * m))
    assert sorted(set(range(11)) - first.keys()) == [1, 3, 4, 5, 9]
    assert first == {0: (-11, 121, -44), 2: (19, 361, 76), 6: (7, 49, 28),
                     7: (13, 169, 52), 8: (-5, 25, -20), 10: (1, 1, 4)}
    assert (1 % 11) != ((-1) % 11)
    print("A02 leading (signed label, square, xi coefficient):", sorted(first.items()))
    print("A02 sign control: exponent 1 occurs in completion class 10, never class 1.")


def crank_controls(N=160, direct=32):
    euler = [1] + [0] * N
    for j in range(1, N + 1):
        for k in range(N, j - 1, -1):
            euler[k] -= euler[k - j]

    # Write (1 + q^j)^(-2) as product of two geometric inverses.
    euler_crank = euler[:]
    for j in range(1, N + 1):
        for _ in range(2):
            for k in range(j, N + 1):
                euler_crank[k] -= euler_crank[k - j]

    direct_crank = [sum(sign(crank(p)) for p in partitions(n)) for n in range(direct + 1)]
    assert (crank((7,)), crank((3, 1, 1, 1, 1))) == (7, -4)
    assert 7 % 11 == (-4) % 11 and sign(7) != sign(-4)
    assert (euler_crank[1], direct_crank[1]) == (-3, -1)
    assert all(euler_crank[n] == direct_crank[n] - 2 * int(n == 1)
               for n in range(direct + 1))

    shadow = [0] * (N + 1)
    for m in range(1 - 24 * N, 2 + 24 * N):
        if m % 6 == 1:
            n, remainder = divmod(m * m - 1, 24)
            assert not remainder
            if 0 <= n <= N:
                assert shadow[n] == 0
                shadow[n] = m
    assert convolve(convolve(euler, euler), euler_crank) == shadow
    wrong = convolve(convolve(euler[:direct + 1], euler[:direct + 1]), direct_crank)
    assert wrong[1] == -3 and shadow[1] == -5
    print(f"C05 Euler-square convolution: {N + 1} coefficients against signed unary squares.")
    print(f"C05 direct partition enumeration: {direct + 1} degrees, singleton correction -2.")
    print("C05 collision: (7) and (3,1,1,1,1) have residue 7 mod 11 and opposite signs.")


if __name__ == "__main__":
    assert __debug__
    sector_controls()
    crank_controls()
