# design-time arithmetic: numbers that the prereg states as arithmetic facts
from math import gcd, lcm
M=30030
print("Phi(40)", sum(1 for a in range(1,41) for b in range(1,41) if gcd(a,b)==1), "coprime ordered pairs; shared", 1600-sum(1 for a in range(1,41) for b in range(1,41) if gcd(a,b)==1))
print("L/29", 289369080//29, 289369080%29, "count", 289369080//29+1)
print("lcm(M,A) for sisters", {a: lcm(M,a) for a in (260,365,584,819,242,1332,484,36,144,17,71)})
print("reduced products", 2*73*292*3*11, "R5", lcm(2,73,292,3,11))
print("L6", lcm(M,260,365,584,819,242,1332), lcm(M,260,365,584,819,242,1332)//289369080)
print("omit-K mismatch predictions (P*(h-1)/h):")
for n,P in ((242,330330),(260,60060),(365,2192190),(36,180180),(144,720720),(34,510510),(142,2132130),(9,90090),(20,60060)):
    h=n//gcd(M,n); print(" n",n,"h",h,"P",P,"pred", P*(h-1)//h, "divisible", (P*(h-1))%h==0)
print("13-smooth count <=1e7:", end=" ")
cnt=0
def sm(n):
    for p in (2,3,5,7,11,13):
        while n%p==0: n//=p
    return n==1
cnt=sum(1 for n in range(1,10**6+1) if sm(n)); print(cnt, "(<=1e6)")
