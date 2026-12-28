"""R-4 form on orders 5/7 at absent primes: D = Q:X(l^2 n + r) - s Q:Y(n+t), locus L = {n : l | N_Y(n+t)}, N_Y(m) = den (m + d_Y).
For every (X, Y, t, s) with integer r: first nonzero off L (n_off), compared with l^2. Also first nonzero overall."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json
FAMS={'A':['f0','f1','psi0','psi1'],'B':['F0','F1','chi0','chi1'],'C':['phi0','phi1'],'G':['G0','G1','G2']}
out=[]
for fam,mem in FAMS.items():
    den=max(D[x].denominator for x in mem)
    for X in mem:
        TX=lift(X)
        for l in [p for p in range(7,400) if isp(p) and den%p and not present(fam,p)]:
            best=None
            for Y in mem:
                TY=lift(Y)
                for t in (0,1):
                    r=l*l*(t+D[Y])-D[X]
                    if r.denominator!=1 or r<0: continue
                    r=int(r); K=min((len(TX)-1-r)//(l*l)+1,len(TY)-t)
                    if K<8: continue
                    n=np.arange(K); N=den*(n+t)+int(den*D[Y]); onL=(N%l)==0
                    for s in (1,-1):
                        Dn=TX[l*l*n+r]-s*TY[n+t]
                        off=np.nonzero(Dn*(~onL))[0]; any_=np.nonzero(Dn)[0]
                        n_off=int(off[0]) if len(off) else K
                        rec=dict(fam=fam,X=X,Y=Y,l=l,r=r,t=t,s=s,K=int(K),n_off=n_off,n_first=int(any_[0]) if len(any_) else K,
                                 onL_nonzero=int(np.count_nonzero(Dn[onL][:max(1,n_off)])) if n_off else 0)
                        if best is None or rec['n_off']>best['n_off']: best=rec
            if best: out.append(best)
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'r4ext11.json'),'w'),indent=0)
for fam in FAMS:
    rows=[o for o in out if o['fam']==fam]
    print(f"== {fam}: absent (X,l) cells {len(rows)}; best n_off over (Y,t,s): max {max(o['n_off'] for o in rows)}; "
          f"cells with n_off=K (no off-locus nonzero in window): {sum(o['n_off']==o['K'] for o in rows)}")
    big=sorted(rows,key=lambda o:-o['n_off']/o['l'])[:10]
    for o in big: print(f"   {o['X']}->{o['Y']} l={o['l']} t={o['t']} s={o['s']:+d} K={o['K']} n_off={o['n_off']} (l^2/{(o['l']**2/max(o['n_off'],1)):.1f}) first nz={o['n_first']} onL nz before n_off={o['onL_nonzero']}")
    print("   n_off by l (first 14):",[(o['X'],o['l'],o['n_off']) for o in sorted(rows,key=lambda o:o['l'])[:14]])
