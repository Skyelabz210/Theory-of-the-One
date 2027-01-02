"""Post-observation extension: preserve existing trays while flipping mod37.
This is a finite arithmetic operator specification, not a live CRAM run.
"""
from math import gcd,lcm
# Computed from independently declared moduli; no Garner cascade in operator.
trays=(30030,72,260,365,584,11960)
L=lcm(*trays)
assert L==605044440 and gcd(L,37)==1
q=(-2*pow(L,-1,37))%37
a=1+L*q
joint=37*L
assert (q,a,joint)==(23,13916022121,22386644280)
assert a%1332==73 and a%37==36
assert all(a%m==1 for m in trays)
assert a*a%joint==1
for x in [*range(-2500,2501),-joint-1,-joint,-1,0,1,joint-1,joint,joint+1,10**100+73]:
 y=a*x%joint
 assert all(y%m==x%m for m in trays)
 assert y%37==(-x)%37
 assert (a*y-x)%joint==0
 r=x%36;s=x%37;k=(r-s)%37
 assert (y%36-y%37)%37==(2*r-k)%37
# Countercontrol: naive 73 multiplication deletes the 73 channel.
assert gcd(73,joint)==73
assert (73*0)%joint==(73*(joint//73))%joint
print('trays',trays,'L',L,'joint',joint,'multiplier',a,'inverse_verified',True)
print('test_vectors',5010,'including signed boundaries and 101-digit sample')
