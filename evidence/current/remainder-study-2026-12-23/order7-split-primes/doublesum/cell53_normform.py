"""Cell l=53, X=G0, Y=G1, s=-1, t=1, r=2508: D(n) = Q:G0(2809 n + 2508) + Q:G1(n+1), N = 28(n+1) - 3.
Hypothesis H (from compact norm form; Z[sqrt7] is the full ring of integers, class number 1, 53 = (9+2sqrt7)(9-2sqrt7) splits):
  D(n) = sum_{X>0, y in Z, X^2 - 7 y^2 = 2809 N, 42 y^2 < 2809 N, NOT(53|X and 53|y)} (-1)^y (X/7).
Also classifies each contributing representation alpha = X + y sqrt7 by (v_pi, v_pibar), pi = 9 + 2 sqrt7."""
import sys, os, numpy as np
from math import isqrt
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
L7=[0,1,1,-1,1,-1,-1]
G0=lift('G0'); G1=lift('G1'); l=53; r=2508
K=min((len(G0)-1-r)//(l*l)+1, len(G1)-1)
def vp(X,y,a,b):  # valuation of X+y sqrt7 at prime a+b sqrt7 of norm 53 (divide by (a+b s7) <=> multiply by conj, /53)
    v=0
    while True:
        u=X*a-7*y*b; w=y*a-X*b
        if u%53 or w%53 or (X==0 and y==0): return v
        X,y=u//53,w//53; v+=1
mis=0; nz=0; vals=Counter(); types=Counter(); cnt_rep=Counter(); ex=[]
for n in range(K):
    N=28*(n+1)-3; T=2809*N
    Dn=int(G0[2809*n+r]+G1[n+1])
    h=0; ndiv=0
    y=0
    while 42*y*y<T:
        X2=T+7*y*y; X=isqrt(X2)
        if X*X==X2:
            for yy in ((y,-y) if y else (0,)):
                if X%53==0 and yy%53==0: continue
                w=(-1 if yy%2 else 1)*L7[X%7]; h+=w; ndiv+=1
                types[(vp(X,yy,9,2),vp(X,yy,9,-2))]+=1
        y+=1
    if h!=Dn: mis+=1
    if Dn: nz+=1; vals[Dn]+=1
    cnt_rep[ndiv]+=1
    if n in (54,153,988,989): ex.append((n,N,Dn,h,ndiv))
print(f'K={K} mismatches(H vs D)={mis} nonzero D={nz} values={dict(vals)}')
print('non-53-divisible representation counts per n (count:#n):',dict(sorted(cnt_rep.items())))
print('(v_pi,v_pibar) of contributing reps:',dict(sorted(types.items())))
print('examples (n,N,D,H,#nondiv reps):',ex)
