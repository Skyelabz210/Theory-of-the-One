"""Generator: (q;q)_inf F_j(q) from Hickerson-type double sums (exact integers).
  S_Z(q) = sum_{r,s>=0} (-1)^{r+s} q^{Q_Z(r,s)} - sum_{r,s<0} (-1)^{r+s} q^{Q_Z(r,s)}
  Q_Z(r,s) = (3r^2 + 8rs + 3s^2 + d(r+s))/2 + c,  (d,c) = G0:(1,0), G1:(5,1), G2:(3,0)
Compares with lift(Z) on n = 0..M."""
import sys, os, numpy as np
from math import isqrt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
PAR={'G0':(1,0),'G1':(5,1),'G2':(3,0)}
if len(sys.argv)>2: PAR={sys.argv[2]:tuple(map(int,sys.argv[3:5]))}
M=int(sys.argv[1]) if len(sys.argv)>1 else 4000000
def gen(d,c,M):
    out=np.zeros(M+1,dtype=np.int64)
    for sgn in (1,-1):
        # sgn=+1: r,s>=0 ; sgn=-1: r,s<=-1  (write r=-1-a, s=-1-b, a,b>=0)
        s=0
        while True:
            S=s if sgn==1 else -1-s
            # exponent as function of r along the half-line; find r-range with 0<=ex<=M
            rs=[]; r_lo=0
            # monotone in a for a large enough; just scan with vector chunks
            a=np.arange(0, 2*isqrt(2*M)+10, dtype=np.int64)
            R=a if sgn==1 else -1-a
            num=3*R*R+8*R*S+3*S*S+d*(R+S)
            assert (num%2==0).all()
            ex=num//2+c
            if ex.min()>M: break
            ok=(ex>=0)&(ex<=M)
            sign=np.where(((R+S)%2)==0,1,-1)*sgn
            np.add.at(out, ex[ok], sign[ok])
            s+=1
    return out
for Z,(d,c) in PAR.items():
    A=lift(Z); m=min(M,len(A)-1)
    B=gen(d,c,m)
    mis=int((A[:m+1]!=B).sum())
    print(f'{Z} d={d} c={c} n=0..{m}: mismatches={mis}; first10 gen={B[:10].tolist()}')
