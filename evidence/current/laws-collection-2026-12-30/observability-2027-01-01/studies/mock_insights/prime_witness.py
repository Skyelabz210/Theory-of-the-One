"""Check supplied stronger prime-class address alias."""
from math import isqrt,lcm
import sympy as sp,json
from pathlib import Path
p=97;q=671599328497
assert sp.isprime(p) and sp.isprime(q)
def rep(x):
    for a in range(1,isqrt(x)+1,2):
        b=isqrt(x-a*a)
        if a*a+b*b==x:return a,b
    raise ValueError('no representation')
D=lcm(260,365,584,11960,30030,36,37)
assert (q-p)%D==0
r={'primes':[p,q],'joint_period':D,'winding_difference':(q-p)//D,'representations':[rep(p),rep(q)],'quartic_values':[pow(-3,(x-1)//4,x) for x in (p,q)]}
assert r['quartic_values']==[96,1]
Path('prime_witness.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
