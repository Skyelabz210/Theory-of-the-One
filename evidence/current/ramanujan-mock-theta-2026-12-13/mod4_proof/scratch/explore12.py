import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from fractions import Fraction
import cypari2; pari=cypari2.Pari()
from qseries import theta4, mul, inverse, neg_q
import mock
N=400
s=[0]*(N+1); n=1
while n*(5*n-1)//2 - n*(3*n-1)//2 <= N:
    for j in range(-n,n):
        e=n*(5*n-1)//2-j*(3*j+1)//2; sg=(-1)**n
        if e<=N: s[e]+=sg
        if e+n<=N: s[e+n]-=sg
    n+=1
Psi=mul(inverse(theta4(N)),s)
H=[None]+[Fraction(str(pari.qfbhclassno(60*m-1))) for m in range(1,N+1)]
print("Psi:",Psi[:25])
print("H(60m-1):",[int(h) for h in H[1:25]])
print("Psi-H:",[Psi[m]-int(H[m]) for m in range(1,25)])
print("(Psi-H)/4 integral to N:", all((Psi[m]-int(H[m]))%4==0 for m in range(1,N+1)))
names=[x for x in dir(mock) if not x.startswith('_') and callable(getattr(mock,x))]
for nm in names:
    try: f=getattr(mock,nm)(N)
    except Exception as e: continue
    for tag,g in (("q",f),("-q",neg_q(f))):
        for sh in range(-3,4):
            ok=True
            for m in range(5,N-5):
                if m+sh<0 or m+sh>N: continue
                if (Psi[m]-g[m+sh])%2!=0 and False: pass
            if all(Psi[m]==g[m+sh] for m in range(5,N-5) if 0<=m+sh<=N): print("Psi equals",nm,tag,"shift",sh)
            if all(Psi[m]==-g[m+sh] for m in range(5,N-5) if 0<=m+sh<=N): print("Psi equals -",nm,tag,"shift",sh)
