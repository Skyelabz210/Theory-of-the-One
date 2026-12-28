import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
from math import isqrt
import numpy as np
C={'G0':1,'G1':-3,'G2':9}; names=['G0','G1','G2']
A={x:lift(x) for x in names}; L=len(A['G0'])
def factor(N):
    f={};p=2
    while p*p<=N:
        while N%p==0: f[p]=f.get(p,0)+1; N//=p
        p+=1
    if N>1: f[N]=f.get(N,0)+1
    return f
def sp(N,l):
    s=1
    for p,e in factor(N).items():
        if p not in (2,7) and p!=l and leg(7,p)==1: s*=p**e
    return s
nonsq=0; tot=0; ex=[]
mus={}
for l in [l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==1]:
    l2=l*l
    for X in names:
        for Y in names:
            r=l2*(1+D[Y])-D[X]
            if r.denominator!=1: continue
            r=int(r); K=min((L-1-r)//l2+1, L-1); n=np.arange(K)
            a=A[X][l2*n+r]; b=A[Y][n+1]; N=28*(n+1)+C[Y]
            for k in np.nonzero(((N%l)!=0)&((a!=0)|(b!=0)))[0]:
                Nk=int(N[k])
                if sp(Nk,l)==1:
                    tot+=1
                    if isqrt(Nk)**2!=Nk: nonsq+=1; ex.append((l,X,Y,Nk))
                    if (l,X,Y) not in mus: mus[(l,X,Y)]=(Nk,int(a[k]),int(b[k]))
print('split-part-1 off-locus support points:',tot,' non-square among them:',nonsq, ex[:5])
print('base point (smallest such N, a, b) per l for the G0-row pair:')
print([(l,X+'<-'+Y,v) for (l,X,Y),v in mus.items() if X=='G0'])
