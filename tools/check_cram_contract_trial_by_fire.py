#!/usr/bin/env python3
"""Exact reference checks for the CRAM Safe Basis and rule set.

Run: python3 tools/check_cram_contract_trial_by_fire.py

This is an arithmetic reference suite. It does not claim to execute the
Python instance contract, Lean proofs, Rust integration, or production runtime.
"""
from itertools import product
from math import gcd, lcm, prod

S6 = (2, 3, 5, 7, 11, 13)
M = prod(S6)


def signed_class(value, modulus):
    residue = value % modulus
    return residue if 2 * residue < modulus else residue - modulus


def overlap_winding(x, anchor):
    d = gcd(M, anchor)
    reduced = anchor // d
    if reduced == 1:
        return 0
    delta = ((x % anchor) - (x % M)) // d
    return (delta * pow(M // d, -1, reduced)) % reduced


def transduce(x, target):
    h = target // gcd(M, target)
    anchor = M * h
    q = overlap_winding(x, anchor)
    return ((x % M) % target + (M % target) * (q % target)) % target


def star_winding(x, c, sign):
    anchor = c * M + sign
    return (sign * c * ((x % M) - (x % anchor))) % anchor


def active_star_period(x):
    p = M
    while not (-p // 2 < x // p < p // 2):
        p *= p + 1
    return p


def defect(period, x, sister):
    shell = x % period
    anchor_read = x % (period + 1)
    kappa = signed_class(shell - anchor_read, period)
    return (x % sister - anchor_read - (period + 1) * (kappa % sister)) % sister


def main():
    # Primary address uniqueness and six omission witnesses.
    addresses = {tuple(x % p for p in S6) for x in range(M)}
    assert len(addresses) == M
    for p in S6:
        witness = M // p
        assert all(witness % q == 0 for q in S6 if q != p)
        assert witness % p != 0

    # Coordinatewise ring laws, exhaustive on every prime lane.
    pairs = sum(p * p for p in S6)
    for p in S6:
        for a, b in product(range(p), repeat=2):
            assert (a + b) % p == ((a % p) + (b % p)) % p
            assert (a - b) % p == ((a % p) - (b % p)) % p
            assert (a * b) % p == ((a % p) * (b % p)) % p

    # The 2730 x 11 foliation reconstructs every primary address.
    for x in range(M):
        r0 = (x % M) % 2730
        k = (6 * ((x % 11) - r0)) % 11
        assert (r0 + 2730 * k) % M == x % M

    # Extension distance bounds.
    assert prod(sorted((*S6, 17, 19))[:6]) == M > M - 1
    assert prod(sorted((*S6, 17, 19, 23))[:7]) == 510510 > 65535

    sources = (-10**80, -10**12, -30031, -1, 0, 1,
               30030, 30031, 10**12, 10**80)
    targets = (1, 2, 4, 11, 17, 22, 34, 77, 121, 143,
               484, M, M * M, 2**40 * 3**20)

    transduction = 0
    for x, target in product(sources, targets):
        assert transduce(x, target) == x % target
        transduction += 1

    star = 0
    for x, c, sign in product(sources, (1, 2, 7), (-1, 1)):
        anchor = c * M + sign
        assert gcd(M, anchor) == 1
        assert star_winding(x, c, sign) == (x // M) % anchor
        star += 1

    overlap = 0
    for x, anchor in product(sources, (4, 8, 11, 22, 44, 121, 242,
                                       17, 37, 73, 89, 30030, 60060)):
        reduced = anchor // gcd(M, anchor)
        assert overlap_winding(x, anchor) == (x // M) % reduced
        overlap += 1

    # LCM theorem versus one-sister implementation gate at target 484.
    h = 484 // gcd(M, 484)
    resolutions = (4 // gcd(M, 4), 121 // gcd(M, 121))
    assert (h, resolutions, lcm(*resolutions)) == (22, (2, 11), 22)
    assert all(resolution % h != 0 for resolution in resolutions)

    # Fixed base-anchor T03f counterexamples, then active-lift controls.
    base_failures = [(x, a) for x in (10**12, -(10**12))
                     for a in (17, 19, 23, 37, 73, 89, 121)
                     if defect(M, x, a) != 0]
    assert base_failures
    lifted = 0
    for x in sources:
        p = active_star_period(x)
        for a in (17, 19, 23, 37, 73, 89, 121):
            assert defect(p, x, a) == 0
            lifted += 1

    # If H_shadow means bijectivity, nonunit multiplication is not admissible.
    images = {c: len({(c * x) % 6 for x in range(6)}) for c in range(6)}
    assert images == {0: 1, 1: 6, 2: 3, 3: 2, 4: 3, 5: 6}

    # Prime-power reduced depth and zero-divisor witness.
    assert 121 // gcd(M, 121) == 11
    assert 289 // gcd(M, 289) == 289
    assert (2 * 2) % 4 == (0 * 2) % 4 == 0

    # Distinct Lane-11 square observables.
    r = 4
    midpoint = int(2 * (r * r % 11) >= 11)
    wrap = (r * r) // 11
    assert (midpoint, wrap) == (0, 1)

    print("PASS primary tuples:", len(addresses))
    print("PASS ring-law assertions:", pairs * 3)
    print("PASS 11-sheet addresses:", M)
    print("PASS extension distance bounds: B8 and B8+23")
    print("PASS fifth-operator cases:", transduction)
    print("PASS star orientation cases:", star)
    print("PASS overlapping-sister cases:", overlap)
    print("PASS pooled LCM witness: target 484, h=22, sisters 4 and 121")
    print("EXPECTED fixed-A_ADJ T03f counterexamples:", len(base_failures))
    print("PASS active-lift T03f checks:", lifted)
    print("EXPECTED non-bijective ring multiplications: Z/6Z")
    print("PASS prime-power depth and Lane-11 observable controls")


if __name__ == "__main__":
    main()
