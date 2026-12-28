import os, sys; from math import isqrt; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
import cypari2; pari = cypari2.Pari()
N=int(sys.argv[1])
def T(n): return int(sum(int(pari.kronecker(60,d)) for d in pari.divisors(n)))
D=[0]+[T(60*m-1)//2 for m in range(1,N+1)]
E=[sum(D[m-k*k]*(1 if k==0 else 2) for k in range(0,isqrt(m)+1)) for m in range(N+1)]
for m in range(1,N+1):
    M=60*m-1
    print(m,M,"E",E[m],"H",pari.qfbhclassno(M),"H15",pari.qfbhclassno(15*M),"H60M",pari.qfbhclassno(60*M), "h(-4*15M)", pari.qfbclassno(-60*M), "h(-15M)", pari.qfbclassno(-15*M) if (-15*M)%4 in (0,1) else '-')
