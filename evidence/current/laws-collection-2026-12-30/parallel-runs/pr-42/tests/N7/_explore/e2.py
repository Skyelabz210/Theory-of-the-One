import sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp
from math import gcd, lcm
C = cp.load_contract(); M = C.M
def fac(n):
    f={};p=2
    while p*p<=n:
        while n%p==0: f[p]=f.get(p,0)+1; n//=p
        p+=1
    if n>1: f[n]=f.get(n,0)+1
    return f
print("30031",fac(30031),"30029",fac(30029),"60061",fac(60061), "9636", fac(9636), "M*R?", M*9636)
P=[M]; A=[M+1]
for t in range(1,7):
    P.append(P[-1]*A[-1]); A.append(P[-1]+1)
for t in range(7): print(t, len(str(P[t])), len(str(A[t])), A[t].bit_length())
base=(260,365,584,819,242)
cfg=C.Config(base)
# lift behaviour
st=C.State.ingest(cfg, 15015*M-3, "clk", 0)
print("star at 15015M-3:", len(st.star), "K_signed", st.K_signed())
for i in range(1,8):
    st=st.step_add(1,i)
    print(i, 15015*M-3+i, "star", [r.mod for r in st.star], "K_signed", st.K_signed(), "g", st.g.val, "adj", st.adj.val)
print(sorted(vars(st).keys()))
st2=C.State.ingest(cfg, -15014*M-1, "n",0); print("neg", len(st2.star), st2.K_signed()); 
st3=C.State.ingest(cfg, -15014*M, "n",0); print("neg2", len(st3.star), st3.K_signed())
st4=C.State.ingest(cfg, 15015*M-1, "n",0); print("pos edge-1", len(st4.star), st4.K_signed())
st5=C.State.ingest(cfg, 15015*M, "n",0); print("pos edge", len(st5.star), st5.K_signed(), [r.mod for r in st5.star])
# E formula
A0=M+1; A1=P[1]+1
def E(Kk):
    return (Kk % A1 - Kk % A0)
for Kk in (0, 5, A0, A0+7, 12345678, A1-1, A1, A1+1, -1, -5, -A0, -A0-3):
    e1 = E(Kk)
    print(Kk, "V1 num", e1, "div?", e1 % A0 == 0, "floor", Kk//A0)
