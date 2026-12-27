#!/usr/bin/env python3
"""Check for the edit to d8-star-lattice/dp_unit_test.py and dp_unit_test_highm.py (line 55): the old test  rng.random() < 0.7
against the new integer test  ((rng.getrandbits(27) << 26) | rng.getrandbits(26)) < 6305039478318694  on the same random stream.
CPython builds random() from a = the top 27 bits and b = the top 26 bits of two 32-bit outputs, as (a*2^26 + b)/2^53, and the
double 0.7 is exactly 6305039478318694/2^53, so the two tests are the same test.  This script draws 3,000,000 pairs of streams on each seed
and counts the draws on which they disagree.   Run:  python3 -I check_dp_unit_draw_baseline_vs_integer.py
The float test is in the function named baseline_ieee754_old_test (baseline (IEEE 754)); the exact value of the double 0.7 is read with Fraction."""
import random
from fractions import Fraction

def baseline_ieee754_old_test(rng):     # baseline (IEEE 754): the test before the edit
    return rng.random() < 0.7

def new_test(rng):              # the test after the edit, integers only
    return ((rng.getrandbits(27) << 26) | rng.getrandbits(26)) < 6305039478318694

def baseline_ieee754_threshold():   # baseline (IEEE 754): the exact value of the double 0.7, times 2^53
    return Fraction(0.7) * 2**53

THRESH = baseline_ieee754_threshold()
print('the double 0.7 times 2^53 =', THRESH, '; equal to 6305039478318694:', THRESH == 6305039478318694)

for seed in (20261226, 20261228):
    ra = random.Random(seed)
    rb = random.Random(seed)
    N = 3000000
    diff = 0
    yes = 0
    for _ in range(N):
        a = baseline_ieee754_old_test(ra)
        b = new_test(rb)
        diff += (a != b)
        yes += b
    print(f'seed {seed}: {N} draws, {diff} differ; the test is true on {yes} of {N}')
