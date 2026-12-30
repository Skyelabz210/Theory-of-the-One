# exploration only: verify closed forms before registering gates
from math import gcd, prod
from collections import Counter
def signed(c,n): return c if 2*c<n else c-n
tot=0
for M in (6,36,210):
    for e in (+1,-1):
        A=M+e; W=range(-2*M*A,2*M*A); tot+=len(W)
        rec=0; hist=Counter(); agree=0; unsigned_ok=0
        for X in W:
            g=X%M; s=X%A; K=X//M
            Kf=(e*(g-s))%A            # c=1: K = e*c*(r-s) mod A
            assert Kf==K%A
            Ks=signed(Kf,A); Xh=g+M*Ks
            if Xh==X: rec+=1
            else: hist[(K-Ks)//A]+=1
            if signed((-Kf)%A,A)==Ks: agree+=1
            if g+M*Kf==X: unsigned_ok+=1
        # closed forms
        cf_hist={-2:M*(A+1)//2, -1:M*A, 1:M*A, 2:M*(A-1)//2}
        print(M,A,"window",len(W),"recovered",rec,"==MA?",rec==M*A,"hist",dict(sorted(hist.items())),"closed",cf_hist==dict(hist),
              "signswap agree",agree,"==4M?",agree==4*M,"disagree",len(W)-agree,"==4M(A-1)?",len(W)-agree==4*M*(A-1),"unsigned ok",unsigned_ok,"==MA?",unsigned_ok==M*A)
print("total window sizes",tot)
# N8.2 unguarded read over one period
M=30030
bad=sum(1 for X in range(-255255,255255) if (X%M)%34 != X%34)
print("unguarded g mod 34 wrong over [-255255,255255):",bad,"=16*30030?",bad==16*30030)
# N8.5 pairs
def agree_sizes(lanes,R):
    h=Counter()
    for D in range(1,R):
        h[sum(1 for p in lanes if D%p==0)]+=1
    return h
L8=(2,3,5,7,11,13,17,19)
for name,lanes in (("B8",L8),("B8+23",L8+(23,))):
    h=agree_sizes(lanes,65536)
    n=len(lanes); mx=max(h); print(name,"16-bit: max agree",mx,"d_min",n-mx,"hist",sorted(h.items()))
    if n-mx==2:
        Ds=[D for D in range(1,65536) if sum(1 for p in lanes if D%p==0)==mx]
        print("   D with max agree:",Ds,"pairs",sum(65536-D for D in Ds))
print("min 7-lane products: B8",min(prod(L8)//p for p in L8),"B9",min(prod(L8+(23,))//(a*b) for i,a in enumerate(L8+(23,)) for b in (L8+(23,))[i+1:]), "min 6-lane B8", min(prod(L8)//(a*b) for i,a in enumerate(L8) for b in L8[i+1:]))
print("9970,40000:",[ (p,9970%p,40000%p) for p in L8+(23,)], 40000-9970)
