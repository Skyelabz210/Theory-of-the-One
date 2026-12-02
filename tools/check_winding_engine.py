"""Independent, finite integer controls for the fixed-primary winding proofs.

Run from the repository root with python3 -I tools/check_winding_engine.py.
All sources used as ground truth are separate from the two-reading decoder.
"""

import csv
from itertools import product
from math import gcd, lcm, prod
from pathlib import Path

LANES = (2, 3, 5, 7, 11, 13)
M = prod(LANES)


def winding_view(shell, reading, anchor, *, period=M):
    shared = gcd(period, anchor)
    if (reading - shell) % shared:
        raise ValueError("sister reading disagrees on shared factors")
    resolution = anchor // shared
    inverse = pow(period // shared, -1, resolution)
    return ((reading - shell) // shared * inverse) % resolution


def project(base, lift, target, *, period=M):
    return (base % target + (period % target) * (lift % target)) % target


def combine_coprime(readings):
    """Project pairwise coprime component readings to their declared product."""
    modulus = prod(mod for mod, _ in readings)
    total = 0
    for mod, value in readings:
        other = modulus // mod
        total += value * other * pow(other, -1, mod)
    return total % modulus


def read_winding(period, shell, sisters, factors):
    """Read K modulo the product of the requested prime powers, for same-source inputs."""
    components = {}
    for anchor, reading in sisters:
        resolution = anchor // gcd(period, anchor)
        if abs(anchor - period) == 1:
            orientation = anchor - period
            winding = (-orientation * (reading - shell)) % anchor
        else:
            winding = winding_view(shell, reading, anchor, period=period)
        for factor in factors:
            if resolution % factor == 0:
                value = winding % factor
                if components.setdefault(factor, value) != value:
                    raise ValueError("sisters disagree on a requested winding component")
    if len(components) != len(factors):
        return None
    return combine_coprime(components.items())


def check_star_frames():
    # Each target declares the prime powers of its reduced winding requirement.
    frames = ((36, 74, (37,)), (72, 584, (73,)), (144, 1001, (7, 11, 13)))
    sources = (-10**80, -30031, -1001, -1, 0, 1, 236, 326,
               576, 584, 1001, 1332, 2920, 30030, 10**80)
    admitted = {route: set() for route in ("local", "pooled", "primary")}
    cases = 0
    for signs in product((1, -1), repeat=3):
        local = [(36, 36 + signs[0]), (72, 72 + signs[1]), (144, 144 + signs[2], 77)]
        pool = tuple(dict.fromkeys(mod for frame in local for mod in frame))
        for route, schedules in (("local", local), ("pooled", [pool] * 3),
                                 ("primary", [(*pool, *LANES)] * 3)):
            can_read_all = True
            for (period, target, factors), moduli in zip(frames, schedules):
                assert prod(factors) == target // gcd(period, target)
                joint = lcm(*moduli)
                sufficient = joint % target == 0
                if not sufficient:
                    # 0 and joint form a signed-domain collision for this route.
                    assert all(joint % mod == 0 for mod in moduli)
                    assert joint % target != 0 % target
                    can_read_all = False
                for x in sources:
                    shell = x % period
                    sisters = [(mod, x % mod) for mod in moduli if mod != period]
                    winding = read_winding(period, shell, sisters, factors)
                    assert (winding is not None) == sufficient
                    if sufficient:
                        assert project(shell, winding, target, period=period) == x % target
                    cases += 1
            if can_read_all:
                admitted[route].add(signs)
    assert admitted["local"] == admitted["pooled"] == {(1, 1, -1)}
    assert admitted["primary"] == {(1, 1, -1), (1, 1, 1)}
    phases = (0, 236, 326, 576, 584)
    assert [(x % 11, x % 13) for x in phases] == [(0, 0), (5, 2), (7, 1), (4, 4), (1, 12)]
    roots = tuple(x for x in range(143) if x*x % 143 == 1)
    assert roots == (1, 12, 131, 142)
    assert min((x - 576) % 143 for x in roots) == 8
    print(f"{cases} signed star-frame queries: local and pooled admit (++-); primary also admits (+++).")


def check_flow_readout():
    """Replay consecutive observations of wx[4][4][4] within each N=32 fixture."""
    fixture = Path(__file__).with_name("fixtures") / "n32_x_vorticity.csv"
    flows = {"Taylor-Green": [], "ABC": []}
    with fixture.open(newline="", encoding="ascii") as stream:
        for row in csv.DictReader(stream):
            samples = flows[row["flow"]]
            assert int(row["step"]) == len(samples)
            lanes = tuple(int(row[f"r{p}"]) for p in LANES)
            oracle = int(row["wx_int"])
            assert all(residue == oracle % p for p, residue in zip(LANES, lanes))
            samples.append((lanes, oracle))

    matches = []
    transitions = 0
    for flow, samples in flows.items():
        assert len(samples) == 10
        for step, ((prev, x), (curr, y)) in enumerate(zip(samples, samples[1:])):
            delta = [(p, (b*b - a*a) % p) for p, a, b in zip(LANES, prev, curr)]
            shell = combine_coprime(delta[-2:])  # squared change modulo 11 * 13
            winding = read_winding(143, shell, delta[:4], LANES[:4])
            assert winding == ((y*y - x*x) // 143) % 210
            assert project(shell, winding, M, period=143) == (y*y - x*x) % M
            for root in (1, 12, 131, 142):
                shared_lanes = zip(LANES[-2:], prev[-2:], curr[-2:])
                if all((root * a - b) % p == 0 for p, a, b in shared_lanes):
                    assert shell == 0
                    matches.append((flow, step, root, winding))
            transitions += 1
    assert matches == [("ABC", 4, 12, 165), ("ABC", 8, 131, 87)]
    print(f"{transitions} N=32 pointwise transitions: ABC 4->5 and 8->9 match roots 12 and 131 mod 143.")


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
    check_star_frames()
    check_flow_readout()


if __name__ == "__main__":
    main()
