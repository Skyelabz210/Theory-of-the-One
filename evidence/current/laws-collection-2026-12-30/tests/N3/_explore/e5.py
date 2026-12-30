import time
import numpy as np
from math import gcd
M=30030
S=(260,365,584,819,242)
L=289369080
pairs=[(i,j,gcd(S[i],S[j])) for i in range(5) for j in range(i+1,5) if gcd(S[i],S[j])>1]
print(pairs)
CH=1<<21
t=time.monotonic_ns()
viol=0
kern=0
for start in range(0, 20*CH, CH):
    x=np.arange(start, min(start+CH, L), dtype=np.int64)
    r=x%M
    s=[x%a for a in S]
    for i,a in enumerate(S):
        d=gcd(M,a)
        viol+=int(np.count_nonzero((s[i]-r)%d))
    for i,j,g in pairs:
        viol+=int(np.count_nonzero((s[i]-s[j])%g))
    z=(r==0)
    for si in s: z&=(si==0)
    kern+=int(np.count_nonzero(z))
dt=(time.monotonic_ns()-t)//10**6
print("20 chunks ms", dt, "viol", viol, "kern", kern, "projected total ms", dt*(L//CH+1)//20)
