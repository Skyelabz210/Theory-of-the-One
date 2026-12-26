import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
M=400
T={k:lift(k)[:M+1].tolist() for k in ('G0','G1','G2')}
def ds(d,e,c,R=40):
    out=[0]*(M+1)
    for r in range(-R,R):
        for s in range(-R,R):
            if (r>=0)!=(s>=0): continue
            num=3*r*r+8*r*s+3*s*s+d*r+e*s
            if num%2: return None
            ex=num//2+c
            if 0<=ex<=M: out[ex]+=(1 if r>=0 else -1)*(-1)**((r+s)%2)
    return out
for d,e,c in itertools.product(range(-9,10),range(-9,10),range(-3,4)):
    if d>e: continue
    B=ds(d,e,c)
    if B is None: continue
    for k,A in T.items():
        if A==B: print(k,'d,e,c=',d,e,c)
