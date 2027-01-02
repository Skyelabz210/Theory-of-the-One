"""Executable extension of the existing CRAM atlas.
Run: python engine.py demo
The engine stores only tray residues with caller-issued provenance, not a source X or K.
All coefficient readers declare their independent coefficient ring.
"""
from dataclasses import dataclass
from math import factorial,gcd
from pathlib import Path
import argparse,json
from cram import State,M,A,B,execute
from route import DB,dispatch
from readouts import Stamp,Residue,Receipt,compile_plan,normalize
from orbit import ORDER,encode,decode
from cm import frob
from previous_ring_audit import flux,rank,field_rank
from spectra import ev
def prime_check(p):
    # Deterministic trial division for small input; sympy deterministic for n < 2^64.
    # For arbitrarily large witnesses a separate verified primality certificate is required.
    from sympy import isprime
    if type(p)!=int or p<2 or p>=2**64 or not isprime(p):
        raise ValueError('prime within certified ingress range required')
@dataclass(frozen=True)
class Engine:
    state:State
    stamp:Stamp
    @staticmethod
    def ingress(x,source,event,wide=True):
        return Engine(State.literal(x,wide),Stamp(source,event))
    def registers(self):
        return tuple(Residue(m,v,self.stamp) for m,v in zip((M,A,B),(self.state.r,self.state.s,self.state.b)) if v is not None)
    def read(self,target):
        r=self.registers()
        return compile_plan(tuple(v.modulus for v in r),target).read(r)
    def move(self,key,event,undo=False):
        if self.stamp.event==event:raise ValueError('new event required')
        return Engine(execute(self.state,DB['programs'][key],undo),Stamp(self.stamp.source,event))
    def orbit_read(self):
        return Receipt(self.stamp,('multiplication-by-four','period-six-sector'),('orbit',36,37,11),encode(tuple(self.state.r%p for p in ORDER)))
    def prime_class(self,p):
        prime_check(p)
        if any(p%r.modulus!=r.residue for r in self.registers()):raise ValueError('prime witness fails phase lock')
        if p%4!=1:raise ValueError('split prime required')
        return Receipt(self.stamp,('ring-class','D=-144','explicit-prime-witness',p),('C4-conjugacy-order',),frob(p))
def carry_read(n,b,stamp,p=None):
    if n<2 or b<2:raise ValueError('n and base >=2 required')
    W=flux(n,b)
    denom=factorial(n)*b**n
    if p is None:r=rank(W);ring=('Q',)
    else:
        prime_check(p)
        if gcd(denom,p)!=1:raise ValueError('carry normalization unavailable in field')
        r=field_rank(W,p);ring=('Fp',p)
    return Receipt(stamp,('carry-flux-rank',n,b,'complement-even','Eulerian-normalized'),ring,r)
def spectral_read(p,z,stamp,exponent=1):
    # Lifted root is an explicit verified coefficient-ring witness; not a primary lane.
    prime_check(p)
    if p in (2,3,37) or p%37!=1 or exponent not in (1,2):raise ValueError('unsupported coefficient ring')
    q=p**exponent
    if pow(z,37,q)!=1 or z%p==1:raise ValueError('root witness mismatch')
    # Coefficients are the exact, certified power basis.
    a=json.loads(Path(__file__).with_name('spectra.json').read_text())['alpha']
    return Receipt(stamp,('mock-theta-f3','root-order=37','root-witness',z%p),('Zmod',q),ev(a,z,q)*4*pow(3,-1,q)%q)
def demo():
    a=Engine.ingress(97,'demo','ingress')
    b=Engine.ingress(18151333297,'demo2','ingress')
    assert a.state==b.state
    print('Same address state',a.state,'distinct class',a.prime_class(97).value,b.prime_class(18151333297).value)
    print('Atlas read at port 11960',a.read(11960))
    for p in (None,11,13,37):
        print('Carry',carry_read(4,36,a.stamp,p))
    s=Engine.ingress(1585195,'atlas','e0');t=s.move('ROW','e1').move('ROW','e2',True)
    assert s.state==t.state
    print('Atlas move and inverse verified',t.state)
    o=a.orbit_read().value;assert decode(o)==tuple(a.state.r%p for p in ORDER)
    print('Orbit',o,'next',o.step(),'inverse',o.step().inverse_step())
    # Choose two roots that collide at p=149; their lifted values are separated.
    p=149;z=next(z for g in range(2,p) if (z:=pow(g,4,p))!=1)
    obs={}
    for j in range(1,37):
        r=pow(z,j,p)
        v=spectral_read(p,r,a.stamp).value
        if v in obs:
            roots=(obs[v],r);break
        obs[v]=r
    def lift(r):
        # Outside live register path: compute the witness using exact Hensel oracle.
        return (r-p*((pow(r,37,p*p)-1)//p)*pow(37*pow(r,36,p)%p,-1,p))%(p*p)
    v=[spectral_read(p,lift(r),a.stamp,2).value for r in roots]
    assert len(set(v))==2
    for r in roots:
        assert spectral_read(p,lift(r),a.stamp,2).project(p).equal(spectral_read(p,r,a.stamp))
    try:carry_read(4,36,a.stamp,13).equal(carry_read(4,36,a.stamp,37))
    except ValueError:pass
    else:raise AssertionError('cross-field comparison accepted')
    print('p149 roots',roots,'equal base-field reading',spectral_read(p,roots[0],a.stamp).value,'separated lifted reads',v)
if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('action',choices=['demo']);cli.parse_args();demo()
