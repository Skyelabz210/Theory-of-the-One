import os, sys; from math import isqrt; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from hecke import S0
from mock import psi0
import cypari2; pari = cypari2.Pari()
N=int(sys.argv[1])
s=S0(N); c=psi0(N)
def T(n): return int(sum(int(pari.kronecker(60,d)) for d in pari.divisors(n)))
D=[0]+[T(60*m-1)//2 for m in range(1,N+1)]
E=[sum(D[m-k*k]*(1 if k==0 else 2) for k in range(0,isqrt(m)+1)) for m in range(N+1)]
def fac(n): f=pari.factor(n); return [(int(f[0][i]),int(f[1][i])) for i in range(len(f[0]))]
for m in range(1,N+1):
    M=60*m-1; f=fac(M)
    if len(f)==2 and all(e==1 for _,e in f):
        p1,p2=f[0][0],f[1][0]
        print(m,M,(p1%60,p2%60),"chi",int(pari.kronecker(60,p1)),"leg",int(pari.kronecker(p1,p2)),int(pari.kronecker(p2,p1)),"c%4",c[m]%4,"s",s[m],"D",D[m],"E%4",E[m]%4,"H%4",int(pari.qfbhclassno(M))%4)
