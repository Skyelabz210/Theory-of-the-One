"""(1) Are remainders at different absent primes the same series up to an integer factor on their common window?
(2) Growth: max|D| and sum|D|/K over doubling n-ranges, compared with the series itself."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json
from fractions import Fraction as Fr
rows=[o for o in json.load(open('scan1.json')) if not o['present']]
Dd={}
for o in rows:
    n,Dn=remainder(o['X'],o['X'],o['l'],o['r'],o['t'],o['s']); Dd[(o['X'],o['l'])]=Dn
print("== (1) exact proportionality D^(l) = c * D^(l') on the common window (both nonzero, window >= 20)")
for X in sorted(set(k[0] for k in Dd)):
    ls=sorted(l for (Y,l) in Dd if Y==X)
    groups=[]
    for l in ls:
        a=Dd[(X,l)]
        if not a.any(): continue
        placed=False
        for g in groups:
            b=Dd[(X,g[0])]; m=min(len(a),len(b))
            if m<20: continue
            i=int(np.nonzero(b[:m])[0][0]) if b[:m].any() else None
            if i is None or a[i]==0: continue
            c=Fr(int(a[i]),int(b[i]))
            if all(Fr(int(x))==c*int(y) for x,y in zip(a[:m],b[:m])): g.append(l); placed=True; break
        if not placed: groups.append([l])
    multi=[g for g in groups if len(g)>1]
    print(f"  {X:5s}: {len(ls)} absent primes, {len(groups)} classes; classes with >1 prime: {multi}")
print("\n== (2) growth over doubling ranges [2^k, 2^(k+1)) : max|D|, mean|D| (display only), and max|Q:X| over the matching m-range")
for X,l in [('F0',11),('phi0',11),('f0',13),('G0',29),('G1',19),('chi0',11),('psi1',13)]:
    if (X,l) not in Dd: print('  skip',X,l); continue
    Dn=Dd[(X,l)]; S=lift(X); line=[]
    k=0
    while (1<<(k+1))<=len(Dn):
        a,b=1<<k,1<<(k+1); seg=Dn[a:b]; ss=S[a:b]
        line.append(f"[{a},{b}):{int(abs(seg).max())}/{abs(seg).sum()/len(seg):.2f} vs {int(abs(ss).max())}")
        k+=1
    print(f"  {X} l={l} K={len(Dn)}: "+"  ".join(line[6:]))
