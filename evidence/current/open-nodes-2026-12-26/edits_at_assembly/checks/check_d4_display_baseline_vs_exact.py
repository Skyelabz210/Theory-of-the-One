#!/usr/bin/env python3
"""Check for the edit to d8-star-lattice/d8_collect.py: the new exact display of a Fraction to 4 decimals (d4) against the
old display (float, 4 decimals) on every empirical tail the script prints.  Inputs: the two jitter CSVs in ../../d8-star-lattice/.
Run:  python3 -I check_d4_display_baseline_vs_exact.py  (from this folder).
The old display is computed here only to compare with the new one: it is in the function named baseline_ieee754_old_display (baseline (IEEE 754))."""
import csv, os
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
D8 = os.path.join(HERE, '..', '..', 'd8-star-lattice')

def frac(s):
    a, b = s.split('/')
    return Fraction(int(a), int(b))

def d4(x):                      # the new display: exact rational arithmetic, round half to even, 4 decimals (x >= 0)
    n = round(x * 10000)
    return f'{n // 10000}.{n % 10000:04d}'

def baseline_ieee754_old_display(x):    # baseline (IEEE 754): what the script printed before the edit
    return f'{float(x):.4f}'

tot = 0
diff = 0
for name in ('D8_N6b_jitter200k_102_tests.csv', 'D8_N4c_window2_jitter_102_tests.csv'):
    rows = list(csv.DictReader(open(os.path.join(D8, name))))
    n = 0
    d = 0
    for r in rows:
        x = frac(r['empirical_tail_exact_fraction'])
        n += 1
        if d4(x) != baseline_ieee754_old_display(x):
            d += 1
            print('DIFFERS', name, r.get('series'), r.get('prime'), r['empirical_tail_exact_fraction'], d4(x), baseline_ieee754_old_display(x))
    print(f'{name}: {n} entries, {d} differ between the exact display and the old float display')
    tot += n
    diff += d
print(f'total: {tot} entries, {diff} differ')
