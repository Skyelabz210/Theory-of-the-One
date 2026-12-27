import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from fractions import Fraction
import numpy as np
import cypari2; pari=cypari2.Pari()
N=int(sys.argv[1])
def series(sigma):
    s=np.zeros(N+1,dtype=np.int64); n=0
    while True:
        base=n*(5*n+3)//2
        es=[base-j*(3*j+1)//2 for j in range(-n,n+1)]
        if min(es)>N: break
        for j in range(-n,n+1):
            e=base-j*(3*j+1)//2
            for br,ee in ((0,e),(1,e+2*n+1)):
                if ee<=N: s[ee]+=sigma(n,j,br)
        n+=1
    t=s.copy(); k=1
    while k*k<=N: t[k*k:]+=2*s[:N+1-k*k]; k+=1
    return t%4
H=[int(Fraction(str(pari.qfbhclassno(60*m+11)))) for m in range(0,N+1)]
br=lambda b: 1 if b==0 else -1
cands={'(-1)^j -br':lambda n,j,b:(-1)**j*br(b),'(-1)^n -br':lambda n,j,b:(-1)**n*br(b),'(-1)^(n+j) -br':lambda n,j,b:(-1)**(n+j)*br(b),'1 -br':lambda n,j,b:br(b),
       '(-1)^j +br':lambda n,j,b:(-1)**j,'(-1)^n +br':lambda n,j,b:(-1)**n,'(-1)^(n+j) +br':lambda n,j,b:(-1)**(n+j),'1 +br':lambda n,j,b:1}
for name,f in cands.items():
    Z=series(f)
    for sg in (1,-1):
        miss=sum(1 for m in range(N+1) if (int(Z[m])-sg*H[m])%4)
        print(f"{name:16s} vs {sg:+d}H: misses {miss}/{N+1}")
