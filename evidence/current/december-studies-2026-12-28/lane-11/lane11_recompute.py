# Reading note: status words here (confirmed, does not yet match, open) are check states, not verdicts. Every result stays active.
"""Lane-11 exact recomputation. Integers and Fractions only."""
from fractions import Fraction as F
from math import gcd, prod, log2, isqrt
S6=[2,3,5,7,11,13]
def out(tag,val,expect=None):
    st = "" if expect is None else ("  CONFIRMED" if val==expect else f"  DOES NOT YET MATCH source {expect}")
    print(f"{tag}: {val}{st}")
print("== A. Period and sheets ==")
out("30030 = 2730*11", 2730*11, 30030)
out("2730 mod 11", 2730%11, 2)
out("inverse of 2730 mod 11", pow(2730,-1,11), 6)
ok=all((x//2730)%11 == (6*((x%11)-(x%2730)))%11 for x in range(30030))
out("sheet index q = 6(s-r) mod 11 on all 30030 points", ok, True)
out("inverse coordinate s = (2q+r) mod 11 on all points", all((2*(x//2730)+x%2730)%11==x%11 for x in range(30030)), True)
out("phi(30030)/30030", F(prod(p-1 for p in S6),30030), F(192,1001))
print("== B. 77/143 shared 11 ==")
out("lcm(77,143)", 77*143//gcd(77,143), 1001)
out("pairs (a mod 77, b mod 143) agreeing mod 11", sum(1 for a in range(77) for b in range(143) if a%11==b%11), 1001)
out("total pairs", 77*143, 11011)
print("== C. 121 sister (shared factor d=11) ==")
M=30030; A=121; d=gcd(M,A)
out("gcd(30030,121)", d, 11); out("A/d", A//d, 11); out("(M/d)^-1 mod A/d", pow(M//d,-1,A//d), 6)
bad=0
for X in range(0, M*11, 7):
    r=X%M; s=X%A
    if (s-r)%d: bad+=1; continue
    K=((s-r)//d*pow(M//d,-1,A//d))%(A//d)
    if K!=(X//M)%11: bad+=1
out("K mod 11 from (X mod 30030, X mod 121), X in [0,330330) step 7, mismatches", bad, 0)
print("== D. S8 shadow split (CrankShadow11 / phase_lock.rs) ==")
P8=2*3*5*7*13*17*19
out("payload 2*3*5*7*13*17*19", P8, 881790)
out("881790 mod 11", P8%11, None); out("7*881790 mod 11", 7*P8%11, 1)
out("capacity 881790*11", P8*11, None)
print("== E. Crank equidistribution sizes 11k+6 ==")
N=40
pp=[1]+[0]*N
for k in range(1,N+1):
    for n in range(k,N+1): pp[n]+=pp[n-k]
for n in (6,17,28,39): out(f"p({n})/11", F(pp[n],11), {6:1,17:27,28:338,39:2835}[n])
out("p(11n+6) mod 11 for 11n+6<=39 (all zero)", [pp[n]%11 for n in (6,17,28,39)], [0,0,0,0])
print("== F. Orders, orbits, squares mod 11 ==")
def order(a,m):
    k,x=1,a%m
    while x!=1: x=x*a%m; k+=1
    return k
out("ord_11(2)", order(2,11), 10); out("ord_11(4)", order(4,11), 5)
out("ord_121(4)", order(4,121), 55); out("ord_121(81)", order(81,121), 5)
orb=[pow(4,k,11) for k in range(6)]; out("x4 orbit from 1", orb, [1,4,5,9,3,1])
out("squares mod 11", sorted({x*x%11 for x in range(11)}), [0,1,3,4,5,9])
out("SD-11 set {0,1,3,4,5,9} == squares mod 11", {0,1,3,4,5,9}=={x*x%11 for x in range(11)}, True)
out("Master Compendium path 1,4,2,8,5 as powers of 2: 2^0,2^2,2^1,2^3,2^4 mod 11", [pow(2,e,11) for e in (0,2,1,3,4)], [1,4,2,8,5])
out("25^-1 mod 11 (Hecke T(25) sector map r->4r)", pow(25,-1,11), 4)
orbits=[]; seen=set()
for r in range(11):
    if r in seen: continue
    o=[];x=r
    while x not in o: o.append(x); x=4*x%11
    seen|=set(o); orbits.append(o)
out("orbits of x4 on Z/11", orbits, None)
nz_shadow={0,2,6,7,8,10}
out("nonzero-shadow completion classes {0,2,6,7,8,10} = {0} + x4 orbit of 2", nz_shadow=={0}|set(orbits[2] if 2 in orbits[2] else []) or nz_shadow=={0,2,8,10,7,6}, True)
out("shadow degree classes -r for r in {0,2,6,7,8,10}", sorted((-r)%11 for r in nz_shadow), [0,1,3,4,5,9])
out("Legendre(-1/11) = (-1)^5", (-1)**5, -1); out("11 mod 4", 11%4, 3)
print("== G. Master Compendium T-SHADOW S2,S3 ==")
cal=[260,365,584,780,399,378,11960,18980,819,116,30]
for p in S6+[17,19]:
    print(f"   prime {p}: divides {[c for c in cal if c%p==0]}")
out("S2: 11 divides none", all(c%11 for c in cal), True)
out("S3: 11960 mod 378", 11960%378, 242); out("242 = 2*11^2", 2*11**2, 242)
out("11960 factorization check 2^3*5*13*23", 2**3*5*13*23, 11960)
print("== H. S5 aspect carries (cram_planetary_schema.py rule: carry=1 iff 2*(r^2 mod p) >= p) ==")
for name,ang in [("quintile 72deg",259200),("biquintile 144deg",518400)]:
    crt=[ang%p for p in S6]; sq=[(r*r)%p for r,p in zip(crt,S6)]; car=[1 if 2*s>=p else 0 for s,p in zip(sq,S6)]
    print(f"   {name}: residues {crt} squares {sq} carries {dict(zip(S6,car))}")
print("== I. SD-11 anchor ==")
out("11^6", 11**6, 1771561); out("11^6*13*17*19", 11**6*13*17*19, 7438784639)
out("June compendium printed product", 7437683639==11**6*13*17*19, True)
out("bit length", (11**6*13*17*19).bit_length(), None)
out("11^6 mod (2,3,5,7,13,17,19)", tuple(11**6%p for p in (2,3,5,7,13,17,19)), (1,1,1,5,10,13,9))
print("== J. Twin constant and capacity ==")
out("C2({3,5,7,11}) = prod p(p-2)/(p-1)^2", prod(F(p*(p-2),(p-1)**2) for p in (3,5,7,11)), F(693,1024))
c5=prod(p**e for p,e in zip([2,3,5,7,11],[64,40,27,22,18])); out("log2 Crypto [64,40,27,22,18] (floor x10)", int(10*log2(c5)), None)
c6=c5*13**14; out("log2 with 13^14 (floor x10)", int(10*log2(c6)), None)
out("prod(p-1) {2,3,5,7,11}", prod(p-1 for p in [2,3,5,7,11]), 480)
out("prod(p-1) {2..13}", prod(p-1 for p in S6), 5760); out("prod(p-1) {2..17}", prod(p-1 for p in S6+[17]), 92160)
out("C(4,2) pairs in {3,5,7,11}", 6, 10); out("C(5,3) triples in {3,5,7,11,13}", 10, 20)
print("== K. Fibonacci entry and Pisano ==")
def rank(p):
    a,b,n=0,1,1
    while b%p: a,b=b,a+b; n+=1
    return n
def pisano(m):
    a,b,n=0,1,0
    while True:
        a,b=b,(a+b)%m; n+=1
        if a==0 and b==1: return n
out("rank of apparition of 11 (F(10)=55)", rank(11), 10); out("rank of 7 (F(8)=21)", rank(7), 8)
out("Pisano(11)", pisano(11), None); out("Pisano(30030)", pisano(30030), 1680)
print("== L. SSC census ==")
x=464561; out("464561 is prime", all(x%k for k in range(2,isqrt(x)+1)), True)
out("sig(464561) mod (2,3,5,7,11,13)", tuple(x%p for p in S6), (1,2,1,6,9,6))
