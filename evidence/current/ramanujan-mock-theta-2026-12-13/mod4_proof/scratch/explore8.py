import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys
from hecke import S0
import cypari2; pari=cypari2.Pari()
from collections import defaultdict
N=int(sys.argv[1]); s=S0(N)
res=defaultdict(set)
for q in (7,17,11,43):
  for m in range(1,N+1):
    M=60*m-1
    if M%q: continue
    p=M//q
    if not pari.isprime(p) or p==q: continue
    t = 'A' if s[m]!=0 else 'B'
    for mod in (120,240,480,960):
        res[(q,mod,p%mod)].add(t)
for mod in (120,240,480,960):
    amb=[k for k,v in res.items() if k[1]==mod and len(v)>1]
    print(mod, "ambiguous classes:", len(amb), "of", len([k for k in res if k[1]==mod]))
