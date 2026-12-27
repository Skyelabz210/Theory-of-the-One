#!/usr/bin/env python3
"""Offline SVD diagnostic for the 5/7/13 square-law observation packet.

This file is deliberately outside formal/universal and outside any CRAM runtime
path.  Residues are embedded as centered representatives and normalized to
[-1/2,1/2] only to inspect correlations in a finite sample.  The SVD is a
floating-point diagnostic, not a modular proof.  Exact modular correctness
remains governed by the square-law checks and the UniversalLift kernel test.
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = (
    ROOT
    / "evidence/current/open-nodes-2026-12-26/square-law-files/baseline_mini_ladder.csv"
)
LANES = (5, 7, 13)


def centered(residue: int, modulus: int) -> int:
    return residue if residue <= modulus // 2 else residue - modulus


def det3(a: tuple[Fraction, Fraction, Fraction],
         b: tuple[Fraction, Fraction, Fraction],
         c: tuple[Fraction, Fraction, Fraction]) -> Fraction:
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - b[0] * (a[1] * c[2] - a[2] * c[1])
        + c[0] * (a[1] * b[2] - a[2] * b[1])
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    args = parser.parse_args()

    with args.input.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 24:
        raise SystemExit(f"expected the pinned 24-row sample, found {len(rows)}")

    # Confirm that the composite 455 observation is exactly the same CRT
    # signature as its three distinct-prime target views.
    for row in rows:
        sister = int(row["law_sister455"])
        for lane in LANES:
            if sister % lane != int(row[f"law_lane{lane}"]):
                raise SystemExit(f"455/prime-view mismatch at m={row['m']}, lane={lane}")

    # Matrix columns are sample points, rows are the three observation lanes.
    # This is a chart-dependent real embedding of exact residue outputs.
    matrix = np.array([
        [
            centered(int(row[f"law_lane{lane}"]), lane) / lane
            for row in rows
        ]
        for lane in LANES
    ], dtype=np.float64)

    u, singular_values, vh = np.linalg.svd(matrix, full_matrices=False)
    energy = singular_values ** 2
    energy_share = energy / energy.sum()

    # Exact rational rank witness for this chosen centered embedding. The
    # determinant of the first three sample columns is nonzero.
    first_columns = [
        tuple(
            Fraction(centered(int(rows[j][f"law_lane{lane}"]), lane), lane)
            for lane in LANES
        )
        for j in range(3)
    ]
    exact_minor = det3(*first_columns)
    if exact_minor == 0:
        raise SystemExit("first 3-column exact minor unexpectedly vanished")

    print(f"rows={len(rows)} lanes={LANES} matrix_shape={matrix.shape}")
    print(f"exact_first_minor={exact_minor}")
    print("singular_values=" + ",".join(f"{x:.9f}" for x in singular_values))
    print("energy_share=" + ",".join(f"{100*x:.4f}%" for x in energy_share))
    print("diagnostic_rank=3 (exact nonzero minor in this centered rational embedding)")
    print("scope=sample diagnostic only; not a modular-rank theorem or CRAM runtime operation")


if __name__ == "__main__":
    main()
