"""Regenerate the archived sweeps from their model inputs and compare every JSON field."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import sys


SWEEPS = Path(__file__).resolve().parent / "sweeps"
RESULTS = SWEEPS / "results"
PRIMES = (5, 7, 11, 13, 17, 19, 29)


def cases():
    """Inputs only. A horizon beyond a recorded refusal leaves the refusal test intact."""
    for p in PRIMES:
        yield f"pulses_p{p}.jsonl", p, ["sweep.py", "pulses", 252, 6, 12000, 320, 8]
    for p, d in ((7, 4), (13, 3), (17, 4), (19, 6), (29, 24)):
        seeds = ";".join(f"{d},{-d},{j0},{j1}" for j0, j1 in ((0, 0), (1, 0), (2, -1)))
        yield f"analog_p{p}.jsonl", p, ["sweep.py", "seeds", 252, 6, 12000, 320, 8, seeds]
    for name, p, seed, grids in (
        ("p11_orig", 11, "1,-1,0,0", ((252, 300, 1), (316, 892, 24))),
        ("p11_21", 11, "2,-1,0,0", ((252, 300, 4), (340, 900, 40))),
        ("p29_orig", 29, "1,-1,0,0", ((252, 300, 4), (340, 700, 40))),
    ):
        for tag, (lo, hi, step) in zip(("a", "b"), grids):
            yield f"ns_{name}_{tag}.jsonl", p, ["sweep.py", "nsweep", 6, lo, hi, step, 20000, seed]
    pairs = [f"{246+w}:{w}" for w in (1, 2, 3, 4, 6, 12, 24, 48, 96, 144, 300)]
    yield "pairs_p11_orig.jsonl", 11, ["sweep.py", "pairs", "1,-1,0,0", 12000, *pairs]
    for p in (7, 13, 17, 19):
        yield f"scan_p{p}.json", p, ["scan.py"]


def run_script(prime, args, background=10000):
    command = [sys.executable, "-IB", *map(str, args)]
    env = dict(os.environ, CRAM_P=str(prime), CRAM_BASE=str(background))
    result = subprocess.run(command, cwd=SWEEPS, env=env, check=True, stdout=subprocess.PIPE, text=True)
    return [json.loads(line) for line in result.stdout.splitlines()]


def check_background():
    rows = run_script(11, ["sweep.py", "pulses", 64, 4, 22, 80, 4, "0,7"], background=9974)
    if len(rows) != 2:
        raise ValueError("expected two nondefault-background controls")
    for row in rows:
        if (row["reason"], row["refusal"], row["exact_steps"], row["steps"]) != ("horizon", 22, 5, 23):
            raise ValueError(f"unexpected control coverage: {row}")
        if any(row[key] for key in ("exact_mismatch_steps", "field_mismatch_steps", "scale_mismatch_steps")):
            raise ValueError(f"background mismatch in control: {row}")
    print("PASS both independent references at background 9974", flush=True)


def check_initial_momentum():
    # The first seed has pressure 1/(2*11) on plane 0, although its momentum
    # vanishes modulo the eight-digit ring. The second seed really is at rest.
    p, cap = 11, 8
    seeds = f"0,1,{p**cap},0;0,1,0,0"
    moving, resting = run_script(p, ["sweep.py", "seeds", cap, 2, 1, 32, 1, seeds],
                                 background=p**(2*cap+1))
    if (moving["reason"], moving["refusal"]) != ("raise:valuation unresolved", 0):
        raise ValueError(f"aliased momentum took the exact-rest shortcut: {moving}")
    if (resting["reason"], resting["refusal"], resting["e"], resting["exact_mismatch_steps"]) != (
            "horizon", 1, 0, 0):
        raise ValueError(f"exact rest control disagrees: {resting}")
    print("PASS exact rest and unresolved nonzero momentum", flush=True)


def replay(case):
    filename, prime, args = case
    actual = run_script(prime, args)
    expected = [json.loads(line) for line in (RESULTS / filename).read_text().splitlines()]
    if len(actual) != len(expected):
        raise ValueError(f"{filename}: produced {len(actual)} rows, expected {len(expected)}")
    for number, (row, saved) in enumerate(zip(actual, expected), start=1):
        if row != saved:
            raise ValueError(f"{filename} row {number}: produced {row}, expected {saved}")
    return filename, len(actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1, help="number of independent processes")
    parser.add_argument("files", nargs="*", help="optional result filenames, e.g. pairs_p11_orig.jsonl")
    args = parser.parse_args()
    available = list(cases())
    filenames = {name for name, _, _ in available}
    if filenames != {f.name for f in RESULTS.iterdir() if f.suffix in (".json", ".jsonl")}:
        raise ValueError("declared experiments and saved result files differ")
    if args.jobs < 1 or set(args.files) - filenames:
        parser.error("provide a positive job count and existing result filenames")
    selected = [case for case in available if not args.files or case[0] in args.files]
    check_background()
    check_initial_momentum()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(replay, case) for case in selected]
        for future in as_completed(futures):
            filename, rows = future.result()
            print(f"PASS {filename} ({rows} records)", flush=True)


if __name__ == "__main__":
    main()
