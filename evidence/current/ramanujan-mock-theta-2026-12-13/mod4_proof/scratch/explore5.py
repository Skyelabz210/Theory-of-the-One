import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from hecke import S0
from mock import psi0
import cypari2; pari = cypari2.Pari()
from collections import Counter, defaultdict
N=int(sys.argv[1])
c=psi0(N)
def fac(n): f=pari.factor(n); return [(int(f[0][i]),int(f[1][i])) for i in range(len(f[0]))]
def eps(p): return -1 if p%60 in (7,17,43,53) else 1
def chi(p): return int(pari.kronecker(60,p))
stats=defaultdict(Counter)
for m in range(1,N+1):
    M=60*m-1; f=fac(M); H=int(pari.qfbhclassno(M))
    assert (c[m]-H)%2==0
    G=((c[m]-H)//2)%2
    odd=[(p,e) for p,e in f if e%2]
    # signature: per odd-exponent prime: (chi, eps, e mod 4)
    sig=tuple(sorted((chi(p),eps(p),e%4) for p,e in odd))
    # also even-exponent primes signature
    sig2=tuple(sorted((chi(p),eps(p),e%4) for p,e in f if e%2==0))
    stats[(sig,sig2)][G]+=1
for k,v in sorted(stats.items(), key=lambda kv:-sum(kv[1].values())):
    print(k, dict(v))
