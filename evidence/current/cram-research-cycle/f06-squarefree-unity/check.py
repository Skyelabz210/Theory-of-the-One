"""Direct residue scans and a separate sign-coordinate prediction. Python integers only."""
from itertools import product
from math import prod
import json

def factors(n):
    counts = {}
    d = 2
    while d*d <= n:
        while n % d == 0:
            counts[d] = counts.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        counts[n] = 1
    return counts

def roots(n):
    return [x for x in range(n) if (x*x - 1) % n == 0]

def inspect(n):
    f = factors(n)
    assert prod(p**e for p,e in f.items()) == n
    xs = roots(n)
    slots = 2**sum(p != 2 for p in f)
    sqfree = all(e == 1 for e in f.values())
    if sqfree:
        actual = {tuple(x % p for p in f) for x in xs}
        choices = [{1,(-1) % p} for p in f]
        expected = set(product(*choices))
        assert actual == expected and len(actual) == len(xs) == slots
    return sqfree, xs, slots

def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    squarefree = 0
    disagreements = []
    for n in range(2, 2049):
        sf, xs, pred = inspect(n)
        squarefree += sf
        if len(xs) != pred:
            disagreements.append(n)
    assert disagreements[0] == 4
    exact = {2:[1], 4:[1,3], 8:[1,3,5,7], 9:[1,8], 12:[1,5,7,11],
             24:[1,5,7,11,13,17,19,23], 143:[1,12,131,142], 145:[1,59,86,144]}
    rows = {}
    for n, xs in exact.items():
        sf, got, pred = inspect(n)
        assert got == xs
        rows[n] = dict(roots=xs, squarefree=sf, odd_lane_prediction=pred)
    sf, got, pred = inspect(30030)
    sf2, odds, _ = inspect(15015)
    assert sf and sf2 and len(got) == len(odds) == pred == 32
    assert len({x%15015 for x in got}) == 32 and {x%15015 for x in got} == set(odds)
    assert [x for x in (12,131) if x*x%143==1] == [12,131] and 12**2%145==144
    signs = [(x%11,x%13) for x in exact[143]]
    assert signs == [(1,1),(1,12),(10,1),(10,12)]
    print(json.dumps(dict(scanned=[2,2048], moduli=2047, squarefree_tested=squarefree,
          first_unrestricted_failure=disagreements[0], fixtures=rows, signs_mod_11_13=signs,
          roots_at_30030=len(got), roots_at_15015=len(odds), parity_reduction_bijective=True),
          sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
