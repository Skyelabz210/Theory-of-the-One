#!/usr/bin/env python3
"""Measure the Watson root at -1 in the exceptional characteristics 2 and 3.

Delta_k = W - (D-1)B is the unreduced integer Watson difference used by
FORWatsonCongruence.lean. All arithmetic is exact over the integers or Z/pZ.
Taylor coefficients at -1 are computed in Z[Y]/(Y^T) after substituting
X = Y-1, which commutes with coefficient reduction.
"""

import argparse
from hashlib import sha256
import json
from math import comb
from pathlib import Path

from check_watson_even_roots import (divide_x_power_plus_one, finite_values,
                                     require, scaled_boundary_row, watson_head)


FULL_DEGREE_LAST = 40
TAYLOR_LAST = 600
MULTIPLICITY_CAP = 130
CLOSED_FORM_RANGE = (5, 200)
BITSET_LAST = 256


def full_difference(k):
    """The ascending integer coefficients of Delta_k at full degree."""
    first = 1 if k % 2 == 0 else 2
    den_degree = k*k + (first-1)*k
    u_degree = k*k
    width = den_degree + u_degree + 1
    den, difference = watson_head(k, width, first)
    unimodal, _ = finite_values(k, width)
    target = scaled_boundary_row(k, unimodal)
    den[0] -= 1
    for j, coefficient in enumerate(den):
        if coefficient:
            for i in range(u_degree+1):
                difference[j+i] -= coefficient*target[i]
    return difference


def monic_divide(coefficients, divisor):
    """Divide by a monic integer polynomial; both ascending."""
    work = coefficients.copy()
    d = len(divisor)-1
    require(divisor[-1] == 1, "divisor is not monic")
    quotient = [0]*max(len(work)-d, 1)
    for degree in range(len(work)-1, d-1, -1):
        c = work[degree]
        if c:
            quotient[degree-d] = c
            for i, b in enumerate(divisor):
                work[degree-d+i] -= c*b
    return quotient, work[:d]


def value_at_minus_one(coefficients):
    return sum(c if i % 2 == 0 else -c for i, c in enumerate(coefficients))


def truncated_mul(a, b, size, modulus):
    result = [0]*size
    for i, x in enumerate(a):
        if x:
            for j in range(size-i):
                result[i+j] += x*b[j]
    return [x % modulus for x in result] if modulus else result


def shifted_power(exponent, size, modulus):
    """(Y-1)^exponent modulo Y^size."""
    row = [comb(exponent, i)*(-1)**(exponent-i) if i <= exponent else 0 for i in range(size)]
    return [x % modulus for x in row] if modulus else row


def combine(a, b, scale, modulus):
    row = [x+scale*y for x, y in zip(a, b)]
    return [x % modulus for x in row] if modulus else row


def taylor_at_minus_one(k, size, modulus=None):
    """[Y^j] Delta_k(Y-1) for j < size, over Z or Z/modulus."""
    first = 1 if k % 2 == 0 else 2
    one = [1] + [0]*(size-1)
    numerator = [0]*size
    suffix = one
    for n in reversed(range(k)):
        suffix = truncated_mul(suffix, combine(one, shifted_power(2*n+first, size, modulus), 1, modulus),
                               size, modulus)
        numerator = combine(numerator, truncated_mul(shifted_power(n*n, size, modulus), suffix, size, modulus),
                            (-1)**n, modulus)
    unimodal = [0]*size
    product = one
    for n in range(k):
        unimodal = combine(unimodal, truncated_mul(product, shifted_power(n+1, size, modulus), size, modulus),
                           1, modulus)
        factor = combine(one, shifted_power(n+1, size, modulus), 1, modulus)
        product = truncated_mul(product, truncated_mul(factor, factor, size, modulus), size, modulus)
    if k % 2:
        boundary = combine([0]*size, unimodal, -2, modulus)
    else:
        boundary = combine(one, unimodal, 1, modulus)
    den_minus_one = combine(suffix, one, -1, modulus)
    return combine(numerator, truncated_mul(den_minus_one, boundary, size, modulus), -1, modulus)


def multiplicity(k, prime, size):
    for j, c in enumerate(taylor_at_minus_one(k, size, prime)):
        if c % prime:
            return j
    return None


def valuation(n, p):
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def predicted_char_two(k):
    return 2**(valuation(k, 2)+1)


def predicted_char_three(k):
    if k % 3 == 0:
        return 3**valuation(k, 3)
    if k % 2 and k % 3 == 2:
        return 4 if k % 18 == 17 else 3
    return 1


