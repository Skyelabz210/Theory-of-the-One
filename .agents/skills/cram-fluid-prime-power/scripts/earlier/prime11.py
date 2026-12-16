"""Five base-11 digits of the exact, unrounded three-plane collision."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json

import fl
import lane


P = 11
W = 5
M = P**W
B = 10_000
ZERO = (0, 0, 0)


def residue(x, modulus):
    """Project a rational with unit denominator."""
    return x.numerator * pow(x.denominator, -1, modulus) % modulus


def residues(values, modulus):
    return tuple(v % modulus for v in values)


@dataclass(frozen=True)
class Reading:
    state: tuple           # Scaled density deviations, then scaled momenta
    contrast: tuple        # G0-G2, G1-G2 at outgoing scale
    exponent: int          # Incoming scale is 11**exponent
    increase: int          # Outgoing scale is 11**(exponent + increase)


def normalized_trace(initial, width, end, target=W):
    """Propagate all exact lifts of an input residue, with guarded unit division."""
    x = residues(initial, P**width)
    exponent = 0
    readings, widths = [], []
    target_mod = P**target
    for _ in range(end + 1):
        modulus = P**width
        d, j = x[:3], x[3:]
        rho = residues((B * P**exponent + di for di in d), modulus)
        if 0 in rho:
            raise ArithmeticError("density valuation is unresolved")
        r = [fl.vp(v, P) for v in rho]
        s = [fl.vp(v, P) if v else width for v in j]
        beta = max(0, *(ri - 2*si for ri, si in zip(r, s)))

        # The unit of J is known to width-s, the unit of rho to width-r.
        gaps = [ri - si for ri, si in zip(r, s)]
        loss = max(0, *(dlt - beta for dlt in gaps), *(2*dlt - beta for dlt in gaps))
        next_width = width - loss
        if next_width < target:
            raise ArithmeticError("requested output digit is unresolved")
        out_mod = P**next_width
        scale = P**beta
        g = []
        for ji, ai, si, ri in zip(j, rho, s, r):
            if ji == 0:
                # Any lift has scaled pressure divisible by the output modulus.
                assert beta + 2*width - ri >= next_width
                g.append(0)
            else:
                ju, au = ji // P**si, ai // P**ri
                power = beta + 2*si - ri
                g.append(P**power * ju**2 * pow(2*au, -1, out_mod) % out_mod)

        contrast = residues((g[0]-g[2], g[1]-g[2]), target_mod)
        readings.append(Reading(residues(x, target_mod), contrast, exponent, beta))
        widths.append((width, next_width))
        inv6 = pow(6, -1, out_mod)
        q = [(scale*(di-3*ji)*inv6 + gi) % out_mod for di, ji, gi in zip(d, j, g)]
        new_d, new_j = [], []
        for i in range(3):
            left, right = i-1, (i+1) % 3
            new_d.append(scale*(d[i]+j[left]-j[i]) + q[left]-2*q[i]+q[right])
            new_j.append(scale*j[left] + q[left]-q[right])
        x = residues(new_d + new_j, out_mod)
        assert sum(x[:3]) % out_mod == sum(x[3:]) % out_mod == 0
        exponent += beta
        width = next_width
    return readings, widths


def state_digit(initial):
    """One compatible division on an authentic starting observation mod 11**7."""
    numerator = (7*(initial[0]-1) + 2*(initial[1]+1)) % P**7
    assert numerator % P**6 == 0
    return numerator // P**6


def split_input(first, second):
    return (1 + first, -1 + second, -first - second, *ZERO)


def expected_at_18(base, digit):
    top = digit * P**(W-1)
    response = (-2, 1, 1, 0, 1, -1)
    return residues((v + a*top for v, a in zip(base, response)), M)


def classify_neighborhood():
    base, base_widths = normalized_trace(split_input(0, 0), 8, 18)
    counts = Counter()
    for a, b in product(range(P**2), repeat=2):
        initial = split_input(P**6*a, P**6*b)
        rows, widths = normalized_trace(initial, 8, 18)
        digit = state_digit(initial)
        assert rows[:17] == base[:17]
        assert rows[17].state == base[17].state
        assert [(z.exponent, z.increase) for z in rows[17:]] == [(2, 1), (3, 0)]
        assert widths == base_widths
        assert rows[17].contrast == ((base[17].contrast[0]+P**4*digit) % M,
                                     base[17].contrast[1])
        assert rows[18].state == expected_at_18(base[18].state, digit)
        counts[digit] += 1
    assert counts == {k: P**3 for k in range(P)}
    return {
        "balanced_source_classes_mod_11^8": sum(counts.values()),
        "classes_per_output_digit": dict(sorted(counts.items())),
        "pole_steps_and_widths_in_out": {
            t: base_widths[t] for t in range(19) if base[t].increase
        },
        "common_normalized_state_at_17": base[17].state,
        "reference_contrasts_at_17": base[17].contrast,
        "reference_state_at_18": base[18].state,
    }


def lane_read(x, scale_exponent):
    """Read 11**scale_exponent times an independently evolved physical lane."""
    shift = scale_exponent - x.S
    assert x.E + shift >= W
    if shift >= 0:
        return x.X * P**shift % M
    divisor = P**(-shift)
    assert x.X % divisor == 0
    return (x.X // divisor) % M


def independent_trace(initial, end, precision):
    """Original unscaled collide/stream order, using the supplied lane.py arithmetic."""
    def integer(n):
        return lane.L(P, n, 0, precision)

    def seed(x):
        return lane.div(integer(x.numerator), integer(x.denominator))

    d, j = list(map(seed, initial[:3])), list(map(seed, initial[3:]))
    exponent = 0
    rows = []
    for _ in range(end + 1):
        rho = [lane.add(integer(B), di) for di in d]
        assert all(v.left() > 0 for v in rho)
        beta = max(0, *(ri.val() - 2*ji.val() - exponent for ri, ji in zip(rho, j)))
        g = [lane.div(lane.mul(ji, ji), lane.mulint(ri, 2)) for ji, ri in zip(j, rho)]
        scaled = [lane_read(gi, exponent + beta) for gi in g]
        contrast = residues((scaled[0]-scaled[2], scaled[1]-scaled[2]), M)
        rows.append(Reading(tuple(lane_read(v, exponent) for v in d+j),
                            contrast, exponent, beta))
        q = [lane.add(lane.div(lane.add(di, lane.mulint(ji, -3)), integer(6)), gi)
             for di, ji, gi in zip(d, j, g)]
        plus = [lane.add(qi, ji) for qi, ji in zip(q, j)]
        rest = [lane.add(lane.add(di, lane.neg(qi)), lane.neg(pi))
                for di, qi, pi in zip(d, q, plus)]
        d = [lane.add(lane.add(plus[i-1], rest[i]), q[(i+1) % 3]) for i in range(3)]
        j = [lane.add(plus[i-1], lane.neg(q[(i+1) % 3])) for i in range(3)]
        exponent += beta
    return rows


def compare_fractions(initial, rows, end):
    d, j = list(map(Fraction, initial[:3])), list(map(Fraction, initial[3:]))
    assert min(B+di for di in d) > 0 and sum(d) == sum(j) == 0
    for t in range(end + 1):
        row = rows[t]
        f = P**row.exponent
        g = [P**row.increase * f * ji**2 / (2*(B+di)) for di, ji in zip(d, j)]
        assert tuple(residue(f*v, M) for v in d+j) == row.state
        assert tuple(residue(g[i]-g[2], M) for i in range(2)) == row.contrast
        if t < end:
            d, j = fl.rstep(d, j)


def witnesses():
    # Both perturbations have real size less than 1/121; their 11-adic orders differ.
    seeds = [split_input(0, 0)]
    seeds += [split_input(Fraction(P**a, 1+P**(a+2)), 0) for a in (6, 7)]
    histories = []
    for k, seed in enumerate(seeds):
        initial = [residue(x, P**32) for x in seed]
        rows, _ = normalized_trace(initial, 32, 21)
        assert independent_trace(seed, 21, 30) == independent_trace(seed, 21, 44) == rows
        compare_fractions(seed, rows, end=8 if k == 0 else 5)
        histories.append(rows)
    base = histories[0]
    result = []
    for seed, alt, event, digit in zip(seeds[1:], histories[1:], (17, 20), (7, 0)):
        assert all(u == v for u, v in zip(base[:event], alt[:event]))
        assert base[event].state == alt[event].state
        assert base[event].contrast != alt[event].contrast
        assert base[event+1].state != alt[event+1].state
        assert all((u.exponent, u.increase) == (v.exponent, v.increase)
                   for u, v in zip(base, alt))
        assert digit == state_digit([residue(x, P**7) for x in seed])
        result.append({
            "source_digit": digit, "first_contrast_split": event,
            "reference_contrast": base[event].contrast, "other_contrast": alt[event].contrast,
            "first_state_split": event+1, "reference_state": base[event+1].state,
            "other_state": alt[event+1].state,
        })
    return result


def main():
    return {"modulus": M, "neighborhood": classify_neighborhood(),
            "independent_witnesses": witnesses()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    print(json.dumps(main(), indent=2))
