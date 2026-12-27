#!/usr/bin/env python3
"""sq_csv_checks.py  (agent squareFiles) -- internal-consistency checks of the two uploaded square-law CSV files, and of
their numbers against the casebook text (B-09, B-24). Integers only.
usage: python3 sq_csv_checks.py PAIRS_CSV LADDER_CSV CASEBOOK_MD OUT_LOG
Each check prints  PASS / FAIL / NOTE  and the exact values it compared."""
import sys, csv, re, math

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

def ratio(a, b, dig=5):                      # a/b as a decimal string by integer arithmetic only
    q = a * 10 ** dig // b
    return f'{q // 10 ** dig}.{q % 10 ** dig:0{dig}d}'

out = []
def rep(status, name, detail=''):
    s = f'{status:4s} {name}' + (f'  [{detail}]' if detail else '')
    print(s); out.append(s)

pairs_csv, ladder_csv, casebook, outlog = sys.argv[1:5]
# ---------------------------------------------------------------- pairs file
raw = open(pairs_csv, 'rb').read()
rep('NOTE', 'pairs file bytes', f'{len(raw)} bytes, CRLF line ends: {raw.count(b"\r\n")}, bare LF: {raw.count(b"\n") - raw.count(b"\r\n")}, ends with newline: {raw.endswith(b"\n")}')
rows = list(csv.DictReader(open(pairs_csv, newline='')))
exp_cols = ['lane', 'n_up_to', 'pairs_checked', 'mismatches', 'pairs_whose_multiplier_reads_0', 'pairs_with_m_not_a_prime', 'largest_m',
            'pairs_recomputed_by_the_bundle_function', 'of_those_differ']
rep('PASS' if list(rows[0].keys()) == exp_cols else 'FAIL', 'P1 header has the 9 expected columns', str(list(rows[0].keys())))
rep('PASS' if len(rows) == 4 and all(all(v.strip().lstrip('-').isdigit() for v in r.values()) for r in rows) else 'FAIL', 'P2 four data rows, every cell an integer')
R = [{k: int(v) for k, v in r.items()} for r in rows]
rep('PASS' if all(r['mismatches'] == 0 and r['of_those_differ'] == 0 for r in R) else 'FAIL', 'P3 mismatches = 0 and of_those_differ = 0 on every row')
rep('PASS' if all(0 <= r['pairs_whose_multiplier_reads_0'] <= r['pairs_checked'] and 0 <= r['pairs_with_m_not_a_prime'] <= r['pairs_checked'] and r['pairs_recomputed_by_the_bundle_function'] <= r['pairs_checked'] for r in R) else 'FAIL',
    'P4 zero-multiplier, composite-m and bundle-sample counts never exceed pairs_checked')
a, b = R[0], R[3]
rep('PASS' if all(b[k] > a[k] for k in ['pairs_checked', 'pairs_whose_multiplier_reads_0', 'pairs_with_m_not_a_prime', 'largest_m', 'pairs_recomputed_by_the_bundle_function']) else 'FAIL',
    'P5 lane 5: every count rises from n <= 30,000,000 to n <= 300,000,000')
