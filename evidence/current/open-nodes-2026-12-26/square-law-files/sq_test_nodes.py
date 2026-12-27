#!/usr/bin/env python3
"""sq_test_nodes.py (agent squareFiles): the test nodes of the report (claim, test, pass, fail, status).
usage: python3 -I sq_test_nodes.py pre  OUT_DIR   writes test_nodes_before_runs.csv: the nodes registered BEFORE their run, status PENDING
       python3 -I sq_test_nodes.py post OUT_DIR   evaluates every node from the files in OUT_DIR, writes test_nodes.csv and prints supporting figures
Exact integers and Fractions only (A1).
"""
import sys, csv, os, re
from fractions import Fraction

# id, registered, claim, test, pass, fail
NODES = [
 ('T01', 'after the run', 'The file column "pairs_checked" counts the pairs (A, m): A = 24n-1 in the law class of the lane, m >= 5 with gcd(m, 6 l) = 1, n2 = (A m^2 + 1)/24 <= N, and no prime of m has its square dividing A ("V3", Claude\'s reading).',
  'Enumerate with that rule on the four file rows; compare pairs, zero-multiplier pairs, pairs with m not a prime, largest m.', 'all four columns equal on all four rows', 'any column differs'),
 ('T02', 'after the run', 'p(n2) = p(n) M(A, m) (mod l) on every pair with n2 <= 3,000,000 (the law, casebook B-09).',
  'Own exact p(n) mod l tables (checked against exact integers and the bundle p_mod.c); compare on every such pair.', '0 mismatches on all pairs with n2 <= 3,000,000', 'any mismatch'),
 ('T03', 'after the run', 'The law holds on pairs with 3,000,000 < n2 <= 300,000,000 (sampled; the files count them, this machine has no p(n) table there).',
  '384 hash-sampled pairs against the Hardy-Ramanujan-Rademacher value of p(n2) (sympy partition; baseline (arbitrary-precision float)).', '0 differ', 'any differ'),
 ('T04', 'after the run', 'The columns pairs_recomputed_by_the_bundle_function / of_those_differ (2,077 / 2,483 / 2,371 / 10,867 sampled pairs, 0 differ) can be recomputed.',
  'Find the bundle multiplier function on this machine and the sample it was run on.', 'function and sample found, 0 differ', 'function or sample not found: BLOCKED; substitute = two own multiplier routes'),
 ('T05', 'after the run', 'Every compared column of the 14 ladder rows (digits, multipliers, readings on lanes 5, 7, 13, sister 455, direct source and equality) is reproduced.',
  'sq_ladder.py: exact integers, big-integer product tree, readings mod 5, 7, 13 and mod 455.', 'differences_from_file is none on all 14 rows (apart from the two blank cells noted)', 'any column differs'),
 ('T06', 'after the run', 'Reading one prime at a time (at the current address) in the given order and in reverse order gives the product reading, on every rung.',
  'sq_ladder.py step_read, both orders, every file rung and the last row (blank in the file).', 'same on every rung', 'any DIFFERENT'),
 ('T07', 'after the run', 'The direct reading at ladder rung 3 (m = 3553, n = 277,197,806, "beyond the files") equals the law: lanes 1, 5, 6 and sister 201.',
  'Hardy-Ramanujan-Rademacher p(n) (sympy; baseline (arbitrary-precision float)) reduced mod 5, 7, 13, 455.', 'equal on all four moduli', 'any modulus differs'),
 ('T08', 'before the run (the 30,000 rung had been timed once earlier in a scratch run; the 117,098-prime and 148,928-prime rungs are new)', 'Extension rungs (30,000 good primes; all good primes below 2,000,000; all primes below 2,000,000): the sister read mod 5, 7, 13 equals the lane readings, and both one-prime-at-a-time orders give the product reading (the all-primes rung is product only and reads 0).',
  'sq_ladder.py with tokens 30000 goodall2M all2M:nostep.', 'flag 1 and "same" wherever stepped; all-primes rung reads 0 on 5, 7, 13 and 455', 'any 0 flag, any DIFFERENT, or a nonzero all-primes reading'),
 ('T09', 'before the run', 'The share of zero-multiplier pairs stays flat beyond the files: at N = 3,000,000,000 each lane is within 0.05 percentage points of its value at N = 30,000,000.',
  'sq_pairs counting only (no p(n) table) at N = 3,000,000,000 on lanes 5, 7, 13.', 'difference < 0.05 percentage points on all three lanes', 'any difference >= 0.05 points'),
 ('T10', 'before the run', 'For a prime m = q the number of zero-multiplier pairs is pairs x z_q: z_q = q / (2 (q + 1)) when q = -2 (mod l), 1 / (q + 1) when q = -1 (mod l), 0 otherwise, up to a boundary term of at most q (Claude\'s derivation from the symbol being equidistributed).',
  'Per-m table of the 30,000,000 rows, prime m <= 241.', 'every prime m: |observed - predicted| <= q', 'any larger difference'),
 ('T11', 'before the run (the counts for primes below 200,000 were already in the earlier ladder log; the range 200,000 to 2,000,000 is new)', 'Ladder primes with a zero factor: share 1/8 on lane 5, 1/12 on lane 7, 1/24 on lane 13, 41/192 on at least one lane (Claude\'s model).',
  'sq_ladder.py bad-prime table over primes 11..199,999 and 11..1,999,999 except 13.', 'each observed share within 0.5 percentage points of the model', 'any share further away'),
 ('T12', 'after the run', 'Negative controls fail loudly: lane 11, the other class (-A/l) = +1, and the sign of e flipped each give a large mismatch rate (at least 50% of the checkable pairs).',
  'sq_pairs at N = 3,000,000 with the control switches.', 'every control at least 50%', 'a control below 50%'),
 ('T13', 'after the run', 'The complete law (third term for q^2 | A) holds on every law-class address up to 3,000,000 for primes q = 5..300, and on the pairs the files leave out.',
  'sq_complete_law.py.', '0 mismatches', 'any mismatch'),
 ('T14', 'after the run', 'The two CSV files are internally consistent and agree with the casebook text (B-09, B-24).',
  'sq_csv_checks.py (24 checks + notes).', 'no FAIL line', 'any FAIL line'),
 ('T15', 'after the run', 'The Hardy-Ramanujan-Rademacher judge agrees with the own tables where both exist.',
  '60 values of n in [46,578, 3,000,000], moduli 5, 7, 13, 455.', '0 differ', 'any differ'),
 ('T16', 'registered now, not run', 'A run of the ladder inside a CRAM configuration (contract module loaded, four controls shown) gives the same readings as the plain lanewise arithmetic used here.',
  'Load the contract module, run the ladder rungs 0..14,090 as a CRAM instance, show the four controls.', 'same readings and four controls pass', 'any reading differs or a control fails'),
 ('T17', 'after the run', 'The law holds on EVERY pair of the 30,000,000 rows (lanes 5, 7, 13) and the 300,000,000 row (lane 5), not only on a sample.',
  'p(n) mod l tables to 30,000,000 on lanes 5, 7, 13 and to 300,000,000 on lane 5, then compare on every pair.', '0 mismatches on all pairs', 'any mismatch; BLOCKED here by the brief (no tables beyond 3,000,000: casebookT)'),
 ('T18', 'after the run', 'The V3 pair set is the casebook\'s own set: the pair counts for one prime m at the 30,000,000 rows equal the address counts of casebook B-34 (lane 5, q = 7: 239,900; lane 7, q = 5: 493,715; lane 13, q = 5: 531,693).',
  'Read the per-m table of the recomputed rows.', 'all three equal', 'any differs'),
 ('T19', 'after the run', 'The share of zero-multiplier pairs is still flat one decade further: at N = 30,000,000,000 each lane is within 0.05 percentage points of its value at N = 30,000,000.',
  'sq_pairs counting only (no p(n) table) at N = 30,000,000,000 on lanes 5, 7, 13.', 'difference < 0.05 percentage points on all three lanes', 'any difference >= 0.05 points'),
]

