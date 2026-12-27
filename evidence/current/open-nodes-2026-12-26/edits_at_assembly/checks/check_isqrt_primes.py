#!/usr/bin/env python3
"""Check for the edit to d6-d7-shadows/scan_prefix.py: primes_upto with the loop bound int(m ** 0.5) + 1 (before) against isqrt(m) + 1 (after).
Compared on every m = 2..20000 and on m = 337.   Run:  python3 -I check_isqrt_primes.py
The old bound is in the function named baseline_ieee754_old_primes_upto (baseline (IEEE 754))."""
from math import isqrt

def baseline_ieee754_old_primes_upto(m):
    s = [True] * (m + 1); s[0] = s[1] = False
    for i in range(2, int(m ** 0.5) + 1):
        if s[i]:
            for j in range(i * i, m + 1, i): s[j] = False
    return [i for i in range(m + 1) if s[i]]

def primes_upto(m):
    s = [True] * (m + 1); s[0] = s[1] = False
    for i in range(2, isqrt(m) + 1):
        if s[i]:
            for j in range(i * i, m + 1, i): s[j] = False
    return [i for i in range(m + 1) if s[i]]

bad = [m for m in range(2, 20001) if baseline_ieee754_old_primes_upto(m) != primes_upto(m)]
print('m = 2..20000: lists differ at', len(bad), 'values of m', bad[:10])
print('m = 337: equal', baseline_ieee754_old_primes_upto(337) == primes_upto(337), '; number of primes up to 337:', len(primes_upto(337)))
big = 10**6 + 3
print('m =', big, ': equal', baseline_ieee754_old_primes_upto(big) == primes_upto(big))
