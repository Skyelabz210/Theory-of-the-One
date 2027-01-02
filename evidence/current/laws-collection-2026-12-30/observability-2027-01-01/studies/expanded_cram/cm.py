"""Prime-dependent ring class observable. No address residue can replace it."""
from collections import Counter
from math import isqrt
from pathlib import Path
import json
from previous_ring_audit import sieve,class_degree,ap,local,eta_coefficients
H=(571751321233328637579104256,490453856866850787293184,269499185406087942528,-23578503968570400,1)
def trim(a):
    while a and not a[-1]:a.pop()
    return a
def rem(a,b,p):
    a=trim([x%p for x in a]);c=pow(b[-1],-1,p)
    while len(a)>=len(b):
        j=len(a)-len(b);v=a[-1]*c%p
        for i in range(len(b)):a[j+i]=(a[j+i]-v*b[i])%p
        trim(a)
    return a
def gcd_degree(a,b,p):
    a=trim(list(a));b=trim(list(b))
    while b:a,b=b,rem(a,b,p)
    return len(a)-1
def mul4(a,b,h,p):
    c=[0]*7
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    for k in (6,5,4):
        t=c[k]%p
        for j in range(4):c[k-4+j]-=t*h[j]
    return tuple(x%p for x in c[:4])
def pow4(a,e,h,p):
    z=(1,0,0,0)
    while e:
        if e&1:z=mul4(z,a,h,p)
        a=mul4(a,a,h,p);e>>=1
    return z
def minus_x(a,p):return (a[0],(a[1]-1)%p,a[2],a[3])
def frob(p):
    """Caller establishes p prime. This operation does not use the source tray."""
    if p<5 or p%4!=1:raise ValueError('split prime required')
    h=tuple(v%p for v in H)
    xp=pow4((0,1,0,0),p,h,p)
    d=gcd_degree(h,minus_x(xp,p),p)
    # Every split prime is unramified and H has four distinct roots in its splitting field.
    xp2=pow4(xp,p,h,p)
    e=gcd_degree(h,minus_x(xp2,p),p)
    try:return {(4,4):1,(0,4):2,(0,0):4}[d,e]
    except KeyError:raise ValueError('unexpected Frobenius; reject input')
def main():
    import sympy as sp
    x=sp.symbols('x')
    disc=int(sp.discriminant(sum(v*x**i for i,v in enumerate(H)),x))
    fac=sp.factorint(abs(disc));assert all(p in (2,3) or p%4==3 for p in fac)
    N=1000000;pr=sieve(N);rep={}
    for a in range(1,isqrt(N-1)+1,2):
        for b in range(2,isqrt(N-1-a*a)+1,2):
            p=a*a+b*b
            if pr[p]:
                assert p not in rep
                rep[p]=1 if b%3==0 else 2 if a%3==0 else 4
    assert len(rep)==sum(pr[5:N:4])
    cnt=Counter()
    for p,k in sorted(rep.items()):
        assert frob(p)==k==class_degree(p)
        cnt[k]+=1
    coeff=[0]*N;coeff[1]=1;spf=list(range(N))
    for p in range(2,isqrt(N-1)+1):
        if spf[p]==p:
            for j in range(p*p,N,p):
                if spf[j]==j:spf[j]=p
    a=eta_coefficients((N-1)//12)
    for n in range(2,N):
        p=spf[n];m=n;e=0
        while m%p==0:m//=p;e+=1
        coeff[n]=coeff[m]*local(p,e)
    assert all(coeff[n]==(a[(n-1)//12] if n%12==1 else 0) for n in range(1,N))
    out={'discriminant':str(disc),'factors':{str(k):v for k,v in fac.items()},'three_reader_agreement':dict(cnt),'eta_checks':N-1}
    Path('cm.json').write_text(json.dumps(out,indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
