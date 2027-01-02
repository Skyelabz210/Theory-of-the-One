"""Ring-sensitive prime action adapter and exact synthetic CRAM audit.
Arithmetic path: componentwise modular add/multiply, binary powers, EEA inversion,
and bounded winding projections. Source literal is test/ingress only.
"""
from dataclasses import dataclass
from math import gcd,lcm,isqrt
from itertools import combinations
from random import Random
from pathlib import Path
import json
from cram import State,M,A,B
R=(260,365,584,11960)
L=lcm(*R)
P=lcm(L,M)
# Precompiled direct read from 365 and 11960. x=E+11960*j with j mod73.
# 11960/5=2392 and 365/5=73. Equivalent division-free selector:
# j=inv(2392,73)*(H-E)/5 mod73, /5 replaced with inv(5,73).
J_WEIGHT=pow(11960,-1,73)
LOCKS=tuple((i,j,gcd(R[i],R[j])) for i,j in combinations(range(4),2))
@dataclass(frozen=True)
class Torus:
    z:tuple
    def __post_init__(self):
        if type(self.z)!=tuple or len(self.z)!=4 or any(type(x)!=int or not 0<=x<m for x,m in zip(self.z,R)):raise ValueError('four in-range readings required')
        if any((self.z[i]-self.z[j])%g for i,j,g in LOCKS):raise ValueError('phase lock')
    @staticmethod
    def from_state(state):return Torus(tuple(state.read(m) for m in R))
    @staticmethod
    def literal(x):return Torus(tuple(x%m for m in R))
    def multiply(self,b):return Torus(tuple(x*y%m for x,y,m in zip(self.z,b.z,R)))
    def add(self,b):return Torus(tuple((x+y)%m for x,y,m in zip(self.z,b.z,R)))
    def inverse(self):return Torus(tuple(pow(x,-1,m) for x,m in zip(self.z,R)))
    def power(self,e):
        if type(e)!=int or e<0:raise ValueError('nonnegative exponent')
        v=Torus.literal(1);b=self
        while e:
            if e&1:v=v.multiply(b)
            b=b.multiply(b);e>>=1
        return v
    def representative(self):
        # Direct fixed-weight CRT projection of two independent rings.
        H,E=self.z[1],self.z[3]
        j=(H-E)*J_WEIGHT%73
        return E+11960*j
    def wound(self,q,s):
        # An independently acquired sister read at q (coprime to L).
        # This is NOT a function of four-ring residues alone.
        if type(q)!=int or type(s)!=int or q<=1 or not 0<=s<q or gcd(q,L)!=1:raise ValueError('invalid independent sister')
        r=self.representative();w=(s-r)*pow(L,-1,q)%q
        return w
    def forbidden_winding(self,q):
        if type(q)!=int or q<=1 or gcd(q,L)!=1:raise ValueError('noncoprime sister')
        r=self.representative();return (-r*pow(L,-1,q))%q
def sieve(n):
    x=bytearray(b'\x01')*(n+1);x[:2]=b'\x00\x00'
    for p in range(2,isqrt(n)+1):
        if x[p]:x[p*p::p]=b'\x00'*len(range(p*p,n+1,p))
    return [i for i in range(2,n+1) if x[i]]
def main():
    rng=Random(0x4C41594552);primes=sieve(1000000)
    # Exhaust all joint scalar addresses and reconstruct only the bounded torus address.
    for x in range(L):assert Torus.literal(x).representative()==x
    # Independently derive through actual existing State readout weights.
    mul=inv=exp=sheet=full=0
    for p in primes:
        x=rng.randrange(-10**50,10**50)
        a=State.literal(x);b=State.literal(p);zero=State.literal(0)
        t=Torus.from_state(a);u=Torus.from_state(b)
        z=Torus.from_state(zero.mac(a,b))
        assert t.multiply(u)==z==Torus.literal(p*x);mul+=1
        assert u.power(2)==Torus.literal(p*p);exp+=1
        if gcd(p,L)==1:
            assert u.inverse().multiply(u)==Torus.literal(1);inv+=1
            assert t.multiply(u).multiply(u.inverse())==t
        else:
            try:u.inverse()
            except ValueError:pass
            else:raise AssertionError('nonunit inverted')
        if gcd(p,P)==1:
            assert zero.mac(a,b).r==x*p%M and zero.mac(a,b).s==x*p%A;full+=1
        for q in (3,7,11,17,37):
            s=x%q
            w=t.wound(q,s);f=t.forbidden_winding(q)
            assert w==(x//L)%q and (w==f)==(s==0)
            sheet+=1
    # Giant signed-control events and fault-injected inconsistent tuples.
    for _ in range(10000):
        x=rng.randrange(-2**1024,2**1024)
        t=Torus.from_state(State.literal(x));assert t==Torus.literal(x)
        q=37;assert t.wound(q,x%q)==(x//L)%q;sheet+=1
        z=list(t.z);z[0]=(z[0]+1)%R[0]
        try:Torus(tuple(z))
        except ValueError:pass
        else:raise AssertionError('inconsistent torus accepted')
    # This is the precise layer-sensitive interpretation of the same operator.
    layers=[]
    for p in (2,3,5,7,11,13,23,37,73):
        layers.append([p,gcd(p,L)==1,gcd(p,P)==1,gcd(p,lcm(P,37))==1])
    result=dict(complete_address_checks=L,prime_inputs=len(primes),multiplication_checks=mul,square_checks=exp,
      inverse_checks=inv,full_state_multiplication_checks=full,independent_sister_winding_checks=sheet,giant_signed_controls=10000,invalid_ring_injections_rejected=10000,
      layer_inverse_eligibility=layers)
    Path('ring_engine.json').write_text(json.dumps(result,indent=2));print(result)
if __name__=='__main__': main()
