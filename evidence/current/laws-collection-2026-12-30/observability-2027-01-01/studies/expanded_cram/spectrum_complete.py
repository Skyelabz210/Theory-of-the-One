"""Complete, independently verifiable resultant-factor certificate."""
import json
from math import gcd,prod
from pathlib import Path
import sympy as sp
from spectra import alpha,spectrum
def main():
    norm=json.load(open('spectra.json'))['norms']
    factors=json.load(open('norm_factors.json'))
    certificates={}
    def prove(p):
        if p==2:return
        if str(p) in certificates:return
        f={int(q):int(e) for q,e in sp.factorint(p-1).items()}
        assert prod(q**e for q,e in f.items())==p-1
        for q in f:prove(q)
        a=next(a for a in range(2,p) if pow(a,p-1,p)==1 and all(gcd(pow(a,(p-1)//q,p)-1,p)==1 for q in f))
        certificates[str(p)]={'witness':a,'factors':f}
    for j,v in factors.items():
        assert prod(int(p)**e for p,e in v.items())==int(norm[j])
        for p in v:prove(int(p))
    # Certificate verifier uses only integer arithmetic; Lucas full-factor criterion.
    verified={2}
    for p in sorted(map(int,certificates)):
        f={int(q):e for q,e in certificates[str(p)]['factors'].items()};a=certificates[str(p)]['witness']
        assert set(f)<=verified and prod(q**e for q,e in f.items())==p-1
        assert pow(a,p-1,p)==1 and all(gcd(pow(a,(p-1)//q,p)-1,p)==1 for q in f)
        verified.add(p)
    primes=sorted({int(p) for v in factors.values() for p in v if int(p)%37==1})
    a=alpha();rows=[]
    for p in primes:
        n,partition=spectrum(a,p);n2,_=spectrum(a,p,2)
        assert n<36
        rows.append({'prime':p,'distinct':n,'partition':partition,'lift_p2':n2})
        print(p,n,n2,flush=True)
    out={'all_split_collision_primes':rows,'primality_certificates':certificates,'certified_primes_including_recursive_factors':len(verified),'max_prime':max(primes),'count':len(primes),'p2_separates_all':all(r['lift_p2']==36 for r in rows)}
    Path('spectrum_complete.json').write_text(json.dumps(out,indent=2)+'\n')
    print('COMPLETE',len(rows),out['max_prime'],out['p2_separates_all'],len(verified))
if __name__=='__main__':main()
