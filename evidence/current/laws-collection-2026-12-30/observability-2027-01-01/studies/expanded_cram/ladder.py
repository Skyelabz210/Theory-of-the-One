"""Prime-dependent orbit diagnostics, quotient collision scans, finite root entry theorem."""
from collections import Counter,defaultdict
from itertools import combinations
from math import gcd,prod
from pathlib import Path
import json
from previous_ring_audit import sieve
BASIS=(2,3,5,7,11,13)
def phi6(a):return a*a-a+1
def first_hit(s,p,limit):
    a=s%p
    for k in range(limit+1):
        if a==0:return k
        a=phi6(a)%p
    return None
def orbit(s,p):
    a=s%p;seen={};k=0
    while a not in seen and a:
        seen[a]=k;a=phi6(a)%p;k+=1
    return (k,0,True) if not a else (seen[a],k-seen[a],False)
def main():
    N=1000001;s=sieve(N);pr=[p for p in range(2,N) if s[p]]
    collisions=[];eligible=0;root_checks=0
    for p in pr:
        if p>3 and p%6==1:
            z=next(z for g in range(2,p) if (z:=pow(g,(p-1)//3,p))!=1)
            for r in (-z%p,-z*z%p):
                assert phi6(r)%p==0 and pow(r,6,p)==1 and pow(r,3,p)!=1 and pow(r,2,p)!=1
                root_checks+=1
            eligible+=1
        if p<=13:continue
        vals=defaultdict(list)
        for a in BASIS:
            u=pow(a,p-1,p*p)
            assert u%p==1
            vals[(u-1)//p].append(a)
        for q,v in vals.items():
            if len(v)>1:collisions.append([p,q,v])
    rungs={7:3,13:4,73:9,6469:152}
    seeds=[x for x in range(2001) if all(first_hit(x,p,k)==k for p,k in rungs.items())]
    assert seeds==[67]
    a=67
    for _ in range(4):a=phi6(a)
    assert len(str(a))==30
    mod=37**2;s37=67
    for _ in range(3):s37=phi6(s37)%mod
    assert s37%37==0 and s37!=0
    hit=Counter();miss=Counter();longest=None
    for p in pr:
        if p>100000:break
        if p<=3 or p%6!=1:continue
        r,period,yes=orbit(67,p)
        if yes:
            hit[r]+=1
            if longest is None or r>longest[1]:longest=(p,r)
        else:miss[period]+=1
    pairs=sum(len(v)*(len(v)-1)//2 for p,q,v in collisions)
    # CY5c primitive root selection for all prime p<=10k and p>37.
    pg=0;hist=Counter();subset=0
    for p in pr:
        if p>10000:break
        if p<=37:continue
        # obtain distinct prime factors of p-1 without FLT inverse.
        qs=[];x=p-1;d=2
        while d*d<=x:
            if x%d==0:
                qs.append(d)
                while x%d==0:x//=d
            d+=1
        if x>1:qs.append(x)
        v=[a for a in BASIS if all(pow(a,(p-1)//q,p)!=1 for q in qs)]
        hist[len(v)]+=1;pg+=1;subset+=v==[2,5,13]
    assert (pg,hist[3],subset)==(1217,283,15)
    units=0;survivors=[]
    for x in range(1,30031):
        if gcd(x,30031)>1:continue
        units+=1
        if x*pow(x,30029,30031)%30031==1:survivors.append(x)
    assert units==29464 and len(survivors)==4
    # Distinguish all-base collisions from the report's both-primitive-root cohort.
    primitive_collisions=[]
    import sympy as sp
    for p,q,v in collisions:
        w=[a for a in v if sp.n_order(a,p)==p-1]
        if len(w)>1:primitive_collisions.append([p,q,w])
    assert [p for p,_,_ in primitive_collisions]==[19,37,47,593,3607,14797]
    out={'primitive_only_collisions':primitive_collisions,'primes_through_1m' :len(pr),'eligible_root_primes':eligible,'root_checks':root_checks,'quotient_pairs_checked':15*(len(pr)-6),'quotient_collision_pairs':pairs,'quotient_collisions':collisions,'rungs':rungs,'seeds':seeds,'A4':str(a),'37_mod_1369':s37,'19_orbit':orbit(67,19),'seed67_hit_count_100k':sum(hit.values()),'seed67_miss_count_100k':sum(miss.values()),'seed67_max_hit':longest,'seed67_hit_histogram':dict(hit),'seed67_miss_histogram':dict(miss),'CY5c':{'primes':pg,'histogram':dict(hist),'subset':subset},'bad_Fermat_inverse_survivors':survivors}
    Path('ladder.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if not k.endswith('histogram')})
if __name__=='__main__':main()
