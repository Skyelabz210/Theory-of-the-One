"""Seventh-order address-plane extensions for the existing CRAM primary engine.
Forward affine operations use only residue MAC and compiled constants.
Depth readers require explicit fresh sister observations; no raw quotient stored.
"""
from dataclasses import dataclass
from math import gcd,lcm
from pathlib import Path
import random,json
from seventh import sigma,C,E,chi7,cone
from cram import State,W,M,A,B
from readouts import Stamp,Receipt
from functools import lru_cache
@lru_cache(maxsize=None)
def operator(p):
    # exact ingress validation for bounded integer primes, only known/inert.
    if type(p)!=int or p<5 or any(p%k==0 for k in range(2,__import__('math').isqrt(p)+1)):
        raise ValueError('certified odd prime required')
    if pow(7,(p-1)//2,p)!=p-1:raise ValueError('not inert')
    return sigma(p)
@dataclass(frozen=True)
class PhaseAddress:
    branch:int
    state:State
    sign:int=1
    def __post_init__(self):
        if self.branch not in (0,1,2) or self.sign not in (-1,1):raise ValueError('phase')
    def step(self,p):
        perm,sign,off=operator(p)
        j=self.branch;wide=self.state.b is not None
        s=State.literal(off[j],wide).mac(self.state,State.literal(p*p,wide))
        return PhaseAddress(perm[j],s,self.sign*sign[j])
def depth_read(p,j,modulus,r,stamp):
    """Given n modulo p^e, report valuation if visible; otherwise lower bound.
    An odd finite depth proves coefficient zero. An even finite depth does not
    prove nonzero. Compile-time powers only; no quotient of a source is taken.
    """
    operator(p)
    if j not in (0,1,2) or not 0<=r<modulus:raise ValueError('range or branch')
    # Validate declared witness ring and compile thresholds.
    m=modulus;levels=[]
    q=p
    while m%p==0:levels.append(q);q*=p;m//=p
    if m!=1 or not levels:raise ValueError('one p-power witness required')
    d=(28*r+C[j])%modulus
    for i,q in enumerate(levels):
        if d%q:return Receipt(stamp,('seventh-norm-valuation',j,p),('depth',modulus),('exact',i,'forced_zero' if i%2 else 'not_decided'))
    return Receipt(stamp,('seventh-norm-valuation',j,p),('depth',modulus),('at_least',len(levels),'unresolved'))
def inverse_read(p,source_branch,target_modulus,observed_modulus,target_residue):
    """Recover n mod t if p is invertible there; otherwise carry p^2*n mod p^2*t.
    For the latter, explicit observation modulo p^2*t is required and retained
    as scaled winding. No integer division or source reconstruction in the read.
    """
    perm,sgn,off=operator(p)
    s=p*p;t=target_modulus
    if not 0<=target_residue<observed_modulus:raise ValueError('range')
    if gcd(s,t)==1:
        if observed_modulus%t:raise ValueError('missing target observation')
        return ('ordinary', (target_residue-off[source_branch])*pow(s,-1,t)%t)
    if observed_modulus%(s*t):raise ValueError('missing lifted observation')
    y=(target_residue-off[source_branch])%(s*t)
    if y%s:raise ValueError('not in transport image')
    return ('scaled',y)
def nth_norm_coefficient(j,n):
    """Independent random-access cone oracle, O(sqrt(n)) exact integer steps."""
    from math import isqrt
    from seventh import chi7,chi12,S
    v=168*n+6*C[j]
    if v<=0:return 0
    z=0;lim=isqrt((9*v)//14)+1
    for a in range(-lim,lim+1):
        if a%6!=1:continue
        b2=7*a*a-v
        if b2<=0:continue
        b=isqrt(b2)
        if b*b!=b2 or 3*b>=7*abs(a):continue
        for bb in (-b,b):
            if S.get(bb%42)==j:z+=E[j]*(1 if bb>0 else -1)*chi12(a)*chi12(bb)*chi7(bb)
    return z
def main():
    ps=(5,11,13,23,73);rng=random.Random(13)
    # Both bounded widths of existing primary engine. Witness integers only in independent oracle.
    count=0
    for wide in (False,True):
        for j in range(3):
            for n in [0,1,6,25,11960]+[rng.getrandbits(2048) for _ in range(150)]:
                s=PhaseAddress(j,State.literal(n,wide));x=n;b=j;sign=1
                for i in range(40):
                    p=rng.choice(ps);perm,sgn,off=operator(p)
                    x=p*p*x+off[b];sign*=sgn[b];b=perm[b]
                    s=s.step(p)
                    assert (s.branch,s.sign,s.state)==(b,sign,State.literal(x,wide))
                    # All available fixed ports verified on every transport.
                    for t in W:
                        try:r=s.state.read(t)
                        except ValueError:continue
                        assert r==x%t
                        count+=1
    # Check division-free inverse against known target and explicit lift negative controls.
    inv_checks=0;refusal=0
    for p in ps:
        for j in range(3):
            _,_,off=operator(p)
            for t in (260,365,584,11960,873080,30030,13432,10800,37):
                for k in range(100):
                    n=rng.getrandbits(512);m=p*p*n+off[j]
                    if gcd(p,t)==1:
                        assert inverse_read(p,j,t,t,m%t)==('ordinary',n%t)
                    else:
                        assert inverse_read(p,j,t,p*p*t,m%(p*p*t))==('scaled',p*p*(n%t))
                        try:inverse_read(p,j,t,t,m%t)
                        except ValueError:refusal+=1
                        else:raise AssertionError('missing lift accepted')
                    inv_checks+=1
    st=Stamp('explicit witness','coefficient event')
    aliases=[]
    # Explicit no-fixed-period counterexamples for all 3 branches at a list of periods.
    periods=(873080,201681480,18151333200,22386644280,13**10*873080,13**33*30030,10**100+7)
    for t in periods:
        for j,seed in enumerate((0,1,0)):
            v=nth_norm_coefficient(j,seed);assert v==1
            e=0;u=t
            while u%13==0:u//=13;e+=1
            odd=e if e%2 else e+1
            k=odd//2+1
            # Iterate pure-sign fixed-branch transport p=13.
            x=seed;y=v
            for _ in range(k):
                perm,sgn,off=operator(13);assert perm[j]==j
                x=169*x+off[j];y*=sgn[j]
            z=x+t*13**(odd-e)
            assert (z-x)%t==0
            d=28*z+C[j]
            assert d%13**odd==0 and d%13**(odd+1)!=0
            a=depth_read(13,j,13**(odd+1),z%13**(odd+1),st)
            assert a.value==('exact',odd,'forced_zero')
            # For bounded examples independently enumerate the random-access cone.
            if x<100000:assert nth_norm_coefficient(j,x)==y
            if z<1000000:assert nth_norm_coefficient(j,z)==0
            aliases.append({'period':str(t),'branch':j,'nonzero_address':str(x),'nonzero_coefficient':y,'zero_address':str(z),'odd_depth':odd,'nonzero_depth':2*k})
    # Strong explicit same-all-40-port witness.
    t=18151333200;n=6;z=n+t
    assert nth_norm_coefficient(0,n)==-1
    assert depth_read(13,0,169,z%169,st).value==('exact',1,'forced_zero')
    assert State.literal(n)==State.literal(z)
    assert all(State.literal(n).read(w)==State.literal(z).read(w) for w in W)
    # Independent random access check for every branch on 5000 address controls.
    v=cone(5001);ra=0
    for j in range(3):
        for n in range(5001):
            assert nth_norm_coefficient(j,n)==v[j][n];ra+=1
    # Selected p^2 finite phase group orders.
    gs={}
    for p in ps:
        q=PhaseAddress(0,State.literal(0));steps=0
        while True:
            q=q.step(p);steps+=1
            if q.branch==0 and q.sign==1:break
            assert steps<=6
        gs[p]=steps
    result={'phase_port_comparisons':count,'inverse_read_checks':inv_checks,'missing_lift_refusals':refusal,'random_access_coefficients':ra,'phase_orders':gs,'alias_proof_witnesses':aliases}
    # Avoid use of loop variables overwritten above.
    result['same_40_ports_zero_nonzero']={'branch':0,'n_nonzero':6,'n_zero':18151333206,'period':18151333200,'values':[-1,0]}
    Path('transport.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='alias_proof_witnesses'},flush=True)
if __name__=='__main__':main()
