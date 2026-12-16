"""Independent exact replay of the A05 finite mode acquisition and readout."""
from fractions import Fraction
from math import gcd, isqrt, lcm
from pathlib import Path
import json
import sys

S6 = (2, 3, 5, 7, 11, 13)
WITH_SISTERS = (*S6, 4, 121)
REFINEMENT = (4, 3, 5, 7, 121, 13)
P = lcm(*S6)
WEIGHTS = {0: 2, 2: -1, 6: 3, 7: -2, 8: 4, 10: 5}


def multiply(a, b, degree):
    out = [0] * (degree + 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b[:degree-i+1]):
            out[i+j] += x*y
    return out


def f_prefix(D):
    out = [0] * (D + 1)
    for n in range(isqrt(D) + 1):
        length = D - n*n
        term = [1]
        for j in range(1, n+1):
            denominator_inverse = [0] * (length+1)
            for k in range(length//j + 1):
                denominator_inverse[j*k] = (-1)**k * (k+1)
            term = multiply(term, denominator_inverse, length)
        for d, c in enumerate(term):
            out[d+n*n] += c
    return out


def read_modes(D, readings, modulus):
    by_degree = dict(readings)
    if len(readings) != len(by_degree) or set(by_degree) != set(range(D+1)):
        raise ValueError("missing or duplicate mock coefficient degree")
    if any(a < 0 or a >= modulus for a in by_degree.values()):
        raise ValueError("noncanonical coefficient residue")
    bits = [by_degree[d] % 2 for d in range(D+1)]
    if bits[0] != 1:
        raise ValueError("constant term is not a unit modulo 2")
    reciprocal = [1]
    for d in range(1, D+1):
        reciprocal.append(sum(bits[j]*reciprocal[d-j] for j in range(1, d+1)) % 2)
    K = isqrt(24*D+1)
    modes = [0] * (K+1)
    for m in range(K+1):
        if m*m % 24 == 1 and reciprocal[(m*m-1)//24]:
            eta = 1 if m % 12 in (1, 11) else -1
            chi_four = 1 if m % 4 == 1 else -1
            modes[m] = 4*m*eta*chi_four
    return reciprocal, modes


def signed_lattice_control(K):
    out = [0] * (K+1)
    for k in range(-K, K+1):
        v = 6*k+1
        if abs(v) <= K:
            out[abs(v)] += 4*v
    return out


def read(a, lanes):
    return tuple(a % p for p in lanes)


def complete_signed_decode(rows, lanes, independent, K):
    if set(rows) != set(range(K+1)):
        raise ValueError("missing signed mode")
    assert all(gcd(x, y) == 1 for i, x in enumerate(independent) for y in independent[i+1:])
    L = lcm(*lanes)
    assert L == lcm(*independent)
    B = 4*K  # established before seeing the data
    assert 2*B < L
    out = []
    for m in range(K+1):
        residues = rows[m]
        by_modulus = dict(zip(lanes, residues, strict=True))
        q = sum(by_modulus[a] * (L//a) * pow(L//a, -1, a) for a in independent) % L
        x = -B + ((q+B) % L)
        assert abs(x) <= B
        assert read(x, lanes) == residues
        out.append(x)
    return out


def sector_mask(m):
    return (-m*m) % 11


def weighted_half(modes, v):
    return sum((WEIGHTS.get(sector_mask(m), 0)*a*v**(m*m)
                for m, a in enumerate(modes) if a), Fraction()) / 2


def expect_refusal(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("missing input must be refused")


assert P == 30030 and lcm(*WITH_SISTERS) == 660660
fixtures = {}
for D in (0, 1, 14, 15):
    exact = f_prefix(D)
    observed = [(d, a % P) for d, a in enumerate(exact)]
    reciprocal, produced = read_modes(D, observed, P)
    K = isqrt(24*D+1)
    expected = signed_lattice_control(K)
    assert produced == expected
    assert reciprocal == [int(isqrt(24*d+1)**2 == 24*d+1) for d in range(D+1)]
    safe_rows = {m: read(a, S6) for m, a in enumerate(produced)}
    overlap_rows = {m: read(a, WITH_SISTERS) for m, a in enumerate(produced)}
    safe = complete_signed_decode(safe_rows, S6, S6, K)
    sisters = complete_signed_decode(overlap_rows, WITH_SISTERS, REFINEMENT, K)
    assert safe == sisters == expected
    for m in range(K+1):
        mutant = safe[:]
        mutant[m] += P
        assert read(mutant[m], S6) == read(safe[m], S6)
        assert abs(mutant[m]) > 4*K
    fixtures[D] = dict(
        mock_degree_cutoff=D, mode_cutoff=K+1, signed_radius=4*K,
        mock_primary_readings=observed, reciprocal_bits=reciprocal,
        primary_moduli=S6, primary_mode_packets=safe_rows,
        overlapping_moduli=WITH_SISTERS, overlapping_mode_packets=overlap_rows,
        recovered_modes=safe,
    )
assert fixtures[15]["recovered_modes"] == [0,4,0,0,0,-20,0,28,0,0,0,-44,0,52,0,0,0,-68,0,76]
assert len(fixtures[14]["recovered_modes"]) == 19
assert len(fixtures[0]["recovered_modes"]) == 2 and fixtures[1]["recovered_modes"][5] == -20
assert read(-15015, S6) == read(15015, S6)
assert read(-330330, WITH_SISTERS) == read(330330, WITH_SISTERS)
assert read(-44, (2, 11)) == (0, 0) and read(-44, S6) != read(0, S6)

f = fixtures[15]
expect_refusal(lambda: read_modes(15, f["mock_primary_readings"][:1]+f["mock_primary_readings"][2:], P))
expect_refusal(lambda: complete_signed_decode(
    {m: r for m, r in f["primary_mode_packets"].items() if m != 5}, S6, S6, 19))
polynomial = {m*m: a for m, a in enumerate(f["recovered_modes"]) if a}
assert polynomial == {1:4, 25:-20, 49:28, 121:-44, 169:52, 289:-68, 361:76}
assert {(-d) % 11 for d in polynomial} == {0, 2, 6, 7, 8, 10}

v = Fraction(1, 2)
expected_eval = sum((WEIGHTS.get((-d) % 11, 0)*a*v**d for d, a in polynomial.items()), Fraction()) / 2
assert weighted_half(f["recovered_modes"], v) == expected_eval
mutant = f["recovered_modes"][:]
mutant[5] = abs(mutant[5])
assert weighted_half(mutant, v) - expected_eval == 80*v**25
mutant[5] = 0
assert weighted_half(mutant, v) - expected_eval == 40*v**25

# M02-style root evaluation of the finite signed polynomial, without analytic inference.
p, z, t = 23, 2, 3
assert pow(z, 11, p) == 1 and all(pow(z, k, p) != 1 for k in range(1, 11))
buckets = [0] * 11
for d, a in polynomial.items():
    buckets[(-d) % 11] += a*pow(t, d, p)
paired = sum(w * pow(z, (-r) % 11, p) for r, w in enumerate(buckets)) % p
assert paired == sum(a * pow(t*z, d, p) for d, a in polynomial.items()) % p
assert paired != sum(a * pow(z, d, p) for d, a in polynomial.items()) % p

for D, K in ((1617, 197), (4267, 320)):
    assert isqrt(24*D+1) == K and 8*K < P
record = dict(
    fixtures=fixtures, d15_polynomial=polynomial,
    weighted_half_example=dict(weights=WEIGHTS, q="1/2", exact_value=str(expected_eval)),
    finite_root_example=dict(modulus=p, root=z, weight_parameter=t, value=paired),
    n02_bounds={1617: dict(mode_count=198, signed_radius=788),
                4267: dict(mode_count=321, signed_radius=1280)},
)
Path(sys.argv[1]).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
print("A05: four independently generated source prefixes, exact reciprocal support and signed lattice match")
print("A05: D=15, all 20 slots incl. zeros, 7 nonzero monomials, all 6 occupied sectors")
print("A05: primary and overlapping signed decoding, exact LCM aliases, missing-degree and missing-mode refusals")
print(f"A05: signed and lost-weight controls pass; exact order-11 finite-ring evaluation {paired} mod {p}")
print("N02: 198 and 321 mode slots with certified radii 788 and 1280")
