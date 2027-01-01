import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
from collections import defaultdict
C = cp.load_contract(); M=C.M
base=(260,365,584,819,242)
cfg1 = C.Config(base)
byh=defaultdict(list)
for b in range(2, 20001):
    if cfg1.readable(b):
        h=b//gcd(M,b)
        if h>1: byh[h].append(b)
for h in sorted(byh): print(h, len(byh[h]), byh[h][:6])
