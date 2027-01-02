"""Explicit composite-modulus collision and exact prime-power certificate.
Test the three split-field pair failures in a true composite coefficient ring.
"""
from collections import defaultdict
from pathlib import Path
from math import gcd,prod
import json
from root_composites import *
def scalar_cert(C,w,m):
 return sum(c*pow(w[0],e[0],m)*pow(w[1],e[1],m)*pow(w[2],e[2],m) for e,c in C.items())%m
def crt2(a,b,m,n):
 return (a*n*pow(n,-1,m)+b*m*pow(m,-1,n))%(m*n)
def lift(z,d,p,e):
 m=p
 for i in range(1,e):
  mm=m*p
  z=(z-(pow(z,d,mm)-1)*pow(d*pow(z,d-1,mm),-1,mm))%mm
  # Newton step mod p^(i+1); derivative a unit since split p∤d.
  assert pow(z,d,mm)==1
  m=mm
 return z
def main():
 results=[];allchecks=0
 for d,p in [(169,2029),(231,463),(299,599)]:
  A=[lap(d,k) for k in NAMES];phi=cyclotomic_poly(d);rr=roots(d,p);hist=defaultdict(list)
  for z in rr:hist[tuple(evalv(a,z,p) for a in A[:2])].append(z)
  pair=next(x for x in hist.values() if len(x)>1)
  z1,z2=pair[:2];w1=tuple(evalv(a,z1,p) for a in A);w2=tuple(evalv(a,z2,p) for a in A)
  assert w1[:2]==w2[:2] and w1[2]!=w2[2]
  for z,w in [(z1,w1),(z2,w2)]:
   deg,_=field_read(phi,A[:2],w[:2],p);assert deg>=2
   assert field_read(phi,A,w,p)==(1,z)
  other=next(q for q in first_split(d,5) if q!=p)
  # Mixed valid roots over product modulus. Third channel uniquely recovers
  # the coefficient-ring root via a compiled polynomial identity.
  mods=(p,other);rows,C=compile_certificate(d,A,mods);assert C is not None
  m=p*other
  R=CyclotomicResidueRing(d,m)
  assert evaluate_certificate(d,m,A,C)==R.x_pow(1)
  z0=roots(d,other)[0]
  x1,x2=crt2(z1,z0,p,other),crt2(z2,z0,p,other)
  v1=tuple(evalv(a,x1,m) for a in A);v2=tuple(evalv(a,x2,m) for a in A)
  assert x1!=x2 and v1[:2]==v2[:2] and v1[2]!=v2[2]
  assert scalar_cert(C,v1,m)==x1 and scalar_cert(C,v2,m)==x2
  # Recompile at p^2 times second field. Local pair rank obstruction mod p
  # survives, but triple certificate lifts through a genuine nilpotent depth.
  mods2=(p*p,other);row2,D=compile_certificate(d,A,mods2)
  mm=p*p*other;assert D is not None
  assert evaluate_certificate(d,mm,A,D)==CyclotomicResidueRing(d,mm).x_pow(1)
  # Test every Galois root in p and an independently selected other-lane root.
  ys=roots(d,other)
  for i,z in enumerate(rr):
   zz=lift(z,d,p,2);x=crt2(zz,ys[(i*7+1)%len(ys)],p*p,other)
   assert evalv(phi,x,mm)==0
   v=tuple(evalv(a,x,mm) for a in A)
   assert scalar_cert(D,v,mm)==x;allchecks+=1
  result=dict(d=d,p=p,second_prime=other,field_roots=[z1,z2],field_observations=[w1,w2],composite_modulus=m,composite_roots=[x1,x2],composite_observations=[v1,v2],depth_modulus=mm,depth_checks=len(rr),pair_rank_at_collision=rows[0]['pair_rank'],triple_rank=rows[0]['triple_rank'],depth_certificate=encode(D))
  results.append(result)
  print({k:v for k,v in result.items() if k!='depth_certificate'},flush=True)
 Path('composite_field_witness.json').write_text(json.dumps(dict(cases=results,total_depth_checks=allchecks),indent=2))
if __name__=='__main__':main()
