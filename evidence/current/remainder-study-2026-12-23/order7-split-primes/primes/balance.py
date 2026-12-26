# For each split l: generator pi = x + y sqrt7 of a prime above l, norm x^2-7y^2 = +l or -l (exact integer search),
# balance b_l = frac( log|pi/pibar| / (2 log eps) ), eps = 8+3sqrt7 (floats ONLY for this display quantity).
# Also: dominant exact ratio a/b off-locus (pair G-row with t=1) and its share, re-read from data exactly.
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
from fractions import Fraction as Fr
from collections import Counter
import numpy as np
C={'G0':1,'G1':-3,'G2':9}; names=['G0','G1','G2']
A={x:lift(x) for x in names}; L=len(A['G0'])
le=math.log(8+3*math.sqrt(7))
for l in [l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==1]:
    gen=None
    for y in range(0,200):
        for sg in (1,-1):
            v=sg*l+7*y*y
            if v>=0:
                x=math.isqrt(v)
                if x*x==v: gen=(x,y,sg); break
        if gen: break
    x,y,sg=gen; assert x*x-7*y*y==sg*l
    bal=(math.log(abs((x+y*math.sqrt(7))/(x-y*math.sqrt(7))))/(2*le))%1.0
    bal=min(bal,1-bal)
    shares=[]
    for X in names:
        for Y in names:
            r=l*l*(1+D[Y])-D[X]
            if r.denominator!=1: continue
            r=int(r); K=min((L-1-r)//(l*l)+1, L-1); n=np.arange(K)
            a=A[X][l*l*n+r]; b=A[Y][n+1]; N=28*(n+1)+C[Y]; off=(N%l)!=0
            idx=np.nonzero(off&((a!=0)|(b!=0)))[0]
            rc=Counter(Fr(int(a[k]),int(b[k])) if b[k]!=0 else 'b0' for k in idx)
            q,c=max(((q,c) for q,c in rc.items() if q!='b0'),key=lambda t:t[1])
            shares.append(f"{X}<-{Y}:mu={q} share={c}/{len(idx)}")
    print(l, 'norm sign %+d'%sg, 'pi=%d+%dsqrt7'%(x,y), 'balance(float)=%.3f'%bal, ' '.join(shares))
