# d8_collect.py (latticeD8): copy the generator source and the small input file next to the results, print the node summary numbers and the file inventory.
import os, csv, math, json, hashlib, shutil
from fractions import Fraction
RES = '/home/claude/results/latticeD8'; SCR = '/home/claude/agents/latticeD8'
for fn in ('gen17.c', 'X_coeffs_0_300.json'): shutil.copy(f'{SCR}/{fn}', f'{RES}/{fn}')
print('gen17.c sha256', hashlib.sha256(open(f'{RES}/gen17.c', 'rb').read()).hexdigest(), '(preregistered e83fa9a03639fba3db9e22c18101be5cbf627125efa9cdf755f953ee89016743)')
def digits(x): s = str(x); return f'{s[0]}.{s[1:4]}e+{len(s) - 1}'
print('\nnumber of compositions of s = 483 into m cells, C(s+m-1, m-1) (upper bound on the sum over o in the exact tail):')
for m in (4, 5, 7, 11, 13, 17, 19): print(f'  m = {m:2d}: {digits(math.comb(483 + m - 1, m - 1))}')
def rd(fn): return list(csv.DictReader(open(f'{RES}/{fn}')))
d8 = rd('D8_102_tests.csv'); n1 = rd('D8_N1_class_matched_102_tests.csv'); n5 = rd('D8_N5_shifted_408_tests.csv'); n3 = rd('D8_N3_primes17_19_34_tests.csv')
n4a = rd('D8_N4a_window2_all_n_102_tests.csv'); n4b = rd('D8_N4b_window2_class_102_tests.csv'); n4c = rd('D8_N4c_window2_jitter_102_tests.csv'); n6 = rd('D8_N6_jitter_102_tests.csv'); n6b = rd('D8_N6b_jitter200k_102_tests.csv')
cnt = lambda rows, key, val: sum(1 for r in rows if r[key] == val)
print('\nnode counts (REACHES / empirical tail below 1/2040):')
print('  D8  :', cnt(d8, 'decision', 'REACHES'), 'of', len(d8), '; UNSETTLED', cnt(d8, 'decision', 'UNSETTLED'))
print('  N1  :', cnt(n1, 'decision', 'REACHES'), 'of', len(n1), '; UNSETTLED', cnt(n1, 'decision', 'UNSETTLED'))
print('  N5  :', cnt(n5, 'decision', 'REACHES'), 'of', len(n5), '; by shift:', {c: sum(1 for r in n5 if r['shift_c'] == c and r['decision'] == 'REACHES') for c in ('-12', '-1', '1', '12')}, '; UNSETTLED', cnt(n5, 'decision', 'UNSETTLED'))
print('  N3  :', cnt(n3, 'decision', 'REACHES'), 'of', len(n3), '; UNSETTLED', cnt(n3, 'decision', 'UNSETTLED'))
print('  N4a :', cnt(n4a, 'decision', 'REACHES'), 'of', len(n4a), '; N4b:', cnt(n4b, 'decision', 'REACHES'), 'of', len(n4b), '; UNSETTLED', cnt(n4a, 'decision', 'UNSETTLED'), cnt(n4b, 'decision', 'UNSETTLED'))
print('  N4c :', cnt(n4c, 'N4c_decision', 'REACHED'), 'of', len(n4c))
print('  N6  :', cnt(n6, 'N6_decision', 'REACHED'), 'of', len(n6), '; N6b:', cnt(n6b, 'N6b_decision', 'REACHED'), 'of', len(n6b))
def frac(s): a, b = s.split('/'); return Fraction(int(a), int(b))
def d4(x): n = round(x * 10000); return f'{n // 10000}.{n % 10000:04d}'   # a Fraction shown to 4 decimals, exact rational arithmetic (display only; x >= 0); same digits the earlier float print gave on all 204 entries
for name, rows, key in (('N6 (K=20000)', n6, 'empirical_tail_exact_fraction'), ('N6b (K=200000)', n6b, 'empirical_tail_exact_fraction'), ('N4c (K=20000)', n4c, 'empirical_tail_exact_fraction')):
    t = [frac(r[key]) for r in rows]
    print(f'  {name}: tests with empirical tail < 0.05: {sum(1 for x in t if x < Fraction(1, 20))}; < 0.01: {sum(1 for x in t if x < Fraction(1, 100))}; < 0.002: {sum(1 for x in t if x < Fraction(1, 500))}; tail < 0.05 among the 72 tests that did not REACH in D8: {sum(1 for x, d in zip(t, d8) if x < Fraction(1, 20) and d["decision"] != "REACHES")}')
# window-1 versus window-2 jitter tails for the series that carry the signal
print('\njitter empirical tails, window 1 (N6b) versus window 2 (N4c), by series (primes 3, 5, 7, 11, 13):')
a = {(r['series'], int(r['prime'])): frac(r['empirical_tail_exact_fraction']) for r in n6b}; b = {(r['series'], int(r['prime'])): frac(r['empirical_tail_exact_fraction']) for r in n4c}
for ser in ('f', 'chi', 'phi', 'psi', 'phi1', 'f1', 'phi0'):
    print(f'  {ser:4s}', ' '.join(f"p{p}: {d4(a[(ser,p)])}/{d4(b[(ser,p)])}" for p in (3, 5, 7, 11, 13)))
print('\nfile inventory (name, bytes, sha256 first 16):')
tot = 0
for fn in sorted(os.listdir(RES)):
    p = f'{RES}/{fn}'; sz = os.path.getsize(p); tot += sz
    print(f'  {fn:48s} {sz:8d}  {hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]}' + ('   (> 2 MB!)' if sz > 2 * 1024 * 1024 else ''))
print('number of files', len(os.listdir(RES)), ' total bytes', tot)
for fn in ('ser17_30030_1400000.bin', 'ser17_2147145001_1400000.bin', 'ser17_2147024881_1400000.bin', 'ser17_323_1400000.bin', 'ser17_30030_4000000.bin', 'lift_rows_int64.npy'):
    print('scratch (not a deliverable):', fn, os.path.getsize(f'{SCR}/{fn}'), 'bytes')
