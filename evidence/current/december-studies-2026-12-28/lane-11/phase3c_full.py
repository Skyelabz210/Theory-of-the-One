# Reading note: status words here (confirmed, does not yet match, open) are check states, not verdicts. Every result stays active.
from math import gcd, prod, isqrt
from itertools import combinations
N=500000
s=bytearray([1])*(N+1); s[0]=s[1]=0
for i in range(2,isqrt(N)+1):
    if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
P=[i for i in range(2,N+1) if s[i]]
def cov(ms):
    M=prod(ms); phi=prod(m-1 for m in ms)
    hit=set(p%M for p in P if M%p); hit={r for r in hit if gcd(r,M)==1}
    return phi,len(hit)
def sat_N(ms):
    M=prod(ms); phi=prod(m-1 for m in ms); seen=set()
    for p in P:
        if M%p==0: continue
        seen.add(p%M)
        if len(seen)==phi: return p
    return None
B=(3,5,7,11,13,17)
for k in (2,3,4,5,6):
    rows=[(c,)+cov(c) for c in combinations(B,k)]
    full=sum(1 for c,phi,h in rows if h==phi)
    print(f"codim {k}: {len(rows)} combos, {full} at 100%")
    for c,phi,h in rows:
        if h<phi: print("   ",c,f"{h}/{phi}", f"{100*h//phi}.{(10000*h//phi)%100:02d}%")
for ms in [(3,5,7,11),(2,3,5,7,11),(3,5,7,11,13),(2,3,5,7,11,13),(3,7,11,13)]:
    print("saturates (last needed prime)", ms, "phi", prod(m-1 for m in ms), "at p =", sat_N(ms))
