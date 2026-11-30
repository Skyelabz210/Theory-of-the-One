"""Sharper tail for the full translated endpoint at degree 4267.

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
import json
from fractions import Fraction
from math import isqrt

from certify_translated_endpoint import run, STEP, GRID
from check_shadow_period import signed_cusp_exponent, INPUT_DEGREE, require
from enclose_shadow_period import acb, arb, phase, pi, terminating, i


def main():
    m_last = isqrt(24*INPUT_DEGREE+1)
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
        require(abs(partial) < 12, "phase prefix bound exceeded")
    a, d, scale = pi/12, arb(5)/408, arb(12).sqrt()
    leading = 2*12/(a*d.sqrt()*start*scale)
    remainder = 1/(2*a**2*d*d.sqrt()*m_last**2*scale)
    require(leading+remainder < arb(4)/5, "tail target exceeded")
    result = run(Fraction(1))
    radius = Fraction(4,5)+3*STEP
    require(radius <= 1, "total budget exceeded")
    result["budget"]["truncation"] = "4/5"
    result.update(radius=str(radius), status="certified", first_omitted=start,
                  leading_bound=str(leading), remainder_bound=str(remainder),
                  inclusive_readings=INPUT_DEGREE+1, published_tolerance_one_readings=2457601)
    ref = terminating(34)/((1+i)*arb(6).sqrt()*phase(-1,24*34))
    for row in result["sources"]:
        x,y = row["center_numerators"]
        center = acb(arb(x)/GRID,arb(y)/GRID)
        require(abs(center-phase(row["source"],34)*ref) < arb(radius.numerator)/radius.denominator,
                "independent endpoint check failed")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
