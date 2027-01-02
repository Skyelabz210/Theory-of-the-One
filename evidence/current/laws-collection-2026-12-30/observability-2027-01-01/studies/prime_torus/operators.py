"""Four-ring prime operators. Exhaustive finite-state checks + explicit witnesses.
All divisions below are in offline compilation or independent test oracles.
"""
from math import gcd,lcm,prod
from itertools import product
from collections import Counter,defaultdict
import json
from pathlib import Path
from sympy import isprime,primitive_root
R=(260,365,584,11960)
F=(8,5,13,23,73)
L=lcm(*R)
M=30030
WIDE=lcm(L,M,10800,37)
P=lcm(L,M)
PHI=304128
lam=lcm(2,4,12,22,72)
U=[r for r in range(L) if gcd(r,L)==1]
assert len(U)==PHI and L==prod(F)
gens=tuple(int(primitive_root(q)) for q in F[1:])
orders=(2,2,4,12,22,72)
logs=[{pow(g,j,q):j for j in range(q-1)} for g,q in zip(gens,F[1:])]
m8={(-1)**a*5**b%8:(a,b) for a,b in product(range(2),repeat=2)}
def coord(p):
    return m8[p%8]+tuple(d[p%q] for q,d in zip(F[1:],logs))
def ring(x):return tuple(x%m for m in R)
def signed_phase(p):
    if p==2 or p%7==0:return None
    s=1 if p%7 in (1,2,4) else -1
    if s*(1 if p%4==1 else -1)!=-1:return None
    C=(1,-3,9);E=(1,-1,-1)
    perm=tuple(next(i for i,c in enumerate(C) if (p*p*a-c)%28==0) for a in C)
    return (perm,tuple(s*E[i]*E[j] for i,j in enumerate(perm)))
def spectrum(p):
    return (gcd(p-1,8),)+tuple((q-1)//gcd(j,q-1) for q,j in zip(F[1:],coord(p)[2:]))
def rank(p):return L//gcd(L,p)
def mul_tail(p):
    m=L;tail=0
    while m%p==0:m//=p;tail+=1
    d=1;x=p%m
    while x!=1:x=x*p%m;d+=1
    return tail,d
data={}
seen=set();sq=Counter();sq_quadratic=Counter();finger=Counter()
# Fixed CRT weights combine independent prime-power projections. These are not new primary lanes.
weights=[L//m*pow(L//m,-1,m) for m in F]
for p in U:
    c=coord(p)
    assert c not in seen;seen.add(c)
    assert sum(w*(p%m) for m,w in zip(F,weights))%L==p
    assert coord(p*p%L)==tuple(2*a%b for a,b in zip(c,orders))
    assert pow(p,lam,L)==1
    z=p*p%L;sq[z]+=1
    sq_quadratic[(z,p%8,tuple(pow(p,(q-1)//2,q) for q in F[1:]))]+=1
    finger[spectrum(p)]+=1
assert len(seen)==PHI and len(sq)==4752 and set(sq.values())=={64}
assert len(sq_quadratic)==38016 and set(sq_quadratic.values())=={8}
assert len(finger)==2592 and max(finger.values())==3840
data['unit_group']={'orders':orders,'primitive_roots':gens,'cardinality':len(U),'exponent':lam,'square_fibers':len(sq),'square_collision_size':64,'square_plus_mod8_and_legendre_fibers':len(sq_quadratic),'remaining_collision_size':8,'fixed_point_fingerprints':len(finger),'max_fixed_point_collision':max(finger.values())}
# Distinguish multiply-by-prime from exponent-by-prime.
d=[]
for p in (2,3,5,7,11,13,17,19,23,37,73,97):
    tail,period=mul_tail(p)
    exponent_kernel=prod(gcd(p,e) for e in orders)
    power_images=[rank(p**i) for i in range(0,5)]
    # Explicit image tests on each local projection; their direct product is exact.
    for i,v in enumerate(power_images):
        assert prod(len({(p**i*x)%q for x in range(q)}) for q in F)==v
    # Verify power-map image on all units from product of local images.
    assert prod(len({pow(x,p,q) for x in range(q) if gcd(x,q)==1}) for q in F)==PHI//exponent_kernel
    d.append(dict(prime=p,image=rank(p),kernel=gcd(L,p),tail=tail,period=period,images=power_images,exponent_kernel=exponent_kernel,exponent_image=PHI//exponent_kernel,ring=ring(p),seventh_phase=signed_phase(p),root37_index=p%37))
data['operators']=d
# Pair geometry for all unit starts. These are feasible starts, not primes.
pairs=[]
for gap in (2,4,6,8,10,12,14,20,26,46,146,260,365,584,11960,L):
    a=sum(gcd(p+gap,L)==1 for p in U)
    b=0 if gap%2 else 4*prod(q-(1 if gap%q==0 else 2) for q in F[1:])
    assert a==b;pairs.append([gap,a])
data['pair_feasibility']=pairs
# CRT coordinate collisions plus prime-dependent observables.
p=97
ps=[p+k*L for k in range(115) if isprime(p+k*L)]
assert all(ring(q)==ring(p) for q in ps)
def cm_sign(p):
    if p%12!=1:return None
    return 1 if pow(p-3,(p-1)//4,p)==1 else -1
same=[]
for q in ps:same.append(dict(p=q,ring=ring(q),mod7=q%7,mod37=q%37,sign=cm_sign(q),seventh=signed_phase(q)))
data['same_address_primes']=same
# One prior class witness holds even after adding M and 36|37.
q=671599328497
assert isprime(p) and isprime(q) and (q-p)%lcm(L,M,36,37)==0
assert cm_sign(p)!=cm_sign(q)
data['class_witness']={'primes':[p,q],'joint':lcm(L,M,36,37),'signs':[cm_sign(p),cm_sign(q)],'ring':ring(p),'full_wide_period':WIDE}
# For any p distinct from the wheel primes, divisibility by an attached q is an affine sheet phase.
rows=[]
for q in (3,7,11,17,19,29,31,37,41,43,47,97,127,997,9973):
    inv=pow(L,-1,q)
    for r in (1,7,97,12345,L-1):
        fr=(-r*inv)%q
        for k in (-q-1,-1,0,1,fr,fr+q,2*q):assert ((r+k*L)%q==0)==(k%q==fr)
    rows.append([q,L%q,(-inv)%q])
data['affine_lines']=rows
# Twin identity under all rings: ((p+1)^2-1) = p(p+2).
for p in U:
    assert ring(p*(p+2))==ring((p+1)**2-1)
    assert ring((p+2)**2-p*p)==ring(4*(p+1))
data['all_unit_twin_identity_checks']=2*len(U)
Path('operators.json').write_text(json.dumps(data,indent=2))
print('unit group',data['unit_group'])
for r in d:print(r['prime'],r['ring'],'mult kernel',r['kernel'],'tail period',r['tail'],r['period'],'power kernel',r['exponent_kernel'],'images',r['images'])
print('r=97 prime witnesses:',same)
print('pair feasibility',pairs)
