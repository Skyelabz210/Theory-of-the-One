# H2: off-locus, classify N by its split part s(N) = product of p^e || N over primes p with (7/p)=+1, p != l.
# Exact integer factorisation by trial division with a sieve of smallest prime factors.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
from fractions import Fraction as Fr
from collections import Counter
import numpy as np
C={'G0':1,'G1':-3,'G2':9}; names=['G0','G1','G2']
A={x:lift(x) for x in names}; L=len(A['G0'])
MAXN=28*L+10
spf=np.zeros(MAXN+1,dtype=np.int32)
# sieve smallest prime factor
spf[:]=0
for p in range(2,int(MAXN**.5)+1):
    if spf[p]==0:
        blk=spf[p*p::p]; m=(blk==0); blk[m]=p; spf[p*p::p]=blk
def factor(N):
    f={}
    while N>1:
        p=int(spf[N]) or N
        f[p]=f.get(p,0)+1; N//=p
    return f
SPL={}
def splitpart(N,l):
    s=1
    for p,e in factor(N).items():
        if p not in (2,7) and p!=l and leg(7,p)==1: s*=p**e
    return s
res=[]
for l in [l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==1]:
    l2=l*l; out=[]
    for X in names:
        for Y in names:
            r=l2*(1+D[Y])-D[X]
            if r.denominator!=1: continue
            r=int(r); K=min((L-1-r)//l2+1, L-1); n=np.arange(K)
            a=A[X][l2*n+r]; b=A[Y][n+1]; N=28*(n+1)+C[Y]
            c1=Counter(); c2=Counter()
            for k in np.nonzero(((N%l)!=0)&((a!=0)|(b!=0)))[0]:
                Nk=int(N[k]); sp=splitpart(Nk,l)
                q=str(Fr(int(a[k]),int(b[k]))) if b[k]!=0 else f'a={int(a[k])},b=0'
                (c1 if sp==1 else c2)[q]+=1
            out.append((X,Y,dict(c1),sum(c2.values())))
    res.append((l,out))
    print(l, ' | '.join(f"{X}<-{Y} splitpart=1: {c1} (others: {m} pts)" for X,Y,c1,m in out))
