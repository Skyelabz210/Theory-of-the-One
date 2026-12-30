# Reading note: status words here (confirmed, does not yet match, open) are check states, not verdicts. Every result stays active.
from math import gcd, isqrt
from fractions import Fraction as F
N=500000; M=30030
s=bytearray([1])*(N+1); s[0]=s[1]=0
for i in range(2,isqrt(N)+1):
    if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
first={}
for p in range(2,N+1):
    if s[p] and M%p and p%M not in first: first[p%M]=p
H=sorted(first.values())
for h in (50000,100000,150000,200000,300000,464561,500000):
    print("occupied by",h,":",sum(1 for x in H if x<=h))
miss=[r for r in range(M) if gcd(r,M)==1 and first[r]>150000]
print("unoccupied at 150000:",len(miss))
cnt=[sum(1 for r in miss if r%13==c) for c in range(1,13)]
E=F(len(miss),12); chi=sum((F(c)-E)**2/E for c in cnt)
print("mod-13 counts",cnt,"chi2 =",chi,"=",float(chi))
# lane-11 view of the same census
cnt11=[sum(1 for r in miss if r%11==c) for c in range(1,11)]
E11=F(len(miss),10); chi11=sum((F(c)-E11)**2/E11 for c in cnt11)
print("mod-11 counts",cnt11,"chi2 =",chi11,"=",float(chi11))
last=max(first,key=first.get); print("latest:",first[last],"residue",last,"sig",tuple(last%p for p in (2,3,5,7,11,13)))
