import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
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
tot_bad=0
for l in [l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==1]:
    l2=l*l; row=[]
    for X in names:
        for Y in names:
            r=l2*(1+D[Y])-D[X]
            if r.denominator!=1: continue
            r=int(r); K=min((L-1-r)//l2+1, L-1); n=np.arange(K)
            a=A[X][l2*n+r]; b=A[Y][n+1]; N=28*(n+1)+C[Y]; off=(N%l)!=0
            # mu from the splitpart=1 points (exact): take the first such point with b != 0
            mu=None; bad=0; cnt1=0
            for k in np.nonzero(off&((a!=0)|(b!=0)))[0]:
                if sp(int(N[k]),l)==1:
                    cnt1+=1
                    if b[k]==0 or (mu is not None and a[k]!=mu*b[k]) or (a[k]%b[k]!=0): bad+=1; continue
                    if mu is None: mu=int(a[k]//b[k])
            Dv=a-mu*b
            offnz=[int(k) for k in np.nonzero(Dv)[0] if N[k]%l!=0]
            nsp1=sum(1 for k in offnz if sp(int(N[k]),l)==1)
            tot_bad+=bad+nsp1
            row.append(f"{X}<-{Y} mu={mu:+d} sp1pts={cnt1} viol={bad} | D_mu: K={K} nz={int(np.count_nonzero(Dv))} off={len(offnz)} off&sp=1:{nsp1}")
    print(l,' || '.join(row))
print('TOTAL violations of H2 (split-part-1 off-locus points with a != mu*b):',tot_bad)
# l=53 detail
l=53; l2=l*l; a=A['G0'][l2*np.arange(1424)+2508]; b=A['G1'][np.arange(1424)+1]; N=28*(np.arange(1424)+1)-3
Dv=a+b
print('l=53 off-locus nonzero D (n,N,D,factorisation of N):')
print([(int(k),int(N[k]),int(Dv[k]),factor(int(N[k]))) for k in np.nonzero(Dv)[0] if N[k]%53!=0])
