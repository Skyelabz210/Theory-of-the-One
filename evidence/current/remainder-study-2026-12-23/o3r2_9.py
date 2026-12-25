"""H-R4: order-3 f, l = 3 mod 4: D_f(n) = Q:f(l^2 n) + Q:f(n) (s = -1) contains 2*r2(n/l) on l | n.
Exact: E = D - 2*r2(n/l)[l|n]; check E == 0 for n < c1=(l^2+5)/6, then band statistics like psi."""
import numpy as np, math
P1,P2=2147145001,2147024881
import os
DD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','order3_data4m','')
def lift(nm):
    a=np.fromfile(DD+nm+'.P1.u32','<u4').astype(np.int64); b=np.fromfile(DD+nm+'.P2.u32','<u4').astype(np.int64)
    la=np.where(a>P1//2,a-P1,a); lb=np.where(b>P2//2,b-P2,b); assert (la==lb).all(); return la
def leg(a,p):
    a%=p; return 0 if a==0 else (1 if pow(a,(p-1)//2,p)==1 else -1)
def isp(n): return n>1 and all(n%d for d in range(2,int(n**.5)+1))
A=lift('f'); N=len(A)-1
M=N//25+2
r2=np.zeros(M,dtype=np.int64)            # r2(m) = #{(x,y) in Z^2: x^2+y^2=m}, exact
R=math.isqrt(M)+1
for x in range(-R,R+1):
    y=np.arange(-R,R+1); v=x*x+y*y; v=v[v<M]; np.add.at(r2,v,1)
for l in [p for p in range(5,80) if isp(p)]:
    s=leg(-1,l); K=N//(l*l)+1; n=np.arange(K); Dn=A[l*l*n]-s*A[n]; c1=(l*l+5)//6; c2=(2*l*l+1)//3
    E=Dn.copy()
    if l%4==3:
        idx=n[n%l==0]; E[idx]-=2*r2[idx//l]
    below=int(np.count_nonzero(E[:c1])); onl=int(np.count_nonzero(E[n%l==0])); offl=int(np.count_nonzero(E[n%l!=0]))
    band=int(np.count_nonzero(E[c1:c2]))
    print(f"l={l:2d} (mod 4={l%4}) s={s:+d} K={K:6d} c1={c1:4d}: nonzero E below c1 = {below}; band [c1,c2) nonzero {band}/{c2-c1} (zeros {c2-c1-band}, 3*floor((l+1)/6)={3*((l+1)//6)}); "
          f"E on l|n nonzero {onl}/{int(np.count_nonzero(n%l==0))}; first E nz {[int(i) for i in np.nonzero(E)[0][:5]]}; max|E|={int(abs(E).max())} max|D|={int(abs(Dn).max())}")
