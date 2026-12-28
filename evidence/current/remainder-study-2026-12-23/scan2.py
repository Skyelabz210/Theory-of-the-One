import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json, math
from fractions import Fraction as Fr
rows=json.load(open('scan1.json'))
def issq(x): return x>=0 and math.isqrt(x)**2==x
# 1) family G absent cells (cut off before)
print("== family G absent cells, l<=200")
for o in rows:
    if o['fam']=='G' and not o['present'] and o['l']<=200:
        print(f"  {o['X']} l={o['l']:3d} (mod 7={o['lmod']}) r={o['r']} t={o['t']} s={o['s']:+d} K={o['K']} zp={o['zero_prefix']} nnz={o['nnz']} ({o['nnz']/o['K']:.3f}) max|D|={o['maxabs']} half={o['maxabs_half']} n={o['first_n'][:4]} D={o['first_D'][:4]}")
# 2) theta-support test on sparse cells: is support n in {n: a*n+c square} for a fixed (a,c)?
print("\n== sparse cells (nnz/K<0.4): support test a*n+c = square")
AS=[24,40,60,120,28,56,168,280,840]
for o in rows:
    if o['present'] or o['nnz']==0 or o['nnz']/o['K']>=0.40: continue
    n,Dn=remainder(o['X'],o['X'],o['l'],o['r'],o['t'],o['s']); sup=[int(i) for i in np.nonzero(Dn)[0]]
    hit=None
    for a in AS:
        for c in range(0,a):
            if all(issq(a*i+c) for i in sup): hit=(a,c); break
        if hit: break
    vals=sorted(set(int(Dn[i]) for i in sup))
    print(f"  {o['X']:5s} l={o['l']:3d} nnz={len(sup):5d}/{o['K']:6d} values={vals[:8]} support[:10]={sup[:10]} theta(a,c)={hit}")
