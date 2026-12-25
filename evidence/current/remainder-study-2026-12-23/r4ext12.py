"""R-4 form, orders 5/7, absent primes. D = Q:X(l^2 n + r) - s Q:Y(n+t). For loci L in {l|N_Y(n+t), l|n, l|(n+t)}:
n_off = first n with D(n) != 0 and n not in L. Best over (Y, t, s). R-4 for order 3 had the locus l | n."""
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
            best={}
            for Y in mem:
                TY=lift(Y)
                for t in (0,1):
                    r=l*l*(t+D[Y])-D[X]
                    if r.denominator!=1 or r<0: continue
                    r=int(r); K=min((len(TX)-1-r)//(l*l)+1,len(TY)-t)
                    if K<8: continue
                    n=np.arange(K)
                    loci={'l|N':(den*(n+t)+int(den*D[Y]))%l==0,'l|n':n%l==0,'l|n+t':(n+t)%l==0}
                    for s in (1,-1):
                        Dn=TX[l*l*n+r]-s*TY[n+t]
                        for nm,onL in loci.items():
                            off=np.nonzero(Dn*(~onL))[0]; n_off=int(off[0]) if len(off) else K
                            if nm not in best or n_off>best[nm][0]: best[nm]=(n_off,Y,t,s,K)
            for nm,(n_off,Y,t,s,K) in best.items():
                out.append(dict(fam=fam,X=X,l=l,locus=nm,n_off=n_off,Y=Y,t=t,s=s,K=K))
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'r4ext12.json'),'w'),indent=0)
for fam in FAMS:
    for nm in ('l|N','l|n','l|n+t'):
        rows=[o for o in out if o['fam']==fam and o['locus']==nm]
        top=sorted(rows,key=lambda o:-o['n_off'])[:6]
        clock=[o for o in rows if o['n_off']>=o['l']]   # at least l terms clean off the locus
        print(f"{fam} {nm:6s}: cells {len(rows)}, cells with n_off >= l: {len(clock)}; top: "
              + "; ".join(f"{o['X']}->{o['Y']} l={o['l']} s={o['s']:+d} t={o['t']} n_off={o['n_off']}/K={o['K']}" for o in top))
