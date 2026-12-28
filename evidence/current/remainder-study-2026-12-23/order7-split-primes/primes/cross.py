import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift, D, leg
from fractions import Fraction as Fr
from collections import Counter, defaultdict
import numpy as np
C={'G0':1,'G1':-3,'G2':9}
cells=[(3,'G0','G1'),(19,'G1','G0'),(29,'G0','G0'),(31,'G0','G1'),(53,'G0','G1'),(83,'G0','G0'),(137,'G0','G1')]
def feats(N,l):
    return {'(N/l)':leg(N,l),'N%3':N%3,'N%8':N%8,'(N/3)':leg(N,3),'(N/5)':leg(N,5),'(N/7)':leg(N,7)}
for l,X,Y in cells:
    l2=l*l; r=int(l2*(1+D[Y])-D[X]); a=lift(X); b=lift(Y)
    K=min((len(a)-1-r)//l2+1,len(b)-1); n=np.arange(K); A=a[l2*n+r]; B=b[n+1]; N=28*(n+1)+C[Y]
    idx=[int(k) for k in np.nonzero(((N%l)!=0)&(B!=0))[0]]
    tab=defaultdict(Counter)
    for k in idx:
        q=Fr(int(A[k]),int(B[k])); Nk=int(N[k])
        for f,v in feats(Nk,l).items(): tab[f][(v,str(q))]+=1
    print(f'l={l} {X}<-{Y} off-locus b!=0 points={len(idx)}')
    for f in tab:
        vs=sorted(set(v for v,_ in tab[f]))
        print('   ',f,' ; '.join(f"{v}: "+', '.join(f"{q}x{c}" for (vv,q),c in sorted(tab[f].items(),key=lambda t:-t[1]) if vv==v)[:80] for v in vs))
