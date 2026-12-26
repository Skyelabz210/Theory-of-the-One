"""Norm-form (Z[sqrt7]) version, exact integers.
For Z in {G0,G1,G2}, N = 28 m + c_Z (c = 1, -3, 9), d_Z = 1, 5, 3:
  Q:Z(m) = sum_{(x,y) in Z^2, x^2 - 7 y^2 = N, x = d_Z mod 7} w(x,y)
  w = (-1)^y        if  x - 7|y| > A
  w = -(-1)^y       if -x - 7|y| > B
  w = 0             otherwise          (default A=0, B=7)
Compares with lift(Z) on m = 0..M."""
import sys, os, numpy as np
from math import isqrt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
CZ={'G0':(1,1),'G1':(-3,5),'G2':(9,3)}
M=int(sys.argv[1]) if len(sys.argv)>1 else 4000000
A=int(sys.argv[2]) if len(sys.argv)>2 else 0
B=int(sys.argv[3]) if len(sys.argv)>3 else 7
def gen(c,d,M,A,B):
    Nmax=28*M+c
    out=np.zeros(M+1,dtype=np.int64); offcong=0; offpar=0
    Y=isqrt(Nmax)+1
    for y in range(-Y,Y+1):
        ay=abs(y); sy=-1 if y%2 else 1
        xmax=isqrt(Nmax+7*y*y)
        # positive cone x > 7|y|+A  ; negative cone x < -7|y|-B
        for lo,hi,w in ((7*ay+A+1, xmax, sy), (-xmax, -7*ay-B-1, -sy)):
            if lo>hi: continue
            x0=lo+((d-lo)%7)
            if x0>hi: continue
            x=np.arange(x0,hi+1,7,dtype=np.int64)
            N=x*x-7*y*y
            ok=(N>=c)&(N<=Nmax)&((N-c)%28==0)
            bad=(N>=c)&(N<=Nmax)&~ok
            offcong+=int(bad.sum()); offpar+=int((((x[bad]+y)%2)==0).sum())
            np.add.at(out,(N[ok]-c)//28,w)
    return out,offcong,offpar
for Z,(c,d) in CZ.items():
    L=lift(Z); m=min(M,len(L)-1)
    G,oc,op=gen(c,d,m,A,B)
    print(f'{Z} c={c} d={d} A={A} B={B} m=0..{m}: mismatches={int((L[:m+1]!=G).sum())}; off-congruence points in range={oc} (of which x+y even: {op}); first10={G[:10].tolist()}')
