import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
import cypari2; pari=cypari2.Pari(); pari.allocatemem(2*10**9)
from fast_mod4 import c_mod4
from collections import defaultdict, Counter
N=int(sys.argv[1]); c=c_mod4(N,0)
res={d:defaultdict(Counter) for d in (1,3,5,15)}
for m in range(1,N+1):
    M=60*m-1
    if not pari.issquarefree(M): continue
    cm=int(c[m]); cls='odd' if cm%2 else cm
    for d in (1,3,5,15):
        D=pari.coredisc(d*M)
        hplus=int(pari.qfbclassno(D))  # wide? qfbclassno gives narrow (forms) class number for D>0
        t=len(pari.factor(D)[0])
        v=0; h=hplus
        while h%2==0: h//=2; v+=1
        res[d][cls][v-(t-1)]+=1
for d in res:
    print("d",d, {k:dict(v) for k,v in res[d].items()})
