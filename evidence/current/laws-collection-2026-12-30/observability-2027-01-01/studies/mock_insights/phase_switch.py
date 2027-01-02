"""Exact finite-block compiler for the other three original third-order functions.
Pointwise root-of-unity series (not a claim about radial limits at poles).
"""
from math import gcd
from pathlib import Path
import json
from cyclotomic import shifted,reduce,plus
def factor(a,j,kind):
    b=shifted(a,j)
    if kind=='plus':return plus(a,b)
    if kind=='minus':return [x-y for x,y in zip(a,b)]
    if kind=='chi':return [x-y+z for x,y,z in zip(a,b,shifted(b,j))]
    raise ValueError(kind)
def block(d,fun):
    one=[1]+[0]*(d-1)
    if fun=='chi':
        k=d;kind='chi';indices=[j for j in range(1,k+1)];start=0
        P=(0,1,3,4,3,1)[d%6];eps=1
    elif fun=='phi':
        k=d//gcd(d,2);kind='plus';indices=[2*j for j in range(1,k+1)];start=0
        P=2 if k%2 else 0;eps=1 if d%2 else (-1 if k%2 else 1)
    elif fun=='psi':
        k=d if d%2 else d//2;kind='minus';indices=[2*j-1 for j in range(1,k+1)];start=1
        P=0 if d%2 else 2;eps=1 if d%2 else (-1 if k%2 else 1)
    else:raise ValueError(fun)
    prod=one
    for j in indices:prod=factor(prod,j,kind)
    assert reduce(prod,d)==reduce([P],d),(fun,d,P)
    if P==0:return {'status':'denominator-zero','period':k,'product':0}
    suffix=one;S=[0]*d
    # For n=0..k-1, include full-period factor k in the suffix, not for n=k.
    for n in range(k,-1,-1):
        if start<=n<start+k:S=plus(S,shifted(suffix,n*n))
        if n>0:suffix=factor(suffix,indices[n-1],kind)
    assert reduce(suffix,d)==reduce([P],d)
    v=reduce(S,d)
    den=P-eps
    return {'status':'convergent-direct-root' if P>1 else 'unit-lap-no-pointwise-convergence','period':k,'product':P,'phase':eps,'normalizer':den,'scaled_coefficients':v}
def main():
    from collections import Counter
    hist=Counter();chi_unit=Counter();rows=[]
    for d in range(1,401):
        for f in ('phi','psi','chi'):
            r=block(d,f);hist[(f,r['status'])]+=1
            if f=='chi' and r['product']==1:chi_unit['zero_block' if not any(r['scaled_coefficients']) else 'nonzero_block']+=1
            info={k:v for k,v in r.items() if k!='scaled_coefficients'}
            if 'scaled_coefficients' in r:info['height']=max(map(abs,r['scaled_coefficients']))
            rows.append({'order':d,'function':f,**info})
    selected=[{'order':d,'function':f,**block(d,f)} for d in (1,2,3,4,5,6,7,9,11,12,13,23,37,73) for f in ('phi','psi','chi')]
    out={'orders':[1,400],'product_identities':1200,'counts':{f'{k[0]}:{k[1]}':v for k,v in hist.items()},'chi_unit_lap_block_counts':dict(chi_unit),'selected_vectors':selected,'classification_rows':rows}
    Path('phase_switch.json').write_text(json.dumps(out,indent=2)+'\n');print(out['counts'],out['chi_unit_lap_block_counts'],flush=True)
if __name__=='__main__':main()
