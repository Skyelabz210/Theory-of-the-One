# design-time arithmetic (exploration only)
from math import gcd, lcm, prod
from itertools import combinations
S6=(2,3,5,7,11,13); M=30030
def fac(n):
    f={};p=2
    while p*p<=n:
        while n%p==0: f[p]=f.get(p,0)+1; n//=p
        p+=1
    if n>1: f[n]=f.get(n,0)+1
    return f
for t in ((6,35,143),(10,21,143)):
    print(t, [ (x+1, fac(x+1)) for x in t], [ (x-1, fac(x-1)) for x in t])
print(30031, fac(30031), 30029, fac(30029), 60061, fac(60061))
# set partitions
def partitions(s):
    s=list(s)
    if not s: yield []; return
    first=s[0]
    for p in partitions(s[1:]):
        yield [[first]]+p
        for i in range(len(p)):
            yield p[:i]+[[first]+p[i]]+p[i+1:]
parts=list(partitions(S6))
print(len(parts))
def smooth(n): return all(p in S6 for p in fac(n))
cnt3=0; allplus3=0; exit3=0; both=[]
for p in parts:
    car=sorted(prod(b) for b in p)
    if len(car)==3:
        cnt3+=1
        plus=all(smooth(c+1) for c in car)
        minus_ext=sum(1 for c in car if not smooth(c-1))
        if plus: allplus3+=1; both.append((car,minus_ext))
print("3-block",cnt3,"all +1 smooth",allplus3)
for b in both: print(b)
# all partitions: +1 closure
allplus=sum(1 for p in parts if all(smooth(prod(b)+1) for b in p))
print("all partitions with all +1 smooth", allplus, "of", len(parts))
# tray exit counts
