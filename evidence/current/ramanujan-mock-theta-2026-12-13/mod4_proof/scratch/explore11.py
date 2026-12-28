import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from fractions import Fraction
from collections import defaultdict, Counter
import numpy as np
import cypari2; pari=cypari2.Pari()
N=int(sys.argv[1])
def series(sigma):
    s=np.zeros(N+1,dtype=np.int64); n=1
    while True:
        base=n*(5*n-1)//2
        if base-(n*(3*n-1)//2) > N and base-((n-1)*(3*(n-1)+1)//2)>N: break
        for j in range(-n,n):
            e=base-j*(3*j+1)//2
            for br,ee in ((0,e),(1,e+n)):
                if ee<=N: s[ee]+=sigma(n,j,br)
        n+=1
    t=s.copy(); k=1
    while k*k<=N: t[k*k:]+=2*s[:N+1-k*k]; k+=1
    return t%4
def eps(p): return -1 if p%60 in (7,17,43,53) else 1
def chi(p): return int(pari.kronecker(60,p))
H=[0]+[int(Fraction(str(pari.qfbhclassno(60*m-1)))) for m in range(1,N+1)]
sig=[None]
for m in range(1,N+1):
    f=pari.factor(60*m-1); fl=[(int(f[0][i]),int(f[1][i])) for i in range(len(f[0]))]
    sig.append((tuple(sorted((chi(p),eps(p),e%4) for p,e in fl if e%2)),tuple(sorted((chi(p),eps(p),e%4) for p,e in fl if e%2==0))))
cands={
 'psi0 (-1)^j, -branch': lambda n,j,b: (-1)**j*(1 if b==0 else -1),
 '(-1)^j, +branch': lambda n,j,b: (-1)**j,
 '(-1)^n, -branch': lambda n,j,b: (-1)**n*(1 if b==0 else -1),
 '(-1)^n, +branch': lambda n,j,b: (-1)**n,
 '(-1)^(n+j), -branch': lambda n,j,b: (-1)**(n+j)*(1 if b==0 else -1),
 '(-1)^(n+j), +branch': lambda n,j,b: (-1)**(n+j),
 '1, -branch': lambda n,j,b: (1 if b==0 else -1),
 '1, +branch': lambda n,j,b: 1,
}
for name,f in cands.items():
    Z=series(f)
    for sgn in (1,-1):
        st=defaultdict(Counter)
        for m in range(1,N+1): st[sig[m]][int((Z[m]-sgn*H[m])%4)]+=1
        det=sum(1 for v in st.values() if len(v)==1); tot=len(st)
        big=sum(sum(v.values()) for v in st.values() if len(v)>1)
        print(f"{name:28s} sign {sgn:+d}: types deterministic {det}/{tot}; m in mixed types {big}")
print("---- table for (-1)^n, -branch")
Z=series(cands['(-1)^n, -branch'])
for sgn in (1,-1):
    st=defaultdict(Counter)
    for m in range(1,N+1): st[sig[m]][int((Z[m]-sgn*H[m])%4)]+=1
    print("sign",sgn, sum(1 for v in st.values() if list(v.keys())==[0]), "types with difference 0")
    for k,v in sorted(st.items(), key=lambda kv:-sum(kv[1].values())): print("  ",k,dict(v))
