"""Follow-up controls motivated by records U04:0049,0051 and synthesis A3.
Exact integer/rational; no replay of cylinder census. Character bounds certified
by summation by parts, not a numerical zero search."""
from math import gcd,lcm,prod,isqrt
from fractions import Fraction as F
from collections import Counter
import json
S=[2,3,5,7,11,13];M=prod(S);P=M//2
def order(x,m):
    v=x%m;k=1
    while v!=1:v=v*x%m;k+=1
    return k
orders={p:order(4,p) for p in S[1:]}
def predicted(x):return lcm(*(v for p,v in orders.items() if x%p))
def direct(x):
    y=4*x%P;k=1
    while y!=x:y=4*y%P;k+=1
    return k
hist=Counter()
for x in range(P):
    k=predicted(x);assert direct(x)==k;hist[k]+=1
assert sum(hist.values())==P
# Hamming controls: two points with three differing lanes, and full CRT one.
primes=S+[17,19];R=prod(primes)
def dist(x,y):return sum(x%p!=y%p for p in primes)
assert min(prod(primes[:6]),R)==M
assert dist(0,prod(primes[:5]))==3
assert dist(0,R//19)==1
# Gap-6 *local wheel* exclusions; this explicitly does not test the undefined 74%.
gap6={}
for p in S:
    unit=[x for x in range(1,p)]
    good=[x for x in unit if (x+6)%p]
    gap6[p]=str(F(len(good),len(unit)))
# General signed star inverse and limits of sign shortcut.
ainv=0; e_nonunit=[]
for m in [36,M,2730,73]:
    for c in range(1,9):
        for e in [-7,-3,-2,-1,1,2,3,7]:
            a=c*m+e
            if a<2 or gcd(m,a)!=1:continue
            if gcd(e,a)==1:
                expected=(-c*pow(e,-1,a))%a
                assert m*expected%a==1
            else:
                e_nonunit.append([m,c,e,a])
                assert m*pow(m,-1,a)%a==1
            assert (m*(-e*c)%a==1)==(e*e%a==1)
            ainv+=1
# Nonprincipal real Dirichlet characters mod 7^2*11^2, via their primitive characters.
# Character mod 5929 is obtained by deleting Euler factors at 7 and/or 11.
def leg(n,p):
    if n%p==0:return 0
    return 1 if n%p in {x*x%p for x in range(1,p)} else -1
def cval(n,ps):return prod(leg(n,p) for p in ps)
Q=7**2*11**2
units=[n for n in range(Q) if gcd(n,Q)==1]
assert len(units)==42*110
biasrows=[]
for ps in [(7,),(11,),(7,11)]:
    d=prod(ps);vals=[cval(n,ps) for n in range(1,d+1)]
    assert sum(vals)==0
    C=0;B=0
    for z in vals:C+=z;B=max(B,abs(C))
    N=100*d
    # Exact rational sum. Tail bound <= B/N via partial summation from N,
    # a full period boundary. Primitive L(1) converges by Dirichlet test.
    a=sum((F(vals[(n-1)%d],n) for n in range(1,N+1)),F())
    tail=F(B,N)
    factor=prod((1-F(cval(p,ps),p) for p in (7,11) if p not in ps),start=F(1))
    lo=(a-tail)*factor;hi=(a+tail)*factor
    bounds=(lo.numerator*1000//lo.denominator,-(-hi.numerator*1000//hi.denominator))
    assert lo>0 and hi<F(1085,237) # 2.5 * 434/237 = 1085/237
    signs=Counter(cval(n,ps) for n in units)
    assert signs=={1:2310,-1:2310}
    biasrows.append(dict(primitive_conductor=d,character_primes=ps,partial_sum_n=N,
                        partial_sum_bound=B,euler_factor=str(factor),
                        certified_interval_units_of_1_over_1000=bounds,unit_sign_counts=signs))
out=dict(orders=orders,odd_torus_population=hist,exact_orbit_checks=P,
         gap6_local_survival=gap6,anchor_inverse_checks=ainv,e_nonunit_examples=e_nonunit,
         hamming_restricted=3,hamming_full=1,
         double_chimera_modulus=Q,reported_weight_ratio=str(F(1085,237)),characters=biasrows)
json.dump(out,open('roles_controls.json','w'),indent=2)
print(json.dumps(out,indent=2))
