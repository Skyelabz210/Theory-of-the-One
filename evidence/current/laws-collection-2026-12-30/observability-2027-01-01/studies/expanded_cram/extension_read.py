"""The exceptional nonsplit characteristic of the 37th-root f3 spectrum."""
from math import gcd
from collections import Counter
from pathlib import Path
import json
from spectra import alpha
def main():
    p=135049
    d=next(d for d in range(2,p) if pow(d,(p-1)//2,p)==p-1)
    def operations(m):
        def add(a,b):return ((a[0]+b[0])%m,(a[1]+b[1])%m)
        def mul(a,b):return ((a[0]*b[0]+d*a[1]*b[1])%m,(a[0]*b[1]+a[1]*b[0])%m)
        def power(a,k):
            r=(1,0)
            while k:
                if k&1:r=mul(r,a)
                a=mul(a,a);k>>=1
            return r
        def inv(a):
            t=pow((a[0]*a[0]-d*a[1]*a[1])%m,-1,m)
            return (a[0]*t%m,-a[1]*t%m)
        return add,mul,power,inv
    a=alpha()
    add,mul,power,inv=operations(p)
    z=next(z for b in range(1,p) if (z:=power((b,1),(p*p-1)//37))!=(1,0))
    assert power(z,37)==(1,0) and z[1]!=0
    def spectrum(z,m):
        add,mul,power,inv=operations(m)
        def eval_at(q):
            v=(0,0)
            for x in reversed(a):v=add(mul(v,q),(x,0))
            v=mul(v,(4*pow(3,-1,m)%m,0))
            # independent rational finite block
            s=(1,0);u=(1,0)
            for k in range(1,37):
                iv=inv(add((1,0),power(q,k)))
                u=mul(u,mul(iv,iv));s=add(s,mul(power(q,k*k),u))
            assert v==mul(s,(4*pow(3,-1,m)%m,0))
            return v
        vals=[eval_at(power(z,j)) for j in range(1,37)]
        return len(set(vals)),sorted(Counter(vals).values(),reverse=True)
    n,c=spectrum(z,p)
    add2,mul2,pow2,inv2=operations(p*p)
    e=pow2(z,37);defect=((e[0]-1)//p,e[1]//p)
    correction=mul(defect,inv(mul((37,0),power(z,36))))
    lift=tuple((x-p*y)%(p*p) for x,y in zip(z,correction))
    assert pow2(lift,37)==(1,0)
    k,_=spectrum(lift,p*p)
    assert n==35 and k==36
    out={'prime':p,'nonresidue':d,'root':z,'rank':n,'partition':c,'lift':lift,'rank_at_p2':k}
    Path('extension.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
if __name__=='__main__':main()
