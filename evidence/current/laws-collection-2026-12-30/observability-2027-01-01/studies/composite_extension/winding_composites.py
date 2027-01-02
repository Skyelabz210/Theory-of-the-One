"""Composite sister transduction: bounded lock, quotient lookup and unit inverse.
No division in the read; exact division only in construction/test oracle.
"""
from math import gcd,lcm
from random import Random
from pathlib import Path
import json
from dataclasses import dataclass
L=873080;P=201681480;M=30030
@dataclass(frozen=True)
class Sister:
 c:int
 g:int
 h:int
 inverse:int
 drop:dict
 @staticmethod
 def compile(c):
  if type(c)!=int or c<=1:raise ValueError('invalid sister')
  g=gcd(c,L);h=c//g
  return Sister(c,g,h,pow(L//g,-1,h) if h>1 else 0,{g*j:j for j in range(h)})
 def read(self,r,s):
  if type(r)!=int or type(s)!=int or not 0<=r<L or not 0<=s<self.c:raise ValueError('range')
  d=(s-r)%self.c
  if d not in self.drop:raise ValueError('shared-factor phase lock')
  return (self.drop[d]*self.inverse)%self.h
def factors(n):
 a=2;o=[]
 while a*a<=n:
  if n%a==0:
   x=1
   while n%a==0:n//=a;x*=a
   o.append(x)
  a+=1
 if n>1:o.append(n)
 return o
def main():
 S=(9,15,21,25,27,35,45,55,65,77,91,105,121,143,169,231,299,365,520,584,1155,1332,1820,2920,6716,10800,11960,13432,30030)
 rng=Random(873080);rows=[];checked=0;bad=0
 for c in S:
  T=Sister.compile(c)
  # Exhaust every difference in the sister ring for r=0; translated r gives
  # exactly the same lock and winding fiber, so this covers all local classes.
  for s in range(c):
   if s%T.g==0:
    k=T.read(0,s);assert (L*k-s)%c==0;checked+=1
   else:
    try:T.read(0,s)
    except ValueError:bad+=1
    else:raise AssertionError('bad lock accepted')
  for i in range(1000):
   x=rng.randrange(-2**1024,2**1024);r=x%L;s=x%c
   assert T.read(r,s)==(x//L)%T.h;checked+=1
   # Exact fiber: all aliases spaced L*h preserve both residues.
   y=x+rng.randrange(-10,11)*L*T.h
   assert y%L==r and y%c==s
  rows.append(dict(sister=c,gcd=T.g,reduced_winding=T.h,joint_period=L*T.h,unit_on_torus=T.g==1,unit_on_full=gcd(c,P)==1,multiplication_kernel=T.g,image=L//T.g,full_kernel=gcd(c,P)))
 # For true composite c, know all component winding classes but only their
 # LCM resolution. This is exactly the same unique bounded winding.
 joint=0
 for c in S:
  T=Sister.compile(c);fs=factors(c);S0=[Sister.compile(t) for t in fs]
  assert lcm(*(t.h for t in S0))==T.h
  for i in range(100):
   x=rng.randrange(-2**256,2**256);k=T.read(x%L,x%c)
   for t in S0:assert k%t.h==t.read(x%L,x%t.c);joint+=1
 # Phase lock compound 231 is coprime to L, whereas M already contains
 # 3,7,11. Add repeated factors to expose depth unavailable to radical.
 # 231 sister vs 693=3^2*7*11: 3-adic depth not determined by first.
 a=231;b=693
 assert lcm(L,a)%b!=0
 x=97;y=x+lcm(L,a)
 assert x%L==y%L and x%a==y%a and x%b!=y%b
 # composite factor support local unit indicator, but actual power depth
 # tests for all composite a<=1000 against local multiplicative image.
 ops=0
 for a in range(2,1001):
  g=gcd(a,L)
  image=1
  for q in (8,5,13,23,73):
   image*=len({a*x%q for x in range(q)})
  assert image==L//g;ops+=1
 result=dict(sisters=rows,local_and_signed_winding_checks=checked,phase_lock_refusals=bad,prime_power_component_projection_checks=joint,operator_image_checks=ops,depth_alias=dict(sources=[x,y],first_sister=231,deep_sister=b,deep_reads=[x%b,y%b]))
 Path('winding_composites.json').write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k!='sisters'})
if __name__=='__main__':main()
