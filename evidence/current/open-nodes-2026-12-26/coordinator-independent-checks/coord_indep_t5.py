
"""Coordinator check of casebookT node T-5, own code.  Exact integers only.
Question: for each (lane, depth parity) series of square_relation_multipliers_by_lane_and_prime.csv, which rational newforms h of
level 6 and weight 2k' (k_prime from the CSV) satisfy  lambda_q = (3/q) a_h(q)  (mod lane)  for EVERY prime q listed for that series?
I do not use casebookT's identification: all newforms of the space are tried.  PARI/GP through cypari."""
import csv, sys, time
from collections import defaultdict
from cypari import pari
t0 = time.perf_counter_ns()
pari.allocatemem(2 * 10**9)
# the CSV is the researcher's upload (not in this repository); its path is the first argument:  python3 -I coord_indep_t5.py PATH_TO_square_relation_multipliers_by_lane_and_prime.csv
rows = list(csv.DictReader(open(sys.argv[1])))
series = defaultdict(list)
for r in rows:
    series[(int(r['lane']), r['depth_parity'], int(r['k_prime']))].append((int(r['prime_q']), int(r['lambda_q_on_the_lane']), int(r['mismatches'])))
print('series in the CSV:', len(series), ' rows:', len(rows), ' rows with mismatches != 0:', sum(1 for r in rows if int(r['mismatches']) != 0))

def jacobi(a, n):               # integers only, no inverse, no Fermat
    a %= n; t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: t = -t
        a %= n
    return t if n == 1 else 0

agent_forms = {(5,'even'):(22,2),(5,'odd'):(18,3),(7,'even'):(22,2),(7,'odd'):(16,3),(11,'even'):(38,1),(11,'odd'):(28,3),(13,'even'):(22,2),(13,'odd'):(10,1),
               (17,'even'):(30,1),(17,'odd'):(14,1),(19,'even'):(34,1),(19,'odd'):(16,1),(23,'even'):(42,1),(23,'odd'):(20,1)}
agent_a23 = {(5,'even'):(1024,59049),(5,'odd'):(-256,-6561),(7,'even'):(1024,59049),(7,'odd'):(128,-2187),(11,'even'):(262144,387420489),(11,'odd'):(-8192,1594323),
             (13,'even'):(1024,59049),(13,'odd'):(-16,81),(17,'even'):(16384,4782969),(17,'odd'):(64,-729),(19,'even'):(65536,43046721),(19,'odd'):(-128,-2187),
             (23,'even'):(1048576,3486784401),(23,'odd'):(512,19683)}
cache = {}
def eigenforms(weight, nmax):
    key = (weight, nmax)
    if key in cache: return cache[key]
    mf = pari.mfinit([6, weight], 0)
    dim = int(pari.mfdim(mf))
    fields = [str(f) for f in pari.mffields(mf)]
    basis = pari.mfeigenbasis(mf)
    forms = []
    for F in basis:
        co = pari.mfcoefs(F, nmax)
        forms.append([co[i] for i in range(nmax + 1)])
    cache[key] = (dim, fields, forms); return cache[key]

allok = True
for (lane, par, kp) in sorted(series):
    lst = sorted(series[(lane, par, kp)])
    qmax = max(q for q, _, _ in lst)
    weight = 2 * kp
    dim, fields, forms = eigenforms(weight, qmax)
    hits = []; untested = 0
    for idx, co in enumerate(forms, 1):
        try:
            ok = True
            for q, lam, mis in lst:
                a_q = int(co[q]); lhs = lam % lane; rhs = (jacobi(3, q) * a_q) % lane
                if lhs != rhs: ok = False; break
            if ok: hits.append((idx, int(co[2]), int(co[3])))
        except Exception:
            untested += 1          # an orbit of dimension 2: its a_q are not integers, so this test cannot decide it (not a hit)
    ag = agent_forms[(lane, par)]
    verdict = 'MATCHES casebookT' if (len(hits) == 1 and hits[0][0] == ag[1] and weight == ag[0] and (hits[0][1], hits[0][2]) == agent_a23[(lane, par)]) else 'DIFFERS'
    if verdict != 'MATCHES casebookT': allok = False
    print(f"lane {lane:2d} {par:4s} k'={kp:2d} weight {weight:2d} newspace dim {dim} fields {fields} primes tested {len(lst)} (q up to {qmax}) rational forms satisfying all primes: {hits}; orbits of dimension 2 not testable here: {untested}  casebookT: weight {ag[0]} form {ag[1]} (a2,a3)={agent_a23[(lane, par)]} -> {verdict}")
    sys.stdout.flush()
print('all 14 series: the one rational newform that fits is casebookT\'s form, and it is the only rational one:', allok, f'[{(time.perf_counter_ns()-t0)//10**6} ms]')
