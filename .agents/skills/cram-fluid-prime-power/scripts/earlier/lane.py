# Independent lane-local p-adic arithmetic: value = X/p^S with X known mod p^E.  Integers only.
def vp(x,p):
    x=abs(x)
    if x==0: return None
    z=0
    while x%p==0: x//=p; z+=1
    return z
class L:
    def __init__(s,p,X,S,E):
        X=X%(p**E); t=vp(X,p); t=E if t is None else min(t,E); k=min(S,t)
        s.p=p; s.S=S-k; s.E=E-k; s.X=X//(p**k)
    def v(s):
        t=vp(s.X,s.p); return s.E if t is None else min(t,s.E)
    def val(s): return s.v()-s.S
    def left(s): return s.E-s.v()
def add(a,b):
    p=a.p; S=max(a.S,b.S); X1=a.X*p**(S-a.S); E1=a.E+(S-a.S); X2=b.X*p**(S-b.S); E2=b.E+(S-b.S)
    return L(p,X1+X2,S,min(E1,E2))
def neg(a): return L(a.p,-a.X,a.S,a.E)
def mulint(a,n):
    t=vp(n,a.p); t=0 if t is None else t
    return L(a.p,a.X*n,a.S,a.E+t)
def mul(a,b):
    p=a.p; return L(p,a.X*b.X,a.S+b.S,min(a.E+b.v(),b.E+a.v()))
def div(a,b):
    p=a.p; w=b.v(); assert w<b.E,'divisor exhausted'
    Kp=b.E-w; inv=pow((b.X//p**w)%p**Kp,-1,p**Kp); T=b.S-w; E=min(a.E,a.v()+Kp)
    if T>=0: return L(p,a.X*inv*p**T,a.S,E+T)
    return L(p,a.X*inv,a.S-T,E)
def run(p,E0,T):
    c=lambda n:L(p,n,0,E0)
    d=[c(1),c(-1),c(0)]; J=[c(0)]*3; hist=[]
    for t in range(1,T+1):
        N=3; q=[]; rhov=[]
        for i in range(N):
            rho=add(c(10000),d[i]); rhov.append(rho.val())
            corr=div(mul(J[i],J[i]),mulint(rho,2)); lin=div(add(d[i],mulint(J[i],-3)),c(6)); q.append(add(lin,corr))
        u=[add(q[i],J[i]) for i in range(N)]
        rest=[add(add(d[i],neg(q[i])),neg(u[i])) for i in range(N)]
        nd=[add(add(u[(i-1)%N],rest[i]),q[(i+1)%N]) for i in range(N)]
        nJ=[add(u[(i-1)%N],neg(q[(i+1)%N])) for i in range(N)]
        # rhov are valuations of rho at the INCOMING state (state index t-1)
        hist.append(dict(step=t,rho_in=rhov,comps=nd+nJ))
        d,J=nd,nJ
    return hist
