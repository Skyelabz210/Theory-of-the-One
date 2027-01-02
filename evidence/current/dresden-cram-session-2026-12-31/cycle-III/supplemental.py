"""Additional report-mining checks, exact arithmetic."""
from run import *

def full_calendar_depth():
    # Full F24 calendar seam (2^5), cubic 11 from 36*37-1.
    c=config("F24 depth",[1366560,819,1331])
    print("F24 capacities",[(p,max(a for a in range(1,10) if c.readable(p**a))) for p in S6])
    count=Counter(); refusals=Counter()
    for k in range(1,41):
        f=factorial(k); weights=[(-1)**(k-j)*comb(k,j) for j in range(k+1)]
        for n in range(k,k+8):
            d=bind_computed(c,lambda m:sum(w*pow(j,n,m) for j,w in enumerate(weights))%m,2**k*k**n,"FD",(n,k))
            h=[0]*(k+1);h[0]=1
            for _ in range(n):
                h=[0]+[(h[j-1]+j*h[j]) for j in range(1,k+1)]
            for p in S6:
                for e in (1,2,3):
                    v=vp(f,p);m=p**(v+e)
                    if not c.readable(m):
                        refuses(lambda:d.transduce(m),"readability");refusals[p,e]+=1;continue
                    r=d.transduce(m)
                    check(r%p**v==0,"exact factor")
                    q=(r//p**v)*pow(f//p**v,-1,p**e)%p**e
                    check(q==h[k]%p**e,"F24 recovery")
                    count[p,e]+=1
    print("F24 FD PASS",sum(count.values()),"successes",sum(refusals.values()),"refusals")
    for p in S6:
        print("F24 FD",p,tuple(count[p,e] for e in (1,2,3)),tuple(refusals[p,e] for e in (1,2,3)))

def beat_distributions():
    c=config("beats",[M])
    for p,q in combinations(S6[1:],2):
        st=State.ingest(c,0,"beat",(p,q,0)); counts=Counter()
        for x in range(p*q):
            if st.transduce(p) and st.transduce(q):
                a=quotient_observation(st,p,q)
                b=quotient_observation(st,q,p)
                check(a-b==x//p-x//q,"beat")
                counts[a-b]+=1
            st=st.step_add(1,(p,q,x+1))
        print("BEAT DISTRIBUTION",p,q,dict(sorted(counts.items())))
    # A shift by pq changes floor differences by q-p. This is not an identification
    # with four-addend Markov currents, whose transition probabilities differ by base.
    for p,q in [(3,5),(5,7),(11,13),(3,7),(7,11)]:
        b=p*q
        print("BEAT GAP vs HOLTE",p,q,"gap",q-p,"current amplitude",Fraction(b*b-1,144*b**3))

def void_schedule_source():
    p=S6[1:]; c=[1]
    for q in p:
        v=[0]*(len(c)+1)
        for i,z in enumerate(c):v[i]+=(q-1)*z;v[i+1]+=z
        c=v
    print("VOID",c)
    check(c==[5760,6336,2456,428,34,1],"void counts")
    for k in range(6):
        for a in combinations(p,k):
            z=prod(Fraction(q-1,q) for q in a)*prod(Fraction(q-1,q) for q in p if q not in a)
            check(z==Fraction(384,1001),"complement")
    print("VOID complement subsets 32 PASS")
    periods=(260,365,584,819,242);ds=[gcd(M,z) for z in periods];hs=[z//d for z,d in zip(periods,ds)]
    print("A5 inferred periods",periods,"gcds",ds,"h",hs,"R",lcm(*hs),"L",lcm(M,*periods))
    check(lcm(M,*periods)==289369080,"schedule")
    # 2 is a unit in every odd modulus and does fill its own class first at prime 2.
    print("SAT early counterexample mod3: prime 2 fills class 2 at 2; mod6 the corresponding unit class 5 fills at 5")
    import csv
    with open("inputs/codex_values.csv") as fp:
        r=next(x for x in csv.DictReader(fp) if x["id"]=="DRS_p52_13s")
    ds=list(map(int,r["carved_digits"].split(".")))
    weight=lambda i: 1 if i==0 else 20 if i==1 else 360*20**(i-2)
    exact=sum(d*weight(i) for i,d in enumerate(reversed(ds)))
    recorded=int(r["n_days_from_creation"])
    print("F52 digit witness",ds,"literal",exact,"CSV",recorded,"difference",exact-recorded,"mod169",exact%169,recorded%169)
    check(exact-recorded==13*144000,"F52 discrepancy")
    # Do not declare historical resolution from uncertain lower-place assumption.
    c=config("F52 candidate sources",[M,169])
    for label,x in [("digit-derived",exact),("CSV",recorded)]:
        st=State.ingest(c,x,label,0)
        print("F52",label,"lane13",st.transduce(13),"mod169",st.transduce(169),"primary",st.g.val)
    print("F52 audit PASS (source discrepancy, not a corrected reading)")

if __name__=="__main__":
    full_calendar_depth();beat_distributions();void_schedule_source()
