import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d), os.path.dirname(os.path.dirname(_d))]
import sys, os
from hecke import S0, S1
import cypari2; pari = cypari2.Pari()
from fractions import Fraction
N=int(sys.argv[1])
def cmod4_from_s(s):
    # theta4*c = sign*s ; c = sign* s/theta4, 1/theta4 == theta3 mod 4 -> c == sign*(s + 2 sum_{k>=1} s[m-k^2]) mod 4
    K=[0]*(len(s))
    for m in range(len(s)):
        k=1; t=0
        while k*k<=m: t+=s[m-k*k]; k+=1
        K[m]=t%2
    return K
s=S0(N); K=cmod4_from_s(s)
rows=[]
for m in range(1,N+1):
    M=60*m-1
    rows.append((m,M,K[m]))
for d in [1,3,4,5,12,15,20,60]:
    hits=0; tot=0
    for m,M,k in rows:
        H=Fraction(str(pari.qfbhclassno(d*M)))
        if H.denominator!=1: continue
        tot+=1
        if int(H)//2 %2 == k and int(H)%2==0: hits+=1
    # also parity H
    hp=sum(1 for m,M,k in rows if Fraction(str(pari.qfbhclassno(d*M))).denominator==1 and int(Fraction(str(pari.qfbhclassno(d*M))))%2==k)
    print("d",d,"K==(H/2 mod2, H even):",hits,"/",tot,"  K==H mod2:",hp)
