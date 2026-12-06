# shared exact oracle for the three-plane pulse d=(1,-1,0), J=0, b=10000.  Fractions/ints only.
from fractions import Fraction as F
def rstep(d,J,b=10000):
    N=3
    q=[(d[i]-3*J[i])/6 + J[i]*J[i]/(2*(b+d[i])) for i in range(N)]
    u=[q[i]+J[i] for i in range(N)]
    rest=[d[i]-q[i]-u[i] for i in range(N)]
    nd=[u[(i-1)%N]+rest[i]+q[(i+1)%N] for i in range(N)]
    nJ=[u[(i-1)%N]-q[(i+1)%N] for i in range(N)]
    return nd,nJ
def states(T):
    d=[F(1),F(-1),F(0)]; J=[F(0)]*3; out=[(d,J)]
    for t in range(T):
        d,J=rstep(d,J); out.append((d,J))
    return out
def vp(x,p):
    x=abs(int(x)); z=0
    if x==0: return None
    while x%p==0: x//=p; z+=1
    return z
def ov(x,p):
    if x==0: return None
    return vp(x.numerator,p)-vp(x.denominator,p)
