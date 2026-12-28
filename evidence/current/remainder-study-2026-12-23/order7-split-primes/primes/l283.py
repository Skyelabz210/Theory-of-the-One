import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D
import numpy as np
l=283; l2=l*l; X,Y='G1','G2'; C={'G0':1,'G1':-3,'G2':9}
for t in (0,1):
    r=l2*(t+D[Y])-D[X]; assert r.denominator==1; r=int(r)
    a=lift(X); b=lift(Y); K=min((len(a)-1-r)//l2+1,len(b)-t); n=np.arange(K)
    A=a[l2*n+r]; B=b[n+t]; N=28*(n+t)+C[Y]
    Dv=A+3*B
    nz=np.nonzero(Dv)[0]
    print('l=283 X=G1 Y=G2 t=%d r=%d K=%d  D=a+3b nonzero n:'%(t,r,K),[(int(k),int(N[k]),int(A[k]),int(B[k]),int(Dv[k]),'l|N' if N[k]%l==0 else 'off') for k in nz])
    print('   b!=0 count',int(np.count_nonzero(B)),' pairs (a,b) where b!=0:',sorted(set((int(A[k]),int(B[k])) for k in np.nonzero(B)[0])))
