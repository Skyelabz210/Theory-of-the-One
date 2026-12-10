"""Compare the online charts to a polynomial source and test the fiber at input 2062."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
SKILL = ROOT.parents[3] / ".agents/skills/cram-fluid-prime-power"
sys.path[:0] = [str(ROOT / "bundle"), str(ROOT / "bundle/controls"),
                str(SKILL / "scripts"), str(SKILL / "scripts/replay")]

from chart import Chart, full
from packet import pressure_pair
from prior_modular import pressure
from producer import Split, Work, contrast, triple


P = 11
PROFILES = ((252, 6), (390, 144))


def polynomial_fields(source, digits):
    assert min(source.nw, source.uw) >= digits
    ring = P ** digits
    unit_inverse = pow(source.unit, -1, ring)
    return [v * unit_inverse % ring for site in zip(triple(source.d, ring), triple(source.j, ring))
            for v in site]


def refusal_fiber(chart, w, wide_fields, wide_contrasts):
    """All eleven variants come from one stored enclosure column at its own depth."""
    assert (chart.t, chart.e, chart.a) == (2062, 502, w)
    ring = P ** w
    fields = chart.fields(w)
    assert fields == [v % ring for v in wide_fields]
    assert [v % P for v in fields] == [0, 9, 10, 9, 1, 4] and fields[0] // P % P == 2
    assert pressure_pair(P, chart.e, w, w - 1, (0, 2), fields) == (1, wide_contrasts[0] % (ring // P))
    try:
        pressure_pair(P, chart.e, w, w, (0, 2), fields)
    except ValueError as error:
        assert "plane 0" in str(error)
    else:
        raise AssertionError("the field-only reader unexpectedly resolved plane 0")
    # This positive read uses only the online fields and scale; the wider source checks it.
    beta, surviving = pressure_pair(P, chart.e, w, w + 1, (1, 2), fields)
    assert beta == 1 and surviving == wide_contrasts[1] % (P * ring)
    generator = next(col for col in chart.basis if col[0] % P)
    leading = [v % P for v in generator]
    assert leading == [1, 0, 7, 0]
    assert all(all(v % P == 0 for v in col) for col in chart.basis if col is not generator)
    outcomes = {}
    lifted_12 = []
    witness_ring = P ** (w + 3)
    for t in range(P):
        center = [x + t * ring * v for x, v in zip(chart.x, generator)]
        d, j = full(center)
        sites = [(x % witness_ring, y % witness_ring) for x, y in zip(d, j)]
        assert [v % ring for site in sites for v in site] == fields
        pair, bump, loss = pressure(sites, chart.e, w + 3, w + 2)
        assert (bump, loss) == (1, 1)
        # The public background vanishes throughout this witness window.
        digit = sites[0][0] // ring % P
        outcomes[digit] = tuple(value % ring for value in pair)
        assert pair[1] % (P * ring) == surviving
        lifted_12.append(pair[1])
    authentic_digit = (wide_fields[0] // ring) % P
    actual = tuple(v % ring for v in wide_contrasts)
    assert len(outcomes) == P and outcomes[authentic_digit] == actual
    for digit, (left, right) in outcomes.items():
        assert (left - actual[0]) % ring == ((digit - authentic_digit) * 5 % P) * (ring // P)
        assert right == actual[1]
    for t, value in enumerate(lifted_12):
        assert (value - lifted_12[0]) % (P**2 * ring) == (9*t % P) * P * ring
    return {"width": w, "leading_column": leading, "plane0_digit": authentic_digit,
            "distinct_pairs": len(set(outcomes.values())), "top_digits": [v // (ring // P) for v in actual],
            "sharp_digits_02_12": [w - 1, w + 1], "distinct_12_at_width_plus_two": len(set(lifted_12)),
            "surviving_pair_12_at_one_extra_digit": str(surviving),
            "input_fields_mod_11_6": [v % P**6 for v in fields],
            "contrasts_mod_11_6": [v % P**6 for v in actual]}


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    charts = [(Chart(cap, 4), w) for cap, w in PROFILES]
    # Separate source, initialized from the integer seed. Its state never enters either chart.
    source = Split((1, -1), (0, 0), 0, 1, 1100, 1100)
    work = Work()
    width = 145
    incoming = (0, 0)
    last_beta = field_checks = contrast_checks = 0
    fibers = []
    for t in range(2063):
        fields = polynomial_fields(source, width)
        reads = [contrast(source, P, width, work, (i, 2)) for i in (0, 1)]
        beta = reads[0][1]
        assert all((a, b) == (source.a, beta) for a, b, _ in reads)
        outgoing = tuple(v for _, _, v in reads)
        for chart, w in charts:
            ring = P ** w
            assert (chart.t, chart.e, chart.last_beta) == (t, source.a, last_beta)
            assert min(chart.a, chart.contrast_depth) >= w
            assert chart.fields(w) == [v % ring for v in fields]
            field_checks += 6
            if t:
                assert tuple(v % ring for v in chart.contrast) == tuple(v % ring for v in incoming)
                contrast_checks += 2
            if t == 2062:
                fibers.append(refusal_fiber(chart, w, fields, outgoing))
            chart.advance()
        source = source.advance(P, work)
        incoming, last_beta = outgoing, beta
    for chart, w in charts:
        assert (chart.t, chart.a, chart.contrast_depth) == (2063, w - 1, w - 1)
    result = {"field_checks": field_checks, "contrast_checks": contrast_checks,
              "first_refused_output": 2063, "profiles": fibers}
    receipt = json.loads((SKILL / "assets/prime11-step2063.json").read_text())
    assert result == receipt["replay"], "polynomial and packet results differ from the registered fixture"
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
