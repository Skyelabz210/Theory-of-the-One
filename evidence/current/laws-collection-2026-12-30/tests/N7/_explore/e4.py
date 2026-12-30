import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
C = cp.load_contract(); M = C.M
cfg = C.Config((260,365,584,819,242))
# (a) drop-star behaviour
bad_ok = []
for K0 in (15014, 15015, 15016, -15014, -15015, -15016, -15017, 40000, -40000):
    x = K0*M + 5
    st = C.State.ingest(cfg, x, "e", 0)
    d = st.but(star=())
    print(K0, "star", len(st.star), "boundary_X(no star)==x:", d.boundary_X()==x, " K_signed active", st.K_signed())
# (b) V2 numbers
A0=M+1; A1=M*A0+1
def sg(c,n): return c if 2*c<n else c-n
for K0 in (450915465, 450915466, -450915465, -450915466, 0, -1):
    num = sg(K0 % A1, A1) - (K0 % A0)
    print("V2", K0, num % A0 == 0, (num//A0 if num % A0==0 else None), K0//A0)
print("A1", A1, (A1-1)//2, A0*15015)
# (c) hot lift mutant counts
cnt=0
for x in range(5256):
    r36=x%36; o=x%584
    c = r36 if (r36 - o) % 4 == 0 else r36+36   # match mod 4 : first candidate that matches
    if c != x % 72: cnt+=1
print("match mod 4 wrong", cnt)
cnt=0
for x in range(5256):
    if x%36 != x%72: cnt+=1
print("always r36 wrong", cnt)
# (d) doc numbers
print(1260%74, 5112%584, 1607760%1001, lcm(144,145,77), lcm(36,37,584), lcm(144,143,77))
# (g) sign choices
import itertools
for s in itertools.product((1,-1), repeat=3):
    o1=(36,36+s[0]); o2=(72,72+s[1]); o3=(144,144+s[2],77)
    loc = (74 % lcm(*o1)==0 if False else lcm(*o1)%74==0, lcm(*o2)%584==0, lcm(*o3)%1001==0)
    allobs = (36,36+s[0],72,72+s[1],144,144+s[2],77)
    P = lcm(*allobs); pool = (P%74==0, P%584==0, P%1001==0)
    P2 = lcm(P, M); poolM = (P2%74==0, P2%584==0, P2%1001==0)
    print(s, loc, pool, poolM)
# (i) Test K_star with c=1 etc.
P=[M]; A=[M+1]
for t in range(1,6):
    P.append(P[-1]*A[-1]); A.append(P[-1]+1)
print([len(str(a)) for a in A])
# T05 check for window
st = C.State.ingest(cfg, 12345, "e", 0)
for t in range(6):
    ct = P[t]//M
    s = C.Reading(A[t], 12345, "e", 0)
    print(t, st.K_star(s, ct, 1), (12345//M) % A[t])
try:
    st.K_star(C.Reading(A[1],12345,"e",0), 1, 1)
except C.ContractViolation as e: print("refused:", e)