def odd_closed(k):
    """[Y^j]Delta_k(Y-1), j = 0..4, for odd k >= 5, as exact integers."""
    a3, r3 = divmod(k*(k**5+3*k**4+6*k**3+16*k**2+41*k+83), 3)
    a4, r4 = divmod(-k*(k**7+4*k**6+10*k**5+34*k**4+127*k**3+430*k**2+1236*k+2718), 12)
    require(r3 == 0 and r4 == 0, f"closed form not integral at odd k={k}")
    return [0, 2*k*(k+1), -k*(k**3+2*k**2+3*k+5), a3, a4]


def even_closed(k):
    """[Y^j]Delta_k(Y-1), j = 0..4, for even k >= 6, as exact integers."""
    a3, r3 = divmod(k*(6*k**4-39*k**3+152*k**2-351*k+358), 6)
    a4, r4 = divmod(-k*(2*k**6-19*k**5+125*k**4-624*k**3+2043*k**2-3770*k+3257), 6)
    require(r3 == 0 and r4 == 0, f"closed form not integral at even k={k}")
    return [0, 2*k, -k*(2*k**2-7*k+9), a3, a4]


def check_full_degree():
    """Over F_2, (X^k+1)^2 divides Delta_k and its cofactor is 1 at X=1."""
    rows = []
    for k in range(1, FULL_DEGREE_LAST+1):
        difference = full_difference(k)
        _, remainder = divide_x_power_plus_one(difference, k)
        require(not any(remainder), f"X^k+1 does not divide Delta_k at k={k}")
        square = [0]*(2*k+1)
        square[0], square[k], square[2*k] = 1, 2, 1
        cofactor, rest = monic_divide(difference, square)
        require(all(c % 2 == 0 for c in rest), f"(X^k+1)^2 does not divide Delta_k mod 2 at k={k}")
        value = value_at_minus_one(cofactor) % 2
        require(value == 1, f"cofactor vanishes mod 2 at k={k}")
        expected = predicted_char_two(k)
        coefficients = [x % 2 for x in difference]
        observed = multiplicity_full(coefficients, 2)
        require(observed == expected, f"full-degree char-2 multiplicity at k={k}")
        observed3 = multiplicity_full([x % 3 for x in difference], 3)
        require(observed3 == predicted_char_three(k), f"full-degree char-3 multiplicity at k={k}")
        rows.append({"k": k, "char2_square_divides": True, "char2_cofactor_at_one": value,
                     "char2_multiplicity": observed, "char3_multiplicity": observed3})
    return {"half_orders": [1, FULL_DEGREE_LAST], "rows": rows}


def multiplicity_full(coefficients, prime):
    work = coefficients.copy()
    count = 0
    while True:
        while work and work[-1] % prime == 0:
            work.pop()
        require(work, f"zero polynomial modulo {prime}")
        quotient, remainder = divide_x_power_plus_one(work, 1)
        if remainder[0] % prime:
            return count
        work = [x % prime for x in quotient]
        count += 1


def f2_mul(a, b):
    """Multiply F_2 polynomials stored as integer bitsets (bit i is the X^i coefficient)."""
    if bin(a).count("1") > bin(b).count("1"):
        a, b = b, a
    result, shift = 0, 0
    while a:
        if a & 1:
            result ^= b << shift
        a >>= 1
        shift += 1
    return result


def f2_divmod(a, b):
    db = b.bit_length()-1
    quotient = 0
    while a and a.bit_length()-1 >= db:
        s = a.bit_length()-1-db
        quotient |= 1 << s
        a ^= b << s
    return quotient, a


def f2_difference(k):
    """Delta_k reduced modulo 2, as a bitset. Signs vanish and -2U is zero."""
    first = 1 if k % 2 == 0 else 2
    numerator, suffix = 0, 1
    for n in reversed(range(k)):
        suffix = f2_mul(suffix, 1 | (1 << (2*n+first)))
        numerator ^= suffix << (n*n)
    unimodal, product = 0, 1
    for n in range(k):
        unimodal ^= product << (n+1)
        product = f2_mul(product, 1 | (1 << (2*n+2)))
    boundary = 1 ^ unimodal if k % 2 == 0 else 0
    return numerator ^ f2_mul(suffix ^ 1, boundary)


