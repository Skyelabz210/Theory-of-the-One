import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
M=300
def ds(a,b,c,e,f,L1,L0,sg,eps):
    out=[0]*(M+1); n=0
    while True:
        base=(a*n*n+b*n)//2+c
        if base-(e*n*n+abs(f)*n)//2>M+10 and n>3: break
        for j in range(-n,n+1):
            ex=base-(e*j*j+f*j)//2
            s=(-1)**(j%2) * ((-1)**(n%2) if sg else 1)
            if 0<=ex<=M: out[ex]+=s
            e2=ex+L1*n+L0
            if 0<=e2<=M: out[e2]-=eps*s
        n+=1
        if n>200: break
    return out
T={k:lift(k)[:M+1].tolist() for k in ('G0','G1','G2')}
for a,b,c,e,f,L1,L0,sg,eps in itertools.product([7,14],range(-8,9),range(0,3),[2,1,3],[0,1,-1],range(0,9),range(0,6),[0,1],[1,-1]):
    if (a+b)%2 or (e+f)%2: continue
    if e==2 and f!=0: continue
    B=ds(a,b,c,e,f,L1,L0,sg,eps)
    for k,A in T.items():
        if A==B: print(k,dict(a=a,b=b,c=c,e=e,f=f,L1=L1,L0=L0,sg=sg,eps=eps))
