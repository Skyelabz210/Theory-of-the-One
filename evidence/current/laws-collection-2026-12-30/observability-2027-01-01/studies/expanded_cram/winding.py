"""Division-free live winding in an ordinary or scaled representation."""
from dataclasses import dataclass
from math import gcd
from functools import lru_cache
from pathlib import Path
import json,random
@dataclass(frozen=True)
class WindingPlan:
    m:int
    a:int
    g:int
    h:int
    inv:int
    decode_inverse:object
    def scaled(self,r,s):
        if not(0<=r<self.m and 0<=s<self.a):raise ValueError('range')
        if (s-r)%self.g:raise ValueError('phase lock')
        return (s-r)*self.inv%self.a
    def reduced(self,r,s):
        v=self.scaled(r,s)
        if self.decode_inverse is None:raise ValueError('scaled winding requires its declared representation')
        return v*self.decode_inverse%self.h
@lru_cache(maxsize=None)
def compile_winding(m,a):
    if m<1 or a<1:raise ValueError('modulus')
    g=gcd(m,a);h=a//g
    # All quotients/inversion occur at plan compilation.
    inv=pow(m//g,-1,h)
    d=pow(g,-1,h) if gcd(g,h)==1 else None
    return WindingPlan(m,a,g,h,inv,d)
def main():
    pairs=((6,13),(11,23),(36,73),(36,37),(30030,30031),(30030,13432),(30030,10800),(30030,11960),(30030,37960),(1332,2920),(11960,37960),(365,584))
    ps=[compile_winding(m,a) for m,a in pairs]
    for m,a in pairs[:3]:assert compile_winding(m,a).inv==-2%a
    assert compile_winding(36,37).inv==36 and compile_winding(30030,30031).inv==30030
    rng=random.Random(73);count=0;scaled_only=0
    for x in list(range(-55000,55001))+[(-1)**k*rng.getrandbits(4096) for k in range(1000)]:
        for w in ps:
            k,r=divmod(x,w.m);s=x%w.a
            assert w.scaled(r,s)==w.g*(k%w.h)
            if w.decode_inverse is not None:assert w.reduced(r,s)==k%w.h
            else:scaled_only+=1
            count+=1
    gate=[]
    for w in ps:
        # Number of compatible s for every r is exactly h. No dependence on r.
        for r in range(min(w.g,1000)):
            assert sum((s-r)%w.g==0 for s in range(w.a))==w.h
        gate.append({'base':w.m,'anchor':w.a,'g':w.g,'h':w.h,'scaled_only':w.decode_inverse is None})
    out={'winding_checks':count,'scaled_without_reduced_division':scaled_only,'gates':gate}
    Path('winding.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
if __name__=='__main__':main()
