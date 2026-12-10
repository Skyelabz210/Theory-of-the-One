"""Exact independent replay of the square-degree shadow Dirichlet coefficients."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import gcd, prod

PRIMARY = (2, 3, 5, 7, 11, 13)
PERIOD = prod(PRIMARY)
SQUARES_11 = {x*x % 11 for x in range(1, 11)}


def chi6(n):
    # Induce the nontrivial character modulo 3 by killing even inputs.
    if gcd(n, 6) != 1:
        return 0
    return 1 if n % 3 == 1 else -1


def signed_source(bound):
    """Bilateral 6j+1 formula. Attach the six readings to this same occurrence."""
    for j in range((-bound-1)//6, bound//6+1):
        m = 6*j+1
        if abs(m) <= bound:
            yield m, tuple(m % p for p in PRIMARY)


def packets(bound):
    all_degrees, zero, complement = {}, {}, {}
    for m, lanes in signed_source(bound):
        d, c = m*m, 4*m
        assert d not in all_degrees
        all_degrees[d] = c
        (zero if lanes[4] == 0 else complement)[d] = c
    return all_degrees, zero, complement


def sum_coefficients(packet, s):
    return sum((Fraction(a, d**s) for d, a in packet.items()), Fraction(0))


def root_sum(bound, w):
    return sum((Fraction(chi6(n), n**w) for n in range(1, bound+1)), Fraction(0))


def main():
    assert PERIOD == 30030
    assert all(chi6(a*b) == chi6(a)*chi6(b) for a,b in product(range(6), repeat=2))
    bound = 4037
    full, zero, complement = packets(bound)
    for n in range(1, bound+1):
        d = n*n
        a = 4*n*chi6(n)
        assert full.get(d, 0) == a
        assert zero.get(d, 0) == (a if d % 11 == 0 else 0)
        legendre_degree = 0 if d % 11 == 0 else (1 if d % 11 in SQUARES_11 else -1)
        assert complement.get(d, 0) == legendre_degree*a
    # Independently enumerate all Fourier degrees through 65^2, including every nonsquare.
    small = packets(65)[0]
    expected = {n*n: 4*n*chi6(n) for n in range(1,66) if chi6(n)}
    assert [small.get(d,0) for d in range(65**2+1)] == [expected.get(d,0) for d in range(65**2+1)]
    print(f"Checked {bound} root indices, {len(full)} nonzero signed coefficients, and all 4226 low degrees.")
    print(f"At root cutoff {bound}, sector 0 has {len(zero)} nonzero terms and its complement has {len(complement)}.")
    for s in (2,3):
        w = 2*s-1
        whole = sum_coefficients(full,s)
        selected = sum_coefficients(zero,s)
        assert whole == 4*root_sum(bound,w)
        assert selected == -Fraction(4,11**w)*root_sum(bound//11,w)
        assert sum_coefficients(complement,s) == whole-selected
        # The selected prefix corresponds to a shorter full prefix. Use the correct cutoff.
        assert selected != -Fraction(1,11**w)*whole
        # Hash canonical numerator/denominator bytes (no decimal-string size cap).
        digest = sha256()
        for k in (whole.numerator, whole.denominator, selected.numerator, selected.denominator):
            raw = abs(k).to_bytes(max(1,(abs(k).bit_length()+7)//8),'big')
            digest.update(bytes([k<0])+len(raw).to_bytes(4,'big')+raw)
        print(f"s={s}, w={w}: exact rational prefix and cutoff-matched sector identity; digest {digest.hexdigest()}")
    assert sum_coefficients(packets(6)[0],2) == Fraction(496,125)
    assert sum_coefficients(packets(66)[1],2) == -Fraction(496,166375)
    print("Hand fixture at s=2: full through root 6 = 496/125; selected through root 66 = -496/166375.")
    assert (full[1], full[23*23], full[121]) == (4,-92,-44)
    assert 1%22 == 23%22 and 1%11 == 23**2%11
    a,b = 1, 1-PERIOD
    assert a%6 == b%6 == 1 and tuple(a%p for p in PRIMARY)==tuple(b%p for p in PRIMARY)
    assert (a*a)%11 == (b*b)%11 and (4*a,4*b) == (4,-120116)
    print("Magnitude 1/23: same mod-22 and square phase, coefficients +4/-92; degree 121 has -44.")
    print("Signed lattice 1/-30029: all six primary lanes agree; coefficients +4/-120116.")
    print("PASS")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    main()
