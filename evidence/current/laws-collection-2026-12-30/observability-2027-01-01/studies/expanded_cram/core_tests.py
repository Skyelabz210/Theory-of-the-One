import csv,json,random
from collections import Counter
from itertools import combinations
from math import lcm,gcd,prod
from pathlib import Path
from cram import M,A,B,W,State
from orbit import *
from readouts import *
from route import whole
def tests():
    out={}
    all_lanes={};periods=Counter();outside=0
    for x in range(15015):
        v=lanes(x)
        t=tuple(4*a%p for a,p in zip(v,ORDER))
        k=1;y=t
        while y!=v:y=tuple(4*a%p for a,p in zip(y,ORDER));k+=1
        periods[k]+=1
        try:o=encode(v)
        except ValueError:outside+=1;assert k not in (6,30);continue
        assert o not in all_lanes;all_lanes[o]=v
        assert decode(o)==v and encode(t)==o.step() and o.step().inverse_step()==o
        assert o.rank11 or (o.step().r==(o.r+222)%36 and o.step().s==(o.s+222)%37)
    assert len(all_lanes)==14652 and periods[6]==1332 and periods[30]==13320 and outside==363
    tray=[o for o in all_lanes if o.rank11==0];diff=0
    for a in tray:
        assert a.transported_add(a.transported_negate())==Orbit(0,0)
        for b in tray:
            c=a.transported_add(b)
            assert c==Orbit((a.r+b.r)%36,(a.s+b.s)%37)
            diff+=c!=a.product_group_add(b)
    assert diff==739260
    out['orbit']={'periods':dict(periods),'mapped':len(all_lanes),'excluded':outside,'pairs':len(tray)**2,'untwisted_carry_errors':diff}
    # Source/event equality is a separate validation from residue compatibility.
    stamp=Stamp('test','e1');rng=random.Random(37)
    plans=[compile_plan((M,A,B),t) for t in W]
    total=0
    for x in list(range(-2000,2001))+[(-1)**k*rng.getrandbits(2048) for k in range(1500)]:
        regs=tuple(Residue(m,x%m,stamp) for m in (M,A,B))
        s=State.literal(x)
        for t,plan in zip(W,plans):
            assert plan.read(regs).value==s.read(t)==x%t
            total+=1
    # Exhaustive target construction across b<=30000. Each needed prime power is
    # individually indispensable; deleting any one makes the target unreadable.
    targets=range(1,30001)
    extra=0;refused=0
    for t in targets:
        b=minimal_sister(t)
        assert lcm(M,b)%t==0
        p=compile_plan((M,b),t)
        x=rng.getrandbits(1024)*(-1 if t%2 else 1)
        assert p.read((Residue(M,x%M,stamp),Residue(b,x%b,stamp))).value==x%t
        extra+=1
        for q in factor_powers(b):
            try:compile_plan((M,b//q),t)
            except ValueError:refused+=1
            else:raise AssertionError('not minimal')
    refusals=Counter()
    def reject(kind,f):
        try:f()
        except ValueError:refusals[kind]+=1
        else:raise AssertionError(kind)
    for x in range(1000):
        r=Residue(M,x%M,stamp);s=Residue(A,x%A,stamp);t=Residue(B,x%B,stamp)
        p=compile_plan((M,A,B),11960)
        reject('parity',lambda:p.read((r,Residue(A,(s.residue+1)%A,stamp),t)))
        reject('event',lambda:p.read((r,Residue(A,s.residue,Stamp('test','e2')),t)))
        reject('source',lambda:p.read((r,Residue(A,s.residue,Stamp('other','e1')),t)))
        reject('ring',lambda:p.read((r,t,s)))
        reject('normalizer',lambda:normalize(x,24,stamp,('carry',4,36),13*2))
    for t in W:
        p=compile_plan((M,A,B),t);r=p.read(tuple(Residue(m,97%m,stamp) for m in (M,A,B)))
        for d in range(1,t+1):
            if t%d==0:assert r.project(d).value==97%d
    reject('compare_cross_ring',lambda:normalize(1,2,stamp,('scalar',),13).equal(normalize(1,2,stamp,('scalar',),37)))
    reject('projection',lambda:Receipt(stamp,('address',),('Zmod',37),5).project(13))
    out['ports']={'fixed_port_checks':total,'minimal_sister_checks':extra,'minimality_refusals':refused,'injected_refusals':dict(refusals)}
    # Same source register width, opposite prime class. Reader requires ingress p.
    from cm import frob
    from previous_ring_audit import ap
    p,q=97,18151333297
    assert State.literal(p)==State.literal(q) and ap(p)==-ap(q) and frob(p)!=frob(q)
    out['same_state_distinct_class']={'p':p,'q':q,'residues':list(State.literal(p).__dict__.values()),'classes':[frob(p),frob(q)],'coefficients':[ap(p),ap(q)]}
    # 69 station stream. Distinguish aggregate correction from locating its stations.
    intervals=[int(r['interval']) for r in csv.DictReader(open('eclipse_source.csv'))]
    assert len(intervals)==69 and sum(intervals)==11958
    slots=[j for j,v in enumerate(intervals) if v==177];assert len(slots)==54
    count=0;worst=0;hist=Counter()
    for i,j in combinations(slots,2):
        # Trusted prefix discrepancy oracle; only mod 3 is needed while two discrepancies remain.
        # Search among the 54 candidates. A prefix comparison modulo 3 gives 0,1,2 defects.
        def oracle(k):
            return (int(i<slots[k]) + int(j<slots[k]))%3 if k<len(slots) else 2
        used={0:0,len(slots):2}
        def get(k):
            if k not in used:used[k]=oracle(k)
            return used[k]
        found=[]
        def search(l,r,num):
            if not num:return
            if r-l==num:found.extend(slots[l:r]);return
            mid=(l+r)//2;left=get(mid)-get(l)
            assert 0<=left<=num
            search(l,mid,left);search(mid,r,num-left)
        search(0,len(slots),2)
        assert found==[i,j]
        count+=1;worst=max(worst,len(used)-2);hist[len(used)-2]+=1
    out['eclipse_diagnosis']={'candidate_repairs':count,'max_interior_prefix_reads':worst,'distribution':dict(hist),'original_total':sum(intervals),'corrected_total':sum(intervals)+2}
    # Page 62 canonical six-place digit repair oracle; do not alter source.
    d=(4,6,7,12,4,10);weights=(2880000,144000,7200,360,20,1);limits=(20,20,20,20,18,20)
    assert sum(a*b for a,b in zip(d,weights))==12438810
    repairs=[]
    for k in (1,2):
        from itertools import product as cartesian
        for inds in combinations(range(6),k):
            for repl in cartesian(*(tuple(v for v in range(limits[i]) if v!=d[i]) for i in inds)):
                delta=sum((v-d[i])*weights[i] for i,v in zip(inds,repl))
                if delta%18980==4160:repairs.append({'indices':inds,'old':[d[i] for i in inds],'new':repl,'delta':delta})
    assert len(repairs)==3 and all(len(r['indices'])==2 for r in repairs)
    out['page62_repairs']=repairs
    for wide in (False,True):
        r,n=whole(wide)
        assert n==3143
    out['atlas_replay']={'programs':len(r),'instructions':n,'forward_reverse_widths':2}
    return out
if __name__=='__main__':
    out=tests();Path('core.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
