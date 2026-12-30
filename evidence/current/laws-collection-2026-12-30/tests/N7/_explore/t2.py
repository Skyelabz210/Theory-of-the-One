import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
C = cp.load_contract()
M = C.M
S6 = C.S6
base=(260,365,584,819,242)
cfg1 = C.Config(base)
cfg2 = C.Config(base+(60061,))
T = list(range(1,421))+[484,1955,2920,11960,37960,60061]
print(len(T), len(set(T)))
Rs = lcm(*[a//gcd(M,a) for a in base]); print("R_sched", Rs, "R_cfg1", cfg1.R, "R_cfg2", cfg2.R)
def prim(n):
    f=set();p=2
    while p*p<=n:
        while n%p==0: f.add(p); n//=p
        p+=1
    if n>1:f.add(n)
    return f
from collections import Counter
cnt=Counter()
rows=[]
for b in T:
    g=gcd(M,b); h=b//g
    ps=prim(h) if h>1 else set()
    inn={p for p in ps if p in S6}; out={p for p in ps if p not in S6}
    cls = 'A' if h==1 else ('B' if not out else ('C' if not inn else 'D'))
    src = (Rs % h == 0)
    cover1 = cfg1.covering(b)
    cover2 = cfg2.covering(b)
    joint1 = (cfg1.R % h == 0)
    joint2 = (cfg2.R % h == 0)
    cnt[(cls, 'src' if src else 'nosrc', 'cov1' if cover1 else 'nocov1', 'joint1' if joint1 else 'nojoint1')]+=1
    rows.append((b,h,cls,src,cover1,joint1,cover2,joint2))
for k,v in sorted(cnt.items()): print(k,v)
print("A in-basis", sum(1 for r in rows if r[2]=='A'))
print("src readable", sum(1 for r in rows if r[3]), "cover1", sum(1 for r in rows if r[4]), "joint1", sum(1 for r in rows if r[5]), "cover2", sum(1 for r in rows if r[6]), "joint2", sum(1 for r in rows if r[7]))
print("joint-only1 (joint1 and not cover1):", [r[0] for r in rows if r[5] and not r[4]][:60], sum(1 for r in rows if r[5] and not r[4]))
print("src-readable but not cover1:", [r[0] for r in rows if r[3] and not r[4]], sum(1 for r in rows if r[3] and not r[4]))
print("cover1 but not src:", [r[0] for r in rows if r[4] and not r[3]])
print("unreadable under R_cfg1:", sum(1 for r in rows if not r[5]), " under Rs:", sum(1 for r in rows if not r[3]))
print("new in cfg2 cover:", [r[0] for r in rows if r[6] and not r[4]])
print("34:", [r for r in rows if r[0] in (34,242,484,391,60061,1955,11960,2920,37960)])
