"""Reproduce the original behavior and test the corrected mod-22 evidence package."""
import argparse
from contextlib import redirect_stdout
from dataclasses import replace
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from math import gcd, isqrt
from pathlib import Path
import sys


def load_module(directory, name):
    spec = spec_from_file_location(name, directory / "replay.py")
    obj = module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj


def original_transcript(m):
    out = StringIO()
    with redirect_stdout(out):
        for check in (m.verify_character, m.route_controls, m.values, m.gauss_sums,
                      m.routed_outputs, m.shadow):
            check()
    return out.getvalue()


def phase_tests(old, new, transcript):
    units = [u for u in range(1, 22) if gcd(u, 22) == 1]
    identical, rejected = [], []
    for u in units:
        for module, is_old in ((old, True), (new, False)):
            saved = module.fourier
            try:
                module.fourier = lambda weight, q, k, poly: saved(weight, q, u*k, poly)
                if is_old:
                    if original_transcript(module) == transcript:
                        identical.append(u)
                else:
                    try:
                        with redirect_stdout(StringIO()):
                            module.phase_calibration()
                    except AssertionError:
                        rejected.append(u)
            finally:
                module.fourier = saved
    assert identical == [1, 3, 5, 9, 15]
    assert rejected == [u for u in units if u != 1]
    print("All 10 unit relabelings passed the original assertions.")
    print("Byte-identical original transcripts for units:", identical)
    print("New impulse calibration rejected relabelings:", rejected)
    # A third oracle evaluates in F23, independent of symbolic division.
    for q, generator, poly in [(11, 2, new.PHI11), (22, 5, new.PHI22)]:
        assert len({pow(generator, j, 23) for j in range(q)}) == q
        for k in range(q):
            for a in range(q):
                v = new.fourier(lambda n: int(n == a), q, k, poly)
                assert sum(c * pow(generator, j, 23) for j, c in enumerate(v)) % 23 == pow(generator, k*a, 23)
    print("605 impulse/frequency pairs independently checked over F23; at q=22, k=a=1, 5 versus 10 for u=3.")


def domain_tests(old, new):
    half = Fraction(1, 2)
    assert old.primary_read(*old.acquire(half)) == half
    for bad in (half, Fraction(1), True):
        new.require_refusal(lambda: new.acquire(bad))
    event, lanes = new.acquire(1)
    for field, invalid in [('residue', half), ('residue', True), ('modulus', Fraction(2))]:
        altered = (replace(lanes[0], **{field: invalid}),) + lanes[1:]
        new.require_refusal(lambda: new.primary_read(event, altered))
    assert new.primary_read(event, lanes) == 1
    print("Original issuer and reader accepted 1/2. Revised integer-only ingress rejected all six invalid fixtures.")


def check_special_values(m):
    # Independent counting by character tables, then cancel 1-X using prefix sums.
    def numerator(q, f):
        return [0] + [f(a) for a in range(1, q+1)]
    p = numerator(11, m.chi)
    t = numerator(22, m.induced)
    assert all(t[n] == (p[n] if n < len(p) else 0)
               + (p[n-11] if n >= 11 else 0)
               + (p[n//2] if n % 2 == 0 else 0) for n in range(23))
    def abel(p):
        assert sum(p) == 0
        return Fraction(sum(sum(p[:j]) for j in range(1, len(p))), len(p)-1)
    assert (abel(p), abel(t)) == (1, 2)
    print("Abel limits of the rational generating functions are 1 and 2; even-deletion identity checked coefficientwise.")


def literal_f(depth):
    coefficients = [0]*(depth+1)
    for j in range(isqrt(depth)+1):
        term = [0]*(depth+1)
        term[j*j] = 1
        for step in range(1, j+1):
            for _ in range(2):
                for n in range(step, depth+1):
                    term[n] -= term[n-step]
        coefficients = [a+b for a, b in zip(coefficients, term)]
    return coefficients


def partition_signs(n, cap, parts=()):
    if n == 0:
        rank = parts[0]-len(parts) if parts else 0
        yield 1 if rank % 2 == 0 else -1
    for h in range(1, min(cap, n)+1):
        yield from partition_signs(n-h, h, parts+(h,))


def shadow_test():
    coeffs = literal_f(10)
    assert coeffs == [sum(partition_signs(n, n)) for n in range(11)]
    rs = [1, 3, 4, 5, 9]
    assert set(rs).isdisjoint({(-m*m) % 11 for m in range(11)})
    rows = []
    for r in rs:
        n = next(n for n in range(11) if (24*n-1) % 11 == r)
        rows.append((r, n, 24*n-1, coeffs[n]))
        assert Fraction(5*2**n, 2**253-1) < abs(coeffs[n])
    assert rows == [(1,1,23,1), (3,2,47,-2), (4,8,191,-6), (5,3,71,3), (9,5,119,3)]
    print("Surviving (sector, n, exponent, coefficient):", rows)
    print("At Q=1/2 the exact normalized tail bound in each sector is less than the leading magnitude.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("repaired", type=Path)
    args = parser.parse_args()
    old = load_module(args.original, "original22")
    new = load_module(args.repaired, "repaired22")
    expected = (args.original / "receipts" / "exact.log").read_text()
    assert original_transcript(old) == expected
    phase_tests(old, new, expected)
    domain_tests(old, new)
    check_special_values(new)
    shadow_test()
    print("PASS")
