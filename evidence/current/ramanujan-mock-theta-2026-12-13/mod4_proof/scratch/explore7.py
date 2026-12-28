import os, sys; from math import isqrt; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from hecke import S0
import cypari2; pari = cypari2.Pari()
from collections import Counter, defaultdict
N=int(sys.argv[1])
s=S0(N)
def T(n): return int(sum(int(pari.kronecker(60,d)) for d in pari.divisors(n)))
D=[0]+[T(60*m-1)//2 for m in range(1,N+1)]
E=[sum(D[m-k*k]*(1 if k==0 else 2) for k in range(0,isqrt(m)+1)) for m in range(N+1)]
def fac(n): f=pari.factor(n); return [(int(f[0][i]),int(f[1][i])) for i in range(len(f[0]))]
def eps(p): return -1 if p%60 in (7,17,43,53) else 1
def chi(p): return int(pari.kronecker(60,p))
stY=defaultdict(Counter); stX=defaultdict(Counter)
for m in range(1,N+1):
    M=60*m-1; f=fac(M); H=int(pari.qfbhclassno(M))
    odd=[(p,e) for p,e in f if e%2]
    sig=(tuple(sorted((chi(p),eps(p),e%4) for p,e in odd)), tuple(sorted((chi(p),eps(p),e%4) for p,e in f if e%2==0)))
    if (E[m]+H)%2: stY[sig]['oddsum']+=1
    else: stY[sig][((E[m]+H)//2)%2]+=1
    stX[sig][(D[m]-s[m])//2%2]+=1
print("Y=(E+H)/2 mod 2 by type")
for k,v in sorted(stY.items(), key=lambda kv:-sum(kv[1].values()))[:14]: print(k, dict(v))
print("X=(D-s)/2 mod 2 by type")
for k,v in sorted(stX.items(), key=lambda kv:-sum(kv[1].values()))[:14]: print(k, dict(v))
