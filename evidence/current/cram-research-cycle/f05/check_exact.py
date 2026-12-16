"""Exhaustive finite membership tests for the F05 clean-checker contract."""
from itertools import combinations
from math import lcm, prod
from pathlib import Path
import json
import sys


LANES = (2, 3, 5, 7, 11, 13)
M = prod(LANES)
CHECKERS = (4, 17, 121, 484)
INDEX = tuple(range(len(LANES)))
assert M == 30030


def primary(x):
    return tuple(x % p for p in LANES)


def replacement(word, i, value):
    return (*word[:i], value, *word[i+1:])


def period(checker, omitted):
    return lcm(checker, *(m for i, m in enumerate(LANES) if i not in omitted))


def project(x, checker, omitted):
    return (x % checker, *(x % p for i, p in enumerate(LANES) if i not in omitted))


def threshold_count(width, L):
    return 2 * sum(width - k*L for k in range(1, (width-1)//L+1))


def immediate_alias(lo, width, checker, omitted):
    seen = {}
    for x in range(lo, lo+width):
        key = project(x, checker, omitted)
        if key in seen:
            return seen[key], x
        seen[key] = x
    return None


def fault_sweep(checker, words):
    clean = {(word, x % checker) for x, word in enumerate(words)}
    assert len(clean) == M
    accepted = [0] * len(LANES)
    attempted = [0] * len(LANES)
    for x, word in enumerate(words):
        check = x % checker
        for i, p in enumerate(LANES):
            for v in range(p):
                if v == word[i]:
                    continue
                attempted[i] += 1
                accepted[i] += (replacement(word, i, v), check) in clean
    return attempted, accepted


words = [primary(x) for x in range(M)]
assert len(set(words)) == M
profile_data = {}
for checker in CHECKERS:
    attempts, accepted = fault_sweep(checker, words)
    periods = [period(checker, (i,)) for i in INDEX]
    assert attempts == [M*(m-1) for m in LANES]
    assert accepted == [threshold_count(M, L) for L in periods]
    detects = [m for m, count in zip(LANES, accepted, strict=True) if count == 0]
    assert detects == [m for m, L in zip(LANES, periods, strict=True) if L >= M]

    signed_boundary = []
    for i, L in enumerate(periods):
        # Windows start negative and cross zero. Width is cardinality.
        lo = -173
        good = min(M, L)
        assert immediate_alias(lo, good, checker, (i,)) is None
        if L < M:
            pair = immediate_alias(lo, L+1, checker, (i,))
            assert pair == (lo, lo+L)
            assert primary(pair[0])[i] != primary(pair[1])[i]
            signed_boundary.append(dict(lane=LANES[i], last_good=L, first_failure=L+1, pair=pair))

    pair_table = []
    for i, j in combinations(INDEX, 2):
        L = period(checker, (i, j))
        first = immediate_alias(0, M, checker, (i, j))
        assert first == ((0, L) if L < M else None)
        pair_table.append((L, LANES[i], LANES[j]))
    correction_width, first_lane, second_lane = min(pair_table)
    assert correction_width < M
    u, v = LANES.index(first_lane), LANES.index(second_lane)
    common = replacement(words[0], u, words[correction_width][u])
    assert common == replacement(words[correction_width], v, words[0][v])
    assert common != words[0] and common != words[correction_width]
    sources = [x for x, word in enumerate(words) if x % checker == 0
               and sum(a != b for a, b in zip(word, common, strict=True)) <= 1]
    assert 0 in sources and correction_width in sources

    profile_data[checker] = dict(
        lane_periods=periods, lane_attempts=attempts, lane_accepted_faults=accepted,
        guaranteed_lanes=detects, signed_width_controls=signed_boundary,
        correction_threshold=correction_width, correction_witness=dict(
            sources=(0, correction_width), changing_lanes=(first_lane, second_lane),
            common_primary=common, clean_checker=0, all_candidate_sources=sources),
    )
    print(f"A={checker}: {sum(attempts):,} single replacements, accepted {tuple(accepted)}, guaranteed lanes {tuple(detects)}")
    print(f"  all-lane detection through W={min(M, min(periods))}; correction through W={correction_width}")

assert profile_data[4]["guaranteed_lanes"] == [2]
assert profile_data[17]["correction_witness"]["sources"] == (0, 3570)
assert profile_data[17]["correction_witness"]["changing_lanes"] == (11, 13)
assert profile_data[484]["correction_witness"]["sources"] == (0, 7260)
assert project(0, 121, (5,)) == project(25410, 121, (5,))
assert primary(0)[5] != primary(25410)[5]

# Minimum positive clean checker modulus for these two full-window contracts.
first_detector = next(a for a in range(1, 150)
                      if all(period(a, (i,)) >= M for i in INDEX))
first_corrector = next(a for a in range(1, 150)
                       if all(period(a, pair) >= M for pair in combinations(INDEX, 2)))
assert (first_detector, first_corrector) == (17, 149)
assert all(immediate_alias(0, M, 149, pair) is None for pair in combinations(INDEX, 2))
# Every smaller candidate has an arithmetically explicit collision in the necessary projection.
for a in range(1, first_detector):
    i = min(INDEX, key=lambda index: period(a, (index,)))
    L = period(a, (i,))
    assert L < M and project(0, a, (i,)) == project(L, a, (i,))
for a in range(1, first_corrector):
    pair = min(combinations(INDEX, 2), key=lambda ij: period(a, ij))
    L = period(a, pair)
    assert L < M and project(0, a, pair) == project(L, a, pair)
print("First full-window clean detector A=17; first full-window single-primary correction A=149")

out = dict(primary_moduli=LANES, window_cardinality=M, exhaustive_single_faults=4*M*sum(p-1 for p in LANES),
           profiles=profile_data, smallest_full_window_detector=first_detector,
           smallest_full_window_corrector=first_corrector)
Path(sys.argv[1]).write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
