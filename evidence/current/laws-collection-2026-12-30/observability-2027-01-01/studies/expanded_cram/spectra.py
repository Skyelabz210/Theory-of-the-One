"""Exact f3 cyclotomic oracle and finite-field collapse classifier."""
from math import gcd
from collections import Counter
import json
from pathlib import Path
import sympy as sp
D=37
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,b):
    c=[0]*D
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:c[(i+j)%D]+=x*y
    return tuple(c)
def shift(a,k):return tuple(a[(i-k)%D] for i in range(D))
ONE=(1,)+(0,)*(D-1)
def inverse_one_plus(k):
    # Alternating inverse because odd order: (1+z^k)*sum_{j=0}^{18} z^(2jk)=1 modulo Phi_37.
    a=[0]*D
    for j in range(19):a[2*j*k%D]+=1
    assert reduce(mul(tuple(a),add(ONE,shift(ONE,k))))==reduce(ONE)
    return tuple(a)
def reduce(a):return tuple(x-a[-1] for x in a[:-1])
def alpha():
    a=ONE;t=ONE
    for k in range(1,D):
        iv=inverse_one_plus(k)
        t=mul(t,mul(iv,iv))
        a=add(a,shift(t,k*k%D))
        # subtract constant vector to cap integer growth
        t=reduce(t)+(0,);a=reduce(a)+(0,)
    return a
def conjugate(a,j):
    b=[0]*D
    for k,x in enumerate(a):b[k*j%D]+=x
    return reduce(b)
def ev(a,z,m):
    v=0
    for x in reversed(a):v=(v*z+x)%m
    return v
def direct(z,m):
    d=1;v=1
    for n in range(1,D):
        d=d*pow((1+pow(z,n,m))%m,-2,m)%m
        v=(v+pow(z,n*n,m)*d)%m
    return v*4*pow(3,-1,m)%m
def spectrum(a,p,h=1):
    z=next(z for g in range(2,p) if (z:=pow(g,(p-1)//D,p))!=1)
    m=p
    for _ in range(1,h):
        # Diagnostic oracle, exact integer quotient, not a primary lane.
        m2=m*p
        e=(pow(z,D,m2)-1)//m
        z=(z-m*e*pow(D*pow(z,D-1,p)%p,-1,p))%m2
        m=m2
    assert pow(z,D,m)==1 and z%p!=1
    values=[ev(a,pow(z,j,m),m)*4*pow(3,-1,m)%m for j in range(1,D)]
    assert values==[direct(pow(z,j,m),m) for j in range(1,D)]
    return len(set(values)),sorted(Counter(values).values(),reverse=True)
def main():
    a=alpha();c=[conjugate(a,j) for j in range(1,D)]
    assert len(set(c))==36
    x=sp.symbols('x');phi=sum(x**i for i in range(D))
    norms={};todo=set(range(2,D))
    for j in range(2,D):
        if j not in todo:continue
        i=pow(j,-1,D);todo.discard(j);todo.discard(i)
        f=sum((u-v)*x**k for k,(u,v) in enumerate(zip(c[0],c[j-1])))
        n=abs(int(sp.resultant(phi,f,x)))
        assert n
        norms[j]=n;assert i==j or n==abs(int(sp.resultant(phi,sum((u-v)*x**k for k,(u,v) in enumerate(zip(c[0],c[i-1]))),x)))
    product=1
    for v in norms.values():product*=v
    candidates=[];types=Counter();collisions={}
    for p in sp.primerange(2,1000001):
        if p%D!=1:continue
        hit=product%p==0
        if p<=100000 or hit:
            n,partition=spectrum(a,p)
            assert hit==(n<36)
            if p<=100000:types[n]+=1
            if hit:
                n2,_=spectrum(a,p,2)
                n3,_=spectrum(a,p,3) if n2<36 else (36,[])
                collisions[p]={'distinct':n,'partition':partition,'lift_p2':n2,'lift_p3':n3}
        candidates.append(p)
    # Keep exact resultant values. Factor only through known small primes; no unproved full factorization.
    out={'degree':36,'alpha':list(reduce(a)),'distinct_exact':len(set(c)),'norms':{j:str(n) for j,n in norms.items()},'split_prime_count_to_1m':len(candidates),'histogram_below_100k':dict(types),'collisions_through_1m':collisions,'norm_digits':[len(str(n)) for n in norms.values()]}
    Path('spectra.json').write_text(json.dumps(out,indent=2)+'\n')
    print('f3', {k:v for k,v in out.items() if k not in ('alpha','norms','collisions_through_1m')}, 'collisions',collisions)
if __name__=='__main__':main()
