"""Certify the translated endpoint from a direct tail or a finite transfer.

Write q_m = sign6(m) e(-m^2/576), a=pi/12, d=5/408 and
K(t)=i/sqrt(-d+it), using the upper-ray limit at zero. The period
mode is 2m q_m times the integral of exp(-a m^2 t) K(t).
Since |K'(t)| <= 1/(2 d^(3/2)), replacing K(t) by K(0) costs
at most 1/(2 d^(3/2) a^2 m^4) in that integral. After weighting,
sum m^-3 for m>M by comparison with its integral from M to infinity.

For the constant part, q_(m+144)=-q_m, so every full 288-block
sums to zero. The checked prefixes of the first omitted block bound
all partial sums from M+1 by B. Abel summation against 1/m therefore
bounds the infinite weighted tail by B/(M+1). These arguments apply
first to finite cutoff differences; the published period convergence
identifies their limit. Divide both bounds by sqrt(12) for translation.
"""
import argparse
import json
from fractions import Fraction
from math import isqrt

from certify_translated_endpoint import evaluate_with_proved_tail
from check_shadow_period import signed_cusp_exponent, sign6, INPUT_DEGREE, require
from enclose_shadow_period import acb, arb, phase, pi, period_from_weights


def direct_tail(degree):
    prefix_bound = arb(36)/5 if degree == 1617 else arb(12)
    m_last = isqrt(24*degree+1)
    start = m_last+1
    partial = acb(0)
    for m in range(start, start+288):
        power = signed_cusp_exponent(m)
        # The exponent is 288-periodic since the sign has period 6 and
        # (m+288)^2-m^2 is divisible by 576. Check a whole period of pairs.
        opposite = signed_cusp_exponent(m+144)
        require(opposite == (None if power is None else (power+288) % 576),
                "pair does not cancel")
        if power is not None:
            partial += phase(power, 576)
        require(abs(partial) < prefix_bound, "phase prefix bound exceeded")
    if degree == 1617:
        # D=1616 omits mode 197. Its next 57 phases escape the 36/5 disk.
        previous = acb(0)
        for m in range(start-1, start-1+57):
            power = signed_cusp_exponent(m)
            if power is not None:
                previous += phase(power, 576)
        require(abs(previous) > prefix_bound, "adjacent-prefix control failed")
    a, d, scale = pi/12, arb(5)/408, arb(12).sqrt()
    leading = 2*prefix_bound/(a*d.sqrt()*start*scale)
    remainder = 1/(2*a**2*d*d.sqrt()*m_last**2*scale)
    require(leading+remainder < arb(4)/5, "tail target exceeded")
    return dict(first_omitted=start, leading_bound=str(leading), remainder_bound=str(remainder))


def transfer_to_145():
    # The published recovered_eq_modes identifies these weights for authentic readings.
    low, high = (isqrt(24*d+1) for d in (145, 4267))
    weights = {m: 2*m*sign6(m) for m in range(low+1, high+1) if sign6(m)}
    difference, count = period_from_weights(weights)
    gap = abs(difference)/arb(12).sqrt()
    require(count == 87 and gap < arb(181)/1000, "finite transfer allowance exceeded")
    require(gap > arb(180)/1000, "degree-145 lower-bound control failed")
    return dict(baseline_degree=4267, transfer_modes=count, normalized_gap=str(gap),
                transfer_allowance="181/1000", baseline_allowance="4/5")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--degree", type=int, choices=(4267, 1617, 145), default=INPUT_DEGREE)
    degree = parser.parse_args().degree
    if degree == 145:
        details = transfer_to_145()
        truncation = Fraction(4, 5) + Fraction(details["transfer_allowance"])
    else:
        details = direct_tail(degree)
        truncation = Fraction(4, 5)
    result = evaluate_with_proved_tail(Fraction(1), degree, truncation)
    require(result["status"] == "certified", "total budget exceeded")
    result.update(details, inclusive_readings=degree+1, published_tolerance_one_readings=2457601)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