def pct4(fr):
    sign = '-' if fr < 0 else ''
    x = abs(fr) * 100 * 10000
    x = (2 * x.numerator + x.denominator) // (2 * x.denominator)
    return f'{sign}{x // 10000}.{x % 10000:04d}%'

def rd(p): return list(csv.DictReader(open(p)))

def ev(out):
    R = {}
    rows = rd(f'{out}/pairs_recomputed_vs_csv.csv')
    ok = all(all(int(r[k]) == 1 for k in ('equal_pairs', 'equal_zero', 'equal_m_not_prime', 'equal_largest_m')) for r in rows)
    R['T01'] = ('PASS' if ok else 'FAIL', f'{len(rows)} rows x 4 columns: ' + '; '.join(f"lane {r['lane']} N {int(r['n_up_to']):,}: {int(r['new_pairs']):,} / {int(r['new_zero']):,} / {int(r['new_m_not_prime']):,} / {int(r['new_largest_m']):,}" for r in rows))
    ok = all(int(r['new_mismatches_where_checkable']) == 0 for r in rows)
    R['T02'] = ('PASS' if ok else 'FAIL', 'pairs with n2 <= 3,000,000 checked / mismatches: ' + '; '.join(f"lane {r['lane']} N {int(r['n_up_to']):,}: {int(r['pairs_checkable_n2_le_3000000']):,} / {r['new_mismatches_where_checkable']}" for r in rows))
    s = rd(f'{out}/baseline_pair_samples.csv')
    bad = [r for r in s if int(r['equal']) != 1]
    zero_ok = sum(1 for r in s if int(r['multiplier_mod_l']) == 0 and int(r['judge_p_n2_mod_l (baseline)']) == 0)
    zero_all = sum(1 for r in s if int(r['multiplier_mod_l']) == 0)
    R['T03'] = ('PASS' if not bad else 'FAIL', f'{len(s)} sampled pairs, {len(bad)} differ from the judge (baseline (arbitrary-precision float)); {zero_all} of them have multiplier 0 and the judge reads 0 on {zero_ok}; largest n2 {max(int(r["n2"]) for r in s):,}')
    rd2 = sum(int(r['two_multiplier_routes_differ']) for r in rows)
    R['T04'] = ('BLOCKED', f'multiplier function partition_multiplier (ledger L-40) is not in the bundle on this machine, sample sets not described; substitute: own two routes (divisor sum, one-prime recurrence) differ on {rd2} pairs over the four rows. Needs: the function source and the sampling rule/seed for 2,077 / 2,483 / 2,371 / 10,867 pairs')
    L = rd(f'{out}/ladder_recomputed_vs_csv.csv')
    L = [r for r in L if r['file_or_recomputed'] == 'recomputed']
    def okdiff(t): return t == 'none' or all(x.strip().endswith('(blank in file, recomputed: same)') for x in t.split(';'))
    bad = [r['file_row_primes_in_m'] for r in L if not okdiff(r['differences_from_file'])]
    notes = [r['file_row_primes_in_m'] for r in L if r['differences_from_file'] != 'none']
    R['T05'] = ('PASS' if not bad and len(L) == 14 else 'FAIL', f'{len(L)} rows recomputed, rows with a real difference: {bad if bad else "none"}; rows whose only note is a blank file cell: {notes}')
    bad = [r['file_row_primes_in_m'] for r in L if r['order_reversed'] != 'same' or r['one_prime_at_a_time'] != 'same']
    R['T06'] = ('PASS' if not bad else 'FAIL', f'{len(L)} rungs, both orders "same" on all except: {bad if bad else "none"}')
    mi = rd(f'{out}/baseline_mini_ladder.csv'); r3 = [r for r in mi if int(r['m']) == 3553][0]
    R['T07'] = ('PASS' if int(r3['equal']) == 1 else 'FAIL', f"m = 3553, n2 = {int(r3['n2']):,}: law (5, 7, 13, 455) = ({r3['law_lane5']}, {r3['law_lane7']}, {r3['law_lane13']}, {r3['law_sister455']}), judge = ({r3['judge_lane5 (baseline)']}, {r3['judge_lane7 (baseline)']}, {r3['judge_lane13 (baseline)']}, {r3['judge_sister455 (baseline)']}); all {len(mi)} base-527 points up to n2 = {max(int(r['n2']) for r in mi):,}: {sum(1 for r in mi if int(r['equal']) != 1)} differ")
    X = rd(f'{out}/ladder_extension_rungs.csv')
    okx = True; parts = []
    for r in X:
        stepped = r['one_prime_at_a_time'] != ''
        good = int(r['sister_reduced_mod_5_7_13_equals_lanes']) == 1 and ((r['one_prime_at_a_time'] == 'same' and r['order_reversed'] == 'same') if stepped else (int(r['reading_lane_5']) == int(r['reading_lane_7']) == int(r['reading_lane_13']) == int(r['reading_on_the_sister']) == 0))
        okx = okx and good
        parts.append(f"{r['primes_in_m']}: sister flag {r['sister_reduced_mod_5_7_13_equals_lanes']}, stepped {'both orders ' + r['one_prime_at_a_time'] if stepped else 'no (product only)'}, readings {r['reading_lane_5']}/{r['reading_lane_7']}/{r['reading_lane_13']}/{r['reading_on_the_sister']}")
    R['T08'] = ('PASS' if okx and len(X) == 3 else 'FAIL', '; '.join(parts))
    E = rd(f'{out}/pairs_zero_share_extension.csv'); okz = True; parts = []
    for l in ('5', '7', '13'):
        a = [r for r in E if r['lane'] == l and int(r['n_up_to']) == 30_000_000][0]; b = [r for r in E if r['lane'] == l and int(r['n_up_to']) == 3_000_000_000][0]
        fa = Fraction(int(a['pairs_with_zero_multiplier']), int(a['pairs_V3'])); fb = Fraction(int(b['pairs_with_zero_multiplier']), int(b['pairs_V3']))
        okz = okz and abs(fb - fa) < Fraction(5, 10000)
        parts.append(f"lane {l}: {pct4(fa)} -> {pct4(fb)} (difference {pct4(fb - fa)} points)")
    R['T09'] = ('PASS' if okz else 'FAIL', '; '.join(parts))
    okz = True; parts = []
    for l in ('5', '7', '13'):
        a = [r for r in E if r['lane'] == l and int(r['n_up_to']) == 30_000_000][0]; b = [r for r in E if r['lane'] == l and int(r['n_up_to']) == 30_000_000_000][0]
        fa = Fraction(int(a['pairs_with_zero_multiplier']), int(a['pairs_V3'])); fb = Fraction(int(b['pairs_with_zero_multiplier']), int(b['pairs_V3']))
        okz = okz and abs(fb - fa) < Fraction(5, 10000)
        parts.append(f"lane {l}: {pct4(fa)} -> {pct4(fb)} (difference {pct4(fb - fa)} points)")
    R['T19'] = ('PASS' if okz else 'FAIL', '; '.join(parts))
    P = rd(f'{out}/pairs_prime_m_zero_prediction.csv')
    worst = max(P, key=lambda r: abs(int(r['difference'])))
    R['T10'] = ('PASS' if all(int(r['within_tolerance']) == 1 for r in P) else 'FAIL', f"{len(P)} (lane, prime m) rows, {sum(int(r['within_tolerance']) for r in P)} within tolerance q; largest |difference| {abs(int(worst['difference']))} at lane {worst['lane']}, m = {worst['m (prime)']} (pairs {worst['pairs']}, observed {worst['zero_observed']}, predicted {worst['zero_predicted_nearest_integer']}); {sum(1 for r in P if int(r['difference']) == 0 and r['rule'] != 'other')} of {sum(1 for r in P if r['rule'] != 'other')} rows with z_q > 0 agree exactly")
    log = open(f'{out}/ladder_run_log.txt').read()
    rx = re.compile(r'all of them\s+(\d+)\s+(\d+)\s+[\d.]+%\s+(\d+)\s+[\d.]+%\s+(\d+)\s+[\d.]+%\s+(\d+)\s+[\d.]+%')
    ms = rx.findall(log); model = (Fraction(1, 8), Fraction(1, 12), Fraction(1, 24), Fraction(41, 192))
    okb = True; parts = []
    for tag, g in (('primes below 200,000', ms[0]), ('primes below 2,000,000', ms[-1])):
        n = int(g[0]); sh = [Fraction(int(x), n) for x in g[1:]]
        okb = okb and all(abs(s - m) < Fraction(5, 1000) for s, m in zip(sh, model))
        parts.append(f"{tag} ({n:,} primes): " + ', '.join(f"{pct4(s)} vs {pct4(m)}" for s, m in zip(sh, model)))
    R['T11'] = ('PASS' if okb else 'FAIL', 'observed vs model (lane 5, lane 7, lane 13, any lane): ' + '; '.join(parts))
    C = rd(f'{out}/pairs_negative_controls.csv')
    R['T12'] = ('PASS' if all(int(r['percent_mismatching (integer)']) >= 50 for r in C) else 'FAIL', '; '.join(f"{r['control']}: {int(r['mismatches']):,} of {int(r['checked']):,} ({r['percent_mismatching (integer)']}%)" for r in C))
    CL = rd(f'{out}/complete_law_summary.csv')
    R['T13'] = ('PASS' if all(int(r['mismatches_of_full_form']) == 0 for r in CL) else 'FAIL', '; '.join(f"lane {r['lane']} {r['test']}: {int(r['checks']):,} checks ({int(r['checks_with_q2_dividing_A_or_pairs_C2']):,} with q^2 | A), {r['mismatches_of_full_form']} mismatches; without third term {r['mismatches_without_third_term_or_pairs_V3_mismatches']}" for r in CL))
    ck = open(f'{out}/csv_internal_checks_log.txt').read().splitlines()
    nf = sum(1 for x in ck if x.startswith('FAIL')); np_ = sum(1 for x in ck if x.startswith('PASS')); nn = sum(1 for x in ck if x.startswith('NOTE'))
    R['T14'] = ('PASS' if nf == 0 else 'FAIL', f'{np_} PASS, {nf} FAIL, {nn} NOTE lines in csv_internal_checks_log.txt')
    bl = open(f'{out}/baseline_samples_log.txt').read()
    m1 = re.search(r'PART 1.*?: (\d+) differ', bl)
    R['T15'] = ('PASS' if m1 and int(m1.group(1)) == 0 else 'FAIL', bl.splitlines()[0])
    R['T16'] = ('PENDING', 'not run: the two CSV files are plain lanewise modular arithmetic; no CRAM configuration was run, no contract module loaded, so no four controls were shown')
    nc = '; '.join(f"lane {r['lane']} N {int(r['n_up_to']):,}: {int(r['pairs_not_checkable_here']):,} of {int(r['new_pairs']):,} pairs have n2 > 3,000,000" for r in rows)
    R['T17'] = ('BLOCKED', nc + '. Needs p(n) mod l tables to 30,000,000 (lanes 5, 7, 13) and 300,000,000 (lane 5); estimate from 4.6 s per 3,000,000 entries and N^1.5 growth: about 145 s per lane and 60 MB at 30,000,000; about 77 min and 600 MB at 300,000,000 (extrapolated, not measured)')
    M = rd(f'{out}/pairs_by_m_first64.csv')
    want = {('5', '7'): 239900, ('7', '5'): 493715, ('13', '5'): 531693}; got = {}
    for r in M:
        if int(r['n_up_to']) == 30_000_000 and (r['lane'], r['m']) in want: got[(r['lane'], r['m'])] = int(r['pairs'])
    R['T18'] = ('PASS' if got == want else 'FAIL', '; '.join(f"lane {k[0]}, m = {k[1]}: pairs {v:,} (B-34: {want[k]:,})" for k, v in sorted(got.items(), key=lambda t: int(t[0][0]))))
    return R, rows, M, E

