"""Replay the actual Lean transduction readout and its Arb endpoint on bound reference events."""
import argparse
import json
import subprocess
from dataclasses import InitVar, dataclass, field
from fractions import Fraction
from pathlib import Path
from types import MappingProxyType

from certify_translated_endpoint import GRID, INPUT_DEGREE, STEP, rounded_disk, ten_packet_at
from check_shadow_period import phase_exponent, require
from enclose_shadow_period import arb, finite_period, i, phase, terminating
from check_winding_engine import LANES, M

HERE = Path(__file__).resolve().parent
STAR = 60061
TARGETS = (34, 7066, 4, 34, 10)
CHART = {tuple(r % p for p in LANES): r for r in range(M)}
FIXTURES = (-1, 0, 30030)


@dataclass(frozen=True, eq=False)
class Primary:
    lanes: tuple


@dataclass(frozen=True, eq=False)
class Sister:
    modulus: int
    value: int


@dataclass(frozen=True, eq=False)
class ReferenceEvent:
    """Single acquisition from a signed input. Retains only immutable residue objects.

    Object identity in this trusted process binds every reading to this issuance
    (source, identity operation, phase and epoch). There is no wire authentication.
    """
    source: InitVar[int]
    anchors: InitVar[tuple] = (STAR, 4)
    primary: Primary = field(init=False)
    sisters: MappingProxyType = field(init=False)

    def __post_init__(self, source, anchors):
        object.__setattr__(self, "primary", Primary(tuple(source % p for p in LANES)))
        issued = {a: Sister(a, source % a) for a in anchors}
        object.__setattr__(self, "sisters", MappingProxyType(issued))

    def admit(self, primary, readings, *, mixed=False):
        if primary is not self.primary:
            raise ValueError("primary belongs to another event")
        needed = (STAR, 4) if mixed else (STAR,)
        values = [CHART[primary.lanes]]
        for modulus in needed:
            lane = readings.get(modulus)
            if lane is None:
                raise ValueError(f"missing sister {modulus}")
            if lane is not self.sisters.get(modulus):
                raise ValueError(f"unbound sister {modulus}")
            values.append(lane.value)
        return values


def must_refuse(reason, operation):
    try:
        operation()
    except ValueError as error:
        require(str(error) == reason, f"unexpected rejection: {error}")
    else:
        raise ArithmeticError(f"missing rejection: {reason}")


def lean_queries(requests):
    lines = "".join(" ".join(map(str, row)) + "\n" for row in requests)
    result = subprocess.run(["lean", "--run", "checks/Order34Query.lean"], cwd=HERE,
                            input=lines, text=True, capture_output=True, check=True)
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    require(len(rows) == len(requests), "incomplete Lean readout")
    return rows