rep('NOTE', 'P6 scale: pairs(300M)/pairs(30M) on lane 5', f"{b['pairs_checked']}/{a['pairs_checked']} = {ratio(b['pairs_checked'], a['pairs_checked'])} (pairs grow like n_up_to, so about 10)")
for r in R:
    N = r['n_up_to']; l = r['lane']
    Amin = next(24 * n - 1 for n in range(1, 100) if jacobi((-(24 * n - 1)) % l, l) == -1)
    bound = math.isqrt((24 * N - 1) // Amin)
    mmax = max(m for m in range(bound, 0, -1) if math.gcd(m, 6 * l) == 1)
    rep('PASS' if mmax == r['largest_m'] else 'FAIL', f'P7 lane {l}, n <= {N:,}: largest m = largest m coprime to 6 x {l} with A_min m^2 < 24 n_up_to',
        f'smallest address in the law class A_min = {Amin}; bound isqrt = {bound}; largest allowed m = {mmax}; file {r["largest_m"]}')
for r in R:
    rep('NOTE', f'P8 lane {r["lane"]}, n <= {r["n_up_to"]:,}: share of pairs whose multiplier reads 0', f"{r['pairs_whose_multiplier_reads_0']}/{r['pairs_checked']} = {ratio(r['pairs_whose_multiplier_reads_0'], r['pairs_checked'])}; m not a prime: {ratio(r['pairs_with_m_not_a_prime'], r['pairs_checked'])}; bundle sample share {ratio(r['pairs_recomputed_by_the_bundle_function'], r['pairs_checked'])}")
cb = open(casebook).read()
i = cb.index('### B-09.'); j = cb.index('### B-10.')
b09 = cb[i:j]
need = ['626,343', '930,600', '1,215,366', '6,262,322', '611,796', '191,289', '17,693', '2,077', '2,483', '2,371', '10,867']
miss = [x for x in need if x not in b09]
rep('PASS' if not miss else 'FAIL', 'P9 every number of casebook B-09 about these rows appears in the file', f'missing: {miss}')
vals = {f'{v:,}' for r in R for v in (r['pairs_checked'], r['pairs_whose_multiplier_reads_0'], r['pairs_with_m_not_a_prime'], r['largest_m'], r['pairs_recomputed_by_the_bundle_function'])}
rep('PASS' if all(x in vals for x in need) else 'FAIL', 'P10 and every one of those 11 numbers is a cell of the file', '')
# ---------------------------------------------------------------- ladder file
rows = list(csv.DictReader(open(ladder_csv, newline='')))
raw = open(ladder_csv, 'rb').read()
rep('NOTE', 'ladder file bytes', f'{len(raw)} bytes, CRLF: {raw.count(b"\r\n")}, LF: {raw.count(b"\n") - raw.count(b"\r\n")}')
cols = list(rows[0].keys())
rep('PASS' if len(cols) == 17 and all(len(r) == 17 for r in rows) else 'FAIL', 'L1 header and every row have 17 cells', f'{len(cols)} columns, {len(rows)} rows')
ks = [r['primes_in_m'] for r in rows]
rep('PASS' if ks[:-1] == ['0', '1', '2', '3', '5', '10', '30', '100', '300', '1000', '3000', '10000', '14090'] and ks[-1] == 'all 17979' else 'FAIL', 'L2 rung counts', str(ks))
num = [int(k) for k in ks[:-1]] + [17979]
rep('PASS' if all(x < y for x, y in zip(num, num[1:])) else 'FAIL', 'L3 rung counts strictly increase')
lp = [int(r['largest_prime']) for r in rows[1:]]
rep('PASS' if all(x <= y for x, y in zip(lp, lp[1:])) else 'FAIL', 'L4 largest prime does not decrease', f'{lp}')
dm = [int(r['digits_of_m']) for r in rows]; da = [int(r['digits_of_the_address']) for r in rows]; dn = [int(r['digits_of_n']) for r in rows]
rep('PASS' if all(x <= y for x, y in zip(dm, dm[1:])) and all(x <= y for x, y in zip(da, da[1:])) and all(x <= y for x, y in zip(dn, dn[1:])) else 'FAIL', 'L5 digit counts do not decrease')
rep('NOTE', 'L6 digits(address) - 2 digits(m) per row', str([x - 2 * y for x, y in zip(da, dm)]) + '   (address = 527 m^2; 527 has 3 digits)')
rep('NOTE', 'L7 digits(address) - digits(n) per row', str([x - y for x, y in zip(da, dn)]) + '   (n = (address + 1)/24)')
base = {l: int(rows[0][f'reading_lane_{l}']) for l in (5, 7, 13)}
ok_mult = all(0 <= int(r[f'multiplier_lane_{l}']) < l for r in rows for l in (5, 7, 13))
rep('PASS' if ok_mult else 'FAIL', 'L8 multipliers lie in 0..l-1 on each lane')
bad = [r['primes_in_m'] for r in rows for l in (5, 7, 13) if int(r[f'reading_lane_{l}']) != base[l] * int(r[f'multiplier_lane_{l}']) % l]
rep('PASS' if not bad else 'FAIL', 'L9 reading = base reading x multiplier (mod l) on lanes 5, 7, 13, every row', f'base readings {base}; failing rows {bad}')
bad = [r['primes_in_m'] for r in rows if any(int(r['reading_on_the_sister']) % l != int(r[f'reading_lane_{l}']) for l in (5, 7, 13)) or int(r['sister']) != 455 or not 0 <= int(r['reading_on_the_sister']) < 455]
rep('PASS' if not bad else 'FAIL', 'L10 sister 455 reading reduced mod 5, 7, 13 equals the three lane readings (no joining), every row', f'failing rows {bad}')
rep('PASS' if all(r['order_reversed'] == 'same' and r['one_prime_at_a_time'] == 'same' for r in rows[:-1]) else 'FAIL', 'L11 order_reversed and one_prime_at_a_time read "same" on rows 0..13')
rep('NOTE', 'L12 blank cells', str([(r['primes_in_m'], c) for r in rows for c in cols if r[c] == '']))
rep('NOTE', 'L13 direct_reading_from / direct_against_the_law by row', str([(r['primes_in_m'], r['direct_reading_from'], r['direct_against_the_law']) for r in rows]))
last = rows[-1]
rep('PASS' if all(int(last[c]) == 0 for c in ['multiplier_lane_5', 'multiplier_lane_7', 'multiplier_lane_13', 'reading_lane_5', 'reading_lane_7', 'reading_lane_13', 'reading_on_the_sister']) else 'FAIL', 'L14 last row (all 17979 primes) reads 0 on all three lanes and on the sister')
i = cb.index('### B-24.'); j = cb.index('### B-25.'); b24 = cb[i:j]
r30 = next(r for r in rows if r['primes_in_m'] == '30')
rep('PASS' if ('17,979' in b24 and '14,090' in b24 and r30['digits_of_m'] == '56' and r30['digits_of_the_address'] == '115' and r30['digits_of_n'] == '113' and r30['largest_prime'] == '191') else 'FAIL',
    'L15 casebook B-24 numbers (17,979 primes; 14,090 good; 30 primes largest 191: m 56, address 115, n 113 digits) against the file',
    f"row 30: largest {r30['largest_prime']}, digits {r30['digits_of_m']}/{r30['digits_of_the_address']}/{r30['digits_of_n']}")
rep('PASS' if rows[0]['digits_of_the_address'] == '3' and rows[0]['digits_of_n'] == '2' and rows[0]['reading_on_the_sister'] == str(1002 % 455) else 'FAIL', 'L16 row 0: address 527 (3 digits), n = 22 (2 digits), sister reading = 1002 mod 455')
rep('PASS' if rows[13]['largest_prime'] == '199999' and rows[12]['largest_prime'] == '199999' else 'FAIL', 'L17 rungs 14090 and all 17979 both end at the prime 199999')
rep('NOTE', 'L18 overall', f'{sum(1 for l in out if l.startswith("PASS"))} PASS, {sum(1 for l in out if l.startswith("FAIL"))} FAIL, {sum(1 for l in out if l.startswith("NOTE"))} NOTE')
open(outlog, 'w').write('\n'.join(out) + '\n')
