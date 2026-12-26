import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
import numpy as np
from math import isqrt
C={'G0':1,'G1':-3,'G2':9}
for x in C:
    a=lift(x); n=np.arange(len(a)); N=28*n+C[x]
    Nn=np.maximum(N,0); s=np.sqrt(Nn.astype(np.float64)).astype(np.int64)
    # exact integer square test with correction
    for d in (-1,0,1): pass
    sq=np.zeros(len(a),bool)
    for d in (-1,0,1):
        k=s+d; sq|=(k>=0)&(k*k==N)
    odd=(a%2)!=0
    # exact recheck of every flagged/odd index with isqrt
    idx=np.nonzero(odd|sq)[0]
    ok=all(((int(a[i])%2)!=0)==(int(N[i])>=0 and isqrt(int(N[i]))**2==int(N[i])) for i in idx)
    print(x,'odd count',int(odd.sum()),'square-N count',int(sq.sum()),'odd<=>N square on all n:',bool((odd==sq).all()) and ok,
          'values at squares:',sorted(set(int(v) for v in a[sq])))
