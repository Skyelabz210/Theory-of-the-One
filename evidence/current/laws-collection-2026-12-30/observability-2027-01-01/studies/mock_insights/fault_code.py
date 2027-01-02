"""Residue-code distance and exact single-register correction by prime-power voting.
Independent readout channels are assumed; repeated reads derived from the same corrupted
state are NOT redundant. Runtime uses only modular projection, majority and fixed weights.
"""
from collections import Counter
from dataclasses import dataclass
from math import lcm,prod,gcd
import json,random
from pathlib import Path
R=(260,365,584,11960);L=lcm(*R);A=13432;M=30030;P=lcm(M,A,*R)
def powers(n):
    d=2;r=[]
    while d*d<=n:
        q=1
        while n%d==0:n//=d;q*=d
        if q>1:r.append(q)
        d+=1
    if n>1:r.append(n)
    return tuple(r)
def cover(moduli):
    return {q:tuple(i for i,m in enumerate(moduli) if m%q==0) for q in powers(lcm(*moduli))}
def distance(moduli):
    return min(map(len,cover(moduli).values()))
def minimal_addition(moduli):
    # If distance currently >=2, one extra read covering full powers with
    # multiplicity exactly two is necessary and sufficient to reach distance 3.
    cv=cover(moduli)
    if min(map(len,cv.values()))<2:raise ValueError('one read cannot raise multiplicity 1 to 3')
    return prod(q for q,ids in cv.items() if len(ids)<3)
@dataclass(frozen=True)
class Decoder:
    moduli:tuple
    joint:int
    lanes:tuple
    views:tuple
    weights:tuple
    def extract(self,values):
        if len(values)!=len(self.moduli) or any(type(v)!=int or not 0<=v<m for m,v in zip(self.moduli,values)):raise ValueError('range or ring identity')
        res=[]
        for q,idx in zip(self.lanes,self.views):
            c=Counter(values[i]%q for i in idx)
            v,k=c.most_common(1)[0]
            if 2*k<=len(idx):raise ValueError('no strict majority')
            res.append(v)
        # Rebuild each individual readout with its compiled CRT projection.
        repaired=tuple(sum(a*b for a,b in zip(w,res))%m for m,w in zip(self.moduli,self.weights))
        bad=tuple(i for i,(a,b) in enumerate(zip(values,repaired)) if a!=b)
        if len(bad)>1:raise ValueError('outside single-fault contract')
        return repaired,bad
def compile_decoder(moduli):
    cv=cover(moduli);q=tuple(cv)
    if distance(moduli)<3:raise ValueError('insufficient redundant support')
    w=[]
    for m in moduli:
        ww=[]
        for a in q:
            b=gcd(m,a)
            if b==1:ww.append(0);continue
            t=m//b;ww.append(t*pow(t,-1,b)%m)
        w.append(tuple(ww))
    return Decoder(moduli,lcm(*moduli),q,tuple(cv.values()),tuple(w))
def encode(x,mods):return tuple(x%m for m in mods)
def exhaustive_single(mods):
    dec=compile_decoder(mods)
    z=(0,)*len(mods)
    # Translation-equivariant decoder: checking all corruptions at zero covers every codeword.
    count=0
    for i,m in enumerate(mods):
        for d in range(1,m):
            v=list(z);v[i]=d
            repaired,bad=dec.extract(tuple(v))
            assert repaired==z and bad==(i,)
            count+=1
    r=random.Random(37)
    for j in range(1500):
        x=r.getrandbits(2048)*(-1 if j%2 else 1);v=encode(x,mods)
        i=r.randrange(len(mods));c=list(v);c[i]=(c[i]+r.randrange(1,mods[i]))%mods[i]
        assert dec.extract(tuple(c))==(v,(i,))
    # Any p with three carriers gives a two-fault miscorrection example. 
    q=next(q for q,ids in cover(mods).items() if len(ids)==3)
    # Find prime underlying maximal power q.
    p=next(p for p in range(2,q+1) if q%p==0)
    target=encode(dec.joint//p,mods)
    support=[i for i,d in enumerate(target) if d]
    assert len(support)==3
    v=[0]*len(mods)
    for i in support[:2]:v[i]=target[i]
    assert dec.extract(tuple(v))[0]==target
    return {'all_single_mutations_at_zero':count,'signed_2048_bit_cases':1500,'double_fault_negative_control':{'corrupted_indices':support[:2],'misdecoded_as':list(target)},'distance':distance(mods)}
def main():
    orig=R;seam=R+(A,);fixed=seam+(299,)
    full=R+(A,M);det=full+(231,);corr=det+(5313,)
    assert minimal_addition(seam)==299
    assert minimal_addition(det)==5313
    for mods,d in ((orig,1),(seam,2),(fixed,3),(full,1),(det,2),(corr,3)):
        assert distance(mods)==d
        # The exact minimum distance is attained by joint/p for a top-power support.
        j=lcm(*mods);assert min(sum(v!=0 for v in encode(j//next(p for p in range(2,q+1) if q%p==0),mods)) for q in cover(mods))==d
    blind={}
    for i,m in enumerate(R):
        bad=[]
        for delta in range(1,m):
            if all(delta%gcd(m,t)==0 for j,t in enumerate(R) if j!=i):bad.append(delta)
        blind[m]=bad
    assert blind[11960]==list(range(520,11960,520))
    assert all(not blind[m] for m in R[:-1])
    result={'period':L,'legal_fraction_denominator':prod(R)//L,'configurations':[
        {'moduli':m,'joint_period':lcm(*m),'distance':distance(m),'coverage':{q:len(idx) for q,idx in cover(m).items()}} for m in (orig,seam,fixed,full,det,corr)
    ],'isolated_blind_shifts':blind,'fixed_torus_correction':exhaustive_single(fixed),'full_safe_basis_correction':exhaustive_single(corr)}
    Path('fault_code.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result,flush=True)
if __name__=='__main__':main()
