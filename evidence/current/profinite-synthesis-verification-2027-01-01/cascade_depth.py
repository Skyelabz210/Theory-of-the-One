"""Exact parity and mod-four inverse-coordinate certificates, beyond N9b.3e.
No historical attribution is inferred."""
from math import comb,gcd
from pathlib import Path
import json
N=8193
mask=(1<<(N+1))-1
ts=[i*i for i in range(1,92,2) if i*i<=N]
# t(q) mod2 via product E(q^8)^3, independently of the odd-square formula.
E=1
for k in range(1,(N-1)//8+1):
    E ^= E<<k
    E &= (1<<((N-1)//8+1))-1
def mul2(a,b,m):
    if a.bit_count()<b.bit_count():a,b=b,a
    c=0
    while b:
        low=b&-b;j=low.bit_length()-1
        c ^= a<<j;b^=low
    return c&m
smallmask=(1<<((N-1)//8+1))-1
Tc=mul2(mul2(E,E,smallmask),E,smallmask)
t_from_product=0
for j in range((N-1)//8+1):
    if Tc>>j&1:t_from_product|=1<<(8*j+1)
assert t_from_product==sum(1<<j for j in ts)
# Invert directly: maintain q - sum_{j<k} u_j t(q)^j.
rem=2;power=1;u=[]
for n in range(1,N+1):
    a=0
    for j in ts:a^=power<<j
    power=a&mask
    if rem>>n&1:
        u.append(n);rem^=power
assert rem==0 and all(n%8==1 for n in u)
# Independent Lagrange coefficient calculation, characteristic 2.
# q/t = product odd (1+x^k)^3 with x=q^8.
Q2=1
for k in range(1,(N-1)//8+1,2):
    Q2=(Q2^(Q2<<k)^(Q2<<(2*k))^(Q2<<(3*k)))&smallmask
Q28=0
for j in range((N-1)//8+1):
    if Q2>>j&1 and 8*j<=(N-1)//8:Q28|=1<<(8*j)
power=Q2;v=[]
for m in range((N-1)//8+1):
    if power>>m&1:v.append(8*m+1)
    power=mul2(power,Q28,smallmask)
assert u==v
# The compressed mod4 products are t/q in x=q^4, and its inverse.
N4=1025;L=(N4-1)//4+1
def mul4(a,b,L):
    ans=[0]*L
    for j,y in enumerate(b[:L]):
        if y:
            for i,x in enumerate(a[:L-j]):
                if x:ans[i+j]=(ans[i+j]+x*y)%4
    return ans
T=[1]+[0]*(L-1);Q4=T[:]
for k in range(1,L,2):
    fac=[0]*L;inv=fac[:]
    for j in range((L-1)//k+1):
        fac[j*k]=((-1)**j*comb(5+j,5))%4
        if j<=6:inv[j*k]=comb(6,j)%4
    T=mul4(T,fac,L);Q4=mul4(Q4,inv,L)
assert mul4(T,Q4,L)==[1]+[0]*(L-1)
T4=mul4(mul4(T,T,L),mul4(T,T,L),L)
Q44=mul4(mul4(Q4,Q4,L),mul4(Q4,Q4,L),L)
# Inverse composition via direct triangular subtraction on compressed basis.
rem=[1]+[0]*(L-1);power=T[:];out=[]
for m in range(L):
    c=rem[m];out.append(c)
    for j,x in enumerate(power[:L-m]):rem[m+j]=(rem[m+j]-c*x)%4
    power=mul4(power,T4,L-m-1)
    if len(power)<L:power+=[0]*(L-len(power))
assert not any(rem)
# Independent Lagrange coefficient mod4; 4m+1 is a unit modulo4.
power=Q4[:];other=[]
for m in range(L):
    other.append(power[m])
    power=mul4(power,Q44,L)
assert out==other
assert [4*m+1 for m,c in enumerate(out) if c%2]==[n for n in u if n<=N4]
# Auxiliary projections to detect the fixed 6144 slip in the deep inverse sequence.
# For n=4m+1, u_n(s) mod4 is out[m] for any integer s because A=1 mod4.
# Valuation of u_n for mod2/mod4 is known without integer coefficient reconstruction.
slip=6144
checks=0
for m,c in enumerate(out):
    for b in (2**12,2**13):
        # Use the representative c of the proven congruence, and test
        # alternate signed representatives c+4j with same dictated reading.
        for j in (-10,0,1,10**12):
            off=slip*(c+4*j)
            M=30030;h=b//gcd(M,b);g=gcd(h,M);B=g*h
            r=off%M;s=off%B
            assert (r-s)%g==0
            K=((s-r)//g*pow(M//g,-1,h))%h
            read=(r+M*K)%b
            assert read==off%b==slip*c%b
            checks+=1
print('mod2 extent',N,'odd count',len(u),'first 40',u[:40])
print('mod4 extent',N4,'nonzero',sum(x!=0 for x in out),'odd',sum(x%2 for x in out),'projections',checks)
print('specific',[(n,int(n in u)) for n in (9,17,25,33,41,49,57,65,73,81,89,97)])
Path('cascade_depth.json').write_text(json.dumps(dict(parity_limit=N,odd_indices=u,mod4_limit=N4,mod4_at_4m_plus1=out,projection_checks=checks,min_detect_at_u1={'2':4096,'3':9}),indent=2))
