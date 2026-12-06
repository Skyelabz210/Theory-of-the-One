"""Quick exact controls for reusable certificates, including a nonlinear failure."""

from collections import Counter
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/"replay"))
from local_certificate import Problem, Refusal, certify, read, residue
from packet import pressure_pair
from producer import execute
from supplied.fl import rstep


def exact_pressure(u, v):
    # Independent single-step formula from zero initial momentum.
    d = [1+343*u,-1+343*v,-343*(u+v)]
    pressure = [(d[i-1]-d[(i+1)%3])**2 / (36*(20_000+d[i])) for i in range(3)]
    return 7*(pressure[1]-pressure[2])


def rational_mod(value, modulus):
    return value.numerator * pow(value.denominator,-1,modulus) % modulus


def require_refusal(operation):
    try:
        operation()
    except Refusal as problem:
        return {"step":problem.step, "reason":str(problem)}
    raise AssertionError("expected a guarded refusal")


def check_finite_packets():
    comparisons = 0
    for p in (5, 7, 11):
        ring = p**3
        fields = (p, 1, 1, 0, -p-1, -1)
        for t in range(p):
            d = (p + t*ring, 1 - t*ring, -p-1)
            j = (1 - 2*t*ring, t*ring, -1 + t*ring)
            g = [Fraction(p*ji**2, 2*(10000*ring + di)) for di, ji in zip(d, j)]
            for pair, digits in (((0, 2), 2), ((1, 2), 4), ((2, 1), 4)):
                actual = pressure_pair(p, 3, 3, digits, pair, fields)
                assert actual == (1, rational_mod(g[pair[0]] - g[pair[1]], p**digits))
                comparisons += 1
    return comparisons


def main():
    if not __debug__:
        raise SystemExit("Use the normal Python interpreter without -O")
    certificate = certify(Problem(7,1,3,4,12,1,2))
    assert certificate["decoder"] == {"fixed_digits":2,"extra_digits":2,"classes":49,"weights":[28,27]}
    counts = Counter()
    for i in range(49):
        for j in range(49):
            u, v = Fraction(i,1+7**6), Fraction(j,1+7**6)
            d0, d1 = 1+343*u, -1+343*v
            assert max(abs(x) for x in (d0,d1,-d0-d1)) < 2
            outcome = read(certificate,densities=(d0,d1))
            expected = rational_mod(exact_pressure(u,v),7**4)
            seed = tuple(residue(x,7,12) for x in (d0,d1))
            forward = execute("split",7,1,12,digits=4,pair=(1,2),seed=seed)
            assert forward.ok and forward.detail == (0,1,expected)
            assert expected == outcome["contrast"] == (169+49*(28*i+27*j)) % 7**4
            counts[expected] += 1
    assert sorted(counts.values()) == [49]*49
    fifth = []
    for v in (0,1,2):
        d0, d1 = Fraction(1), Fraction(-1+343*v)
        d, j = rstep([d0,d1,-d0-d1],[Fraction(0)]*3)
        pressures = [ji**2/(2*(10_000+di)) for di,ji in zip(d,j)]
        value = 7*(pressures[1]-pressures[2])
        assert value == exact_pressure(Fraction(0),Fraction(v))
        fifth.append(rational_mod(value,7**5))
    curvature = (fifth[2]-2*fifth[1]+fifth[0]) % 7**5
    assert fifth == [169,13497,14820] and curvature == 2*7**4
    refused = require_refusal(lambda: certify(Problem(7,1,3,5,32,1,2)))
    short = require_refusal(lambda: read(certificate,densities=(1,-1),known_digits=4))
    outside = require_refusal(lambda: read(certificate,densities=(2,-1)))
    constant = certify(Problem(7,0,3,4,12,0,2))
    assert constant["decoder"]["classes"] == 1 and read(constant,exported=0)["contrast"] == 0
    reversed_pair = certify(Problem(7,1,3,4,12,2,1))
    assert read(reversed_pair,exported=0)["contrast"] == (-169) % 7**4
    altered = deepcopy(certificate)
    altered["problem"]["left"], altered["problem"]["right"] = 2,1
    try:
        read(altered,exported=0)
    except ValueError as refusal:
        assert "digest" in str(refusal)
    else:
        raise AssertionError("changed target passed the certificate binding")
    print(json.dumps({"positive_rational_pairs":sum(counts.values()),"distinct_outputs":len(counts),
                      "pairs_per_output":49, "fifth_digit_samples":fifth, "second_difference":curvature,
                      "fifth_digit_refusal":refused,"one_short_source":short,"outside_ball":outside,
                      "constant_at_zero":True,"reversed_contrast":(-169) % 7**4,
                      "changed_target_rejected":True, "finite_packet_checks":check_finite_packets()},indent=2))


if __name__ == "__main__":
    main()
