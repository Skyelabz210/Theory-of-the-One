"""Integer polynomial lap compilation. Modular reduction is a separate projection."""
from functools import lru_cache
from math import comb,gcd
from pathlib import Path
from collections import Counter
import json
from supplied_harness import cyclotomic_poly,chi6,CyclotomicResidueRing,eval_W_lap,eval_5th_f0_f1_odd,eval_5th_psi0_even,eval_3f_odd_direct_hensel
def shifted(a,k):
    n=len(a);k%=n
    return a[-k:]+a[:-k] if k else a[:]
def plus(a,b):return [x+y for x,y in zip(a,b)]
def times(a,c):return [x*c for x in a]
def mult_factor(a,j,power):
    b=shifted(a,j)
    if power==1:return plus(a,b)
    return [x+2*y+z for x,y,z in zip(a,b,shifted(b,j))]
def reduce(a,d):
    p=cyclotomic_poly(d);n=len(p)-1
    w=list(a)+[0]*max(0,n-len(a))
    for k in range(len(w)-1,n-1,-1):
        v=w[k]
        if v:
            for j,c in enumerate(p):
                w[k-n+j]-=v*c
    return tuple(w[:n])
def lap(d,kind):
    one=[1]+[0]*(d-1);prod=one;out=[0]*d
    if kind=='f3': power=2;length=d if d%2 else d//2
    elif kind in ('f0','f1','psi0'):power=1;length=d if kind!='psi0' else d//2
    else:raise ValueError(kind)
    for m in range(length):
        e=m+1 if kind=='f3' else (m+1)*(m+2)//2 if kind in ('f0','psi0') else m*(m+1)//2
        out=plus(out,shifted(prod,e))
        prod=mult_factor(prod,m+1,power)
    if d%2==0:
        # At the first zero factor the accumulated product is exactly zero in the cyclotomic quotient.
        assert not any(reduce(prod,d))
    return reduce(out,d)
def direct_odd(d,kind):
    assert d%2
    prod=[1]+[0]*(d-1);out=[0]*d
    power=2 if kind=='f3' else 1
    for n in range(d-1,-1,-1):
        e=n*n+n if kind=='f1' else n*n
        out=plus(out,shifted(prod,e))
        if n:prod=mult_factor(prod,n,power)
    # Full period minus unity factor is 1 in the quotient.
    assert reduce(prod,d)==reduce([1],d)
    return reduce(out,d)
def saw(d):
    out=[0]*d
    mult=6 if d%2 else 12
    for m in range(1,mult*d+1):
        z=chi6(m)
        if z:out[-((m*m-1)//24)%d]+=z*(mult*d//2-m)
    return reduce(out,d)
def galois(a,d,k):
    v=[0]*d
    for i,c in enumerate(a):v[i*k%d]+=c
    return reduce(v,d)
def evalv(a,z,m):
    y=0
    for x in reversed(a):y=(y*z+x)%m
    return y
def main():
    summary={};hist=Counter();heights={k:[0,None] for k in ('3f_odd','f3_compensated_even','f0','f1','psi0')};rows=[];checks=0
    for d in range(1,401):
        f=lap(d,'f3')
        if d%2:
            assert f==direct_odd(d,'f3')
            assert times(f,4*d)==list(saw(d))
            a=lap(d,'f0');b=lap(d,'f1')
            assert a==direct_odd(d,'f0') and b==direct_odd(d,'f1')
            checks+=4
            vals={'3f_odd':times(f,4),'f0':times(a,2),'f1':times(b,2)}
        else:
            assert times(f,-24*d)==list(saw(d))
            vals={'f3_compensated_even':times(f,-4),'psi0':lap(d,'psi0')}
            checks+=2
        for k,v in vals.items():
            h=max(map(abs,v))
            if h>heights[k][0]:heights[k]=[h,d]
            hist[k]+=len(v)
        rows.append({'order':d,'degree':len(f),'heights':{k:max(map(abs,v)) for k,v in vals.items()}})
    # Independent finite modular evaluator, not merely reprojecting the integral vector.
    mod_checks=0
    for d in (3,5,7,9,11,13,21,23,25,35,37,49,73,9*11,73*2):
        for p,e in ((2,3),(5,1),(13,1),(23,1),(73,1)):
            q=p**e;r=CyclotomicResidueRing(d,q)
            k=d if d%2 else d//2
            a=lap(d,'f3')
            assert list(x%q for x in a)==eval_W_lap(r,k);mod_checks+=1
            if d%2:
                assert [4*x%q for x in a]==eval_3f_odd_direct_hensel(r,p,e);mod_checks+=1
                (a0,b0),(a1,b1)=eval_5th_f0_f1_odd(r,p,e)
                assert a0==b0==[2*x%q for x in lap(d,'f0')]
                assert a1==b1==[2*x%q for x in lap(d,'f1')]
                mod_checks+=2
            else:
                assert list(x%q for x in lap(d,'psi0'))==eval_5th_psi0_even(r);mod_checks+=1
    # Cross-check previous exact primitive-37 f3 vector from an independent construction.
    try:
        old=json.loads(Path('prior_certificates/spectra.json').read_text())['alpha']
        assert tuple(old)==lap(37,'f3')
        prev=True
    except FileNotFoundError:prev=None
    out={'orders_swept':[1,400],'integer_identity_or_termination_checks':checks,'coefficients_per_family':dict(hist),'max_coefficient_heights':heights,'independent_modular_route_checks':mod_checks,'previous_f3_37_agreement':prev,'rows':rows}
    Path('cyclotomic.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k!='rows'},flush=True)
if __name__=='__main__':main()
