import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
M=3000
def ds(a,b,c,L1,L0):
    # sum_{n>=0} sum_{|j|<=n} (-1)^j q^{(a n^2 + b n)/2 + c - j^2} (1 - q^{L1 n + L0})
    out=[0]*(M+1)
    n=0
    while True:
        base=(a*n*n+b*n)//2+c
        if base-n*n>M: break
        for j in range(-n,n+1):
            e=base-j*j; s=-1 if j%2 else 1
            if 0<=e<=M: out[e]+=s
            e2=e+L1*n+L0
            if 0<=e2<=M: out[e2]-=s
        n+=1
    return out
cands={'G0':(7,1,0,6,3),'G1':(7,5,1,2,1),'G2':(7,3,0,4,2)}
for k,v in cands.items():
    A=lift(k)[:M+1].tolist(); B=ds(*v)
    print(k,v,'first',A[:12],'mism',sum(1 for x,y in zip(A,B) if x!=y))
