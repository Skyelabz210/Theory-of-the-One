"""Order 3 on 4M data (agents2/o7o3/data4m): D(n) = Q:A(l^2 n) - s Q:A(n), s = chi(l). Known: D=0 below c1=(l^2+5)/6,
periodic until c2=(2l^2+1)/3. Find every break: n where the support/values stop matching period-P continuation."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
P1,P2=2147145001,2147024881
import os
DD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','order3_data4m','')
def lift(nm):
    a=np.fromfile(DD+nm+'.P1.u32','<u4').astype(np.int64); b=np.fromfile(DD+nm+'.P2.u32','<u4').astype(np.int64)
    la=np.where(a>P1//2,a-P1,a); lb=np.where(b>P2//2,b-P2,b); assert (la==lb).all(); return la
def leg(a,p):
    a%=p; return 0 if a==0 else (1 if pow(a,(p-1)//2,p)==1 else -1)
for nm,chi in (('psi',lambda l:leg(-2,l)),('f',lambda l:leg(-1,l))):
    A=lift(nm); print(f"== {nm}: N={len(A)-1}")
    for l in (5,7,11,13,17,19,23):
        s=chi(l); K=(len(A)-1)//(l*l)+1; n=np.arange(K); Dn=A[l*l*n]-s*A[n]
        nz=np.nonzero(Dn)[0]; c1=(l*l+5)//6; c2=(2*l*l+1)//3
        # sparse description: first nonzeros, and gaps; record "events": n where |D| first exceeds each new max
        recs=[]; mx=0
        for i in nz:
            v=abs(int(Dn[i]))
            if v>mx: mx=v; recs.append((int(i),int(Dn[i])))
        dens=[]
        for a,b in [(0,c1),(c1,c2),(c2,2*c2),(2*c2,4*c2),(4*c2,9*l*l),(9*l*l,min(K,36*l*l))]:
            if a<b<=K: dens.append(f"[{a},{b}):{np.count_nonzero(Dn[a:b])}/{b-a}")
        print(f"  l={l:2d} s={s:+d} K={K} c1={c1} c2={c2} (3l)^2={9*l*l} first nz={[int(i) for i in nz[:6]]} new-max events={recs[:8]}")
        print(f"        density by clock band: {'  '.join(dens)}")
