"""Exact joint cyclotomic readout discriminant test at primitive order 37.
Pair-resultant gcds give a global sufficient certificate for no joint collision.
"""
from cyclotomic import lap,galois,evalv
from math import gcd,prod
from collections import Counter
from pathlib import Path
import json
import sympy as sp
def main():
    d=37;x=sp.symbols('x');phi=sp.cyclotomic_poly(d,x)
    vals={k:lap(d,k) for k in ('f3','f0','f1')}
    conj={k:[galois(a,d,j) for j in range(1,d)] for k,a in vals.items()}
    print('distinct', {k:len(set(v)) for k,v in conj.items()},flush=True)
    # Exact resultants of each integral difference; routine avoids any factorization requirement.
    reps=[]
    for j in range(2,d):
        inv=pow(j,-1,d)
        if j<=inv:reps.append(j)
    assert len(reps)==18
    rows=[]
    def strip(n):
        for q in (2,3,37):
            while n%q==0 and n:n//=q
        return n
    for j in reps:
        norms={}
        for k,v in conj.items():
            diff=sum((a-b)*x**i for i,(a,b) in enumerate(zip(v[0],v[j-1])))
            assert diff!=0
            norms[k]=abs(int(sp.resultant(phi,diff,x)))
        g0=gcd(norms['f3'],norms['f0'])
        g1=gcd(norms['f3'],norms['f1'])
        g01=gcd(norms['f0'],norms['f1'])
        g3=gcd(g0,norms['f1'])
        rows.append({'j':j,'inverse':pow(j,-1,d),'norms':{k:str(v) for k,v in norms.items()},'gcd_f3_f0':g0,'gcd_f3_f1':g1,'gcd_f0_f1':g01,'gcd_all':g3,'nondegenerate_gcd_f3_f0':strip(g0),'nondegenerate_gcd_f3_f1':strip(g1),'nondegenerate_gcd_f0_f1':strip(g01),'nondegenerate_gcd_all':strip(g3)})
    residuals={k:sorted({r[k] for r in rows if r[k]!=1}) for k in ('nondegenerate_gcd_f3_f0','nondegenerate_gcd_f3_f1','nondegenerate_gcd_f0_f1','nondegenerate_gcd_all')}
    print('residual gcds',residuals,flush=True)
    # Check exceptional primes from prior certificate to see if independent observation separates them.
    old=json.loads(Path('prior_certificates/spectrum_complete.json').read_text())
    bad=[r['prime'] for r in old['all_split_collision_primes']]
    # Prove that the new exact f3 norms match old certificate, up to each inverse representative.
    prior=json.loads(Path('prior_certificates/spectra.json').read_text())['norms']
    assert all(int(prior.get(str(r['j']),prior.get(str(r['inverse']))))==int(r['norms']['f3']) for r in rows)
    spectra=[]
    for p in bad:
        z=next(z for a in range(2,p) if (z:=pow(a,(p-1)//d,p))!=1)
        assert pow(z,d,p)==1
        v={k:[evalv(a,pow(z,j,p),p) for j in range(1,d)] for k,a in vals.items()}
        n={k:len(set(x)) for k,x in v.items()}
        n['f3_f0']=len(set(zip(v['f3'],v['f0'])))
        n['f3_f1']=len(set(zip(v['f3'],v['f1'])))
        n['all']=len(set(zip(v['f3'],v['f0'],v['f1'])))
        spectra.append({'p':p,**n})
    # Nonsplit exceptional char of f3, eval in F_{p^2}.
    p=135049;D=7
    def add(a,b):return ((a[0]+b[0])%p,(a[1]+b[1])%p)
    def mul(a,b):return ((a[0]*b[0]+D*a[1]*b[1])%p,(a[0]*b[1]+a[1]*b[0])%p)
    z=(101767,86519);root=(1,0);v={k:[] for k in vals}
    for j in range(1,d):
        root=mul(root,z)
        for k,a in vals.items():
            y=(0,0)
            for i in reversed(a):y=add(mul(y,root),(i,0))
            v[k].append(y)
    assert mul(root,z)==(1,0) and z!=(1,0)
    n={k:len(set(a)) for k,a in v.items()}
    n['f3_f0']=len(set(zip(v['f3'],v['f0'])))
    n['f3_f1']=len(set(zip(v['f3'],v['f1'])))
    n['all']=len(set(zip(v['f3'],v['f0'],v['f1'])))
    spectra.append({'p':p,'extension_degree':2,**n})
    summaries={k:dict(Counter(r[k] for r in spectra)) for k in ('f3','f0','f1','f3_f0','f3_f1','all')}
    print('exception spectra',summaries,flush=True)
    out={'order':37,'integral_conjugacy_counts':{k:len(set(v)) for k,v in conj.items()},'vectors':vals,'norm_rows':rows,'nondegenerate_residual_gcds':residuals,'exception_spectra':spectra,'histograms_on_prior_exception_fields':summaries}
    Path('joint_spectrum.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
