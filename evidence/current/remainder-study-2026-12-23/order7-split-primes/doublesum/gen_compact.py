"""Compact symmetric norm-form version (exact integers):
  Q:Z(m) = (d_Z/7) * sum_{y in Z, 42 y^2 < N, N + 7 y^2 = X^2, X > 0} (-1)^y (X/7),  N = 28 m + c_Z
  (c,d) = G0:(1,1), G1:(-3,5), G2:(9,3); (./7) Legendre symbol; (1/7)=+1, (5/7)=(3/7)=-1."""
import sys, os, numpy as np
from math import isqrt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
CZ={'G0':(1,1),'G1':(-3,5),'G2':(9,3)}
LEG7=np.array([0,1,1,-1,1,-1,-1],dtype=np.int64)
M=int(sys.argv[1]) if len(sys.argv)>1 else 4000000
def gen(c,d,M):
    Nmax=28*M+c; out=np.zeros(M+1,dtype=np.int64); y=0
    while 42*y*y<Nmax:
        X=np.arange(7*y+1, isqrt(Nmax+7*y*y)+1, dtype=np.int64)
        N=X*X-7*y*y
        ok=(N>=0)&(N<=Nmax)&((N-c)%28==0)
        w=LEG7[d%7]*LEG7[X[ok]%7]*(-1 if y%2 else 1)*(1 if y==0 else 2)  # y and -y
        np.add.at(out,(N[ok]-c)//28,w)
        y+=1
    return out
for Z,(c,d) in CZ.items():
    L=lift(Z); m=min(M,len(L)-1); G=gen(c,d,m)
    print(f'{Z} c={c} d={d} (d/7)={LEG7[d%7]} m=0..{m}: mismatches={int((L[:m+1]!=G).sum())}; nonzero={int((G!=0).sum())}; max|coef|={int(abs(G).max())}')
