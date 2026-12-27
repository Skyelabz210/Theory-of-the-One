#!/usr/bin/env python3
"""Exact continuum CRAM controls: adaptive StarLift, generalized K-elimination,
two-sided winding, LCM/Recombinant CRT coordination, and FPD sister readout.

Run from the repository root:
    python3 tools/check_continuum_lift_fpd.py

This imports the executable reference contract in AGENTS.md rather than
reimplementing its state machine. All arithmetic tests use Python integers;
there are no floating-point operations in the CRAM test paths.
"""
from __future__ import annotations

import json
import math
import random
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = runpy.run_path(str(ROOT / "AGENTS.md"))
Config = CONTRACT["Config"]
State = CONTRACT["State"]
run_controls = CONTRACT["run_controls"]
M = CONTRACT["M"]
S6 = CONTRACT["S6"]
inside = CONTRACT["_inside"]

RNG = random.Random(0x3637_2026_1227)


def random_signed(bits: int) -> int:
    value = RNG.getrandbits(bits)
    return -value if RNG.randrange(2) else value


def decimal_digits(value: int) -> int:
    """Exact decimal digit count without Python's large-int string limit."""
    value = abs(value)
    if value == 0:
        return 1
    digits = 0
    chunk = 10**9
    while value >= chunk:
        value //= chunk
        digits += 9
    return digits + len(str(value))


def check_contract_controls() -> dict:
    cfg = Config((34, 57, 115, 203, 341, 481))
    result = run_controls(cfg)
    assert result["distinct primary tuples"] == M
    assert result["T05 incompatible pair refused"]
    assert result["T08b single-tray step refused"]
    assert result["O8 foreign splice refused"]
    assert result["oracle (transduction, boundary read)"] == "agree"
    return result


def check_adaptive_starlift() -> dict:
    cfg = Config((34, 57, 115, 203, 341, 481))
    values = [
        0, 1, -1, 12_345, -(10**30), 10**100, -(10**100),
        10**1_000 + 987_654_321, -(10**1_000 + 987_654_321),
        10**10_000 + 123_456_789, -(10**10_000 + 123_456_789),
    ]
    largest_digits = 0
    max_lifts = 0

    for index, x in enumerate(values):
        state = State.ingest(cfg, x, "continuum-probe", index)
        assert state.boundary_X() == x
        assert not hasattr(state, "K"), "K must remain derived, not stored"
        shell, anchor = state.pair()
        assert anchor.mod == shell.mod + 1
        k = state.K_signed()
        assert inside(k, shell.mod), "active winding escaped its local signed window"
        largest_digits = max(largest_digits, decimal_digits(shell.mod))
        lifts = 0
        p = M
        while p != shell.mod:
            p = p * (p + 1)
            lifts += 1
            assert lifts < 64
        max_lifts = max(max_lifts, lifts)

    # Cross multiple rung boundaries in both directions. Every tray moves
    # under the same Update Law; a lift is inserted before the active window
    # would be crossed.
    state = State.ingest(cfg, 12_345, "continuum-step", 0)
    expected = 12_345
    deltas = [
        10**30, -(10**30), 10**100, -(10**100),
        10**1_000, -(10**1_000), 10**10_000, -(10**10_000),
    ]
    for event, delta in enumerate(deltas, 1):
        state = state.step_add(delta, event)
        expected += delta
        assert state.boundary_X() == expected
        assert not hasattr(state, "K")
        shell, anchor = state.pair()
        assert anchor.mod == shell.mod + 1
        assert inside(state.K_signed(), shell.mod)
        largest_digits = max(largest_digits, decimal_digits(shell.mod))

    return {
        "source_cases": len(values),
        "step_updates": len(deltas),
        "largest_active_shell_decimal_digits": largest_digits,
        "maximum_lifts_seen": max_lifts,
        "exact_boundary_readback": True,
        "stored_K_field": False,
    }


