import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from hecke import S0
from mock import psi0
import cypari2; pari = cypari2.Pari()
N=3000
s = S0(N); c = psi0(N)
def fac(n): return [(int(p),int(e)) for p,e in zip(*[list(x) for x in pari.factor(n)])] if n>1 else []
def chi(p): return int(pari.kronecker(60,p))
for m in range(1,120):
    M=60*m-1; f=fac(M)
    T=1
    for p,e in f: T*= (e+1) if chi(p)==1 else (1 if e%2==0 else 0)
    H=pari.qfbhclassno(M)
    print(m, M, f, "chi",[chi(p) for p,_ in f], "mod60",[p%60 for p,_ in f], "s",s[m],"c",c[m],"T/2",T//2, "H",H)
