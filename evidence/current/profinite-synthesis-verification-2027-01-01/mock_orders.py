"""Exact root-order classification of the 17 direct series in repo mock.py.
The finite fields are independent offline witnesses for the algebraic term identities,
not the Safe Basis registers and not a numerical radial-limit computation.
"""
from math import gcd,isqrt
from fractions import Fraction as Q
from collections import Counter
import json
M=30030
def prime(n):return n>1 and all(n%i for i in range(2,isqrt(n)+1))
def factor(n):
    ans=[]
    for p in range(2,isqrt(n)+1):
        if n%p==0:
            ans.append(p)
            while n%p==0:n//=p
    return ans+([n] if n>1 else [])
def generator(p):
    ds=factor(p-1)
    return next(g for g in range(2,p) if all(pow(g,(p-1)//d,p)!=1 for d in ds))
fields=[]
for k in range(1,100):
    p=k*M+1
    if prime(p):
        fields.append((p,generator(p)))
        if len(fields)==2:break
D=[d for d in range(1,M+1) if M%d==0]
names=['f3','phi3','psi3','chi3','f0','phi0','psi0','chi0','F0','f1','phi1','psi1','chi1','F1','F7_0','F7_1','F7_2']
# Predict statuses from factor cosets; use no field evaluations at this stage.
def prediction(f,d):
    odd=d%2==1
    if f in ('chi0','chi1','F7_0','F7_1','F7_2'):return 'pole',None
    if f in ('f3','f0','f1'):
        return ('summable',Q(1,4 if f=='f3' else 2)) if odd else ('pole',None)
    if f=='phi3':return 'summable',Q(1,2 if odd else 4)
    if f in ('psi3','F0','F1'):return ('pole',None) if odd else ('summable',Q(1,4))
    if f=='chi3':
        if odd:return ('summable',Q(1,4)) if d%3==0 else ('nondecay',Q(1))
        return ('pole',None) if d%3==0 else ('summable',Q(1,3))
    if f in ('phi0','psi0','phi1','psi1'):return ('growing',Q(2)) if odd else ('finite',None)
    raise ValueError(f)
PRED={(f,d):prediction(f,d) for d in D for f in names}
# Prefix products indexed by k, treating zero separately.
class Products:
    def __init__(self,factors,p):
        self.p=p;self.prod=[1];self.zeros=[0]
        for v in factors:
            self.prod.append(self.prod[-1]*(v or 1)%p)
            self.zeros.append(self.zeros[-1]+(v==0))
        self.inv=[0]*len(self.prod);self.inv[-1]=pow(self.prod[-1],-1,p)
        for i in range(len(factors)-1,-1,-1):
            self.inv[i]=self.inv[i+1]*(factors[i] or 1)%p
    def range(self,a,b):
        if a>b:return 1
        if self.zeros[b]!=self.zeros[a-1]:return 0
        return self.prod[b]*self.inv[a-1]%self.p
def direct_field(p,g,d):
    z=pow(g,(p-1)//d,p);roots=[1]
    for _ in range(1,d):roots.append(roots[-1]*z%p)
    assert len(set(roots))==d
    plus=Products([(1+roots[j%d])%p for j in range(1,4*d+5)],p)
    plus_odd=Products([(1+roots[(2*j-1)%d])%p for j in range(1,2*d+4)],p)
    plus_even=Products([(1+roots[(2*j)%d])%p for j in range(1,2*d+4)],p)
    minus=Products([(1-roots[j%d])%p for j in range(1,4*d+5)],p)
    minus_odd=Products([(1-roots[(2*j-1)%d])%p for j in range(1,2*d+4)],p)
    chi=Products([(1-roots[j%d]+roots[(2*j)%d])%p for j in range(1,2*d+4)],p)
    def components(f,n):
        e=n*n;u=v=1
        if f=='f3':v=plus.range(1,n)**2%p
        elif f=='phi3':v=plus_even.range(1,n)
        elif f=='psi3':v=minus_odd.range(1,n)
        elif f=='chi3':v=chi.range(1,n)
        elif f=='f0':v=plus.range(1,n)
        elif f=='phi0':u=plus_odd.range(1,n)
        elif f=='psi0':e=(n+1)*(n+2)//2;u=plus.range(1,n)
        elif f=='chi0':e=n;v=minus.range(n+1,2*n)
        elif f=='F0':e=2*n*n;v=minus_odd.range(1,n)
        elif f=='f1':e=n*(n+1);v=plus.range(1,n)
        elif f=='phi1':e=(n+1)**2;u=plus_odd.range(1,n)
        elif f=='psi1':e=n*(n+1)//2;u=plus.range(1,n)
        elif f=='chi1':e=n;v=minus.range(n+1,2*n+1)
        elif f=='F1':e=2*n*(n+1);v=minus_odd.range(1,n+1)
        elif f=='F7_0':v=minus.range(n+1,2*n)
        elif f=='F7_1':v=minus.range(n,2*n-1)
        elif f=='F7_2':e=n*(n+1);v=minus.range(n+1,2*n+1)
        return roots[e%d]*u%p,v
    out=[];checks=0
    for f in names:
        n0=int(f in ('psi3','F7_1'))
        a=[];pole=terminal=None
        for n in range(n0,n0+2*d):
            u,v=components(f,n)
            if not v:
                pole=n;break
            if not u:
                terminal=n;break
            a.append(u*pow(v,-1,p)%p)
        expected,ratio=PRED[(f,d)]
        if pole is not None:
            actual='pole';assert terminal is None and expected==actual
            out.append(dict(name=f,status=actual,first_pole=pole))
        elif terminal is not None:
            actual='finite';assert expected==actual
            for n in range(terminal,n0+2*d):
                u,v=components(f,n);assert u==0 and v!=0;checks+=1
            out.append(dict(name=f,status=actual,first_zero=terminal,finite_value=sum(a)%p))
        else:
            assert len(a)==2*d and ratio is not None
            lam=ratio.numerator*pow(ratio.denominator,-1,p)%p
            assert all(a[i+d]==lam*a[i]%p for i in range(d));checks+=d
            A=sum(a[:d])%p;B=sum(a)%p
            assert B==(1+lam)*A%p
            row=dict(name=f,status=expected,lap=str(ratio),block=A,two_blocks=B)
            if ratio<1:
                closed=A*pow(1-lam,-1,p)%p;row['closed']=closed
                assert (closed-B)%p==lam*lam*closed%p
            out.append(row)
    return dict(field=p,generator=g,order=d,root=z,checks=checks,functions=out)
samples=[]
for p,g in fields:
    for d in D:samples.append(direct_field(p,g,d))
assert len(D)==64
count=Counter(t[0] for t in PRED.values())
print('fields',fields,'divisors',len(D),'cases',len(PRED),'checks',sum(a['checks'] for a in samples))
print(count)
for f in names:
    print(f,dict(Counter(PRED[f,d][0] for d in D)))
print('selected odd roots',[(d,[(f,str(PRED[f,d][1])) for f in ('f3','phi3','chi3','f0','f1')]) for d in [1,3,7,11,21,77,15015]])
json.dump(dict(fields=fields,orders=D,counts=count,samples=samples),open('mock_orders.json','w'),indent=2)
