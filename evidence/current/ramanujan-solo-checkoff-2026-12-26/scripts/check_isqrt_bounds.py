#!/usr/bin/env python3
"""check_isqrt_bounds.py -- the integer square root that replaced int(n ** 0.5) in a sieve bound gives the same bound.

Run:  python3 -I check_isqrt_bounds.py
The function whose name starts with baseline_ieee754 computes the old float bound on purpose, to compare it with the new exact one;
it is the only place in this file where a float is used.  Compared: every argument the two edited scripts use, and every integer
from 0 to 3,000,000 as a wider control.  Prints counts only."""
from math import isqrt


def baseline_ieee754_old_bound(n):
    return int(n ** 0.5)


# arguments the edited scripts use
used = {
    'n11 PRIMES: p in 5..337': list(range(5, 338)),
    'n11 fundamental(120): abs(d) and abs(d // 4), d in -120..120': sorted({abs(d) for d in range(-120, 121)} | {abs(d // 4) for d in range(-120, 121)}),
    'd2 spf_upto(top = 1369): n = 1369': [1369],
}
for name, xs in used.items():
    differ = sum(1 for x in xs if baseline_ieee754_old_bound(x) != isqrt(x))
    print(f'{name}: {len(xs)} arguments, {differ} differ')
wide = sum(1 for x in range(0, 3000001) if baseline_ieee754_old_bound(x) != isqrt(x))
print(f'wider control, every integer 0 to 3,000,000: 3000001 arguments, {wide} differ')
