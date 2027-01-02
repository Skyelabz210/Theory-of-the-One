"""Python 3.9+ standard library. External arithmetic reference, no CRAM input."""
from array import array
from collections import Counter
from math import isqrt, lcm
import json

LIMIT = 10_000_000
H_LIMIT = 1_000_000
# H_{-144} low to high, monic term implicit, NumberDB T129
H = (571751321233328637579104256,490453856866850787293184,
     269499185406087942528,-23578503968570400)
X = (0,1,0,0)

def order(p):
    # Operate on X in F_p[X]/H. Determine the order of Frobenius.
    h = tuple(c%p for c in H)
    def mul(a,b):
        r=[0]*7
        for i,y in enumerate(a):
            for j,z in enumerate(b):
                r[i+j]+=y*z
        for i in (6,5,4):
            u=r[i]%p
            for j,t in enumerate(h):
                r[i-4+j]-=u*t
        return tuple(v%p for v in r[:4])
    q=X
    for bit in bin(p)[3:]:
        q=mul(q,q)
        if bit=='1':
            q=mul(q,X)
    if q==X:
        return 1
    def compose(f):
        a,b,c,d=f
        u=mul(f,f)
        v=mul(u,f)
        return tuple((b*f[i]+c*u[i]+d*v[i]+(a if i==0 else 0))%p for i in range(4))
    g=compose(q)
    if g==X:
        return 2
    assert compose(g)==X, p
    return 4

def read(p):
    # Precondition p is a prime congruent to 1 mod 4, certified by sieve.
    u=pow(-3,(p-1)>>2,p)
    if u==1:
        return 1
    if u==p-1:
        return 2
    assert u*u%p==p-1
    return 4

def run():
    assert __debug__, 'Run without -O'
    N=LIMIT
    spf=array('I',[0])*N
    for p in range(2,isqrt(N-1)+1):
        if not spf[p]:
            for m in range(p*p,N,p):
                if not spf[m]:
                    spf[m]=p
    forms=bytearray(N)
    for a in range(1,isqrt(N-1)+1,2):
        aa=a*a
        for b in range(2,isqrt(N-1-aa)+1,2):
            p=aa+b*b
            if not spf[p]:
                assert not forms[p]
                forms[p]=1 if b%3==0 else 2 if a%3==0 else 4
    counts=Counter()
    low=Counter()
    cyl=[Counter() for _ in range(1332)]
    T=lcm(30030,36,37)
    assert T==30030*222
    collisions=[]
    coef=array('i',[0])*N
    coef[1]=1
    nproj=0
    for n in range(2,N):
        if spf[n]:
            # Multiplicativity and the local recurrence for the eta-square.
            p=spf[n]
            m=n//p
            coef[n]=coef[p]*coef[m]
            if m%p==0 and p>3:
                coef[n]-=(1 if p%4==1 else -1)*coef[m//p]
            continue
        if n>37:
            r=n%30030
            k6=(((n%36-r)//6)*pow(5005,-1,6))%6
            k37=((n%37-r)*pow(30030,-1,37))%37
            k222=(37*k6+186*k37)%222
            assert (r+30030*k222)%1332==n%1332
            nproj+=1
        if n%4!=1:
            continue
        o=read(n)
        assert forms[n]==o,n
        counts[o]+=1
        if n<H_LIMIT:
            assert order(n)==o,n
            low[o]+=1
        if o!=4:
            coef[n]=2 if o==1 else -2
            cyl[n%1332][o]+=1
            if n>T and forms[n-T] in (1,2) and forms[n-T]!=o:
                collisions.append((n-T,n))
    # Euler pentagonal expansion squared. Address 1+12*k is coefficient k.
    pent=[]
    for j in range(-isqrt(N),isqrt(N)+1):
        k=(j*(3*j-1))>>1
        if 1+12*k<N:
            pent.append((k,1-2*(j&1)))
    direct=array('i',[0])*N
    for k,a in pent:
        for j,b in pent:
            n=1+12*(k+j)
            if n<N:
                direct[n]+=a*b
    assert coef==direct
    assert (109,6666769) in collisions and coef[97]==coef[109]==-2 and coef[1429]==coef[6666769]==2
    return dict(exclusive_limit=N, coefficient_addresses=N-1, coefficient_mismatches=0,
        active_progression_addresses=(N-2)//12+1, nonzero=sum(map(bool,coef)), 
        split_form_vs_power_orders=dict(counts),H_exclusive_limit=H_LIMIT,
        H_vs_power_orders=dict(low),class_mismatches=0,projections_over_37=nproj,
        cylinder_1332_mixed_sign_cells=sum(len(c)==2 for c in cyl),
        cylinder_1332_occupied_sign_cells=sum(bool(c) for c in cyl),
        joint_period=T,opposite_sign_pairs_same_joint_state=len(collisions),
        first_pairs=collisions[:8],witness_coefficients={n:coef[n] for n in [97,1429,109,6666769]})
if __name__=='__main__':
    print(json.dumps(run(),indent=2))
