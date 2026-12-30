# exploration only (pure arithmetic, no contract module): gcd table, factorizations, lock-invisible subgroups
from math import gcd, lcm, prod
S6=(2,3,5,7,11,13); M=prod(S6)
def fac(n):
    f={};d=2
    while d*d<=n:
        while n%d==0: f[d]=f.get(d,0)+1; n//=d
        d+=1
    if n>1: f[n]=f.get(n,0)+1
    return f
for n in (30029,30030,30031,260,365,584,819,242,1332,11960,23,37,17,19,901830929,901830931):
    print(n,fac(n))
sis=(260,365,584,819,242,1332,23,37); ext=(17,19)
views=list(sis)+list(ext)+[M-1]
print("d =",{a:gcd(M,a) for a in sis})
for t in views:
    others=[v for v in views if v!=t]
    L=lcm(gcd(M,t),*[gcd(t,v) for v in others])
    print("tray",t,"Lt (lock-visible subgroup generator) =",L,"a/Lt =",t//L, "partners>1:",{v:gcd(t,v) for v in others if gcd(t,v)>1})
# 4294 arithmetic
n_range=len(range(-100000,100000,97)); n_deep=len(list(range(9,60,3)))*2
print("contract list sizes:",n_range,n_deep, "T03f std total =",2*n_range+5*n_deep)
for c in (2,4,6):
    print("c =",c,"2062*c+34*(c+3) =",n_range*c+n_deep*(c+3))
# toy tray 26040
print("toy:",30*31*sum(a-1 for a in (4,6,10,12)))
# P-1 gcds at rung 1
P1=M*(M+1)
print("P1",P1,"gcd(P1-1,a):",{a:gcd(P1-1,a) for a in sis+ext+(M-1,)})
print("gcd(P1+1,a):",{a:gcd(P1+1,a) for a in sis+ext+(M-1,)})
