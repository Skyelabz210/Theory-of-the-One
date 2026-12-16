"""All-time ternary chart certificates for the 300 seeds in verify_L.py."""

from collections import Counter
from fractions import Fraction
from itertools import product
import json
import random

import fl


def balanced(a, b):
    return (a, b, (-a-b) % 3)


def chart_step(state, background):
    h, j = state
    rho = [(background + h[i-1] - h[i]) % 3 for i in range(3)]
    if 0 in rho:
        return None
    g = [ji**2 * pow(2*ri, -1, 3) % 3 for ji, ri in zip(j, rho)]
    next_h, next_j = [], []
    for i in range(3):
        right = (i+1) % 3
        next_h.append((2*(h[i]+j[i]+j[right]) + g[i]-g[right]) % 3)
        next_j.append((2*(-j[i]+h[right]) + g[i-1]-g[right]) % 3)
    assert sum(next_h) % 3 == sum(next_j) % 3 == 0
    return tuple(next_h), tuple(next_j)


def closed_states(background):
    triples = [balanced(a, b) for a, b in product(range(3), repeat=2)]
    closed = {}
    cycles = set()
    for state in product(triples, repeat=2):
        path, seen = [], {}
        node = state
        while node is not None and node not in seen:
            seen[node] = len(path)
            path.append(node)
            node = chart_step(node, background)
        if node is not None:
            lead = seen[node]
            cycle = tuple(path[lead:])
            cycles.add(min(cycle[i:]+cycle[:i] for i in range(len(cycle))))
            closed[state] = (lead, len(cycle))
    return closed, cycles


def find_certificate(d, j, basins):
    h0 = (d[1]-d[0]) / 3
    h = [h0, h0-d[1], h0+d[0]]
    assert sum(h) == sum(j) == 0 and [h[i-1]-h[i] for i in range(3)] == d
    exponent = max([0] + [-fl.ov(v, 3) for v in h+j if v])
    factor = 3**exponent

    def scale(x):
        y = factor*x
        return y.numerator * pow(y.denominator, -1, 3) % 3

    key = tuple(map(scale, h)), tuple(map(scale, j))
    chart = basins[10_000 * factor % 3]
    if key in chart:
        if exponent:
            assert len(set(key[0])) == 3
        return exponent, chart[key][0]
    return None


def main():
    # Scale e>0 gives B=0 mod 3. Scale zero gives B=10000=1 mod 3.
    basins, graphs = {}, {}
    for background in (0, 1):
        states, cycles = closed_states(background)
        basins[background] = states
        graphs[background] = {
            "all_states": 81, "closed": len(states), "cycles": len(cycles),
            "cycle_lengths": sorted(len(cycle) for cycle in cycles),
            "states_by_distance_to_cycle": dict(sorted(Counter(
                lead for lead, _ in states.values()).items())),
        }
    assert len(basins[0]) == 54 and graphs[0]["cycle_lengths"] == [3]*6
    assert len(basins[1]) == 9 and graphs[1]["cycle_lengths"] == [1]
    rest = ((0, 0, 0), (0, 0, 0))
    assert basins[1][rest] == (0, 1)

    rng = random.Random(2026)
    entry_times, exponents, rest_times = Counter(), Counter(), Counter()
    latest = []
    for seed_index in range(300):
        # Same draws and dependent third entries as the supplied verify_L.py.
        a, b = (rng.randint(-12, 12) for _ in range(2))
        x, y = (rng.randint(-6, 6) for _ in range(2))
        d, j = list(map(Fraction, (a, b, -a-b))), list(map(Fraction, (x, y, -x-y)))
        for t in range(9):
            certificate = find_certificate(d, j, basins)
            if certificate is not None:
                exponent, lead = certificate
                entry_times[t] += 1
                exponents[exponent] += 1
                if exponent == 0:
                    rest_times[t+lead] += 1
                if t == 8:
                    latest.append({"index_from_zero": seed_index, "d": [a, b, -a-b],
                                   "J": [x, y, -x-y], "exponent": exponent})
                break
            if t < 8:
                d, j = fl.rstep(d, j)
        else:
            raise AssertionError(f"No certificate for seed {seed_index}")

    assert sum(entry_times.values()) == 300
    assert exponents == {0: 16, 1: 131, 2: 44, 3: 77, 4: 21, 5: 7, 6: 3, 7: 1}
    assert max(rest_times) <= 2
    return {
        "mod_3_graphs_by_scaled_background": graphs,
        "certified_seeds": 300,
        "first_certificate_by_step": dict(sorted(entry_times.items())),
        "counts_by_scale_exponent": dict(sorted(exponents.items())),
        "first_zero_chart_by_step_with_scale_one": dict(sorted(rest_times.items())),
        "last_two_entries": latest,
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    print(json.dumps(main(), indent=2))
