import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd
C = cp.load_contract(); M = C.M
SCHED=(260,365,584,819,242)
cfg=C.Config(SCHED)
ex = set(SCHED)|{30031,30029}
blocks={292:[],146:[],73:[]}
for b in range(2,3000001):
    if b in ex: continue
    h=b//gcd(M,b)
    if h in blocks and len(blocks[h])<{292:30,146:31,73:39}[h]:
        blocks[h].append(b)
print({h:(len(v), v[-1] if v else None) for h,v in blocks.items()})
# refused targets & sister_for distinct count
T=list(range(1,421))+[484,1955,2920,11960,37960,60061]
ref=[b for b in T if not cfg.readable(b)]
sf=sorted({C.sister_for(b) for b in ref})
print(len(ref), len(sf), sf[:20], max(sf))
print([ (s, s//gcd(M,s)) for s in sf if s//gcd(M,s) > 20000][:10])
