"""Exact denominator transfer through step nine. Python standard library only."""

from fractions import Fraction
from hashlib import sha256
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import json

import fl
import lane


LIMIT = 2**20
SAFE = (2, 3, 5, 7, 11, 13)
# Large factors of the step-2 and step-3 density numerators from the supplied census.
NAMED_LARGE = {
    3: [6185567, 29486421421, 8196627981239],
    4: [7449180799406797721531, 36076256525549081180965855559725640694827089202629,
        6254537, 157827254300659, 13587129547021932703825109, 20036649358785032471294417,
        188941950295508087071206818894420141, 711166992476669202738111571987215461],
}


def prime_pool():
    flags = bytearray([1]) * LIMIT
    flags[:2] = bytes(2)
    for k in range(2, isqrt(LIMIT-1)+1):
        if flags[k]:
            flags[k*k::k] = bytes(len(flags[k*k::k]))
    return [i for i, flag in enumerate(flags) if flag]


def certify_named(pool):
    """Complete n-1 factorization and a witness of multiplicative order n-1."""
    proven = set(pool)
    certificates = json.loads(Path(__file__).with_name("primality.json").read_text())
    for n in sorted(map(int, certificates)):
        a, primes = certificates[str(n)]
        assert set(primes) <= proven and len(set(primes)) == len(primes)
        remaining = n-1
        for q in primes:
            assert remaining % q == 0 and gcd(pow(a, (n-1)//q, n)-1, n) == 1
            while remaining % q == 0:
                remaining //= q
        assert remaining == 1 and pow(a, n-1, n) == 1
        proven.add(n)
    assert all(q in proven for layer in NAMED_LARGE.values() for q in layer)
    return len(certificates)


def coprime_part(n, support):
    """Remove every power of every prime in support, without factoring it."""
    assert n > 0 and support > 0
    while (g := gcd(n, support)) > 1:
        n //= g
    return n


def scan(n, blocks):
    found = {}
    for primes, block_product in blocks:
        if gcd(n, block_product) == 1:
            continue
        for p in primes:
            if n % p == 0:
                exponent = fl.vp(n, p)
                found[p] = exponent
                n //= p**exponent
    return found, n


def digest(n):
    return sha256(n.to_bytes((n.bit_length()+7)//8, "big")).hexdigest()


def lane_checks(states, primes):
    nonzero, zeros = 0, 0
    for p in primes:
        for t, row in enumerate(lane.run(p, 24, 9), 1):
            for x, c in zip(states[t][0]+states[t][1], row["comps"]):
                if x == 0:
                    assert c.X == 0
                    zeros += 1
                else:
                    a, b = fl.vp(x.numerator, p), fl.vp(x.denominator, p)
                    assert c.left() > 0 and c.val() == a-b
                    m = p**c.left()
                    unit = (x.numerator//p**a) * pow(x.denominator//p**b, -1, m) % m
                    assert c.X//p**c.v() % m == unit
                    nonzero += 1
    return {"nonzero_valuation_and_unit_checks": nonzero, "exact_zero_congruences": zeros}


def main():
    pool = prime_pool()
    assert len(pool) == 82025
    certificate_count = certify_named(pool)
    chunks = [pool[i:i+256] for i in range(0, len(pool), 256)]
    blocks = [(part, prod(part)) for part in chunks]
    states = fl.states(9)
    history = 6
    known = set()
    layers = []
    for t in range(1, 10):
        incoming_d, incoming_j = states[t-1]
        den = [x.denominator for v in states[t] for x in v]
        common = lcm(*den)
        atoms = [abs((10_000+di).numerator) for di in incoming_d]
        pressures = [a // gcd(a, ji.numerator**2) for a, ji in zip(atoms, incoming_j)]
        fresh = [coprime_part(v, history) for v in pressures]
        assert all(gcd(fresh[i-1], fresh[i]) == 1 for i in range(3))
        total = prod(fresh)
        predicted = [total]*3 + [total//v for v in fresh]
        assert [coprime_part(v, history) for v in den] == predicted

        per_plane = [scan(v, blocks) for v in fresh]
        # Lattice constants 2 and 3 are excluded from "fresh"; record their actual entry.
        named = {p for primes, _ in per_plane for p in primes}
        if t == 1:
            named.update(p for p in (2, 3) if common % p == 0)
        large = NAMED_LARGE.get(t, [])
        assert all(total % p == 0 for p in large)
        if t <= 4:
            assert all(coprime_part(rest, prod(large)) == 1 for _, rest in per_plane)
        named.update(large)
        assert not (known & named)
        known.update(named)
        record = {
            "step": t, "max_component_denominator_bits": max(v.bit_length() for v in den),
            "lcm_bits": common.bit_length(), "identified_new_primes": sorted(named),
        }
        if t >= 8:
            largest = max(den)
            record.update(safe_divisor_of_largest=prod(p**fl.vp(largest, p) for p in SAFE))
        if t == 9:
            assert fresh == atoms and all(rest > 1 for _, rest in per_plane)
            record.update(
                fresh_atom_bits=[v.bit_length() for v in fresh],
                fresh_product_bits=total.bit_length(), fresh_product_sha256=digest(total),
                lcm_sha256=digest(common),
                small_factors_by_plane=[found for found, _ in per_plane],
                remaining_bits_by_plane=[rest.bit_length() for _, rest in per_plane],
                remaining_sha256_by_plane=[digest(rest) for _, rest in per_plane],
                minimum_distinct_new_primes=len(named)+len(fresh),
                lane_cross_checks=lane_checks(states, sorted(named)),
            )
        layers.append(record)
        history = lcm(history, common)

    # Both controls have a local prime divisor in density. Momentum or streaming cancels it.
    d = list(map(Fraction, (3, -1, -2)))
    assert (10_000 + d[0]) % 7 == 0
    for k, expected in [(1, True), (7, False)]:
        out = fl.rstep(d, list(map(Fraction, (k, -k, 0))))
        assert any(x.denominator % 7 == 0 for v in out for x in v) == expected
    uniform = [Fraction(13)]*3, [Fraction(1)]*3
    assert fl.rstep(*uniform) == uniform and (2*(10_000+13)) % 17 == 0
    assert len(known) == 44
    return {"identified_primes_through_9": len(known),
            "large_prime_certificate_nodes": certificate_count, "pool_size": len(pool),
            "fresh_component_predictions_checked": 9*6, "layers": layers}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    print(json.dumps(main(), indent=2))
