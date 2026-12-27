
"""Coordinator check of casebookT node T-8.3 (the coincidences), own code, exact integers.
beta_q = (3/q) q^-2 a_h2(q) mod l, h2 the level-6 newform of weight l + 1 with the (a_2, a_3) that casebookT names;
tow_q = the CSV's multiplier at odd depth on lane l (k_prime from the CSV).  List the primes q (from the CSV's 61, q != l) with beta_q = tow_q."""
import csv
import sys
from collections import defaultdict
from cypari import pari
pari.allocatemem(2 * 10**9)
# the CSV is the researcher's upload (not in this repository); its path is the first argument:  python3 -I coord_indep_t8.py PATH_TO_square_relation_multipliers_by_lane_and_prime.csv
rows = list(csv.DictReader(open(sys.argv[1])))
tow = defaultdict(dict)
for r in rows:
    if r['depth_parity'] == 'odd':
        tow[int(r['lane'])][int(r['prime_q'])] = int(r['lambda_q_on_the_lane'])
def jacobi(a, n):
    a %= n; t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: t = -t
        a %= n
    return t if n == 1 else 0
want = {17: (18, (256, -6561)), 19: (20, (-512, -19683))}
for lane, (weight, (a2, a3)) in want.items():
    qs = sorted(tow[lane]); qmax = max(qs)
    mf = pari.mfinit([6, weight], 0)
    found = None
    for F in pari.mfeigenbasis(mf):
        try:
            co = pari.mfcoefs(F, qmax)
            if int(co[2]) == a2 and int(co[3]) == a3: found = [int(co[i]) for i in range(qmax + 1)]
        except Exception:
            pass
    assert found is not None
    coinc = []
    for q in qs:
        beta = (jacobi(3, q) * found[q] * pow(q * q, -1, lane)) % lane      # pow(x, -1, m) is the extended Euclid inverse
        if beta == tow[lane][q] % lane: coinc.append(q)
    print(f'lane {lane}: weight {weight} newform with (a2,a3)=({a2},{a3}); primes tested {len(qs)} (CSV rows at odd depth); beta_q = tow_q at q = {coinc}  (count {len(coinc)}; chance count 61/{lane})')
