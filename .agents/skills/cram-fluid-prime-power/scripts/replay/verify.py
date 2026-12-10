"""Recompute the refinement receipts, optionally replaying the supplied transcripts."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import boundary
import charts
import experiments
import precision


ROOT = Path(__file__).resolve().parent
SUPPLIED = ROOT / "supplied"


def read_guard():
    # The original scripts import their sibling files by top-level name.
    sys.path.append(str(SUPPLIED))
    from cram_native_h import run_v3

    narrow = run_v3(7, 20, 5)
    wide = run_v3(7, 20, 12)
    guarded = run_v3(7, 20, 5, expect=wide["vals"])
    assert narrow["ok"] and wide["ok"] and not guarded["ok"]
    assert narrow["vals"][-1][4] is None and wide["vals"][-1][4] == 5
    return {"prime": 7, "step": guarded["step"], "start_digits": 5,
            "momentum_plane": 1, "resolved_order": 5}


def original_runs(records):
    for label, expected in records.items():
        path = SUPPLIED / ("cram_native_" + label + ".py")
        result = subprocess.run([sys.executable, "-B", str(path)], cwd=SUPPLIED,
                                capture_output=True, check=True)
        if label == "f":
            # F includes machine-dependent timings. Compare its nine read counts.
            lines = [s for s in result.stdout.decode().splitlines() if "7/7" in s and "28/28" in s]
            assert len(lines) == 9 and all("6/6" in s and "True" in s for s in lines)
        else:
            assert hashlib.sha256(result.stdout).hexdigest() == expected["sha256"]
            assert len(result.stdout.splitlines()) == expected["lines"]
        print("PASS supplied", label.upper(), flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Run the verifier without Python's -O option")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--supplied", action="store_true",
                        help="also rerun F through K from the uploaded scripts")
    args = parser.parse_args()
    receipt = json.loads((ROOT / "receipts.json").read_text())
    for name, digest in receipt["provenance"]["supplied_scripts_sha256"].items():
        assert hashlib.sha256((SUPPLIED / name).read_bytes()).hexdigest() == digest, name
    groups = {"guard_control": read_guard, "chart_cycles": charts.verify,
              "strict_laws": experiments.strict_laws, "source_benchmarks": experiments.source_benchmarks,
              "local_source_digit": precision.verify, "staircases": experiments.staircases,
              "integer_boundary": boundary.verify}
    assert groups.keys() == receipt["checks"].keys()
    for name, compute in groups.items():
        actual = json.loads(json.dumps(compute()))
        if actual != receipt["checks"][name]:
            raise ValueError("Receipt mismatch for " + name)
        print("PASS", name, flush=True)
    if args.supplied:
        original_runs(receipt["provenance"]["supplied_transcripts"])


if __name__ == "__main__":
    main()
