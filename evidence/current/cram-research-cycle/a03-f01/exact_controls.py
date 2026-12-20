"""Exact finite controls for the block bounds, endpoint polynomials and decoder."""

from fractions import Fraction


def times(x, y):
    a, b = x
    c, d = y
    return a * c - b * d, a * d + b * c


def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def endpoint(root, k):
    power = root
    numerator = (1, 0)
    value = (0, 0)
    for _ in range(k):
        value = add(value, times(numerator, power))
        factor = add((1, 0), power)
        numerator = times(numerator, times(factor, factor))
        power = times(power, root)
    assert numerator == (0, 0)
    return -4 * value[0], -4 * value[1]


def check_blocks():
    radii = [Fraction(1, 5), Fraction(1, 2), Fraction(4, 5),
             Fraction(9, 10), Fraction(99, 100), Fraction(999, 1000)]
    for t in radii:
        minus_prefix = Fraction(1)
        i_prefix_square = Fraction(1)
        for m in range(32):
            u, v = t ** (2 * m + 1), t ** (2 * m + 2)
            minus_block = (1 + u) * (1 - v) / ((1 - u)**2 * (1 + v)**2)
            assert minus_block >= 1 / (1 - u*u) >= 1
            minus_prefix *= minus_block
            assert minus_prefix >= 1 / (1 - t*t)

            a, u, c, v = (t ** (4 * m + j) for j in range(1, 5))
            even = (1 + u) * (1 - v) / ((1 - u)**2 * (1 + v)**2)
            i_block_square = even**2 / ((1 + a*a) * (1 + c*c))
            next_a = t ** (4 * m + 5)
            assert i_block_square >= (1 / ((1 - u*u) * (1 + a*a)))**2
            assert i_block_square >= ((1 + next_a**2) / (1 + a*a))**2
            i_prefix_square *= i_block_square
            assert i_prefix_square >= (1 / (4 * (1 - t**4)))**2
    print("Product bounds: 192 exact pair checks on the negative ray and 192 exact block checks on the imaginary ray.")


def check_fibers():
    assert 0 % 30030 == 30030 % 30030
    assert 0 % 780 == 0 and 30030 % 780 == 390
    assert 0 % 4 != 30030 % 4
    count = 0
    for residue in (0, 1, 2, 156, 30028, 30029):
        for winding in (-3, -2, -1, 0, 1, 2, 3):
            x = residue + 30030 * winding
            b, s = x % 30030, x % 4
            assert (s - b) % 2 == 0
            k = ((s - b) // 2) % 2
            assert k == winding % 2
            assert (b + 30030*k) % 780 == x % 780
            count += 1
    print(f"F01: collision 0 / 30030, then {count} exact signed decoder cases with authentic mod-4 sisters.")


if __name__ == "__main__":
    assert __debug__
    assert endpoint((-1, 0), 1) == (4, 0)
    assert endpoint((0, 1), 2) == (0, 4)
    print("Endpoint polynomials: (-1, 4) and (i, 4i), checked over Gaussian integers.")
    check_blocks()
    check_fibers()
