"""Independent test models for the visible screen recording.
Integer division here belongs to the verification oracle, not the CRAM datapath.
Run: python CRAM_Ring_Readout_Audit.py
"""
from math import factorial, gcd, isqrt, lcm
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

def rank(rows):
    a=[list(map(int,r)) for r in rows]
    if not a:return 0
    k=0
    for j in range(len(a[0])):
        pivot=next((i for i in range(k,len(a)) if a[i][j]),None)
        if pivot is None:continue
        a[k],a[pivot]=a[pivot],a[k]
        for i in range(k+1,len(a)):
            if not a[i][j]:continue
            x,y=a[k][j],a[i][j]
            g=gcd(x,y)
            a[i]=[v*(x//g)-u*(y//g) for u,v in zip(a[k],a[i])]
            g=0
            for v in a[i]:g=gcd(g,v)
            if g>1:a[i]=[v//g for v in a[i]]
        k+=1
        if k==len(a):break
    return k

def counts(n,b,mod=None):
    v=[1]
    for _ in range(n):
        w=[]
        z=0
        for j in range(len(v)+b-1):
            if j<len(v):z+=v[j]
            if j>=b:z-=v[j-b]
            if mod:z%=mod
            w.append(z)
        v=w
    return v

def eulerian(n):
    a=[1]
    for m in range(2,n+1):
        a=[(k+1)*(a[k] if k<len(a) else 0)+(m-k)*(a[k-1] if k else 0) for k in range(m)]
    return a

def carry_counts(n,b):
    c=counts(n,b)
    return [[sum(c[max(0,b*j-i):max(0,b*(j+1)-i)]) for j in range(n)] for i in range(n)]

def flux(n,b):
    c=counts(n,b)
    assert len(c)==n*(b-1)+1 and sum(c)==b**n
    e=eulerian(n)
    assert sum(e)==factorial(n) and e==e[::-1]
    C=carry_counts(n,b)
    assert all(sum(r)==b**n for r in C)
    assert all(sum(e[i]*C[i][j] for i in range(n))==e[j]*b**n for j in range(n))
    W=[[e[i]*C[i][j]-e[j]*C[j][i] for j in range(n)] for i in range(n)]
    assert all(sum(r)==0 for r in W)
    assert all(W[i][j]==-W[j][i]==W[n-1-i][n-1-j] for i,j in product(range(n),repeat=2))
    return W

def field_rank(W,p):
    a=[[v%p for v in r] for r in W]
    k=0
    for j in range(len(a[0])):
        i=next((i for i in range(k,len(a)) if a[i][j]),None)
        if i is None:continue
        a[k],a[i]=a[i],a[k]
        c=pow(a[k][j],-1,p)
        a[k]=[v*c%p for v in a[k]]
        for i in range(k+1,len(a)):
            t=a[i][j]
            a[i]=[(x-t*y)%p for x,y in zip(a[i],a[k])]
        k+=1
        if k==len(a):break
    return k

def transition(n,b,p):
    scale=pow(pow(b,n,p),-1,p)
    return [[v*scale%p for v in r] for r in carry_counts(n,b)]

def matmul(a,b,p):
    return [[sum(x*y for x,y in zip(r,c))%p for c in zip(*b)] for r in a]

def dim(n,sign):
    edges=list(combinations(range(n),2))
    # One variable per oriented upper triangular entry.
    E={ij:t for t,ij in enumerate(edges)}
    eq=[]
    for i in range(n):
        v=[0]*len(edges)
        for j in range(n):
            if i!=j:v[E[tuple(sorted((i,j)))]]=1 if i<j else -1
        eq.append(v)
    for t,(i,j) in enumerate(edges):
        v=[0]*len(edges)
        v[t]+=sign
        v[E[(n-1-j,n-1-i)]]+=1 # reversed ordered pair has opposite orientation
        eq.append(v)
    return len(edges)-rank(eq)

def sieve(N):
    s=bytearray(b'\x01')*N;s[:2]=b'\0\0'
    for i in range(2,isqrt(N-1)+1):
        if s[i]:s[i*i:N:i]=b'\0'*len(range(i*i,N,i))
    return s

def class_degree(p):
    z=pow(-3,(p-1)//4,p)
    if z==1:return 1
    if z==p-1:return 2
    assert z*z%p==p-1
    return 4

def ap(p):
    if p in (2,3):return 0
    if p%12==1:return 2 if class_degree(p)==1 else -2
    return 0

def local(p,e):
    if e==0:return 1
    if p in (2,3):return 0
    a=ap(p);chi=1 if p%4==1 else -1
    x,y=1,a
    for _ in range(2,e+1):x,y=y,a*y-chi*x
    return y

def eta_coefficients(N):
    # Euler pentagonal identity on q*prod_(k>=1)(1-q^(12k))^2.
    terms=[(0,1)]
    k=1
    while k*(3*k-1)//2<=N:
        for v in (k*(3*k-1)//2,k*(3*k+1)//2):
            if v<=N:terms.append((v,(-1)**k))
        k+=1
    c=[0]*(N+1)
    for i,a in terms:
        for j,b in terms:
            if i+j<=N:c[i+j]+=a*b
    return c

def l_interval(char,m,blocks=1000):
    # L(1,chi) interval, computed using fixed-point integer floors and
    # Abel summation. Tail <= m/N since full periods sum to zero.
    assert sum(char(k) for k in range(1,m+1))==0
    N=m*blocks;scale=10**12
    lo=sum(char(k)*scale//k for k in range(1,N+1))-scale//blocks
    hi=lo+N+2*scale//blocks
    return [lo,hi,scale]

def legendre(x,p):
    z=x%p
    if not z:return 0
    return 1 if z in {k*k%p for k in range(1,p)} else -1

def main():
    out={}
    dim_rows=[]
    for n in range(2,17):
        plus=dim(n,1);minus=dim(n,-1)
        assert plus==(n-2)**2//4 and minus==(n-1)**2//4
        dim_rows.append([n,plus,minus])
    out['dimensions_n_plus_minus']=dim_rows
    out['carry_rank']=[]
    for n in range(2,26):
        for b in (2,3,5,7,11,13,36,37):
            W=flux(n,b)
            r=rank(W)
            assert r%2==0
            out['carry_rank'].append([n,b,r])
    out['small_flux']={str(n):flux(n,2) for n in (3,4,5)}
    assert all(r==((n-2) if n%2==0 else n-1 if n%4==1 else n-3) for n,b,r in out['carry_rank'])
    out['coefficient_ring_reads']=[]
    for n,b in [(4,36),(5,2),(9,2),(4,37)]:
        w=flux(n,b)
        for p in (2,3,5,7,11,13,37,1000003):
            out['coefficient_ring_reads'].append(dict(n=n,base=b,modulus=p,rank_Q=rank(w),rank_Fp=field_rank(w,p),denominator_unit=gcd(factorial(n)*b**n,p)==1))
    # Characteristic two identifies + and - even when the underlying
    # integral orientation is distinct.
    triangle=[[0,1,-1],[-1,0,1],[1,-1,0]]
    assert all(triangle[i][j]==-triangle[2-i][2-j] for i,j in product(range(3),repeat=2))
    assert all((triangle[i][j]-triangle[2-i][2-j])%2==0 for i,j in product(range(3),repeat=2))
    out['anchor_carry_checks']=[]
    for p in (5,7,13,23,37,73):
        passed=0
        for n in range(2,p):
            J=[[int(i+j==n-1) for j in range(n)] for i in range(n)]
            assert transition(n,p-1,p)==J
            assert all(v%p==0 for row in flux(n,p-1) for v in row)
            m=(p-1)//2
            assert matmul(transition(n,2,p),transition(n,m,p),p)==J
            assert matmul(transition(n,m,p),transition(n,2,p),p)==J
            passed+=1
        out['anchor_carry_checks'].append(dict(prime=p,half=(p-1)//2,cases=passed))
    # One diagnostic witness at the architecture's actual 36|37 anchor.
    W36=flux(4,36)
    assert W36==[[-7770*v for v in row] for row in [[0,1,-1,0],[-1,0,0,1],[1,0,0,-1],[0,-1,1,0]]]
    assert field_rank(W36,37)==0 and gcd(24*36**4,37)==1
    assert field_rank(W36,11)==2 and field_rank(W36,13)==2
    count_checks=0
    for n in range(1,26):
        for b in (2,3,5,7,11,13,36,37):
            exact=counts(n,b)
            assert exact==exact[::-1]
            for p in (2,3,5,7,11,13,1000003):
                assert counts(n,b,p)==[x%p for x in exact]
                count_checks+=1
    out['convolution_checks']=count_checks
    # Independently mark unique Gaussian two-square pairs, odd coordinate first.
    N=1000000
    prime=sieve(N);rep={}
    for a in range(1,isqrt(N-1)+1,2):
        for b in range(2,isqrt(N-1-a*a)+1,2):
            p=a*a+b*b
            if prime[p]:
                assert p not in rep
                rep[p]=1 if b%3==0 else 2 if a%3==0 else 4
    assert len(rep)==sum(prime[5:N:4])
    cnt=Counter(rep.values())
    assert all(class_degree(p)==k for p,k in rep.items())
    out['split_classes']=dict(cnt)
    # Compare the prime-dependent read and local factors with an independent
    # sparse convolution of Euler pentagonal terms, all n=1,...,999999.
    a=eta_coefficients((N-1)//12)
    coeff=[0]*N;coeff[1]=1
    spf=list(range(N))
    for p in range(2,isqrt(N-1)+1):
        if spf[p]==p:
            for j in range(p*p,N,p):
                if spf[j]==j:spf[j]=p
    for n in range(2,N):
        p=spf[n];m=n;e=0
        while m%p==0:m//=p;e+=1
        coeff[n]=coeff[m]*local(p,e)
    assert all(coeff[n]==(a[(n-1)//12] if n%12==1 else 0) for n in range(1,N))
    out['eta_coefficient_checks']=N-1
    out['a3_a9']=[coeff[3],coeff[9]]
    assert coeff[3]==coeff[9]==0
    # Find fixed-ring collisions. All moduli divide the joint width; p itself
    # remains available only to the prime-dependent field reader.
    def is_prime(x):
        if x<2:return False
        if x%2==0:return x==2
        return all(x%k for k in range(3,isqrt(x)+1,2))
    out['collisions']=[]
    for periods in ((36,37),(30030,13432),(30030,13432,10800)):
        P=lcm(*periods)
        for k in range(1,10000):
            q=97+k*P
            if is_prime(q) and ap(q)==-ap(97):break
        else:raise AssertionError('no witness')
        assert all(97%m==q%m for m in periods)
        odd,even=next((a,isqrt(q-a*a)) for a in range(1,isqrt(q)+1,2) if isqrt(q-a*a)**2==q-a*a)
        assert even%6==0 and odd%3!=0
        out['collisions'].append(dict(gaussian=[odd,even],periods=periods,joint=P,p=97,q=q,k=k,reads=[97%m for m in periods],signs=[ap(97),ap(q)],quartic=[pow(-3,24,97),pow(-3,(q-1)//4,q)]))
    chi7=lambda k:legendre(k,7)
    chi11=lambda k:legendre(k,11)
    i7=lambda k:chi7(k) if k%11 else 0
    i11=lambda k:chi11(k) if k%7 else 0
    prod=lambda k:chi7(k)*chi11(k)
    out['L1_intervals_scaled']={k:l_interval(c,m) for k,c,m in [('primitive_7',chi7,7),('primitive_11',chi11,11),('induced_7_to_77',i7,77),('induced_11_to_77',i11,77),('primitive_77',prod,77)]}
    for c in (i7,i11,prod):
        lo,hi,scale=l_interval(c,77)
        assert 0<lo<hi and 100*hi<458*scale
    assert chi7(11)==1 and chi11(7)==-1
    out['Euler_factors']={'7_to_77':'10/11','11_to_77':'8/7'}
    return out
if __name__=='__main__':
    out=main()
    Path(__file__).with_name('CRAM_Ring_Readout_Results.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Dimensions:',out['dimensions_n_plus_minus'][:7])
    print('Base-2 carry ranks:',[(n,r) for n,b,r in out['carry_rank'] if b==2])
    print('Split degrees:',out['split_classes'],'coefficient checks:',out['eta_coefficient_checks'])
    print('Collisions:',out['collisions'])
    print('L(1) scaled intervals:',out['L1_intervals_scaled'])
