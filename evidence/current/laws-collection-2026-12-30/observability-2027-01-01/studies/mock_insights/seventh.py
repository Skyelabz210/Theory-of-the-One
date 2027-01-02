"""Exact coefficient cone and reversible p^2 transduction derived from Garvan 5.4.
The source coefficient shift is D=28*n+c_j; coefficient signs are resolved in the cone.
Source: https://qseries.org/fgarvan/papers/newmock57.pdf, Theorem 5.4.
"""
from math import isqrt,gcd
from collections import Counter
from pathlib import Path
import json
from supplied_harness import seventh_order_stripped_mod
C=(1,-3,9)
E=(1,-1,-1)
B=((1,13),(5,19),(11,17))
S={b:j for j,bs in enumerate(B) for b in bs}
def chi12(x):
    r=x%12
    if r in (1,11):return 1
    if r in (5,7):return -1
    return 0
def chi7(x):
    r=x%7
    return 0 if r==0 else (1 if r in (1,2,4) else -1)
def sigma(p):
    assert p%2==1 and p%7 and pow(7,(p-1)//2,p)==p-1
    perm=tuple(next(j for j,d in enumerate(C) if (p*p*c-d)%28==0) for c in C)
    signs=tuple(chi7(p)*E[j]*E[k] for j,k in enumerate(perm))
    offsets=tuple((p*p*c-C[k])//28 for c,k in zip(C,perm))
    return perm,signs,offsets
def cone(N):
    """Exact signed lattice count, no q-series truncation or integer reconstruction."""
    out=[[0]*N for _ in range(3)]
    # 7*a^2-b^2 > (14/9)*a^2 throughout the strict cone.
    lim=isqrt(108*N+1000)+2
    for a in range(-lim,lim+1):
        if a%6!=1:continue
        A=7*a*a
        v=(7*abs(a)-1)//3
        # For n<N, abs(b)^2 > A - max permitted norm.
        bmin=isqrt(max(A-(168*(N-1)+54),0))
        for sign in (-1,1):
            for r,j in S.items():
                # Signed b congruence r mod42; start at bmin and end at v.
                start=max(1,bmin)
                u=start+(sign*r-start)%42
                for b0 in range(u,v+1,42):
                    b=sign*b0
                    w=A-b*b-6*C[j]
                    assert w%168==0
                    n=w//168
                    if 0<=n<N:
                        out[j][n]+=E[j]*sign*chi12(a)*chi12(b)*chi7(b)
    return out
def primes(n):
    a=bytearray(b'\x01')*(n+1);a[:2]=b'\0\0'
    for p in range(2,isqrt(n)+1):
        if a[p]:a[p*p::p]=b'\0'*len(range(p*p,n+1,p))
    return [p for p in range(2,n+1) if a[p]]
def main():
    import time
    N=1000001
    T=cone(N)
    print('cone generated',N, 'coefficients per branch',flush=True)
    # Independent direct q-series recurrence modulo L. A separate C++ oracle
    # additionally evaluates the recurrence independently in each of ten rings.
    n0=6000
    Q=seventh_order_stripped_mod(n0,873080)
    assert all(T[j][n]%873080==Q[j][n] for j in range(3) for n in range(n0))
    print('direct q-series',3*n0,'checks',flush=True)
    rows=[];all_tests=0;odd_zeros=0;nonzero=0;per_prime={}
    ps=[p for p in primes(1000) if p>2 and p!=7 and pow(7,(p-1)//2,p)==p-1]
    for p in ps:
        perm,sgn,off=sigma(p)
        total=0;nz=0
        for j,k in enumerate(perm):
            for n in range(0,(N-1-off[j])//(p*p)+1):
                m=p*p*n+off[j]
                if m<0:continue
                assert T[k][m]==sgn[j]*T[j][n],(p,j,n,m,T[k][m],T[j][n],sgn[j])
                total+=1;nz+=T[j][n]!=0
        # v_p(D) odd: exact zero, including higher odd valuations.
        vz=0;higher=0
        for j,c in enumerate(C):
            residue=(-c*pow(28,-1,p))%p
            for n in range(residue,N,p):
                d=28*n+c
                if d<=0:continue
                v=0
                while d%p==0:d//=p;v+=1
                if v%2:
                    assert T[j][n]==0,(p,j,n,v)
                    vz+=1;higher+=v>1
        all_tests+=total;odd_zeros+=vz;nonzero+=nz
        per_prime[p]={'destinations':perm,'signs':sgn,'offsets':off,'stride_checks':total,'nonzero_stride_checks':nz,'odd_valuation_zeros':vz,'higher_odd_valuation_zeros':higher}
        if p in (5,11,13,23,73):
            print('p',p,per_prime[p],flush=True)
    selected=(5,11,13,23,73)
    counts=[]
    # Count joint sieve coverage, not double-counted across primes.
    for j,c in enumerate(C):
        rejected=0;allzeros=0
        for n,v in enumerate(T[j]):
            if not v:allzeros+=1
            D=28*n+c
            if D<=0:continue
            hit=False
            for p in selected:
                if D%p:continue
                x=D;k=0
                while x%p==0:x//=p;k+=1
                if k%2:hit=True;break
            if hit:
                assert v==0;rejected+=1
        counts.append({'branch':j,'zero_count':allzeros,'joint_inert_sieve_rejections':rejected})
    # Verify the gauge-normalized operator action for all six residue classes of inert primes
    # using composition of signed permutations, and commutation of full affine address lifts.
    def compose(a,b):
        pa,sa,oa=a;pb,sb,ob=b
        return tuple(pb[pa[j]] for j in range(3)),tuple(sa[j]*sb[pa[j]] for j in range(3))
    groups=set()
    for p in ps:
        perm,sgn,_=sigma(p);groups.add((perm,sgn))
    assert len(groups)==6
    pair_ops=0
    for p in selected:
        for q in selected:
            P=sigma(p);Q=sigma(q)
            assert compose(P,Q)==compose(Q,P)
            for j in range(3):
                k=P[0][j];l=Q[0][j]
                assert q*q*P[2][j]+Q[2][k]==p*p*Q[2][j]+P[2][l]
                pair_ops+=1
    result={'coefficient_addresses_per_branch':N,'exact_cone_coefficients':3*N,'direct_q_series_compares':3*n0,'inert_primes_through_1000':len(ps),'exact_signed_stride_checks':all_tests,'nonzero_stride_checks':nonzero,'odd_valuation_zero_checks':odd_zeros,'operator_group_size':len(groups),'commuting_affine_pair_checks':pair_ops,'selected_sieve_counts':counts,'all_prime_operators':per_prime}
    Path('seventh.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='all_prime_operators'},flush=True)
    # Compact integer coefficient cache for independent C++ direct q-series check.
    with open('cone_first_25000.csv','w') as f:
        for n in range(25000):f.write(','.join(str(T[j][n]) for j in range(3))+'\n')
if __name__=='__main__':main()
