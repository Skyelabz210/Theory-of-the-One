"""Independent, finite integer controls for the fixed-primary winding proofs.

Run from the repository root with python3 -I tools/check_winding_engine.py.
All sources used as ground truth are separate from the two-reading decoder.
"""

from itertools import product
from math import gcd, lcm, prod

LANES = (2, 3, 5, 7, 11, 13)
M = prod(LANES)


def winding_view(shell, reading, anchor):
    shared = gcd(M, anchor)
    if (reading - shell) % shared:
        raise ValueError("sister reading disagrees on shared factors")
    resolution = anchor // shared
    inverse = pow(M // shared, -1, resolution)
    return ((reading - shell) // shared * inverse) % resolution


def project(base, lift, target):
    return (base % target + (M % target) * (lift % target)) % target


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    assert M == 30030
    chart = {tuple(x % p for p in LANES): x for x in range(M)}
    assert len(chart) == M == prod(LANES)
    for lost in LANES:
        witness = M // lost
        assert all(witness % p == 0 for p in LANES if p != lost)
        assert witness % lost != 0
    print("30030 distinct primary tuples; all 6 single-lane omissions have a collision.")

    sources = (-10**100 - 1, -M**2 - 1, -M, -1, 0, 1, M - 1, M, M + 1, 10**100 + 1)
    targets = (1, 2, 4, 11, 17, 22, 34, 77, 121, 143, 484, M, M**2, 2**40 * 3**20)
    checked = 0
    for x, b in product(sources, targets):
        h = b // gcd(M, b)
        anchor = M * h
        shell = x % M
        q = winding_view(shell, x % anchor, anchor)
        assert q == (x // M) % h
        assert project(shell, q, b) == x % b
        assert project(shell, q - 3 * h, b) == x % b
        assert (project(shell, q + 1, b) == x % b) == (h == 1)
        checked += 1
    print(f"{checked} signed source/target cases, with equivalent and perturbed lift evidence.")

    count = 0
    for c, sign, x in product((1, 2, 7), (-1, 1), sources):
        anchor = c * M + sign
        shell, reading = x % M, x % anchor
        assert (M * (-sign * c)) % anchor == 1
        assert ((reading - shell) * (-sign * c)) % anchor == (x // M) % anchor
        count += 1
    print(f"{count} signed star cases across both orientations and three public multipliers.")

    assert (0 % M, M % M, 0 % 17, M % 17) == (0, 0, 0, 8)
    assert (0 % (M**2), M % (M**2)) == (0, M)
    assert ((-1) % M, (-1) % (M**2)) == (30029, 901800899)
    for x in sources:
        r = x % M
        assert winding_view(r, x % 121, 121) == (x // M) % 11
        assert winding_view(r, x % 11, 11) == 0
    assert lcm(4 // gcd(M, 4), 121 // gcd(M, 121)) == 22
    assert 484 // gcd(M, 484) == 22 and lcm(M, 4, 121) == 660660
    assert 0 % 4 == (M * 2) % 4 and 0 % 484 != (M * 2) % 484
    assert 0 % 121 == (M * 11) % 121 and 0 % 484 != (M * 11) % 484
    try:
        winding_view(1, 24, 121)
    except ValueError:
        pass
    else:
        raise AssertionError("the incompatible mod-11 overlap passed")
    print("Repeated 11, genuine 121, omitted 17 and both missing-anchor controls passed.")

    # This public finite chart is used only at query boundaries. Machine state
    # contains six primary residues and two sisters. The oracle stays separate.
    moduli = (*LANES, 17, 121)
    oracle = -1
    state = tuple(oracle % m for m in moduli)
    for step in range(1, 257):
        operand = (step % 31) - 15
        if step % 3 == 0:
            oracle = oracle * 19
            state = tuple(value * 19 % m for value, m in zip(state, moduli))
        else:
            oracle += operand
            state = tuple((value + operand) % m for value, m in zip(state, moduli))
        shell = chart[state[:len(LANES)]]
        for reading, anchor, b in zip(state[len(LANES):], (17, 121), (34, 242)):
            assert project(shell, winding_view(shell, reading, anchor), b) == oracle % b
    assert project(0, winding_view(0, 1, 17), 34) != 0
    print("256 six-lane updates; 512 on-demand target readings agree with a separate integer oracle.")
    print("A coprime sister for the wrong source can survive the gcd check and change the output.")

    valid = {(x % 77, x % 143) for x in range(lcm(77, 143))}
    pairwise = {(a, b) for a in range(77) for b in range(143) if a % 11 == b % 11}
    assert pairwise == valid and len(valid) == 1001
    assert all(((a + 1) % 77, (b + 1) % 143) in valid for a, b in valid)
    assert (1, 0) not in valid
    assert all((x % 6, x % 10) != (0, 1) for x in range(30))
    print("77/143 pullback: 1001 compatible pairs; shared increment preserves every pair.")
    print("One-lane increment and incompatible 6/10 assignments rejected.")


if __name__ == "__main__":
    main()
