import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from fractions import Fraction
from collections import defaultdict, Counter
import cypari2; pari=cypari2.Pari()
from fast_mod4 import c_mod4
N=int(sys.argv[1])
for which,B,m0 in ((0,-1,1),(1,11,0)):
    c=c_mod4(N,which)
    st={mod:defaultdict(Counter) for mod in (2,4,8,3,5,15,16)}
    for m in range(m0,N+1):
        if c[m]%2==0: continue
        H=int(Fraction(str(pari.qfbhclassno(60*m+B))))
        sg= 1 if (int(c[m])-H)%4==0 else -1
        for mod in st: st[mod][m%mod][sg]+=1
    for mod in st:
        clean=all(len(v)==1 for v in st[mod].values())
        print(which,"mod",mod,"clean" if clean else "mixed", {k:dict(v) for k,v in sorted(st[mod].items())} if mod<=8 else "")
