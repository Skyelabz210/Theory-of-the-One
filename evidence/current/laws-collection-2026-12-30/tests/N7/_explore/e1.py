import sys, time
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
C = cp.load_contract(); M = C.M
base=(260,365,584,819,242)
cfg=C.Config(base)
T=list(range(1,421))+[484,1955,2920,11960,37960,60061]
cov={}
for b in T:
    a=cfg.covering(b)
    cov.setdefault(a,[]).append(b)
for a in cov: print(a, len(cov[a]), cov[a][:12])
# timing for 584 full-period sweep portion
tg=[b for b in cov[584] if b//gcd(M,b)>1]
print("584 targets", len(tg), tg)
t0=time.monotonic_ns()
n=200000
bad=0
for x in range(-n//2, n//2):
    st=C.State.ingest(cfg,x,"e1",0)
    for b in tg:
        if st.transduce(b)!=x%b: bad+=1
t1=time.monotonic_ns()
print("us per state (ingest + %d transduce)"%len(tg), (t1-t0)//1000//n, "bad",bad)