def main():
    mode, out = sys.argv[1], sys.argv[2]
    if mode == 'pre':
        with open(f'{out}/test_nodes_before_runs.csv', 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(['id', 'registered', 'claim', 'test', 'pass', 'fail', 'status', 'evidence'])
            for n in NODES:
                if n[1].startswith('before the run'): w.writerow(list(n) + ['PENDING', ''])
        return
    R, rows, M, E = ev(out)
    with open(f'{out}/test_nodes.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['id', 'registered', 'claim', 'test', 'pass', 'fail', 'status', 'evidence'])
        for n in NODES: w.writerow(list(n) + [R[n[0]][0], R[n[0]][1]])
    for n in NODES: print(f'{n[0]} [{R[n[0]][0]}] ({n[1]}) {n[2][:110]}\n      evidence: {R[n[0]][1]}')
    # supporting figures
    print('\nSUPPORTING FIGURE 1: which m carry the zero-multiplier pairs (rows N = 30,000,000, first 64 m only)')
    for l, tot in (('5', 61175), ('7', 243634), ('13', 66040)):
        sub = sorted(((int(r['pairs_with_zero_multiplier']), int(r['m']), int(r['pairs'])) for r in M if r['lane'] == l and int(r['n_up_to']) == 30_000_000), reverse=True)[:4]
        cum = 0; parts = []
        for z, m, p in sub:
            cum += z; parts.append(f'm={m}: {z:,} of {p:,} pairs')
        print(f'  lane {l}: ' + '; '.join(parts) + f'; these four m give {cum:,} of {tot:,} zero pairs = {pct4(Fraction(cum, tot))}')
    print('\nSUPPORTING FIGURE 2: pairs per million of N (lane 5) -- linear growth')
    for r in E:
        if r['lane'] == '5': print(f"  N = {int(r['n_up_to']):>14,}: pairs {int(r['pairs_V3']):>12,}  per million of N: {r['pairs_per_million_of_N (integer)']}")
    print('\nSUPPORTING FIGURE 3: ladder rung 3 is itself a pair of the lane-5 row N = 300,000,000')
    A = 527; m = 3553; n2 = (A * m * m + 1) // 24
    sq5 = {(x * x) % 5 for x in range(5)}
    def gcd(a, b):
        while b: a, b = b, a % b
        return a
    print(f'  A = {A} (n = {(A + 1) // 24}), m = {m} = 11 x 17 x 19: gcd(m, 6 x 5) = {gcd(m, 30)}; (-A/5) = {"-1" if (-A) % 5 not in sq5 and (-A) % 5 != 0 else "not -1"}; 17^2 divides A: {A % 289 == 0}, 11^2, 19^2 divide A: {A % 121 == 0 or A % 361 == 0}; n2 = {n2:,} <= 300,000,000: {n2 <= 300_000_000}; prime of m dividing A: 17 (category C1)')

if __name__ == '__main__':
    main()
