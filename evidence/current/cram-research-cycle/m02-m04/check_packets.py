"""Exact source, packet, root and signed-window comparisons."""
from collections import defaultdict
from math import gcd, lcm
from pathlib import Path
import runpy
import sys


# The sealed prior oracle independently checks the source-indexed coefficients.
prior = runpy.run_path(str(Path(__file__).with_name("check_exact.py")))
oracle = prior["oracle"]
source_term = prior["source_term"]
shift_poly = prior["shift_poly"]
mul = prior["mul"]
N = 42


def buckets(a, t, period):
    out = defaultdict(int)
    for d, coefficient in enumerate(a[:N]):
        out[d % period] += coefficient * t**d
    return dict(out)


def pairing(packet, z, prime):
    return sum(v * pow(z, r, prime) for r, v in packet.items()) % prime


def exact_order(z, b, prime):
    return pow(z, b, prime) == 1 and all(pow(z, i, prime) != 1 for i in range(1, b))


def joint_period(primary, anchors):
    return lcm(primary, *anchors)


small = joint_period(6, (4, 4))
period34 = joint_period(30030, (60061,))
period68 = joint_period(30030, (60061, 4, 121, 60061))
assert (small, period34, period68) == (12, 1803631830, 39679900260)
assert period34 // 30030 == 60061
assert period68 // 30030 == 1321342
observed = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    name, period, r, value = line.split(",")
    period, r, value = int(period), int(r), int(value)
    packet = observed.setdefault((name, period), {})
    assert r not in packet
    packet[r] = value
for name, a in oracle.items():
    for period in (small, 34, 68, period34, period68):
        wanted = buckets(a, 2, period)
        tested_indices = set(range(period)) if period <= 68 else {*range(N), period-1}
        checked = observed[name, period]
        assert set(checked) == tested_indices
        assert all(v == wanted.get(r, 0) for r, v in checked.items())
        assert wanted.keys() <= checked.keys()
print(f"M02: 17 actual named APIs, {sum(map(len, observed.values()))} bucket comparisons")

root_cases = (
    (small, small, 4, 6, 101),
    (period34, 34, 34, 30030, 103),
    (period68, 68, 68, period34, 137),
)
for period, refined, b, inadequate, prime in root_cases:
    z = next(z for z in range(2, prime) if exact_order(z, b, prime))
    assert period % b == 0 and inadequate % b != 0
    assert pow(z, period, prime) == 1 and pow(z, inadequate, prime) != 1
    # The first wrapped degree separates these phases even when N is shorter.
    assert pairing({0: 1}, z, prime) != pow(z, inadequate, prime)
    short_inadequate = inadequate if inadequate < N else gcd(inadequate, b)
    bad_period, short_bad_period, dropped_weight = [], [], []
    for name, a in oracle.items():
        direct = sum(a[d]*pow(2*z, d, prime) for d in range(N)) % prime
        packet = observed[name, period]
        if refined == period:
            reduced = buckets(a, 2, b)
        else:
            reduced = observed[name, refined]
        pushforward = defaultdict(int)
        for r, value in packet.items():
            pushforward[r % b] += value
        assert all(pushforward[r] == reduced.get(r, 0) for r in range(b))
        assert pairing(packet, z, prime) == pairing(reduced, z, prime) == direct
        if pairing(buckets(a, 2, inadequate), z, prime) != direct:
            bad_period.append(name)
        if pairing(buckets(a, 2, short_inadequate), z, prime) != direct:
            short_bad_period.append(name)
        if pairing(buckets(a, 1, period), z, prime) != direct:
            dropped_weight.append(name)
    # The genuine inadequate period can exceed the coefficient prefix.
    if inadequate >= N:
        assert not bad_period
    assert short_bad_period and dropped_weight
    print(f"order {b} z={z} mod {prime}: 17 correct; lost weight fails {len(dropped_weight)}")
    print(f"  inadequate P={inadequate}: {len(bad_period)} prefix failures; first wrapped monomial fails")
    print(f"  short inadequate P={short_inadequate}: {len(short_bad_period)} prefix failures")


def majorant(name, max_degree):
    """Absolute-coefficient product majorant independent of residue readings."""
    result = [0] * (max_degree + 1)
    first = int(name in ("psi", "calF1"))
    for n in range(first, max_degree+1):
        e, factors = source_term(name, n)
        if e > max_degree:
            break
        rest = max_degree-e
        value = [1]
        for j, factor, inverse in factors:
            if not inverse:
                p = shift_poly(j, tuple(map(abs, factor)))
            elif factor == (1, 2, 1):
                p = [d//j + 1 if d % j == 0 else 0 for d in range(rest+1)]
            elif factor == (1, -1, 1):
                p = [int(d % j == 0 and d//j % 3 in (0, 1)) for d in range(rest+1)]
            else:
                assert factor in ((1, 1), (1, -1))
                p = [int(d % j == 0) for d in range(rest+1)]
            value = mul(value, p, rest)
        for d, v in enumerate(value):
            result[e+d] += v
    return result


def read(x, moduli):
    return tuple(x % m for m in moduli)


def decode_at_boundary(observations, independent_moduli, lo, hi):
    assert all(gcd(x, y) == 1 for i, x in enumerate(independent_moduli)
               for y in independent_moduli[i+1:])
    period = lcm(*observations)
    assert period == lcm(*independent_moduli)
    assert hi-lo < period
    # Classical CRT with public orthogonal idempotents at the final boundary.
    q = sum(observations[m] * (period//m)
            * pow(period//m, -1, m) for m in independent_moduli) % period
    x = lo + (q-lo) % period
    assert x <= hi
    assert read(x, observations) == tuple(observations.values())
    return x


safe = (2, 3, 5, 7, 11, 13)
overlap = (*safe, 4, 121)
independent_overlap = (4, 3, 5, 7, 121, 13)
assert read(-15015, safe) == read(15015, safe) == (1, 0, 0, 0, 0, 0)
assert read(-2, safe) == read(30028, safe)
assert read(-330330, overlap) == read(330330, overlap)
assert oracle["f"][2] == -2
for moduli, refinement in ((safe, safe), (overlap, independent_overlap)):
    tried = certified = largest = 0
    for name, coefficients in oracle.items():
        bounds = majorant(name, N-1)
        for d, (a, bound) in enumerate(zip(coefficients[:N], bounds, strict=True)):
            assert abs(a) <= bound
            if d < 9:
                assert bound <= 64
            tried += 1
            # The majorant is computed from source factors, without these lanes.
            if 2*bound >= lcm(*moduli):
                continue
            observed_lanes = dict(zip(moduli, read(a, moduli), strict=True))
            assert decode_at_boundary(observed_lanes, refinement, -bound, bound) == a
            certified += 1
            largest = max(largest, bound)
    assert certified > 153
    print(f"M04 L={lcm(*moduli)}: {certified}/{tried} covered by absolute-factor bounds, largest accepted radius {largest}")
print("M04: equality-width collisions at both centered endpoints and the actual f degree-two alias control")
