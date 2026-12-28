"""Derived sign rule (hypothesis): at a prime l != 2,7 with Q:X(l^2 n + r) = s Q:Y(n+t) + D(n),
 Y is fixed by N_Y = l^{-2}(28(l^2 n+r)+c_X), and s = (l/7)(d_X/7)(d_Y/7) with d = 1,5,3 for G0,G1,G2.
 Inert l ((7/l)=-1): prediction D == 0. Checks predicted s and D on the whole window, all l<200."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import numpy as np
from lib import lift, D, leg, isp, rt
L7=[0,1,1,-1,1,-1,-1]; dd={'G0':1,'G1':5,'G2':3}
Zs=['G0','G1','G2']; rows=[]; bad=0
for l in [p for p in range(3,200) if isp(p) and p!=7]:
    for X in Zs:
        for Y in Zs:
            q=rt(X,Y,l)
            if q is None: continue
            r,t=q; A=lift(X); B=lift(Y)
            K=min((len(A)-1-r)//(l*l)+1, len(B)-t); n=np.arange(K)
            s=L7[l%7]*L7[dd[X]]*L7[dd[Y]]
            Dn=A[l*l*n+r]-s*B[n+t]
            nz=int((Dn!=0).sum()); inert=(leg(7,l)==-1)
            if inert and nz: bad+=1
            rows.append((l,X,Y,r,t,s,'inert' if inert else 'split',K,nz))
            if not inert and nz==0: bad+=1
print('l X Y r t s_pred type K nonzeroD'); [print(*rw) for rw in rows if rw[0]<60]
print('total cells',len(rows),'inert cells with D!=0:',sum(1 for rw in rows if rw[6]=='inert' and rw[8]),'split cells with D==0:',sum(1 for rw in rows if rw[6]=='split' and rw[8]==0))
c=[rw for rw in rows if rw[0]==53]; print('l=53 rows:',c)
