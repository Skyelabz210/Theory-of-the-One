# Reading note: status words here are check states, not verdicts. Every result stays active.
# Boundary readout: inverse Vandermonde over the 16 embeddings, public denominator D^n, direct weighted CRT per coordinate.
import sys, pickle; import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import exact_abc as E
from fractions import Fraction as F
out=pickle.load(open(os.path.join(HERE,'abc_evolve_24.pkl'),'rb'))
D=50000000; c=F(8333333,D)
def mul(a,b):  # Q[zeta]/(zeta^16+1)
    r=[F(0)]*16
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:
                    k=i+j
                    if k<16: r[k]+=x*y
                    else: r[k-16]-=x*y
    return r
lam=[F(0)]*16; lam[0]=1-2*c; lam[1]=c; lam[15]=-c   # 1 + c(z + z^-1 - 2), z^-1 = -z^15
def coords_mod_p(p,res,n):
    g=E.prim_root32(p); i16=pow(16,-1,p)
    return [ i16*sum(r[4][n-1]*pow(g,(-t*j)%32,p) for (t,_,_,_,r4) in [(x[0],0,0,0,x) for x in res] for r in [r4]) %p for j in range(16)]
def crt(rs,ps):
    M=1
    for p in ps: M*=p
    X=sum(r*(M//p)*pow(M//p,-1,p) for r,p in zip(rs,ps))%M     # direct weighted CRT
    return X-M if X>M//2 else X
for n in (1,2,5,10,19,20):
    exact=[1]+[0]*15; exact=[F(x) for x in exact]
    for _ in range(n): exact=mul(exact,lam)
    want=[int(x*D**n) for x in exact]; assert all((x*D**n).denominator==1 for x in exact)
    per=[(p,[(v*pow(D,n,p))%p for v in coords_mod_p(p,res,n)]) for p,res in out]
    reads={}
    for k in (20,21,22,23,24):
        ps=[q for q,_ in per[:k]]; reads[k]=[crt([v[j] for _,v in per[:k]],ps) for j in range(16)]
    stable=all(reads[k]==reads[24] for k in (21,22,23)) if n<=20 else None
    bits=max(abs(x).bit_length() for x in want)
    print(f"n={n:2d} coord bits={bits:3d} read(24 lanes)==exact Fraction power: {reads[24]==want}  stable over 21..24 lanes: {stable}  nonzero coords at j={[j for j in range(16) if want[j]]}")
    if n in (1,19):
        print("   D^n*lambda^n coords j=0,1,15:", want[0], want[1], want[15])
import math
lam_real=1-2*c+2*c*F(math.cos(math.pi/16)) # display only
print("display only: lambda ~", float(lam_real), " 2000*lambda^19 ~", 2000*float(lam_real)**19, " 2000*lambda^20 ~", 2000*float(lam_real)**20)
