"""New realized-current rank certificates for n=11..40, using exact
convolution followed by modular elimination. The analytic upper bound is in report."""
from math import comb,factorial
import json
from pathlib import Path
Q=1000003
def eulerian(n):
    E=[1]
    for m in range(2,n+1):
        E=[(j+1)*(E[j] if j<len(E) else 0)+(m-j)*(E[j-1] if j else 0) for j in range(m)]
    assert sum(E)==factorial(n)
    return E
def distribution(n,M):
    a=[1]
    for _ in range(n):
        z=0;b=[]
        for j in range(len(a)+M-1):
            if j<len(a):z+=a[j]
            if j>=M and j-M<len(a):z-=a[j-M]
            b.append(z)
        a=b
    assert sum(a)==M**n
    c=[0]
    for v in a:c.append(c[-1]+v)
    return c
def posvec(n,M,E):
    c=distribution(n,M)
    def F(s):return c[max(0,min(s+1,len(c)-1))]
    T=[[F((j+1)*M-i-1)-F(j*M-i-1) for j in range(n)] for i in range(n)]
    assert all(sum(row)==M**n for row in T)
    W=[[E[i]*T[i][j]-E[j]*T[j][i] for j in range(n)] for i in range(n)]
    assert all(sum(row)==0 for row in W)
    assert all(W[i][j]==W[n-1-i][n-1-j] for i in range(n) for j in range(n))
    assert W[0][1]<0
    assert W[0][1]==comb(2*M+n-1,n)-(n+1)*comb(M+n-1,n)-(2**n-n-1)*comb(M+n-2,n)
    return [W[i][j] for i in range(n) for j in range(i+1,n)]
def rank_cert(rows):
    # Row operations only, exact modulo prime Q. Retain pivot list and
    # product of nonzero pivots in the selected original row order.
    pivots=[];factor=1
    for v in rows:
        a=[x%Q for x in v]
        for j,b in pivots:
            m=a[j]
            if m:a=[(x-m*y)%Q for x,y in zip(a,b)]
        j=next((j for j,x in enumerate(a) if x),None)
        if j is None:continue
        d=a[j];factor=factor*d%Q;inv=pow(d,-1,Q)
        pivots.append((j,[x*inv%Q for x in a]))
    return dict(rank=len(pivots),pivot_columns=[j for j,b in pivots],pivot_product_mod_Q=factor)
res=[]
for n in range(11,41):
    E=eulerian(n);base=list(range(2,n-1))
    rows=[posvec(n,M,E) for M in base]
    rk=rank_cert(rows)
    assert len(rows)==n-3 and rk['rank']==n-3
    row=dict(n=n,bases=base,allowed=(n-2)**2//4,**rk)
    res.append(row)
    print(n,row['allowed'],rk['rank'],flush=True)
Path('currents.json').write_text(json.dumps(dict(prime=Q,rows=res),indent=2))
