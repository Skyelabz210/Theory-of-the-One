"""H-R3: for absent primes l < l' with l = l' (mod m), D^(l)(n) = c * D^(l')(n) holds for n below a clock.
Measure the agreement prefix P (first n where it fails, c fixed by the first nonzero term) for m in {den, 2den, 4den, 8den}."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json, collections
from fractions import Fraction as Fr
rows=[o for o in json.load(open('scan1.json')) if not o['present']]
Dd={(o['X'],o['l']):(remainder(o['X'],o['X'],o['l'],o['r'],o['t'],o['s'])[1],o['s'],o['r']) for o in rows}
den={'A':40,'B':30,'C':30,'G':28}
def prefix(a,b):
    m=min(len(a),len(b)); c=None
    for i in range(m):
        x,y=int(a[i]),int(b[i])
        if c is None:
            if x==0 and y==0: continue
            if x==0 or y==0: return i,None,m
            c=Fr(x,y); continue
        if Fr(x)!=c*y: return i,c,m
    return m,c,m
for X in ['f0','psi0','F0','F1','chi0','phi0','G0','G1','G2']:
    fam=FAM[X]; d=den[fam]
    ls=sorted(l for (Y,l) in Dd if Y==X)
    print(f"== {X} (den {d})")
    for mult in (1,2,4,8):
        m=d*mult; out=[]
        for i,l in enumerate(ls):
            for l2 in ls[i+1:]:
                if (l2-l)%m==0:
                    P,c,W=prefix(Dd[(X,l)][0],Dd[(X,l2)][0])
                    out.append((l,l2,P,W,str(c)))
        if not out: continue
        full=sum(1 for o in out if o[2]==o[3])
        print(f"   mod {m:3d}: pairs {len(out)}, agree on whole window {full}; (l,l',prefix,window,c): {[(a,b,p,w,c) for a,b,p,w,c in out[:14]]}")
