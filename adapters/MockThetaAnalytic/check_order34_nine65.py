"""End-to-end analytic checkpoint with a trusted local NINE65 phase producer."""
import argparse
import json
from pathlib import Path
import subprocess

from check_order34_native import endpoint_report
from check_shadow_period import require


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("producer", type=Path, help="built NINE65 order34_phase example")
    cli.add_argument("--degree", type=int, choices=(4267, 1617, 145), default=4267)
    args = cli.parse_args()
    producer = args.producer.resolve()
    commands = "start -1\nadd 1\nadd 30030\n"
    result = subprocess.run([str(producer)], input=commands, text=True, capture_output=True,
                            check=True, timeout=10)
    phase_lines = result.stdout.splitlines()
    require(len(phase_lines) == 3, "expected three producer rows")
    phases = [tuple(map(int, line.split())) for line in phase_lines]
    require(all(len(pair) == 2 and 0 <= pair[0] < 34 and 0 <= pair[1] < 10
                for pair in phases), "invalid phase pair")
    require(phases == [(33, 9), (0, 0), (8, 0)], "signed trajectory mismatch")
    invalid = subprocess.run([str(producer)], input="add 1\n", text=True,
                             capture_output=True, timeout=10)
    require(invalid.returncode != 0 and not invalid.stdout, "accepted update without source")
    report = endpoint_report(phases, {"update_without_source_rejected": True}, args.degree)
    if args.degree == 4267:
        expected = [[692927843851, 11340672485979], [-1402713670486, 11274901143232],
                    [-11356230491838, -356413309663]]
        require([row["center_numerators"] for row in report["sources"]] == expected,
                "native consumer centers disagree with reference certificate")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
