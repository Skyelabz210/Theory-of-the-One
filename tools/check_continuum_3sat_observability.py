#!/usr/bin/env python3
"""Continuum CRAM 3-SAT observability probe.

This is a self-contained 10-variable, 3-literal CNF fixture. It demonstrates
target observability using primary square-index moments (2,3,5,7), a lazily
acquired shadow moment (11), and a boundary check (13). It deliberately does
not import NINE65 code.

Run:
    python3 tools/check_continuum_3sat_observability.py
"""
from __future__ import annotations

import json
from collections import defaultdict
from itertools import product

VARIABLES = 10
PRIMARY_LANES = (2, 3, 5, 7)
SHADOW_LANE = 11
BOUNDARY_LANE = 13

# Literals are signed variable indices. Each clause has exactly three literals.
CLAUSES = (
    (-8, -9, 7),
    (-6, -10, 8),
    (-2, -4, -7),
    (-4, -6, 10),
    (8, 3, 4),
    (-8, -4, 2),
    (2, 7, -3),
    (-6, 9, 8),
    (6, -10, 7),
    (8, 7, -9),
    (-3, 2, 5),
    (8, -6, 4),
    (3, -4, -6),
    (-2, 7, -10),
    (-3, -2, -4),
    (5, 7, 2),
    (-10, 6, 8),
    (-3, 1, 8),
    (1, -7, 6),
    (-9, 1, -7),
    (-5, 8, 7),
    (-6, 7, -3),
)


def literal_value(literal: int, assignment: tuple[int, ...]) -> int:
    bit = assignment[abs(literal) - 1]
    return bit if literal > 0 else 1 - bit


def satisfies(assignment: tuple[int, ...]) -> bool:
    return all(
        any(literal_value(lit, assignment) for lit in clause)
        for clause in CLAUSES
    )


def primary_square_packet(assignment: tuple[int, ...]) -> tuple[int, ...]:
    # The address weights are the exact square sequence 1^2, 2^2, ..., n^2.
    moment = sum((i + 1) ** 2 * bit for i, bit in enumerate(assignment))
    return tuple(moment % p for p in PRIMARY_LANES)


def shadow11(assignment: tuple[int, ...]) -> int:
    # Lane 11 takes a distinct linear projection of the same Boolean source.
    return sum((i + 1) * bit for i, bit in enumerate(assignment)) % SHADOW_LANE


def boundary13(assignment: tuple[int, ...]) -> int:
    # Boundary diagnostic: a cubic address moment, independent of the square packet.
    return sum((i + 1) ** 3 * bit for i, bit in enumerate(assignment)) % BOUNDARY_LANE


def observable_targets(
    fibers: dict[tuple[int, ...], list[tuple[int, ...]]]
) -> list[int]:
    result = []
    for variable in range(VARIABLES):
        if all(len({row[variable] for row in rows}) == 1 for rows in fibers.values()):
            result.append(variable + 1)
    return result


def main() -> None:
    assignments = list(product((0, 1), repeat=VARIABLES))
    models = [row for row in assignments if satisfies(row)]
    assert len(CLAUSES) == 22
    assert all(len(clause) == 3 for clause in CLAUSES)
    assert len(models) == 107

    primary_fibers: dict[tuple[int, ...], list[tuple[int, ...]]] = defaultdict(list)
    for row in models:
        primary_fibers[primary_square_packet(row)].append(row)

    collision_fibers = {
        signature: rows
        for signature, rows in primary_fibers.items()
        if len(rows) > 1
    }
    rows_requiring_shadow = sum(len(rows) for rows in collision_fibers.values())
    singleton_rows = sum(len(rows) for rows in primary_fibers.values() if len(rows) == 1)

    # Lazily acquire lane 11 only for assignments in a primary collision fiber.
    refined: dict[tuple[int, ...], list[tuple[int, ...]]] = {}
    for signature, rows in primary_fibers.items():
        if len(rows) == 1:
            refined[signature] = rows
            continue
        for row in rows:
            refined.setdefault(signature + (shadow11(row),), []).append(row)

    # Check that the refinement fully separates this fixture.
    refined_unique = len(refined) == len(models)
    assert refined_unique
    assert all(len(rows) == 1 for rows in refined.values())
    assert observable_targets(refined) == list(range(1, VARIABLES + 1))

    # The boundary channel is tested after the 11-shadow refinement. Here the
    # fibers are already singletons, so lane 13 cannot add another split.
    with_boundary = {
        signature + (boundary13(rows[0]),): rows
        for signature, rows in refined.items()
    }
    assert len(with_boundary) == len(refined)

    result = {
        "status": "PASS",
        "formula": {
            "variables": VARIABLES,
            "clauses": len(CLAUSES),
            "candidate_assignments": len(assignments),
            "satisfying_assignments": len(models),
            "unsatisfying_assignments": len(assignments) - len(models),
        },
        "primary_square_packet": {
            "lanes": PRIMARY_LANES,
            "distinct_fibers": len(primary_fibers),
            "collision_fibers": len(collision_fibers),
            "rows_in_collision_fibers": rows_requiring_shadow,
            "singleton_rows_needing_no_shadow": singleton_rows,
            "targets_observable_before_shadow": observable_targets(primary_fibers),
        },
        "shadow_refinement": {
            "lane": SHADOW_LANE,
            "lazy_reads": rows_requiring_shadow,
            "refined_fibers": len(refined),
            "targets_observable_after_shadow": observable_targets(refined),
        },
        "boundary_check": {
            "lane": BOUNDARY_LANE,
            "additional_fiber_splits": len(with_boundary) - len(refined),
        },
        "scope": (
            "Exact solution-fiber observability on a finite fixture. "
            "This probe enumerates 2^10 assignments; it is not a general "
            "SAT complexity or runtime-speedup result."
        ),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
