"""Complete local factor type of cyclotomic address ring (including ramified jets)."""
from math import gcd
from pathlib import Path
import json, warnings
import sympy as sp
from sympy.utilities.exceptions import SymPyDeprecationWarning
warnings.filterwarnings('ignore',category=SymPyDeprecationWarning)
from cyclotomic import lap,evalv
def type_of(d,p):
    m=d;a=0
    while m%p==0:m//=p;a+=1
    e=p**(a-1)*(p-1) if a else 1
    f=1
    if m>1:
        v=p%m
        while v!=1:v=v*p%m;f+=1
    count=int(sp.totient(m))//f
    return {'prime':p,'order':d,'prime_to_p_order':m,'jet_length':e,'extension_degree':f,'factor_count':count}
def main():
    x=sp.symbols('x')
    hist={}
    checks=0
    for d in range(1,121):
        poly=sp.cyclotomic_poly(d,x)
        for p in (2,3,5,7,11,13,23,73):
            t=type_of(d,p)
            _,fs=sp.factor_list(poly,x,modulus=p)
            assert len(fs)==t['factor_count']
            assert all(sp.degree(f,x)==t['extension_degree'] and e==t['jet_length'] for f,e in fs)
            checks+=1
            key=('jet-' if t['jet_length']>1 else '')+('split' if t['extension_degree']==1 else 'extension')
            hist[key]=hist.get(key,0)+1
    table={d:[type_of(d,p) for p in (2,5,13,23,73,11)] for d in (5,7,9,11,13,21,23,35,37,73)}
    out={'factorization_checks':checks,'regime_counts':hist,'selected_factorizations':table}
    Path('prism.json').write_text(json.dumps(out,indent=2)+'\n')
    print('independent factorization checks',checks,hist,flush=True)
    print('order 37',table[37],flush=True)
if __name__=='__main__':main()