def observe_and_check():
    require(LANES == (2, 3, 5, 7, 11, 13) and len(CHART) == M == 30030, "primary chart")
    require(STAR == 2*M+1 == 17*3533 and (-2*M) % STAR == 1, "star certificate")
    adjacent_alias, star_alias = M*(M+1), M*STAR
    sources = (*FIXTURES, adjacent_alias, star_alias, -star_alias, 1, M+1,
               -(10**100)-1, 10**100+1)
    events = [ReferenceEvent(x) for x in sources]
    zero, other = events[1:3]
    require(zero.primary.lanes == other.primary.lanes, "primary-alias control")
    require(zero.sisters[STAR].value != other.sisters[STAR].value, "wrong-source witness")
    must_refuse("unbound sister 60061",
                lambda: zero.admit(zero.primary, other.sisters))
    must_refuse("primary belongs to another event",
                lambda: zero.admit(other.primary, zero.sisters))
    same_value_later = ReferenceEvent(0)
    must_refuse("unbound sister 60061",
                lambda: zero.admit(zero.primary, same_value_later.sisters))
    alien_four = {STAR: zero.sisters[STAR], 4: events[4].sisters[4]}
    must_refuse("unbound sister 4", lambda: zero.admit(zero.primary, alien_four, mixed=True))
    missing = ReferenceEvent(0, ())
    must_refuse("missing sister 60061", lambda: missing.admit(missing.primary, missing.sisters))
    missing = ReferenceEvent(0, (M+1,))
    must_refuse("missing sister 60061", lambda: missing.admit(missing.primary, missing.sisters))
    only_star = ReferenceEvent(0, (STAR,))
    must_refuse("missing sister 4",
                lambda: only_star.admit(only_star.primary, only_star.sisters, mixed=True))
    require((adjacent_alias % M, adjacent_alias % (M+1)) == (0, 0), "adjacent collision")
    require((star_alias % M, star_alias % STAR) == (0, 0), "two-reading collision")

    # First three are the minimal analytic path: no mod-4 input.
    requests = [e.admit(e.primary, e.sisters) for e in events[:3]]
    requests.extend(e.admit(e.primary, e.sisters, mixed=True) for e in events)
    # Diagnostic outside the admission API: coprime residues accept the splice.
    requests.append([CHART[zero.primary.lanes], other.sisters[STAR].value])
    rows = lean_queries(requests)
    for x, values in zip(sources, rows[3:-1], strict=True):
        q, p34, p10, *tray = values
        oracle = phase_exponent(x % 2, x % 17, 17)
        require(p34 == oracle == x % 34 and p10 == x % 10 and q == (x//M) % 17,
                "signed readout failed")
        require(tray == [x % b for b in TARGETS], "ordered mixed signature")
    require(rows[:3] == [r[:3] for r in rows[3:6]], "optional sister changed endpoint")
    require(rows[-1][1] == 8 != rows[1][1], "unbound residue splice did not change phase")
    zero_tray, adjacent_tray, star_tray = rows[4][3:], rows[6][3:], rows[7][3:]
    differing = [j for j, (a, b) in enumerate(zip(zero_tray, star_tray)) if a != b]
    require(differing == [2] and adjacent_tray[0] == 4, "alias separation")
    controls = dict(signed_mixed_sources=len(sources), targets=list(TARGETS),
                    mixed_zero=zero_tray, mixed_M_times_star=star_tray,
                    distinguishing_indices_zero_based=differing,
                    adjacent_alias=dict(source=adjacent_alias, wrong_anchor=M+1,
                                        correct_phase34=adjacent_tray[0]),
                    wrong_source_rejected=True, wrong_epoch_rejected=True, mixed_foreign_four_rejected=True,
                    missing_star_and_missing_four_rejected=True,
                    arithmetic_only_splice_phase34=rows[-1][1])
    return rows[:3], controls


def endpoint_report(phases, controls, degree=INPUT_DEGREE):
    require(degree in (145, 1617, 4267), "no certified tail for this degree")
    period, modes = finite_period(degree)
    scale = (1+i)*arb(6).sqrt()
    c34, c10 = scale*phase(-1, 24*34), scale*phase(-1, 24*10)
    finite_center, _ = rounded_disk(period/c34)
    truncation = Fraction(981, 1000) if degree == 145 else Fraction(4, 5)
    radius = truncation + 3*STEP
    require(radius < 1, "tolerance unmet")
    output = []
    for x, (p34, p10) in zip(FIXTURES, phases, strict=True):
        # x is used only by the independent terminating comparison and receipt.
        rotated = phase(p34, 34)
        packet = ten_packet_at(lambda n: (p10+n) % 10)
        ten_raw = (arb(17)/5).sqrt()*c10*packet/phase(p10, 10)
        ten_center, _ = rounded_disk(ten_raw/c34)
        center, coords = rounded_disk(rotated*(finite_center+ten_center))
        # Check the unrounded literal ordering independently: rotate before division.
        normalized = (rotated*(period+ten_raw))/c34
        require(abs(normalized-center) < arb(3*STEP.numerator)/STEP.denominator,
                "three-rounding enclosure failed")
        exact_reference = phase(x, 34)*terminating(34)/c34
        require(abs(exact_reference-center) < arb(radius.numerator)/radius.denominator,
                "terminating reference outside disk")
        output.append(dict(source=x, exponent34=p34, exponent10=p10,
                           center_numerators=coords))
    return dict(degree=degree, inclusive_readings=degree+1,
                          modes=modes, radius=str(radius), center_denominator=GRID,
                          truncation=str(truncation), each_rounding=str(STEP),
                          sources=output, controls=controls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--degree", choices=(4267, 1617, 145), type=int, default=INPUT_DEGREE)
    degree = parser.parse_args().degree
    rows, controls = observe_and_check()
    report = endpoint_report([(p34, p10) for _, p34, p10 in rows], controls, degree)
    for row, (q, _, _) in zip(report["sources"], rows, strict=True):
        row["q17"] = q
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
