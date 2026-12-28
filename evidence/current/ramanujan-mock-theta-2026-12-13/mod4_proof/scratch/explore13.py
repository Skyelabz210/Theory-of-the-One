import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from collections import defaultdict, Counter
import cypari2; pari=cypari2.Pari()
N=int(sys.argv[1])
Deq=[0]*(N+1); Dall=[0]*(N+1); n=1
while n*(5*n-1)//2 - n*(3*n-1)//2 <= N:
    for j in range(-n,n):
        e=n*(5*n-1)//2-j*(3*j+1)//2
        for ee in (e,e+n):
            if ee<=N:
                Dall[ee]+=1
                if (j-n)%2==0: Deq[ee]+=1
    n+=1
def eps(p): return -1 if p%60 in (7,17,43,53) else 1
def chi(p): return int(pari.kronecker(60,p))
st=defaultdict(Counter)
for m in range(1,N+1):
    f=pari.factor(60*m-1); fl=[(int(f[0][i]),int(f[1][i])) for i in range(len(f[0]))]
    sig=tuple(sorted((chi(p),eps(p),e) for p,e in fl))
    st[sig][(Dall[m],2*Deq[m]-Dall[m])]+=1
for k,v in sorted(st.items(), key=lambda kv:-sum(kv[1].values()))[:30]: print(k,dict(v))
