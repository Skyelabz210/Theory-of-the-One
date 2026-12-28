"""Independent enumeration over beta (norm N), not over alpha:
  H2: D(n) = 2 * sum_{beta = X + y sqrt7, N(beta) = N, pibar does not divide beta, pi^2 beta in C+} (-1)^y (X/7)
  pi = 9 + 2 sqrt7 (norm 53), pi^2 = 109 + 36 sqrt7, C+ = {a + b sqrt7 : a > 7|b|}.  N = 28(n+1) - 3."""
import sys, os
from math import isqrt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
L7=[0,1,1,-1,1,-1,-1]
G0=lift('G0'); G1=lift('G1'); r=2508; K=1424
def div(X,y,a,b): return (X*a-7*y*b)%53==0 and (y*a-X*b)%53==0   # (a+b s7) | (X+y s7) ?
mis=0; maxy=0; nzc=0
for n in range(K):
    N=28*(n+1)-3; Dn=int(G0[2809*n+r]+G1[n+1]); h=0
    Y=42*isqrt(N)+42
    for y in range(-Y,Y+1):
        X2=N+7*y*y; X=isqrt(X2)
        if X*X!=X2: continue
        for x in ((X,-X) if X else (0,)):
            if div(x,y,9,-2): continue
            a=109*x+252*y; b=36*x+109*y
            if a>7*abs(b):
                h+=2*(-1 if y%2 else 1)*L7[x%7]; maxy=max(maxy,abs(y))
    if h!=Dn: mis+=1
    nzc+= (Dn!=0)
print(f'K={K} mismatches(H2 vs D)={mis} nonzeroD={nzc} max|y| used={maxy} (search bound 42*sqrt(N)+42)')
