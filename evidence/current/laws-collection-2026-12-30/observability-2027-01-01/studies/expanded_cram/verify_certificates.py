"""Read-only verification of saved norm/primality certificates, including the exceptional extension."""
import json
from math import prod,gcd
from pathlib import Path
from collections import Counter
from spectra import alpha,conjugate,spectrum
import sympy as sp
def main():
    recorded=json.loads(Path('spectra.json').read_text())
    factors=json.loads(Path('norm_factors.json').read_text())
    complete=json.loads(Path('spectrum_complete.json').read_text())
    cert=complete['primality_certificates'];valid={2}
    for p in sorted(map(int,cert)):
        f={int(q):e for q,e in cert[str(p)]['factors'].items()};a=cert[str(p)]['witness']
        assert set(f)<=valid and prod(q**e for q,e in f.items())==p-1
        assert pow(a,p-1,p)==1 and all(gcd(pow(a,(p-1)//q,p)-1,p)==1 for q in f)
        valid.add(p)
    a=alpha();cv=[conjugate(a,j) for j in range(1,37)]
    assert len(set(cv))==36
    assert list(cv[0])==recorded['alpha']
    x=sp.symbols('x');phi=sum(x**k for k in range(37))
    covered=set();disc=Counter()
    for j,f in factors.items():
        j=int(j);i=pow(j,-1,37)
        assert j not in covered and i not in covered;covered.update((j,i))
        f={int(p):e for p,e in f.items()};assert set(f)<=valid
        actual=abs(int(sp.resultant(phi,sum((u-v)*x**k for k,(u,v) in enumerate(zip(cv[0],cv[j-1]))),x)))
        assert actual==int(recorded['norms'][str(j)])==prod(p**e for p,e in f.items())
        for p,e in f.items():disc[p]+=e*(1 if j==i else 2)
    assert covered==set(range(2,37))
    assert disc[37]==35 and len(disc)==45 and disc[149]==12 and disc[223]==4 and disc[135049]==2
    bad=set(disc)-{37};split={p for p in bad if p%37==1}
    assert bad-split=={135049}
    assert len(split)==43
    assert split=={r['prime'] for r in complete['all_split_collision_primes']}
    for row in complete['all_split_collision_primes']:
        n,part=spectrum(a,row['prime'])
        n2,_=spectrum(a,row['prime'],2)
        assert (n,part,n2)==(row['distinct'],row['partition'],36)
    import extension_read
    extension_read.main()
    info={'primes_certified':len(valid),'norms_verified':len(factors),'discriminant_factors':dict(sorted(disc.items())),'exceptional_characteristics_excluding_37':len(bad),'all_lifted_spectra_distinct':True}
    Path('certificate_results.json').write_text(json.dumps(info,indent=2)+'\n')
    print('Verified',len(valid),'primes;',len(factors),'resultants;',len(bad),'exceptional characteristics;',len(split),'split cases')
if __name__=='__main__':main()
