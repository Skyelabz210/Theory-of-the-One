import os, sys; from math import isqrt; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from hecke import S0
from mock import psi0
import cypari2; pari = cypari2.Pari()
from fractions import Fraction
N=int(sys.argv[1])
s=S0(N); c=psi0(N)
def T(n):
    return int(sum(int(pari.kronecker(60,d)) for d in pari.divisors(n)))
D=[0]+[T(60*m-1)//2 for m in range(1,N+1)]
E=[sum(D[m-k*k]*(1 if k==0 else 2) for k in range(0,isqrt(m)+1)) for m in range(N+1)]
X=[(D[m]-s[m])//2 for m in range(N+1)]
assert all((c[m]-(2*X[m]-E[m]))%4==0 for m in range(1,N+1)), "c == 2X - E mod 4 fails"
print("c == 2X - E (mod 4): ok to", N)
def H(n): return Fraction(str(pari.qfbhclassno(n)))
for d in [1,3,4,5,12,15,20,60]:
    for sgn in (1,-1):
        ok=sum(1 for m in range(1,N+1) if H(d*(60*m-1)).denominator==1 and (E[m]-sgn*int(H(d*(60*m-1))))%4==0)
        print("E == %+d*H(%d M) mod4: %d/%d"%(sgn,d,ok,N))
