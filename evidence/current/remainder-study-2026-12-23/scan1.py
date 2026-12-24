import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json
SER=['f0','f1','psi0','psi1','F0','F1','chi0','chi1','phi0','phi1','G0','G1','G2']
out=[]
for X in SER:
    fam=FAM[X]; mod=7 if fam=='G' else 5
    for l in [p for p in range(5,401) if isp(p) and p not in (5,7)]:
        q=rt(X,X,l)
        if q is None: continue
        r,t=q; best=None
        for s in (1,-1):
            n,Dn=remainder(X,X,l,r,t,s); nz=np.nonzero(Dn)[0]; K=len(n)
            z=int(nz[0]) if len(nz) else K
            rec=dict(X=X,fam=fam,l=l,lmod=l%mod,present=present(fam,l),r=r,t=t,s=s,K=K,zero_prefix=z,nnz=int(len(nz)),
                     first_D=[int(Dn[i]) for i in nz[:6]],first_n=[int(i) for i in nz[:6]],maxabs=int(abs(Dn).max()) if K else 0,
                     maxabs_half=int(abs(Dn[:K//2]).max()) if K>1 else 0)
            if best is None or rec['zero_prefix']>best['zero_prefix']: best=rec
        out.append(best)
json.dump(out,open('scan1.json','w'),indent=0)
for fam in 'ABCG':
    rows=[o for o in out if o['fam']==fam]
    pres=[o for o in rows if o['present']]; ab=[o for o in rows if not o['present']]
    print(f"== family {fam}: same-function cells with integer r: {len(rows)}; present {len(pres)} (all D=0: {all(o['nnz']==0 for o in pres)}); absent {len(ab)}")
    for o in ab[:400]:
        if o['l']>200: continue
        print(f"  {o['X']:5s} l={o['l']:3d} (l mod {7 if fam=='G' else 5}={o['lmod']}) r={o['r']:6d} t={o['t']} s={o['s']:+d} K={o['K']:6d} zero-prefix={o['zero_prefix']:5d} nnz={o['nnz']:6d} ({o['nnz']/max(o['K'],1):.3f}) max|D|={o['maxabs']:3d} half={o['maxabs_half']:3d} first n={o['first_n'][:4]} D={o['first_D'][:4]}")
