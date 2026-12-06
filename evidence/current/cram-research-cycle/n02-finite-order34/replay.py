"""Run the finite A05 packet input through the existing order-34 reference endpoint."""

import json
import sys
from fractions import Fraction
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path
from unittest.mock import patch

source_tree = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(source_tree / "adapters/MockThetaAnalytic"))
import check_order34_native as native
from check_shadow_reconstruction import (
    INPUT_DEGREE, first_moment, mock_coefficients, odd_part_product,
    parity_readings, recover_eta, signed_lattice,
)
from check_shadow_period import phase_exponent, require
from enclose_shadow_period import acb, arb, finite_period, i, phase, pi

DEGREE = 4267
LAST = isqrt(24 * DEGREE + 1)
RADIUS = 4 * LAST


def decode_packet(packet):
    labels = tuple(label for label, _ in packet)
    require(labels == tuple(range(LAST + 1)), "incomplete or unordered mode packet")
    require(2 * RADIUS < native.M, "mode window aliases")
    decoded = []
    for _, lanes in packet:
        # The public chart returns a representative at the declared finite boundary.
        rep = native.CHART[lanes]
        value = (rep + RADIUS) % native.M - RADIUS
        require(-RADIUS <= value <= RADIUS, "mode outside certified window")
        decoded.append(value)
    return tuple(decoded)


def signed_packet():
    require(INPUT_DEGREE == DEGREE and LAST == 320, "source cutoff")
    prefix = mock_coefficients(DEGREE, native.M)
    bits = parity_readings(DEGREE, enumerate(prefix))
    require(bits == odd_part_product(DEGREE), "independent parity check")
    coefficients = {isqrt(square): first_moment(isqrt(square)) * sign
                    for square, sign in recover_eta(bits).items()}
    packet = [(m, tuple(coefficients.get(m, 0) % p for p in native.LANES))
              for m in range(LAST + 1)]
    decoded = decode_packet(packet)
    expected = signed_lattice(24 * DEGREE + 1)
    require(decoded == tuple(expected.get(m * m, 0) for m in range(LAST + 1)),
            "decoded modes differ from independent signed lattice")
    try:
        decode_packet(packet[:-1])
    except ArithmeticError as error:
        require(str(error) == "incomplete or unordered mode packet", "wrong packet refusal")
    else:
        raise ArithmeticError("omitted zero mode accepted")
    return decoded, sha256(json.dumps(packet, separators=(",", ":")).encode()).hexdigest()


def evaluate_decoded_period(decoded):
    distance = arb(5) / 408
    endpoint = i * distance.sqrt()
    total = acb(0)
    count = 0
    for m, signed_mode in enumerate(decoded):
        if signed_mode == 0:
            continue
        rate = pi * m**2 / 12
        root = (1 - i) * (rate / 2).sqrt()
        moment = pi.sqrt() / root * (i * rate * distance).exp() * (root * endpoint).erfc()
        total += (arb(signed_mode) / 2) * phase(-m * m, 576) * moment
        count += 1
    return total, count


def read_bound_phases():
    require(native.LANES == (2, 3, 5, 7, 11, 13)
            and (native.M, native.STAR) == (30030, 60061), "unexpected primary or star")
    require(34 // gcd(native.M, 34) == 17 and native.STAR % 17 == 0
            and (native.M + 1) % 17 != 0, "reduced target period")
    events = [native.ReferenceEvent(x, (native.STAR,)) for x in native.FIXTURES]
    zero, other = events[1:]
    require(zero.primary.lanes == other.primary.lanes, "same-primary alias")
    foreign = other.sisters[native.STAR]
    require((foreign.value - native.CHART[zero.primary.lanes]) % gcd(native.M, native.STAR) == 0,
            "misbound control must pass overlap")
    native.must_refuse("missing sister 60061", lambda: zero.admit(zero.primary, {}))
    native.must_refuse("unbound sister 60061", lambda: zero.admit(zero.primary, other.sisters))
    later = native.ReferenceEvent(0, (native.STAR,))
    require(later.sisters[native.STAR].value == zero.sisters[native.STAR].value,
            "different event must have identical residue")
    native.must_refuse("unbound sister 60061", lambda: zero.admit(zero.primary, later.sisters))
    adjacent = native.ReferenceEvent(0, (native.M + 1,))
    native.must_refuse("missing sister 60061", lambda: adjacent.admit(adjacent.primary, adjacent.sisters))
    adjacent_alias = native.M * (native.M + 1)
    require(adjacent_alias % native.M == adjacent_alias % (native.M + 1) == 0
            and adjacent_alias % 34 == 4, "adjacent-only alias must change the observable")
    requests = [event.admit(event.primary, event.sisters) for event in events]
    # Send the invalid splice to the residue-only query as a negative control, outside ingress.
    rows = native.lean_queries(requests + [[0, foreign.value]])
    for source, (winding, p34, p10) in zip(native.FIXTURES, rows[:-1], strict=True):
        require((winding, p34, p10) ==
                ((source // native.M) % 17, phase_exponent(source % 2, source % 17, 17), source % 10),
                "native phase differs from independent residue oracle")
    require(rows[-1][1] == 8 and rows[1][1] == 0, "splice must change the observable")
    return rows[:-1], {
        "required_reduced_winding_period": 17,
        "missing_star_refused": True,
        "adjacent_only_refused": True,
        "adjacent_only_alias": [0, adjacent_alias],
        "adjacent_only_alias_phases34": [0, adjacent_alias % 34],
        "wrong_source_splice_refused": True,
        "same_value_other_epoch_refused": True,
        "unchecked_splice_phase34": rows[-1][1],
        "omitted_zero_mode_refused": True,
    }


def main():
    decoded, packet_hash = signed_packet()
    rows, controls = read_bound_phases()
    from_packet, count = evaluate_decoded_period(decoded)
    direct_period, direct_count = finite_period()
    require(count == direct_count == 107, "active mode count")
    disk_center = acb(arb("-1.614746872691875"), arb("-2.023655325449928"))
    disk_radius = arb(1) / 10**14
    require(abs(from_packet - disk_center) < disk_radius
            and abs(direct_period - disk_center) < disk_radius, "finite period disk")
    require(abs(from_packet - direct_period) < arb(1) / 10**65, "direct finite period mismatch")
    # Supply exactly the witnessed finite period through the existing endpoint entry point.
    with patch.object(native, "finite_period", return_value=(from_packet, count)):
        result = native.endpoint_report([(p34, p10) for _, p34, p10 in rows], controls)
    prior_file = source_tree / "evidence/current/cram-research-cycle/a04/replayed-4267.json"
    prior = json.loads(prior_file.read_text())
    for actual, reference, (winding, _, _) in zip(result["sources"], prior["sources"], rows, strict=True):
        for key in ("source", "exponent34", "exponent10", "center_numerators"):
            require(actual[key] == reference[key], f"independent same-observable center differs: {key}")
        actual["q17"] = winding
    require(Fraction(result["radius"]) == Fraction(prior["radius"]) < 1, "radius comparison")
    result.update(status="PASS", packet_slots=len(decoded), lane_readings=len(decoded) * len(native.LANES),
                  mode_radius=RADIUS, packet_sha256=packet_hash, direct_a04_centers_equal=True,
                  finite_period_center=["-1.614746872691875", "-2.023655325449928"],
                  finite_period_radius="1/100000000000000", direct_finite_period_gap_below="1e-65")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
