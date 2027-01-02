"""Exact circulation and ring-specific rank certificates."""
import json
from math import factorial,comb
from pathlib import Path
from previous_ring_audit import field_rank,flux,eulerian,dim,transition,matmul
def polyprod(a,c,n):
    p=[1]
    for j in range(n):
        v=[0]*(len(p)+1)
        for k,x in enumerate(p):v[k]+=(c-j)*x;v[k+1]+=a*x
        p=v
    return p
def certificate(n):
    p=polyprod(2,n+3,n);q=polyprod(1,n+1,n);r=polyprod(1,n,n)
    return [a-(n+1)*b-(2**n-n-1)*c for a,b,c in zip(p,q,r)]
def expected(n):
    a=(n-1)//2;b=n//2
    return 2*(a//2+b//2)
def main():
    from collections import Counter
    # Rational rank upper bound: complement-even nonconstant and complement-odd 
    # subspaces have dimensions a,b. Skew forms on each have even rank.
    # A matching modular rank certifies rational rank because integer reduction cannot increase it.
    results=[];poly=[]
    for n in range(2,121):
        c=certificate(n)
        assert (not any(c)) if n<=3 else (c[0]<0 and all(x<=0 for x in c))
        poly.append([n,str(c[0]),sum(x<0 for x in c),len(c)])
        for b in (2,3,5,7,11,13,36,37):
            w=flux(n,b)
            assert w[0][1]==comb(2*b+n-1,n)-(n+1)*comb(b+n-1,n)-(2**n-n-1)*comb(b+n-2,n)
            r=field_rank(w,1000003)
            assert r==expected(n),(n,b,r,expected(n))
            results.append([n,b,r])
    # Every n below field characteristic: the normalized carry chain reverses at base p-1.
    anchors=[]
    for p in (5,7,13,23,37,73):
        for n in range(2,p):
            J=[[int(i+j==n-1) for j in range(n)] for i in range(n)]
            assert transition(n,p-1,p)==J
            assert matmul(transition(n,2,p),transition(n,(p-1)//2,p),p)==J
            assert matmul(transition(n,(p-1)//2,p),transition(n,2,p),p)==J
            anchors.append([p,n])
    d=[]
    for n in range(2,17):
        u=dim(n,1);v=dim(n,-1)
        assert (u,v)==((n-2)**2//4,(n-1)**2//4)
        d.append([n,u,v])
    w=flux(4,36)
    out={'rank_certificates':results,'poly_certificates':poly,'reflection_checks':anchors,'dim_plus_minus':d,'base36_n4':w,'ranks_at_36':{p:field_rank(w,p) for p in (11,13,37,1000003)}}
    Path('carry.json').write_text(json.dumps(out,indent=2)+'\n')
    print('rank',len(results),'polynomials',len(poly),'reflection',len(anchors),'anchor',out['ranks_at_36'])
if __name__=='__main__':main()
