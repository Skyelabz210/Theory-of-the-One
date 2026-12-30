# exploration only: can the stated T31 / Winding Engine counts be matched by a natural window?
from math import gcd
targets = {26064:"WE shared-factor cases", 695364:"T31 shared triples", 1789314:"T31 exhaustive", 24342:"T31 exact-division", 111:"pairs", 105760:"rns refused", 190368:"rns cases"}
def factor(n):
    f={};p=2
    while p*p<=n:
        while n%p==0: f[p]=f.get(p,0)+1; n//=p
        p+=1
    if n>1: f[n]=f.get(n,0)+1
    return f
for k,v in targets.items(): print(k, v, factor(k))
# forms: sum over pairs (d,b) in [lo..D]^2 with property of (c * d * b) or const W
hits=[]
for lo in (1,2):
  for D in range(2,120):
    pairs_all=[(d,b) for d in range(lo,D+1) for b in range(lo,D+1)]
    pairs_sh=[(d,b) for d,b in pairs_all if gcd(d,b)>1]
    unord_sh=[(d,b) for d,b in pairs_sh if d<=b]
    for name,pl in (("all",pairs_all),("shared",pairs_sh),("shared_unordered",unord_sh)):
        for c in (1,2,3,4,5,6):
            s=sum(d*b for d,b in pl)*c
            if s in targets: hits.append((lo,D,name,"c*d*b",c,s,targets[s]))
        if len(pl) in targets: hits.append((lo,D,name,"count",len(pl),targets[len(pl)]))
        for W in range(1,200):
            s=len(pl)*W
            if s in targets: hits.append((lo,D,name,"const W",W,s,targets[s]))
print(len(hits))
for h in hits[:60]: print(h)
