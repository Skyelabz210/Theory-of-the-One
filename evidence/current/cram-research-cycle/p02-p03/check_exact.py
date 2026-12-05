from math import gcd, lcm, prod

SAFE = (2, 3, 5, 7, 11, 13)
PACKED = (6, 35, 143)
OVERLAP = (*SAFE, 4, 121)
LANES = tuple(dict.fromkeys((*SAFE, *PACKED, *OVERLAP, 1, 36, 30030)))


def product_coefficients(limit, modulus=None):
    coefficients = [1] + [0] * limit
    if modulus is not None:
        coefficients[0] %= modulus
    for part in range(1, limit + 1):
        for degree in range(part, limit + 1):
            value = coefficients[degree] + coefficients[degree - part]
            coefficients[degree] = value if modulus is None else value % modulus
    return coefficients


def enumerate_partitions(remaining, largest):
    if remaining == 0:
        yield ()
        return
    for first in range(min(remaining, largest), 0, -1):
        for tail in enumerate_partitions(remaining - first, first):
            yield (first, *tail)


def offset_pairs(limit):
    """Generate generalized pentagonal degrees by adding first differences."""
    lower = upper = index = 0
    sign = -1
    while True:
        lower += 3 * index + 1
        upper += 3 * index + 2
        if lower > limit:
            break
        index += 1
        sign = -sign
        yield lower, upper, sign


def euler_coefficients(limit, modulus, *, discard_sign=False):
    pairs = tuple(offset_pairs(limit))
    result = [1 % modulus]
    for degree in range(1, limit + 1):
        value = 0
        for lower, upper, sign in pairs:
            if lower > degree:
                break
            if discard_sign:
                sign = 1
            value = (value + sign * result[degree - lower]) % modulus
            if upper <= degree:
                value = (value + sign * result[degree - upper]) % modulus
        result.append(value)
    return result


def readings(lanes, number):
    return tuple(number % modulus for modulus in lanes)


def recover_at_boundary(lanes, observed):
    """Reference decoder for one residue class using an explicit bounded scan."""
    return next((x for x in range(lcm(*lanes)) if readings(lanes, x) == observed), None)


limit = 120
exact = product_coefficients(limit)
enumeration_degrees = (*range(41), 57, 58)
for degree in enumeration_degrees:
    assert sum(1 for _ in enumerate_partitions(degree, degree)) == exact[degree]
per_lane = {}
for modulus in LANES:
    lane = product_coefficients(limit, modulus)
    assert lane == [p % modulus for p in exact]
    assert lane == euler_coefficients(limit, modulus)
    per_lane[modulus] = lane
assert tuple(offset_pairs(15)) == ((1, 2, 1), (5, 7, -1), (12, 15, 1))
assert euler_coefficients(5, 4, discard_sign=True)[5] != per_lane[4][5]
print(f"P02: {len(LANES)} lane moduli, degrees 0..{limit}, {len(enumeration_degrees)} independent enumeration degrees")
print("P02: signed stencil agrees on all tested lanes, lost-sign control fails at n=5 mod 4")

assert all(gcd(x, y) == 1 for i, x in enumerate(SAFE) for y in SAFE[i+1:])
assert all(gcd(x, y) == 1 for i, x in enumerate(PACKED) for y in PACKED[i+1:])
assert prod(SAFE) == prod(PACKED) == lcm(*SAFE) == lcm(*PACKED) == 30030
assert lcm(*OVERLAP) == 660660 < prod(OVERLAP)
assert len({readings(SAFE, x) for x in range(30030)}) == 30030
assert readings(OVERLAP, 0) == readings(OVERLAP, 660660)
assert recover_at_boundary((4, 6), (1, 0)) is None
print(f"P03: S6 and coprime composite layout period {lcm(*SAFE)}, overlap period {lcm(*OVERLAP)}, overlap nominal product {prod(OVERLAP)}")
assert exact[38:40] == [26015, 31185]
assert (exact[57], exact[58]) == (614154, 715220)
profiles = (
    ("S6", SAFE, ((38, 26015), (39, 1155))),
    ("packed", PACKED, ((38, 26015), (39, 1155))),
    ("overlap", OVERLAP, ((39, 31185), (57, 614154), (58, 54560))),
)
for name, lanes, fixture in profiles:
    for degree, expected_representative in fixture:
        packet = tuple(per_lane[modulus][degree] for modulus in lanes)
        representative = recover_at_boundary(lanes, packet)
        assert representative == expected_representative
        assert readings(lanes, representative) == packet
        assert expected_representative == exact[degree] % lcm(*lanes)
        print(f"{name:7} n={degree} p(n)={exact[degree]:6} packet={packet} boundary={representative}")
print("P03: p(38) < 30030 <= p(39); p(57) < 660660 <= p(58)")
