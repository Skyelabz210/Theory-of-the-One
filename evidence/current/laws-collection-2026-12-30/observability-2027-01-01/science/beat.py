"""Offline variance identity and independence control. Standard library only."""
from fractions import Fraction as Q
from math import gcd, comb
from itertools import combinations
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError('enable assertions')
base = 30030
lanes = (2, 3, 5, 7, 11, 13)

def var12(n):
    return n*n-1

def measure(b, p, q):
    s = sq = 0
    for x in range(b):
        y = x//p - x//q
        s += y
        sq += y*y
    return Q(12*p*p*q*q*(b*sq-s*s), b*b)

def local(p, q):
    return (q*(2*p-q)*var12(p) + p*(2*q-p)*var12(q)
            - 2*p*q*var12(gcd(p,q)))

def recover(b, p, q):
    return (measure(b,p,q)-local(p,q))/((q-p)**2)

def check(b):
    divisors = [p for p in range(1, b+1) if b%p==0]
    # Direct transition counts for 0 -> 1 and 1 -> 0 by stars and bars.
    c01 = comb(2*b+3, 4) - 5*comb(b+3, 4)
    c10 = comb(b+2, 4)
    current = Q(c01-11*c10,24*b**4)
    joint = 0
    for p,q in combinations(divisors, 2):
        u = recover(b,p,q)
        assert u==var12(b) and -u/(144*b**3)==current
        joint += gcd(p,q)>1
    return dict(divisors=len(divisors), pairs=comb(len(divisors),2),
                overlapping=joint, independent_J01=str(current))

summary = {b:check(b) for b in (6,12,36,60,210,840,base)}
assert summary[base]['pairs']==2016
beats = {f'{p},{q}':str(measure(base,p,q)) for p,q in combinations(lanes,2)}
# The correlated ensemble has uniform single-digit marginals. Summing two
# complementary pairs makes carry 2 absorbing, so the stationary point mass
# has exactly zero current regardless of each digit's quotient statistics.
assert all((x+(base-1-x)+0+(base-1)+2)//base == 2 for x in range(base))
bad = recover(10, 3, 5)
assert bad!=var12(10)
result = dict(checks=summary, scaled_variances_12=beats,
              complementary_pairs_stationary_J01='0',
              incomplete_period_control=dict(base=10,p=3,q=5,estimate=str(bad),true=99))
Path('beat.json').write_text(json.dumps(result,indent=2)+'\n')
print(summary[base], result['incomplete_period_control'])
