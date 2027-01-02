"""Seventh-order denominator pole counts, compiled scaled floor drop."""
from math import gcd
from pathlib import Path
import random,json
def compile_depth(d):
    # Compile residue-class correction table. No source quotient enters runtime.
    return tuple(((2*r)//d,(2*r-1)//d-(r-1)//d,(2*r+1)//d) for r in range(d))
def read_depth(d,t,r,source_dt,table):
    if not 0<=r<d or not 0<=source_dt<d*t or (source_dt-r)%d:raise ValueError('phase lock or range')
    base=(source_dt-r)%(d*t)
    depths=tuple((base+d*v)%(d*t) for v in table[r])
    if gcd(d,t)==1:
        return 'ordinary',tuple(x*pow(d,-1,t)%t for x in depths)
    return 'scaled',depths
def main():
    splits=0;direct_checks=0;signed=0;scaled=0
    rng=random.Random(11960)
    for d in range(2,201):
        tab=compile_depth(d)
        diff=[r for r,row in enumerate(tab) if len(set(row))>1]
        assert diff==[(d-1)//2 if d%2 else d//2]
        assert tab[diff[0]]==((0,0,1) if d%2 else (1,0,1))
        splits+=1
        for n in range(1,2*d+2):
            oracle=tuple(sum(j%d==0 for j in range(lo,hi+1)) for lo,hi in ((n+1,2*n),(n,2*n-1),(n+1,2*n+1)))
            assert oracle==tuple(n//d+v for v in tab[n%d])
            direct_checks+=3
        for k in range(300):
            n=rng.getrandbits(4096)
            oracle=tuple(n//d+v for v in tab[n%d])
            for t in (260,365,584,11960,873080,30030):
                typ,res=read_depth(d,t,n%d,n%(d*t),tab)
                if typ=='ordinary':assert res==tuple(v%t for v in oracle)
                else:
                    assert res==tuple(d*(v%t) for v in oracle);scaled+=1
                signed+=1
    out={'order_range':[2,200],'split_residue_checks':splits,'exact_denominator_count_checks':direct_checks,'giant_4096bit_depth_read_checks':signed,'scaled_observations':scaled}
    Path('depth_poles.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
if __name__=='__main__':main()
