"""Construct an explicit integer polynomial inverse for the joint 37-root lap map.
Bézout combinations of exact full-rank minors produce an integral witness.
"""
from cyclotomic import lap,reduce
from math import gcd
from pathlib import Path
from random import Random
import json
import sympy as sp
D=37
def mul(a,b):
    c=[0]*D
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:c[(i+j)%D]+=x*y
    return reduce(c,D)
def main():
    a=lap(D,'f3');b=lap(D,'f0');unit=reduce([1],D)
    P=[unit];Q=[unit]
    for _ in range(12):P.append(mul(P[-1],a));Q.append(mul(Q[-1],b))
    terms=[(i,j,mul(P[i],Q[j])) for deg in range(13) for i in range(deg+1) for j in [deg-i]]
    rng=Random(37)
    # A deterministic seed for random minors; selection is only an offline certificate search.
    best=0;witnesses=[];steps=0
    for maxdeg in (8,9,10,11,12):
        available=[i for i,(a,b,_) in enumerate(terms) if a+b<=maxdeg]
        for _ in range(120):
            idx=sorted(rng.sample(available,36))
            B=sp.Matrix([terms[i][2] for i in idx]).T
            det=int(B.det(method='domain-ge'));steps+=1
            if not det:continue
            g=gcd(best,det)
            if best!=0 and g==best:continue
            witnesses.append((idx,det))
            best=g
            print('minor',steps,'degree',maxdeg,'det digits',len(str(abs(det))),'gcd',best,flush=True)
            if best==1:break
        if best==1:break
    if best!=1:raise RuntimeError('did not construct unit lattice certificate')
    # Solve B*x=det(B)*z. Each solution is integral by the adjugate identity.
    z=sp.Matrix([int(i==1) for i in range(36)])
    running=0;coeff=[0]*len(terms);meta=[]
    for idx,det in witnesses:
        B=sp.Matrix([terms[i][2] for i in idx]).T
        # exact solve via domain matrix inversion, then scale by determinant.
        v=B.inv(method='DM')*z*det
        assert all(x.q==1 for x in v)
        aa,bb,g=map(int,sp.gcdex(running,det))
        assert aa*running+bb*det==g
        coeff=[aa*x for x in coeff]
        for k,x in zip(idx,v):coeff[k]+=bb*int(x)
        running=g
        meta.append({'monomials':[terms[k][:2] for k in idx],'determinant':str(det),'bezout':[str(aa),str(bb),str(g)]})
    assert running==1
    out=[0]*36
    for w,(i,j,t) in zip(coeff,terms):
        if w:
            out=[x+w*y for x,y in zip(out,t)]
    assert out==list(z)
    polynomial=[{'alpha_power':i,'beta_power':j,'coefficient':str(w)} for (i,j,_),w in zip(terms,coeff) if w]
    result={'order':37,'minors_tested':steps,'gcd_lattice_index':1,'max_total_degree':max(r['alpha_power']+r['beta_power'] for r in polynomial),'term_count':len(polynomial),'largest_coefficient_digits':max(len(str(abs(int(r['coefficient'])))) for r in polynomial),'integer_inverse_polynomial':polynomial,'minor_witnesses':meta}
    Path('integral_basis.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('minor_witnesses','integer_inverse_polynomial')},flush=True)
if __name__=='__main__':main()