def check_char_two_square():
    """(X^k+1)^2 = X^(2k)+1 divides Delta_k over F_2 with cofactor 1 at X = 1, for every k."""
    for k in range(1, BITSET_LAST+1):
        cofactor, remainder = f2_divmod(f2_difference(k), 1 | (1 << (2*k)))
        require(remainder == 0, f"(X^k+1)^2 does not divide Delta_k over F_2 at k={k}")
        require(bin(cofactor).count("1") % 2 == 1, f"cofactor vanishes at 1 for k={k}")
    covered = [k for k in range(1, BITSET_LAST+1) if predicted_char_two(k) > MULTIPLICITY_CAP]
    return {"half_orders": [1, BITSET_LAST], "square_divides_with_unit_cofactor": BITSET_LAST,
            "implied_multiplicity": "2^(v_2(k)+1)", "covers_taylor_skips": covered}


def check_taylor_classification():
    skipped = []
    counts = {2: 0, 3: 0}
    exceptional = []
    for k in range(1, TAYLOR_LAST+1):
        for prime, predicted in ((2, predicted_char_two), (3, predicted_char_three)):
            expected = predicted(k)
            if expected > MULTIPLICITY_CAP:
                skipped.append({"prime": prime, "k": k, "predicted": expected})
                continue
            observed = multiplicity(k, prime, expected+1)
            require(observed == expected, f"multiplicity {observed} != {expected} at k={k} modulo {prime}")
            counts[prime] += 1
            if prime == 3 and k % 2 and k % 3 == 2 and k < 120:
                exceptional.append({"k": k, "multiplicity": observed})
    return {"half_orders": [1, TAYLOR_LAST], "cap": MULTIPLICITY_CAP, "checked": counts,
            "skipped_above_cap": skipped, "char3_odd_k_plus_one_divisible": exceptional}


def check_closed_forms():
    low, high = CLOSED_FORM_RANGE
    for k in range(low, high+1):
        expected = odd_closed(k) if k % 2 else even_closed(k)
        require(taylor_at_minus_one(k, 5) == expected, f"closed Taylor form fails at k={k}")
    small = {k: taylor_at_minus_one(k, 5) for k in range(1, low)}
    return {"range": [low, high], "orders": 5, "below_range": small,
            "odd": ["0", "2k(k+1)", "-k(k^3+2k^2+3k+5)", "k(k^5+3k^4+6k^3+16k^2+41k+83)/3",
                    "-k(k^7+4k^6+10k^5+34k^4+127k^3+430k^2+1236k+2718)/12"],
            "even": ["0", "2k", "-k(2k^2-7k+9)", "k(6k^4-39k^3+152k^2-351k+358)/6",
                     "-k(2k^6-19k^5+125k^4-624k^3+2043k^2-3770k+3257)/6"]}


def char_three_reduction():
    """Assuming the odd closed forms, the exceptional class depends on k mod 9 and k mod 36."""
    cubic = {}
    for r in range(9):
        if r % 3 == 2:
            value = r*(r**5+3*r**4+6*r**3+16*r**2+41*r+83) % 9
            require(value % 3 == 0, "cubic residue is not divisible by 3")
            cubic[r] = value // 3
    quartic = {}
    for r in range(36):
        if r % 2 and r % 9 == 8:
            value = -r*(r**7+4*r**6+10*r**5+34*r**4+127*r**3+430*r**2+1236*r+2718) % 36
            require(value % 12 == 0, "quartic residue is not divisible by 12")
            quartic[r] = value // 12
    require(cubic == {2: 1, 5: 2, 8: 0}, f"cubic residues {cubic}")
    require(all(v % 3 for v in quartic.values()), f"quartic residues {quartic}")
    return {"cubic_mod3_by_k_mod9": cubic, "quartic_mod3_by_k_mod36": quartic}


def controls():
    """The p > 3 formula is not valid at p = 2, 3."""
    rows = []
    for prime, k, generic in ((3, 5, 2), (3, 17, 2), (2, 1, 1), (2, 4, 4)):
        observed = multiplicity(k, prime, 20)
        require(observed != generic, f"control did not separate at k={k}, p={prime}")
        rows.append({"prime": prime, "k": k, "generic_formula": generic, "observed": observed})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    result = json.dumps({"status": "PASS", "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                         "full_degree": check_full_degree(), "char2_square_bitset": check_char_two_square(), "taylor_classification": check_taylor_classification(),
                         "closed_taylor_forms": check_closed_forms(), "char3_reduction": char_three_reduction(),
                         "controls": controls()}, indent=2) + "\n"
    if args.receipt:
        args.receipt.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
