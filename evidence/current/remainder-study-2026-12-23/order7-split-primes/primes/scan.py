import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg, isp
from fractions import Fraction as Fr
import numpy as np, json
C={'G0':1,'G1':-3,'G2':9}
names=['G0','G1','G2']
A={x:lift(x) for x in names}
L=len(A['G0'])
mode=sys.argv[1] if len(sys.argv)>1 else 'split'
want = 1 if mode=='split' else -1
primes=[l for l in range(3,400) if isp(l) and l!=7 and leg(7,l)==want]
out=[]
for l in primes:
    l2=l*l; cells=[]
    for X in names:
        for Y in names:
            for t in (0,1):
                r=l2*(t+D[Y])-D[X]
                if r.denominator!=1 or r<0: continue
                r=int(r)
                K=min((L-1-r)//l2+1, L-t)
                n=np.arange(K)
                a=A[X][l2*n+r]; b=A[Y][n+t]
                N=28*(n+t)+C[Y]
                assert all(28*(l2*int(k)+r)+C[X]==l2*int(m) for k,m in zip(n[:3],N[:3]))
                for s in (1,-1):
                    Dv=a-s*b
                    nz=np.nonzero(Dv)[0]
                    on=[int(k) for k in nz if N[k]%l==0]
                    off=[int(k) for k in nz if N[k]%l!=0]
                    vals=sorted(set(int(Dv[k]) for k in nz))
                    cells.append(dict(l=l,lmod28=l%28,l2mod28=l2%28,X=X,Y=Y,t=t,s=s,r=r,K=int(K),nz=int(len(nz)),
                        bnz=int(np.count_nonzero(b)),anz=int(np.count_nonzero(a)),
                        vals=vals,on=len(on),off=len(off),
                        on_l2=sum(1 for k in on if N[k]%l2==0),
                        first_nz=(int(nz[0]),int(N[nz[0]])) if len(nz) else None,
                        first_off=(off[0],int(N[off[0]]),str(Fr(int(N[off[0]]),l2))) if off else None,
                        first_on=(on[0],int(N[on[0]])) if on else None,
                        allvals_even=all(v%2==0 for v in vals)))
    m=min(c['nz'] for c in cells)
    best=[c for c in cells if c['nz']==m]
    out.append(dict(l=l,best=best,all=cells))
json.dump(out,open(f'scan_{mode}.json','w'))
for o in out:
    for c in o['best']:
        print(c['l'],c['lmod28'],c['l2mod28'],f"{c['X']}<-{c['Y']}",'t=%d s=%+d r=%d'%(c['t'],c['s'],c['r']),
              'K=%d nz=%d bnz=%d on=%d(l2:%d) off=%d'%(c['K'],c['nz'],c['bnz'],c['on'],c['on_l2'],c['off']),
              'vals=%s'%c['vals'],'first_off=%s'%(c['first_off'],),'first_on=%s'%(c['first_on'],))
