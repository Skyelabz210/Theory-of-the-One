"""Read a scaled pressure difference from six finite, balanced field residues."""

from math import isqrt


def order(x, p, width):
    if x == 0:
        return width
    v = 0
    while x % p == 0:
        x //= p
        v += 1
    return v


def pressure_pair(p, scale, field_digits, digits, planes, fields):
    """Coordinates are (d0,J0,d1,J1,d2,J2) after scaling by p**scale."""
    if p < 5 or any(p % q == 0 for q in range(2, isqrt(p) + 1)):
        raise ValueError("the packet read requires a prime of at least five")
    if scale < 0 or min(digits, field_digits) < 1:
        raise ValueError("the scale must be nonnegative and both widths positive")
    if len(planes) != 2 or planes[0] == planes[1] or any(i not in range(3) for i in planes):
        raise ValueError("choose two distinct planes from 0, 1, 2")
    if len(fields) != 6:
        raise ValueError("provide the six interleaved scaled fields")
    ring = p ** field_digits
    if sum(fields[::2]) % ring or sum(fields[1::2]) % ring:
        raise ValueError("density and momentum must each balance at the declared width")
    background = 0 if scale >= field_digits else 10000 * p ** scale
    rho = [(background + d) % ring for d in fields[::2]]
    j = [v % ring for v in fields[1::2]]
    r = [order(x, p, field_digits) for x in rho]
    s = [order(x, p, field_digits) for x in j]
    if field_digits in r:
        raise ValueError("a density valuation needed for the scale is unresolved")
    beta = max(0, *(v - 2*u for v, u in zip(r, s)))
    values = []
    for i in planes:
        shift = beta + 2*s[i] - r[i]
        needed = digits - shift
        if needed <= 0:
            values.append(0)
            continue
        if needed > min(field_digits - r[i], field_digits - s[i]):
            raise ValueError(f"insufficient unit digits on plane {i} for this pressure read")
        modulus = p ** needed
        denominator = rho[i] // p ** r[i]
        momentum = j[i] // p ** s[i]
        unit = (momentum * momentum % modulus) * pow(2 * denominator, -1, modulus) % modulus
        values.append(p ** shift * unit)
    return beta, (values[0] - values[1]) % p ** digits
