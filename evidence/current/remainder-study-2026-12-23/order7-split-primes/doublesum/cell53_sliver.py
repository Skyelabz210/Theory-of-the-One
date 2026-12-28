"""H3 (sliver form, l=53 cell): with w(g) = (-1)^y (X/7) for g = X + y sqrt7, N(g) = N = 28(n+1)-3,
  D(n) = sum_{g: N(g)=N} w(g) * ( [pi does not divide g] 1_{C+}((109 - 36 sqrt7) g)  -  [pibar does not divide g] 1_{C+}((116 - 39 sqrt7) g) )
  pi = 9+2sqrt7, pibar = 9-2sqrt7; 109-36sqrt7 = pibar^2; 116-39sqrt7 = pi^2 * (8-3sqrt7) (unit 8+3sqrt7, norm 1).
Reports how many g lie in exactly one of the two cones (the 'slivers') and whether D is supported there."""
import sys, os
from math import isqrt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
L7=[0,1,1,-1,1,-1,-1]
G0=lift('G0'); G1=lift('G1'); r=2508; K=1424
def div(X,y,a,b): return (X*a-7*y*b)%53==0 and (y*a-X*b)%53==0
def inC(a,b,X,y):  # (a+b s7)(X+y s7) in C+
    u=a*X+7*b*y; v=a*y+b*X; return u>7*abs(v)
mis=0; both=0; only1=0; only2=0; nzD_without_sliver=0; nsl_n=0
for n in range(K):
    N=28*(n+1)-3; Dn=int(G0[2809*n+r]+G1[n+1]); h=0; sl=0
    Y=42*isqrt(N)+42
    for y in range(-Y,Y+1):
        X2=N+7*y*y; X=isqrt(X2)
        if X*X!=X2: continue
        for x in ((X,-X) if X else (0,)):
            w=(-1 if y%2 else 1)*L7[x%7]
            c1=inC(109,-36,x,y); c2=inC(116,-39,x,y)
            t1=c1 and not div(x,y,9,2); t2=c2 and not div(x,y,9,-2)
            h+=w*(t1-t2)
            if c1 and c2: both+=1
            elif c1: only1+=1; sl+=1
            elif c2: only2+=1; sl+=1
    if h!=Dn: mis+=1
    if Dn and not sl: nzD_without_sliver+=1
    nsl_n+= (sl>0)
print(f'K={K} mismatches(H3 vs D)={mis}; reps in both cones={both}, only cone1={only1}, only cone2={only2}; n with sliver reps={nsl_n}; n with D!=0 but no sliver rep={nzD_without_sliver}')
