import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
C = cp.load_contract(); M=C.M
base=(260,365,584,819,242)
cfg1=C.Config(base); cfg2=C.Config(base+(60061,)); cfg3=C.Config(base+(391,184))
T=list(range(1,421))+[484,1955,2920,11960,37960,60061]
hb=lambda b:b//gcd(M,b)
for name,cfg in (("C1",cfg1),("C2",cfg2),("C3",cfg3)):
    cov=[b for b in T if cfg.readable(b)]
    jo=[b for b in T if (cfg.R % hb(b)==0) and not cfg.readable(b)]
    print(name,"R",cfg.R,"single-cover",len(cov),"joint-only",len(jo),jo)
print("C3 new vs C1:",[b for b in T if cfg3.readable(b) and not cfg1.readable(b)])
print("C2 sister_for(34)",C.sister_for(34),"sister_for(391)",C.sister_for(391),"sister_for(11960)",C.sister_for(11960),"sister_for(1955)",C.sister_for(1955))
# chain availability
avail={292:[],146:[],73:[]}
excl=set(base)|{30031,30029}
for b in range(2,3_000_001):
    h=b//gcd(M,b)
    if h in avail and len(avail[h])<60 and b not in excl and cfg1.readable(b):
        avail[h].append(b)
for h in avail: print(h,len(avail[h]),avail[h][:5],avail[h][-3:])
