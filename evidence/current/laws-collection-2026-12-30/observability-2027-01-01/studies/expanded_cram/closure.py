"""Bounded exact closure search for H(H+1)=c^3+1."""
from math import isqrt
from pathlib import Path
import json
# Every c satisfying the equation must survive all square tests.
N=100000000
P=(2,3,5,7,11,13,17,19)
wheel=[0];m=1
for p in P:
    squares={x*x%p for x in range(p)}
    allowed={x for x in range(p) if (4*x**3+5)%p in squares}
    if p==2:allowed={1} # if c is even then 4c^3+5=5 mod 8
    wheel=sorted(x+m*k for k in range(p) for x in wheel if (x+m*k)%p in allowed)
    m*=p
out=[];tested=0
for base in range(0,N+1,m):
    for x in wheel:
        c=base+x
        if not 1<=c<=N:continue
        tested+=1;v=4*c**3+5;y=isqrt(v)
        if y*y==v and y%2:out.append(((y-1)//2,c))
assert out==[(1,1),(36,11)]
r={'c_bound':N,'tested_after_certified_square_filters':tested,'wheel_modulus':m,'wheel_residue_count':len(wheel),'solutions':out}
print(r);Path('closure.json').write_text(json.dumps(r,indent=2)+'\n')
