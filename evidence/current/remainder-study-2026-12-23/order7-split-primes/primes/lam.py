import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
from fractions import Fraction as Fr
import numpy as np, json
C={'G0':1,'G1':-3,'G2':9}; names=['G0','G1','G2']
A={x:lift(x) for x in names}; L=len(A['G0'])
# t0 vs t1 equivalence check (exact): D_t0(n+1) == D_t1(n) on the common range
o=json.load(open('scan_split.json'))
maxd=0
for e in o:
    for c in e['all']:
        if c['t']==0:
            m=[d for d in e['all'] if d['X']==c['X'] and d['Y']==c['Y'] and d['t']==1 and d['s']==c['s']][0]
            maxd=max(maxd,abs(c['nz']-m['nz']))
print('max |nz(t=0)-nz(t=1)| over split cells:',maxd)
rows=[]
for l in [l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==1]:
    l2=l*l
    for X in names:
        for Y in names:
            r=l2*(1+D[Y])-D[X]
            if r.denominator!=1: continue
            r=int(r); K=min((L-1-r)//l2+1, L-1); n=np.arange(K)
            a=A[X][l2*n+r]; b=A[Y][n+1]; N=28*(n+1)+C[Y]
            # shift check vs t=0 version
            r0=r-l2
            if r0>=0:
                a0=A[X][l2*np.arange(1,K)+r0]; assert (a0==a[:-1]).all()
            off=(N%l)!=0
            U=int(np.count_nonzero((a!=0)|(b!=0)))
            Uoff=int(np.count_nonzero(((a!=0)|(b!=0))&off))
            cnt={lam:int(np.count_nonzero(a-lam*b)) for lam in range(-3,4)}
            cnto={lam:int(np.count_nonzero((a-lam*b)[off])) for lam in range(-3,4)}
            rows.append(dict(l=l,X=X,Y=Y,K=int(K),U=U,Uoff=Uoff,cnt=cnt,cnto=cnto))
json.dump(rows,open('lam_split.json','w'))
for rw in rows:
    best=min(rw['cnto'],key=lambda k:rw['cnto'][k])
    print(rw['l'],rw['l']%28,f"{rw['X']}<-{rw['Y']}",'K=%d U=%d Uoff=%d'%(rw['K'],rw['U'],rw['Uoff']),
          'offnz[lam=-3..3]=',[rw['cnto'][k] for k in range(-3,4)],'best_lam_off=%d ratio=%s'%(best,str(Fr(rw['cnto'][best],rw['Uoff'])) if rw['Uoff'] else '-'))
