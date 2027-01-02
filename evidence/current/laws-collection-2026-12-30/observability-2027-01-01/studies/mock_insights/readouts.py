"""Typed and phase-locked CRAM readout path. Compile-time factorization, runtime fixed weights.
Source stamps are caller-issued event identities; they must be authenticated at ingress.
"""
from dataclasses import dataclass
from math import gcd,lcm,prod
from fractions import Fraction
from functools import lru_cache
from cram import M
@dataclass(frozen=True)
class Stamp:
    source:str
    event:str
    def __post_init__(self):
        if not self.source or not self.event:raise ValueError('missing source/event')
@dataclass(frozen=True)
class Residue:
    modulus:int
    residue:int
    stamp:Stamp
    def __post_init__(self):
        if type(self.modulus)!=int or type(self.residue)!=int or self.modulus<1 or not 0<=self.residue<self.modulus:raise ValueError('invalid register')
@dataclass(frozen=True)
class Plan:
    moduli:tuple
    target:int
    weights:tuple
    def read(self,registers):
        regs=tuple(registers)
        if tuple(r.modulus for r in regs)!=self.moduli:raise ValueError('ring mismatch')
        if len({r.stamp for r in regs})!=1:raise ValueError('source/event mismatch')
        for i,a in enumerate(regs):
            for b in regs[:i]:
                if (a.residue-b.residue)%gcd(a.modulus,b.modulus):raise ValueError('phase lock')
        return Receipt(regs[0].stamp,('address',),('Zmod',self.target),sum(w*r.residue for w,r in zip(self.weights,regs))%self.target)
@lru_cache(maxsize=None)
def factor_powers(n):
    if type(n)!=int or n<1:raise ValueError('invalid modulus')
    v=[];p=2
    while p*p<=n:
        q=1
        while n%p==0:n//=p;q*=p
        if q>1:v.append(q)
        p+=1
    if n>1:v.append(n)
    return tuple(v)
def minimal_sister(target,base=M):
    return prod(q for q in factor_powers(target) if base%q)
@lru_cache(maxsize=None)
def compile_plan(moduli,target):
    if not moduli or any(type(m)!=int or m<1 for m in moduli) or type(target)!=int or target<1:raise ValueError('invalid modulus')
    weights=[0]*len(moduli)
    for q in factor_powers(target):
        i=next((i for i,m in enumerate(moduli) if m%q==0),None)
        if i is None:raise ValueError('unreadable target')
        t=target//q
        weights[i]+=t*pow(t,-1,q)
    return Plan(moduli,target,tuple(w%target for w in weights))
@dataclass(frozen=True)
class Receipt:
    stamp:Stamp
    observable:tuple
    ring:tuple
    value:object
    def equal(self,other):
        if (self.stamp,self.observable,self.ring)!=(other.stamp,other.observable,other.ring):raise ValueError('incomparable readouts')
        return self.value==other.value
    def project(self,q):
        if type(q)!=int or q<1 or self.ring[0]!='Zmod' or self.ring[1]%q:raise ValueError('no canonical projection')
        return Receipt(self.stamp,self.observable,('Zmod',q),self.value%q)
def normalize(numerator,denominator,stamp,observable,modulus=None):
    if type(numerator)!=int or type(denominator)!=int or not denominator:raise ValueError('invalid rational')
    if modulus is None:return Receipt(stamp,observable,('Q',),Fraction(numerator,denominator))
    if type(modulus)!=int or modulus<2 or gcd(denominator,modulus)!=1:raise ValueError('nonunit denominator')
    return Receipt(stamp,observable,('Zmod',modulus),numerator*pow(denominator,-1,modulus)%modulus)
