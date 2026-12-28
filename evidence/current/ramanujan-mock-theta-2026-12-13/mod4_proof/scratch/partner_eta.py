import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from fractions import Fraction
from qseries import mul, inverse, neg_q, shift, one, div_1pm, mul_1pm
import mock
N=240
def num(which):
    s=[0]*(N+1)
    if which==0:
        n=1
        while n*(5*n-1)//2 - n*(3*n-1)//2 <= N:
            for j in range(-n,n):
                e=n*(5*n-1)//2-j*(3*j+1)//2; sg=(-1)**n
                if e<=N: s[e]+=sg
                if e+n<=N: s[e+n]-=sg
            n+=1
    else:
        n=0
        while n*(5*n+3)//2 - n*(3*n-1)//2 <= N+10 and n<200:
            for j in range(-n,n+1):
                e=n*(5*n+3)//2-j*(3*j+1)//2; sg=(-1)**n
                if 0<=e<=N: s[e]+=sg
                if 0<=e+2*n+1<=N: s[e+2*n+1]+=sg
            n+=1
    return s
def eta_exponents(f):
    v=next(i for i,x in enumerate(f) if x)
    c=f[v]
    if c not in (1,-1): return v,c,None
    g=[x*c for x in f[v:]]
    M=len(g)-1
    gi=inverse(g)
    d=[i*g[i] for i in range(M+1)]
    b=mul(d,gi)  # q f'/f
    a=[0]*(M+1)
    for n in range(1,M+1):
        t=-b[n]-sum(dd*a[dd] for dd in range(1,n) if n%dd==0)
        if t%n: return v,c,None
        a[n]=t//n
    return v,c,a[1:]
names=['f0','f1','phi0','phi1','psi0','psi1','chi0','chi1','F0','F1']
for which in (0,1):
    P=num(which)
    for nm in names:
        f=getattr(mock,nm)(N)
        for tag,g in (('q',f),('-q',neg_q(f))):
            v0=next(i for i,x in enumerate(g) if x)
            gg=g[v0:]+[0]*v0
            q=mul(P,inverse(gg)) if gg[0] in (1,-1) else None
            if q is None: continue
            v,c,a=eta_exponents(q)
            if a is None: continue
            a=a[:150]
            for per in range(1,121):
                if all(a[i]==a[i%per] for i in range(len(a))):
                    print("partner",which,"=",nm,tag,"* q^",v,"(shift",v0,") * eta with period",per,"exps",a[:per]); break