def check_generalized_k_elimination(cases: int = 50_000) -> int:
    # For arbitrary positive M,A, d=gcd(M,A), h=A/d. The only inverse is
    # (M/d)^(-1) mod h, which exists by construction. No interval for X or K.
    for _ in range(cases):
        shell = RNG.randint(1, 10**12)
        anchor = RNG.randint(1, 10**12)
        x = random_signed(RNG.randint(1, 4096))
        d = math.gcd(shell, anchor)
        h = anchor // d
        defect = (x % anchor) - (x % shell)
        assert defect % d == 0
        if h == 1:
            got = 0
        else:
            got = ((defect // d) * pow(shell // d, -1, h)) % h
        assert got == (x // shell) % h
    return cases


def fpd_from_authentic_sister(
    same_source_residue: int, divisor: int, target: int
) -> int:
    """FPD readout from the one authentic observation X mod (|d|*b).

    The caller supplies the source-bound residue, not the full source X.
    Exactness d|X means the canonical residue is divisible by |d|.
    """
    if divisor == 0:
        raise ZeroDivisionError("division by zero")
    if target <= 0:
        raise ValueError("target must be positive")
    d = abs(divisor)
    if same_source_residue % d:
        raise ValueError("sister residue is inconsistent with exact divisibility")
    quotient_residue = same_source_residue // d
    if divisor < 0:
        quotient_residue = -quotient_residue
    return quotient_residue % target


def check_fpd_arbitrary_targets(cases: int = 100_000) -> int:
    for _ in range(cases):
        quotient = random_signed(RNG.randint(1, 4096))
        divisor = RNG.randint(1, 10**6)
        if RNG.randrange(2):
            divisor = -divisor
        source = quotient * divisor
        target = RNG.randint(1, 10**9)
        observation = source % (abs(divisor) * target)
        got = fpd_from_authentic_sister(observation, divisor, target)
        assert got == (source // divisor) % target
    return cases


def check_fpd_whole_primary(cases: int = 20_000) -> int:
    # A single source-bound observation X mod (d*M) returns q mod M;
    # the six Safe Basis views are then direct projections of that quotient.
    for _ in range(cases):
        divisor = RNG.randint(1, 10**8)
        quotient = random_signed(RNG.randint(1, 2048))
        source = divisor * quotient
        residue = source % (divisor * M)
        q_mod_M = residue // divisor
        assert q_mod_M == quotient % M
        assert [q_mod_M % p for p in S6] == [quotient % p for p in S6]
    return cases


def check_two_sided_star(cases: int = 100_000) -> int:
    # For even P, both P+1 and P-1 are coprime to P:
    # K = r-s+ (mod P+1), and K = s- - r (mod P-1).
    for _ in range(cases):
        shell = 2 * RNG.randint(2, 10**6)
        x = random_signed(RNG.randint(1, 2048))
        r = x % shell
        s_plus = x % (shell + 1)
        s_minus = x % (shell - 1)
        k = x // shell
        assert (r - s_plus) % (shell + 1) == k % (shell + 1)
        assert (s_minus - r) % (shell - 1) == k % (shell - 1)
    return cases


def check_recombinant_lcm_join(cases: int = 100_000) -> dict:
    # Two authentic sisters expose K mod 2 and K mod 11. Their LCM is 22,
    # enough for target 484 because 484/gcd(30030,484)=22.
    # The CRT is a single idempotent sum: 11*q_2 + 12*q_11 (mod 22).
    a2 = M * 2
    a11 = M * 11
    h2 = a2 // math.gcd(M, a2)
    h11 = a11 // math.gcd(M, a11)
    joint = math.lcm(h2, h11)
    assert (h2, h11, joint) == (2, 11, 22)
    assert 484 // math.gcd(M, 484) == joint

    for _ in range(cases):
        x = random_signed(RNG.randint(1, 2048))
        r = x % M
        s2 = x % a2
        s11 = x % a11
        q2 = ((s2 - r) // M) % 2
        q11 = ((s11 - r) // M) % 11
        winding_mod_22 = (11 * q2 + 12 * q11) % 22
        target = (r + M * winding_mod_22) % 484
        assert target == x % 484

    # Either coordinate alone is insufficient: K and K+2 agree mod 2;
    # K and K+11 agree mod 11, while the target residue changes.
    assert (2 * M) % 484 == 44
    assert (11 * M) % 484 == 242
    return {
        "reduced_sister_periods": [h2, h11],
        "joint_lcm": joint,
        "target_modulus": 484,
        "cases": cases,
        "single_sister_alias_deltas_mod_484": [44, 242],
    }


def check_coprime_packing() -> dict:
    packed = (2 * 3, 5 * 7, 11 * 13)
    assert packed == (6, 35, 143)
    assert math.gcd(packed[0], packed[1]) == 1
    assert math.gcd(packed[0], packed[2]) == 1
    assert math.gcd(packed[1], packed[2]) == 1
    assert math.prod(packed) == M
    signatures = {(x % 6, x % 35, x % 143) for x in range(M)}
    assert len(signatures) == M
    return {"packed_moduli": packed, "period": M, "distinct_addresses": len(signatures)}


def check_ramanujan_square_laws() -> dict:
    # 30-squares row: multiplier 36, star anchor 37.
    k2_30 = -42_401_497_344
    k1_30 = 5_980_796_664
    v2_30 = 172_907_182_560
    assert k2_30 + 36 * k1_30 == v2_30
    assert (k2_30 - v2_30) % 37 == k1_30 % 37

    # 22-squares row: corrected pair (1109416, -944768).
    k1_22 = 1_109_416
    k2_22 = -944_768
    v2_22 = 21_243_552
    assert k2_22 + 20 * k1_22 == v2_22
    assert (k2_22 - v2_22) % 21 == k1_22 % 21
    return {
        "30_squares_multiplier_anchor": [36, 37],
        "30_squares_k1_mod_37": k1_30 % 37,
        "22_squares_corrected_pair": [k1_22, k2_22],
        "22_squares_k1_mod_21": k1_22 % 21,
    }


def main() -> None:
    controls = check_contract_controls()
    adaptive = check_adaptive_starlift()
    report = {
        "status": "PASS",
        "reference_contract": "AGENTS.md",
        "contract_controls": controls,
        "adaptive_starlift": adaptive,
        "generalized_k_elimination_cases": check_generalized_k_elimination(),
        "fpd_arbitrary_target_cases": check_fpd_arbitrary_targets(),
        "fpd_whole_primary_cases": check_fpd_whole_primary(),
        "two_sided_star_cases": check_two_sided_star(),
        "recombinant_lcm": check_recombinant_lcm_join(),
        "coprime_packing": check_coprime_packing(),
        "ramanujan_square_laws": check_ramanujan_square_laws(),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
