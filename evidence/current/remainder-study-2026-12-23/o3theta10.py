"""H-R4' (order 3, f, l = 3 mod 4): D_f(n) = Q:f(l^2 n) + Q:f(n) = [l|n] c(n/l) + E(n), sum c(m) q^m = 4 - 2*theta(-q)^2,
and E(n) = 0 for n < c1 = (l^2+5)/6. Exact on the 4M window; then band counts of E against the l = 1 mod 4 law."""
import numpy as np, math
P1,P2=2147145001,2147024881
import os
DD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','order3_data4m','')
def lift(nm):
    a=np.fromfile(DD+nm+'.P1.u32','<u4').astype(np.int64); b=np.fromfile(DD+nm+'.P2.u32','<u4').astype(np.int64)
    la=np.where(a>P1//2,a-P1,a); lb=np.where(b>P2//2,b-P2,b); assert (la==lb).all(); return la
def isp(n): return n>1 and all(n%d for d in range(2,int(n**.5)+1))
A=lift('f'); N=len(A)-1; M=N//49+2
r2=np.zeros(M,dtype=np.int64); R=math.isqrt(M)+1
for x in range(-R,R+1):
    y=np.arange(-R,R+1); v=x*x+y*y; v=v[v<M]; np.add.at(r2,v,1)
m=np.arange(M); c=-2*((-1)**m)*r2; c[0]+=4          # 4 - 2 theta(-q)^2
for l in [p for p in range(7,100) if isp(p) and p%4==3]:
    K=N//(l*l)+1; n=np.arange(K); Dn=A[l*l*n]+A[n]; c1=(l*l+5)//6; c2=(2*l*l+1)//3
    E=Dn.copy(); idx=n[n%l==0]; E[idx]-=c[idx//l]
    below=int(np.count_nonzero(E[:min(c1,K)]))
    full=c2<=K
    band=f"band zeros {c2-c1-int(np.count_nonzero(E[c1:c2]))} vs 3*floor((l+1)/6)={3*((l+1)//6)}" if full else f"(band cut by window K={K} < c2={c2})"
    onl=int(np.count_nonzero(E[c1:][(n[c1:]%l)==0])) if c1<K else 0
    print(f"l={l:2d} K={K:6d} c1={c1:5d}: nonzero E below c1 = {below}/{min(c1,K)}; {band}; E on l|n above c1 nonzero {onl}; max|E|={int(abs(E).max())} max|D|={int(abs(Dn).max())}")
