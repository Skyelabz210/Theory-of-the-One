import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
from fractions import Fraction as Fr
from collections import Counter
import numpy as np
C={'G0':1,'G1':-3,'G2':9}; names=['G0','G1','G2']
A={x:lift(x) for x in names}; L=len(A['G0'])
for l in [l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==1]:
    l2=l*l; line=[]
    for X in names:
        for Y in names:
            r=l2*(1+D[Y])-D[X]
            if r.denominator!=1: continue
            r=int(r); K=min((L-1-r)//l2+1, L-1); n=np.arange(K)
            a=A[X][l2*n+r]; b=A[Y][n+1]; N=28*(n+1)+C[Y]
            off=(N%l)!=0
            rc=Counter(); z=0
            for k in np.nonzero(off&((a!=0)|(b!=0)))[0]:
                if b[k]==0: z+=1
                else: rc[Fr(int(a[k]),int(b[k]))]+=1
            top=', '.join(f'{str(q)}:{c}' for q,c in rc.most_common(4))
            line.append(f"{X}<-{Y} [b=0,a!=0:{z}] {top}")
    print(l, l%28, (l*l)%28, ' | '.join(line))
