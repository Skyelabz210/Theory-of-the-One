"""H-R2 (Hecke split-prime law): at absent l, Q:X(l^2 n + r) - lam*Q:Y(n+t) is supported only on n with l | N_Y(n+t),
N_Y(m) = den*(m + d_Y). Exact integers. Report best lam in -4..4 for every (X,Y,l,r)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json
FAMS={'A':['f0','f1','psi0','psi1'],'B':['F0','F1','chi0','chi1'],'C':['phi0','phi1'],'G':['G0','G1','G2']}
res=[]
for fam,mem in FAMS.items():
    den=max(D[x].denominator for x in mem)
    for X in mem:
        TX=lift(X)
        for l in [p for p in range(7,400) if isp(p) and den%p]:
            for Y in mem:
                for t in (0,1):
                    r=l*l*(t+D[Y])-D[X]
                    if r.denominator!=1 or r<0: continue
                    r=int(r); TY=lift(Y)
                    K=min((len(TX)-1-r)//(l*l)+1,len(TY)-t)
                    if K<8: continue
                    n=np.arange(K); T=TX[l*l*n+r]; B=TY[n+t]
                    N=den*(n+t)+int(den*D[Y])
                    off=(N%l)!=0
                    best=None
                    for lam in range(-4,5):
                        R=T-lam*B
                        bad=int(np.count_nonzero(R[off]))
                        if best is None or bad<best[1]: best=(lam,bad,int(np.count_nonzero(R)),int(np.count_nonzero(~off)))
                    res.append(dict(fam=fam,X=X,Y=Y,l=l,r=r,t=t,K=int(K),present=present(fam,l),lam=best[0],off_support_nonzero=best[1],
                                    total_nonzero=best[2],n_with_l_div_N=best[3]))
json.dump(res,open('hecke4.json','w'),indent=0)
import collections
for fam in FAMS:
    cells=[o for o in res if o['fam']==fam and o['t']==0]
    ab=[o for o in cells if not o['present']]
    hold=[o for o in ab if o['off_support_nonzero']==0]
    print(f"== {fam}: absent-prime (X,Y,l) cells with integer r (t=0): {len(ab)}; law H-R2 holds (0 nonzero off l|N): {len(hold)}")
    by=collections.defaultdict(list)
    for o in hold: by[o['l']].append(f"{o['X']}->{o['Y']} lam={o['lam']:+d} K={o['K']} nz={o['total_nonzero']}")
    for l in sorted(by)[:40]: print(f"   l={l:3d}: "+"; ".join(by[l]))
    fails=[o for o in ab if o['off_support_nonzero']>0]
    ls=sorted(set(o['l'] for o in fails))
    print(f"   absent primes with at least one cell, none holding: {sorted(set(ls)-set(by))[:40]}")
