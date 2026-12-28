import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from fractions import Fraction
from qseries import theta4, mul, inverse, neg_q, shift, one
import mock
N=300
def partner0():
    s=[0]*(N+1); n=1
    while n*(5*n-1)//2 - n*(3*n-1)//2 <= N:
        for j in range(-n,n):
            e=n*(5*n-1)//2-j*(3*j+1)//2; sg=(-1)**n
            if e<=N: s[e]+=sg
            if e+n<=N: s[e+n]-=sg
        n+=1
    return mul(inverse(theta4(N)),s)
P=partner0()
names=['f0','f1','phi0','phi1','psi0','psi1','chi0','chi1','F0','F1']
basis=[('1',one(N))]
for nm in names:
    if not hasattr(mock,nm): continue
    f=getattr(mock,nm)(N)
    for tag,g in (('q',f),('-q',neg_q(f))):
        basis.append((nm+'('+tag+')',g))
        basis.append(('q*'+nm+'('+tag+')',shift(g,1)))
print(len(basis),"basis series")
# solve least: rows m=0..R, exact Gaussian elimination over Q
R=len(basis)+40
A=[[Fraction(b[1][m]) for b in basis]+[Fraction(P[m])] for m in range(R)]
ncol=len(basis); piv=[]; r=0
for col in range(ncol):
    pr=next((i for i in range(r,R) if A[i][col]!=0),None)
    if pr is None: continue
    A[r],A[pr]=A[pr],A[r]
    pv=A[r][col]; A[r]=[x/pv for x in A[r]]
    for i in range(R):
        if i!=r and A[i][col]!=0:
            fct=A[i][col]; A[i]=[a-fct*b for a,b in zip(A[i],A[r])]
    piv.append(col); r+=1
consistent=all(A[i][-1]==0 for i in range(r,R))
print("consistent:",consistent)
if consistent:
    sol={basis[c][0]:A[i][-1] for i,c in enumerate(piv) if A[i][-1]!=0}
    print(sol)
