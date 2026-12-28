#!/usr/bin/env python3
"""Exact generalized K-elimination and target-transduction controls.

This is an observation/target test over the fixed S6 primary.  Target and
anchor moduli are query views, not compute lanes.  No prime-power primary lane,
p-adic lane tower, float, factorization or Garner reconstruction is used.
"""
from math import gcd

S6 = (2, 3, 5, 7, 11, 13)
M = 30_030
assert M == __import__("math").prod(S6)


def mod(x: int, m: int) -> int:
    if m <= 0:
        raise ValueError("modulus must be positive")
    return x % m


def inverse(a: int, m: int) -> int:
    """Extended-Euclid inverse; m=1 is the trivial quotient ring."""
    if m == 1:
        return 0
    old_r, r = a % m, m
    old_s, s = 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    if old_r != 1:
        raise ValueError(f"reduced multiplier is not a unit: gcd={old_r}")
    return old_s % m


def reduced_period(M: int, target: int) -> int:
    """h_b = b/gcd(M,b), the exact winding precision used by target b."""
    if M <= 0 or target <= 0:
        raise ValueError("M and target must be positive")
    return target // gcd(M, target)


def generalized_k_residue(r: int, s: int, M: int, anchor: int) -> int:
    """Derive K mod anchor/gcd(M,anchor) from same-source readings.

    If d=gcd(M,A), then (s-r)/d is exact and M/d is a unit modulo A/d.
    No full integer K is produced or retained.
    """
    if M <= 0 or anchor <= 0:
        raise ValueError("M and anchor must be positive")
    d = gcd(M, anchor)
    delta = s - r
    if delta % d:
        raise ValueError("T05 overlap failure: (s-r) is not divisible by gcd(M,A)")
    precision = anchor // d
    if precision == 1:
        return 0
    unit = M // d
    return (((delta // d) * inverse(unit, precision)) % precision)


def target_projection(r: int, k_residue: int, M: int, target: int) -> int:
    """Fifth-operator projection, using only target-sized reductions."""
    return (r % target + (M % target) * (k_residue % target)) % target


def read_target(r: int, s: int, M: int, anchor: int, target: int) -> int:
    """Fail closed unless this one anchor resolves the target by itself."""
    h = reduced_period(M, target)
    precision = anchor // gcd(M, anchor)
    if precision % h:
        raise ValueError(f"target unreadable: need reduced precision {h}, have {precision}")
    k = generalized_k_residue(r, s, M, anchor)
    return target_projection(r, k % h, M, target)


def main() -> None:
    # The same-source producer reads the requested composite anchor.  The
    # primary remains S6; A=M*h is one dependent composite observation, not
    # a new lane or a prime-power compute channel.
    targets = sorted(set(range(1, 501)) | {
        455, 484, 1001, 1332, 2664, 30_031, 60_061, 65_537,
        99_991 * 99_989, 7 * 11 * 13 * 17 * 19,
    })
    source_oracles = (
        -(10**30) + 17, -M * 12_345 - 1, -M - 1, -M, -1, 0, 1,
        M - 1, M, M * 12_345 - 1, M * 12_345, M * 12_345 + 1,
        10**30 + 21,
    )

    universal_checks = 0
    for target in targets:
        h = reduced_period(M, target)
        anchor = M * h
        assert gcd(M, anchor) == M
        assert anchor // gcd(M, anchor) == h
        for X in source_oracles:
            r, s = mod(X, M), mod(X, anchor)
            k = generalized_k_residue(r, s, M, anchor)
            assert k == (X // M) % h
            assert read_target(r, s, M, anchor, target) == mod(X, target)
            universal_checks += 1

    # Existing composite observation inventory from the owner contract.  Each
    # target is tested against one tray at a time: no CRT join of incomplete K
    # classes.  This measures the next-observation demand of the current set.
    existing_anchors = (
        M + 1, M - 1, 260, 365, 584, 819, 242, 11_960, 36, 530, 455, 60_061,
    )
    individually_readable = 0
    needs_observation = 0
    existing_anchor_checks = 0

    for target in targets:
        h = reduced_period(M, target)
        covering = next(
            (a for a in existing_anchors if (a // gcd(M, a)) % h == 0),
            None,
        )
        if covering is not None:
            individually_readable += 1
            for X in source_oracles:
                r, s = mod(X, M), mod(X, covering)
                assert read_target(r, s, M, covering, target) == mod(X, target)
                existing_anchor_checks += 1
        else:
            needs_observation += 1
            # Exact alias witness: 0 and M*(A/gcd(M,A)) agree on both
            # observations for this anchor. If h does not divide its reduced
            # precision, they differ on the requested target.
            for anchor in existing_anchors:
                precision = anchor // gcd(M, anchor)
                x0, x1 = 0, M * precision
                assert mod(x0, M) == mod(x1, M)
                assert mod(x0, anchor) == mod(x1, anchor)
                if mod(x0, target) != mod(x1, target):
                    break
            else:
                raise AssertionError("no one-anchor collision witness found")

    assert universal_checks == 6_604
    assert existing_anchor_checks == 1_859
    assert universal_checks + existing_anchor_checks == 8_463
    assert individually_readable == 143
    assert needs_observation == 365
    print(
        "PASS generalized K/target transport: "
        f"{universal_checks} target-specific checks; {len(targets)} target moduli; "
        f"{existing_anchor_checks} existing-anchor projections; "
        f"{universal_checks + existing_anchor_checks} total projections; "
        f"{individually_readable} individually readable; "
        f"{needs_observation} need another same-source observation."
    )


if __name__ == "__main__":
    main()
