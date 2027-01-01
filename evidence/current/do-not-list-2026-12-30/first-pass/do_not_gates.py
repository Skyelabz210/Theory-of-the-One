"""First look: the do-not list and packed composites against the gates. Exact integers only."""
from math import gcd, prod
from itertools import product
S=(2,3,5,7,11,13); M=30030
SIS=(260,365,584,819,242,1332); FL=(5*30029,13*30031)
e={p:(M//p)*pow(M//p,-1,p)%M for p in S}
def parts(xs):
    if not xs: yield []; return
    a,*r=xs
    for P in parts(r):
        yield [[a]]+P
        for i in range(len(P)): yield P[:i]+[[a]+P[i]]+P[i+1:]
def field_bad(m): return sum(gcd(x,m)>1 for x in range(1,m))
def nil(m): return sum(pow(x,8,m)==0 for x in range(1,m))
def idem(m): return sum(x*x%m==x for x in range(m))
def fermat_bad(m): 
    u=[x for x in range(1,m) if gcd(x,m)==1]; return sum(x*pow(x,m-2,m)%m!=1%m for x in u),len(u)
locks=[gcd(M,A) for A in SIS+FL]
res=[]
for P in parts(list(S)):
    T=[prod(b) for b in P]
    addr=len({tuple(x%t for t in T) for x in range(M)})==M
    unpack=all(tuple((x%t)%p for t,b in zip(T,P) for p in b)==tuple(x%p for b in P for p in b) for x in range(0,M,7))
    cover={p for A in SIS for p in S for t in T if gcd(t,A)%p==0}==set(S)
    et=[(M//t)*pow(M//t,-1,t)%M if t<M else 1 for t in T]
    faults=[(i,d*et[i]%M) for i,t in enumerate(T) for d in range(1,t)]
    caught=sum(any(d%g for g in locks) for i,d in faults)
    sig={}
    for i,d in faults: sig.setdefault(tuple(d%g!=0 for g in locks),set()).add(i)
    fuse=sum(len(v)>1 for v in sig.values())           # refusal patterns naming more than one tray
    fb=sum(field_bad(t) for t in T); n=sum(nil(t) for t in T)
    f=[fermat_bad(t) for t in T]
    res.append((tuple(sorted(T)),addr,unpack,cover,len(faults),caught,fuse,fb,n,sum(a for a,_ in f),sum(b for _,b in f)))
print('packings of the six primes into coprime trays:',len(res))
for nm,i in (('address: 30,030 distinct',1),('unpacks to the six atoms',2),('sisters cover all six',3)): print(f'  {nm}: {sum(r[i] for r in res)} of {len(res)}')
print('  every single-tray fault refused by the locks:',sum(r[4]==r[5] for r in res),'of',len(res),'; faults tried',sum(r[4] for r in res))
print('  every refusal pattern names one tray:',sum(r[6]==0 for r in res),'of',len(res))
print('  field gate (each nonzero reading has an inverse in its tray):',sum(r[7]==0 for r in res),'of',len(res),'->',[r[0] for r in res if r[7]==0])
print('  no nonzero reading powers to 0:',sum(r[8]==0 for r in res),'of',len(res))
print('  Fermat inverse right on every unit:',[r[0] for r in res if r[9]==0][:6], sum(r[9]==0 for r in res),'of',len(res))
for want in ((2,3,5,7,11,13),(6,35,143),(10,21,143),(30030,)):
    r=[q for q in res if q[0]==want][0]; print('  ',want,'faults',r[4],'caught',r[5],'| nonzero with no inverse',r[7],'| Fermat wrong',r[9],'of',r[10])
print('\nprime powers put in place of one atom (primary compute lane)')
for p,q in ((2,4),(3,9),(5,25),(7,49),(11,121),(13,169)):
    T=[q if x==p else x for x in S]; N=prod(T)
    print(f'  {p}->{q}: coprime trays {all(gcd(a,b)==1 for i,a in enumerate(T) for b in T[:i])}; nonzero with no inverse {field_bad(q)}; nonzero powering to 0: {nil(q)}; values fixed by squaring {idem(q)}; times {p} sends {q} readings to {len({x*p%q for x in range(q)})}')
print('  squarefree trays for comparison:',{t:(nil(t),idem(t)) for t in (6,35,143,1001)})
print('  as a sister: 121 adds winding 11, 242 adds',242//gcd(M,242))
# Garner / mixed radix digits on the atoms
def mr(r):
    v=[];
    for i,p in enumerate(S):
        x=r[i]
        for j in range(i): x=(x-v[j])*pow(S[j],-1,p)%p
        v.append(x)
    return tuple(v)
bij=len({mr(tuple(x%p for p in S)) for x in range(M)}); spread=n=0; addok=0
writes=syn=0
for x in range(0,M,7):
    r=[x%p for p in S]; v=mr(r)
    for i,p in enumerate(S):
        y=r[i]
        for j in range(i): y=(y-v[j])*pow(S[j],-1,p)%p; writes+=1; syn+= y!=x%p
        for d in range(1,p):
            q=r[:]; q[i]=(q[i]+d)%p; w=mr(q); spread+=sum(a!=b for a,b in zip(v,w)); n+=1
    z=(x*17+4321)%M; w=mr([z%p for p in S]); s=mr([(x+z)%p for p in S]); addok+= tuple((a+b)%p for a,b,p in zip(v,w,S))==s
N=len(range(0,M,7))
print(f'\nGarner / mixed radix on the atoms: digits distinct {bij} of {M}; one wrong lane changes {spread}/{n} = {spread*1000//n}/1000 digits (a lane reading: 1); register writes that are not the source reading {syn} of {writes}; adding digit by digit right on {addok} of {N}')
# DynCRT: swap one primary atom for another mid-run
for p,q in ((13,17),(11,19),(2,23)):
    T=[q if x==p else x for x in S]; N2=prod(T); cov={a for A in SIS for a in T if A%a==0}
    keep=sum(all(((x%N2)-(x%A))%gcd(M,A)==0 for A in SIS) for x in range(M,2*M))
    print(f'DynCRT swap {p}->{q}: lanes no sister guards {sorted(set(T)-cov)}; sources in the next winding that still pass the old locks {keep} of {M}')
