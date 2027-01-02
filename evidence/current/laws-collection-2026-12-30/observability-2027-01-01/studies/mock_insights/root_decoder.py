"""Verify and execute the integral joint lap inverse, independent of determinant search."""
from pathlib import Path
from math import comb
import json,random
from cyclotomic import lap,reduce,galois,evalv
from supplied_harness import CyclotomicResidueRing
from integral_basis import mul
def cert():
    return json.loads(Path('integral_basis.json').read_text())['integer_inverse_polynomial']
def evaluate(rows,a,b,one,mul,add,scale):
    maxa=max(r['alpha_power'] for r in rows);maxb=max(r['beta_power'] for r in rows)
    A=[one];B=[one]
    for _ in range(maxa):A.append(mul(A[-1],a))
    for _ in range(maxb):B.append(mul(B[-1],b))
    out=scale(0,one)
    for r in rows:
        out=add(out,scale(int(r['coefficient']),mul(A[r['alpha_power']],B[r['beta_power']])))
    return out
def integral_verify(rows):
    a,b=lap(37,'f3'),lap(37,'f0')
    out=evaluate(rows,a,b,reduce([1],37),mul,lambda a,b:tuple(x+y for x,y in zip(a,b)),lambda c,a:tuple(c*x for x in a))
    assert out==reduce([0,1],37)
def decode_scalar(rows,a,b,p):
    return evaluate(rows,a,b,1,lambda a,b:a*b%p,lambda a,b:(a+b)%p,lambda c,a:c*a%p)
def main():
    rows=cert();integral_verify(rows)
    a,b=lap(37,'f3'),lap(37,'f0')
    # Exact reduction through multiple coefficient rings, including ramified and non-field rings.
    mods=(2,3,4,5,7,8,11,13,23,37,73,121,149,223,1369,22201,873080,201681480,18151333200)
    cases=0
    for m in mods:
        R=CyclotomicResidueRing(37,m)
        for j in range(1,37):
            A=[v%m for v in galois(a,37,j)];B=[v%m for v in galois(b,37,j)]
            out=evaluate(rows,A,B,R.one(),R.mul,R.add,R.scale)
            assert out==R.x_pow(j),(m,j)
            cases+=1
    old=json.loads(Path('prior_certificates/spectrum_complete.json').read_text())
    ps=[r['prime'] for r in old['all_split_collision_primes']]
    scalar_cases=0
    for p in ps:
        z=next(z for g in range(2,p) if (z:=pow(g,(p-1)//37,p))!=1)
        for j in range(1,37):
            r=pow(z,j,p)
            assert decode_scalar(rows,evalv(a,r,p),evalv(b,r,p),p)==r
            scalar_cases+=1
    # Nonsplit p=135049 in Fp^2, where u^2=7.
    p=135049;z=(101767,86519);v=(1,0)
    def add(a,b):return ((a[0]+b[0])%p,(a[1]+b[1])%p)
    def mul2(a,b):return ((a[0]*b[0]+7*a[1]*b[1])%p,(a[0]*b[1]+a[1]*b[0])%p)
    def scale(c,a):return (c*a[0]%p,c*a[1]%p)
    def ev(a,z):
        y=(0,0)
        for c in reversed(a):y=add(mul2(y,z),(c%p,0))
        return y
    for j in range(1,37):
        v=mul2(v,z)
        assert evaluate(rows,ev(a,v),ev(b,v),(1,0),mul2,add,scale)==v
        scalar_cases+=1
    jet_a=[sum(c*comb(i,j) for i,c in enumerate(a) if i>=j)%37 for j in range(36)]
    jet_b=[sum(c*comb(i,j) for i,c in enumerate(b) if i>=j)%37 for j in range(36)]
    assert jet_a[1] and jet_b[1]
    result={'integral_polynomial_identity':True,'monomials':len(rows),'modular_ring_conjugate_checks':cases,'exception_field_root_recoveries':scalar_cases,'ramified_linear_jet_coefficients':[jet_a[1],jet_b[1]],'moduli':mods}
    print(result);Path('root_decoder.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
