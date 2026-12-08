"""Certify a rational tolerance for the authentic translated endpoint."""
import argparse
from fractions import Fraction
import json
from math import isqrt

from flint import acb, arb
from check_shadow_period import INPUT_DEGREE, PRIMARY, phase_exponent, require
from enclose_shadow_period import finite_period, i, phase, terminating

GRID = 10**12
STEP = Fraction(2, GRID)


def rounded_disk(z):
    """Select a decimal grid point, then certify its Euclidean error directly."""
    coords = [int((v.mid()*GRID).floor().unique_fmpz()) for v in (z.real, z.imag)]
    center = acb(arb(coords[0])/GRID, arb(coords[1])/GRID)
    require(abs(z-center) < arb(STEP.numerator)/STEP.denominator, "rounding budget exceeded")
    return center, coords


def ten_packet_at(power_at):
    product = acb(1)
    total = acb(0)
    for n in range(1, 6):
        power = power_at(n)
        total += product*phase(power, 10)
        product *= (1+phase(n, 10))**2
    return -4*total


def ten_packet(parity, mod5):
    return ten_packet_at(lambda n: phase_exponent((parity+n) % 2, (mod5+n) % 5, 5))


def evaluate_with_proved_tail(tol, degree, truncation):
    """Enclose the finite endpoint given an established uniform tail at this degree."""
    period, count = finite_period(degree)
    scale = (1+i)*arb(6).sqrt()
    c34 = scale*phase(-1, 24*34)
    c10 = scale*phase(-1, 24*10)
    first, _ = rounded_disk(period/c34)
    radius = truncation + 3*STEP
    rows = []
    for source in (-1, 0, 30030):
        parity, mod5, mod17 = source % 2, source % 5, source % 17
        p10 = phase_exponent(parity, mod5, 5)
        p34 = phase_exponent(parity, mod17, 17)
        require((p10, p34) == (source % 10, source % 34), "CRT control failed")
        second, _ = rounded_disk((arb(17)/5).sqrt()*c10*ten_packet(parity, mod5)
                                 / (phase(p10, 10)*c34))
        # Exact beta34 has norm one. Rotate the two rounded terms, then
        # budget rounding of that rotation alone, by the triangle inequality.
        center, coords = rounded_disk(phase(p34, 34)*(first+second))
        reference = phase(source, 34)*terminating(34)/c34
        require(abs(reference-center) < arb(radius.numerator)/radius.denominator,
                "independent terminating reference falls outside certificate")
        rows.append(dict(source=source, primary=source % PRIMARY, mod17=mod17,
                         exponent10=p10, exponent34=p34, center_numerators=coords))
    zero, alias = rows[1:]
    require(zero["primary"] == alias["primary"] and zero["exponent10"] == alias["exponent10"]
            and zero["exponent34"] != alias["exponent34"], "missing-anchor control failed")
    return dict(degree=degree, retained_modes=count, tolerance=str(tol),
                status="certified" if radius <= tol else "unmet_at_this_degree",
                budget=dict(truncation=str(truncation), finite_evaluation=str(STEP),
                            order10_contribution=str(STEP), final_phase_and_rounding=str(STEP)),
                radius=str(radius), center_denominator=GRID, sources=rows,
                omitted_mod17_control="0 and 30030 share the primary reading and require different order-34 exponents")


def run(tol, degree=INPUT_DEGREE):
    truncation = Fraction(7680, isqrt(24*degree+1))
    return evaluate_with_proved_tail(tol, degree, truncation)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tolerance", type=Fraction)
    tolerance = parser.parse_args().tolerance
    if tolerance <= 0:
        parser.error("tolerance must be positive")
    print(json.dumps(run(tolerance), indent=2))
