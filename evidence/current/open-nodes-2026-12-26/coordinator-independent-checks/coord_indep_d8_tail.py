#!/usr/bin/env python3
"""Coordinator's independent check of latticeD8's headline test (exact integers and Fractions only; no floating point).

What it re-derives, from the three counts printed in latticeD8's report and nothing else of that agent's code:
  1. the Pearson statistic X2 of the star counts [411, 35, 37] against the all-n counts [775586, 317065, 307350]
     (T = 1,400,001 positions, s = 483 star positions);
  2. the exact tail: the chance, when the 483 star positions are replaced by a uniformly random 483-subset of the
     T positions, that X2 is at least the stars' X2 (ties count), summed over every (a, b, c) split of 483 into three
     residue cells with its hypergeometric weight C(N0,a) C(N1,b) C(N2,c) / C(T,483);
  3. the register's arithmetic fact: every star number S_k = 6k(k-1)+1 is 1 mod 12 and every prime factor of S_k is
     1 or 11 mod 12 (sieve over the 816 stars up to 4,000,000), plus the two-line hand proof as a residue identity.
Run:  python3 -I coord_indep_d8_tail.py
"""
from fractions import Fraction
from math import comb
import time

t0 = time.perf_counter_ns()

# ---- 1. the statistic
N = [775586, 317065, 307350]          # all-n counts of residues (as printed in the D8 report, cell 200)
O = [411, 35, 37]                     # star counts
T = 1400001
s = 483
assert sum(N) == T and sum(O) == s


def x2(counts):
    tot = Fraction(0)
    for c, n in zip(counts, N):
        e = Fraction(s * n, T)
        tot += (Fraction(c) - e) ** 2 / e
    return tot


X = x2(O)
print('X2 of the stars =', X, '  (report: 14985361122507799238/86917919613498225)')
print('equal to the report:', X == Fraction(14985361122507799238, 86917919613498225))

# integer-only decimal print of a positive Fraction to 6 significant digits
def sci(fr, digits=6):
    num, den = fr.numerator, fr.denominator
    e = 0
    # scale so that 10^(digits-1) <= num/den*10^-e < 10^digits
    while num * 10 ** (e + 0) < den * 10 ** (digits - 1) and e < 4000:
        e += 1
    # now num*10^e/den >= 10^(digits-1) ... refine upward if too large
    k = (num * 10 ** e) // den
    while k >= 10 ** digits:
        e -= 1
        k = (num * 10 ** e) // den if e >= 0 else num // (den * 10 ** (-e))
    return k, -e


# ---- 2. the exact tail
den = comb(T, s)
num = 0
cases = 0
reach_cases = 0
for a in range(0, s + 1):
    ca = comb(N[0], a)
    for b in range(0, s - a + 1):
        c = s - a - b
        cases += 1
        if x2((a, b, c)) >= X:
            reach_cases += 1
            num += ca * comb(N[1], b) * comb(N[2], c)
tail = Fraction(num, den)
k, e10 = sci(tail)
print('splits enumerated:', cases, ' splits with X2 >= stars\' X2:', reach_cases)
print('exact tail = %d x 10^%d  (6 significant digits, integer arithmetic)   report: 3.65484e-33' % (k, e10))
print('tail < 1/2040 (the register threshold 0.05/102):', tail * 2040 < 1)

# ---- 3. the arithmetic fact on the stars
def prime_factors(n):
    out = set()
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.add(d)
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        out.add(n)
    return out


bad = 0
stars = 0
k_ = 1
while True:
    S = 6 * k_ * (k_ - 1) + 1
    if S > 4_000_000:
        break
    stars += 1
    if S % 12 != 1:
        bad += 1
    for p in prime_factors(S):
        if p % 12 not in (1, 11):
            bad += 1
    k_ += 1
print('stars up to 4,000,000:', stars, ' violations of "S = 1 mod 12 and every prime factor 1 or 11 mod 12":', bad)

# the hand proof as an identity:  (12k - 6)^2 = 144 k^2 - 144 k + 36 = 24 * (6k(k-1)) + 36,
# so p | S_k  gives  (12k-6)^2 = 12 (mod p): 12, hence 3, is a square mod p, hence p = 1 or 11 mod 12 (p > 3).
ok = all((12 * k2 - 6) ** 2 == 24 * (6 * k2 * (k2 - 1) + 1) + 12 for k2 in range(1, 2001))
print('identity (12k-6)^2 = 24 * S_k + 12 for k = 1..2000:', ok)
print('elapsed ms:', (time.perf_counter_ns() - t0) // 1_000_000)
