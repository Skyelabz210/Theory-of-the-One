import sys, os
from math import isqrt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
from collections import Counter
L7=[0,1,1,-1,1,-1,-1]; G0=lift('G0'); G1=lift('G1'); r=2508; K=1424
def inC(a,b,X,y): u=a*X+7*b*y; v=a*y+b*X; return u>7*abs(v)
C=Counter()
for n in range(K):
    N=28*(n+1)-3; Dn=int(G0[2809*n+r]+G1[n+1]); sl=0; slsum=0
    for y in range(-(42*isqrt(N)+42),42*isqrt(N)+43):
        X2=N+7*y*y; X=isqrt(X2)
        if X*X!=X2: continue
        for x in (X,-X):
            c1=inC(109,-36,x,y); c2=inC(116,-39,x,y)
            if c1!=c2: sl+=1; slsum+=(-1 if y%2 else 1)*L7[x%7]*(c1-c2)
    C[('on' if N%53==0 else 'off', 'D!=0' if Dn else 'D=0', 'sliver' if sl else 'nosliver', 'D==slivsum' if Dn==slsum else 'D!=slivsum')]+=1
for k,v in sorted(C.items()): print(k,v)
