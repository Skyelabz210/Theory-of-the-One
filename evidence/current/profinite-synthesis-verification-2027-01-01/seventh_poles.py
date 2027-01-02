"""New winding-dependent pole-depth read for the three direct seventh-order terms.
No inference about the analytic limit of the summed mock function."""
from math import gcd
from random import Random
from pathlib import Path
from json import dumps
M=30030
def four(d,r):
    return (2*r//d, (2*r-1)//d-(r-1)//d, (2*r+1)//d)
def projected(n,d,b):
    # Independent residue observations from one source, no stored quotient.
    target=d*b;h=target//gcd(M,target);g=gcd(M,h);B=g*h
    r=n%M;s=n%B
    assert (s-r)%g==0 and gcd(M//g,h)==1
    z=0 if h==1 else ((s-r)//g*pow(M//g,-1,h))%h
    v=(r+M*z)%target
    rd=v%d;kd=v//d
    return tuple((kd+c)%b for c in four(d,rd)),B
def oracle(n,d):
    return ((2*n)//d-n//d,(2*n-1)//d-(n-1)//d,(2*n+1)//d-n//d)
rng=Random(731321)
cases=0
mods=set()
orders=[d for d in range(1,M+1) if M%d==0]+[37,73]
for d in orders:
    for b in [2,3,5,7,11,13,37,73,36,1332]:
        for r in sorted({0,1%d,d//2,(d-1)//2,d-1}):
            for k in [1,2,b-1,b,b+1,10**100+rng.randrange(1,10**8)]:
                n=d*k+r
                ans,B=projected(n,d,b)
                assert ans==tuple(c%b for c in oracle(n,d))
                cases+=1;mods.add(B)
# Leading Laurent packet at n=kd on the 64 Safe Basis orders, independently
# evaluate normalized factors in F_120121. Add 37 and 73 using separately
# chosen exact fields containing roots of these orders.
from math import factorial,isqrt
def prime(q):return q>1 and all(q%v for v in range(2,isqrt(q)+1))
def factors(q):
    z=[]
    for v in range(2,isqrt(q)+1):
        if q%v==0:
            z.append(v)
            while q%v==0:q//=v
    return z+([q] if q>1 else [])
def make_root(d):
    p=120121 if 120120%d==0 else next(v*d+1 for v in range(2,20000,2) if prime(v*d+1) and v*d+1>1000)
    ds=factors(d)
    for a in range(2,p):
        z=pow(a,(p-1)//d,p)
        if all(pow(z,d//r,p)!=1 for r in ds):break
    assert pow(z,d,p)==1
    return p,z
rc=0;data=[]
for d in orders:
    p,z=make_root(d);w=[pow(z,i,p) for i in range(d)]
    for k in [1,2,3,5,9,12]:
        n=k*d
        ranges=[(n+1,2*n),(n,2*n-1),(n+1,2*n+1)]
        results=[]
        for i,(lo,hi) in enumerate(ranges):
            den=1;zeros=0
            for j in range(lo,hi+1):
                if j%d==0:
                    den=den*(j%p)%p;zeros+=1
                else:den=den*(1-w[j%d])%p
            # Require nonzero normalized factors in the certification field.
            assert den and zeros==oracle(n,d)[i]
            if i==0:expected=d**(2*k)*factorial(2*k)//factorial(k)
            elif i==1:expected=d**(2*k)*factorial(2*k-1)//factorial(k-1)
            elif d>1:expected=(d**(2*k)*factorial(2*k)//factorial(k))*(1-z)
            else:expected=factorial(2*k+1)//factorial(k)
            assert den==expected%p
            results.append(dict(pole_order=zeros,normalized_denominator=den,leading=pow(den,-1,p)))
            rc+=1
        data.append(dict(d=d,k=k,field=p,z=z,series=results))
print('winding mod b checks',cases,'distinct auxiliary moduli',len(mods),'normalized Laurent checks',rc)
Path('seventh_poles.json').write_text(dumps(dict(projection_checks=cases,moduli=sorted(mods),laurent_checks=rc,examples=data),indent=2))
