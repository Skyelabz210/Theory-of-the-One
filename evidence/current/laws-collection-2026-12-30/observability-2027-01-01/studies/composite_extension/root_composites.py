"""Exact composite-order mock lap inverse in split fields and composite coefficient rings.
Offline compiler uses exact bounded int64 modular matrix products (bounds checked)
and EEA. The executable certificates use add/multiply only.
"""
from math import gcd, prod
from itertools import product
from collections import deque, Counter
from pathlib import Path
import json
import numpy as np
from cyclotomic import lap,direct_odd,evalv,reduce
from supplied_harness import cyclotomic_poly,CyclotomicResidueRing
from supplied_prime_harness import poly_gcd,poly_sub,is_prime,sieve_primes
L=873080;P=201681480
FACTORS=(8,3,5,7,11,13,23,73)
assert prod(FACTORS)==P
NAMES=('f3','f0','f1')
def prime_factors(n):
 q=[];a=2
 while a*a<=n:
  if n%a==0:
   q.append(a)
   while n%a==0:n//=a
  a+=1
 if n>1:q.append(n)
 return q
def prime_powers(n):
 out=[]
 for p in prime_factors(n):
  a=1
  while n%p==0:a*=p;n//=p
  out.append(a)
 return out
def first_split(d,count=3):
 r=[];k=2
 while len(r)<count:
  p=k*d+1
  if is_prime(p):r.append(p)
  k+=2
 return r
def roots(d,p):
 qs=prime_factors(d)
 for a in range(2,p):
  z=pow(a,(p-1)//d,p)
  if all(pow(z,d//q,p)!=1 for q in qs):
   assert pow(z,d,p)==1
   return [pow(z,j,p) for j in range(d) if gcd(j,d)==1]
 raise ValueError('no root')
def scalar_direct(d,p,z):
 powers=[pow(z,j,p) for j in range(d)]
 den=1;a=b=c=0
 for n in range(d):
  inv=pow(den,-1,p)
  a=(a+powers[n*n%d]*inv*inv)%p
  b=(b+powers[n*n%d]*inv)%p
  c=(c+powers[(n*n+n)%d]*inv)%p
  den=den*(1+powers[(n+1)%d])%p
 return a,b,c
def field_read(phi,coeffs,values,p):
 # Monic Euclidean gcd over a verified field. Refuse degree zero or nonunique.
 g=[x%p for x in phi]
 for a,v in zip(coeffs,values):
  g=poly_gcd(g,poly_sub([x%p for x in a],[v],p),p)
 return len(g)-1,(-g[0])%p if len(g)==2 else None
def mats(d,m,vals):
 n=len(vals[0]);phi=np.array([c%m for c in cyclotomic_poly(d)[:-1]],dtype=np.int64)
 assert n*(m-1)**2<2**62
 out=[]
 for a in vals:
  a=np.array([x%m for x in a],dtype=np.int64);cols=[]
  for i in range(n):
   cols.append(a.copy())
   v=np.roll(a,1);v[0]=0
   a=(v-a[-1]*phi)%m
  out.append(np.array(cols,dtype=np.int64).T)
 return out
def span_basis(d,p,vals):
 """Breadth-first monomial basis; rejected columns are in established span.
 Closure follows when every basis monomial times every channel is examined."""
 M=mats(d,p,vals);n=len(vals[0]);ranks={}
 z=np.zeros(n,dtype=np.int64);z[0]=1
 Q=deque([(tuple([0]*len(vals)),z)]);seen=set();basis={};mons=[]
 while Q and len(mons)<n:
  ex,v=Q.popleft()
  if ex in seen:continue
  seen.add(ex);w=v.copy()
  for i,b in basis.items():
   if w[i]:w=(w-int(w[i])*b)%p
  piv=np.flatnonzero(w)
  if not len(piv):continue
  i=int(piv[0]);basis[i]=(w*pow(int(w[i]),-1,p))%p;mons.append(ex)
  for j,A in enumerate(M):
   e=list(ex);e[j]+=1;Q.append((tuple(e),(A@v)%p))
 return mons
def monomial_matrix(d,m,vals,mons):
 M=mats(d,m,vals);n=len(vals[0]);z=np.zeros(n,dtype=np.int64);z[0]=1
 cache={tuple([0]*len(vals)):z}
 def calc(e):
  if e in cache:return cache[e]
  j=next(j for j,a in enumerate(e) if a)
  e0=list(e);e0[j]-=1
  v=(M[j]@calc(tuple(e0)))%m;cache[e]=v;return v
 return np.array([calc(e) for e in mons],dtype=np.int64).T
def solve(d,m,vals,mons,p):
 n=len(vals[0]);assert len(mons)==n
 B=monomial_matrix(d,m,vals,mons);orig=B.copy()
 x=np.zeros(n,dtype=np.int64);x[1]=1
 H=np.column_stack((B,x))
 for j in range(n):
  i=next(i for i in range(j,n) if int(H[i,j])%p)
  H[[j,i]]=H[[i,j]]
  H[j]=H[j]*pow(int(H[j,j]),-1,m)%m
  v=H[:,j].copy();v[j]=0;H=(H-v[:,None]*H[j])%m
 assert np.array_equal(H[:,:n],np.eye(n,dtype=np.int64))
 c=H[:,-1];assert np.array_equal(orig@c%m,x)
 return {tuple(e)+(0,)*(3-len(e)):int(w) for e,w in zip(mons,c) if w}
def compile_certificate(d,vals,mods=FACTORS):
 rows=[];local=[]
 for m in mods:
  p=prime_factors(m)[0];n=len(vals[0])
  B=span_basis(d,p,vals[:2]);rank=len(B);k=2
  if rank<n:B=span_basis(d,p,vals);k=3
  r=len(B)
  entry={'modulus':m,'prime':p,'pair_rank':rank,'triple_rank':r,'degree':n,'channels_used':k}
  if r==n:
   C=solve(d,m,vals[:k],B,p);local.append(C);entry['terms']=len(C);entry['degree_max']=max(map(sum,C),default=0)
  else:
   local.append(None)
  rows.append(entry)
 if any(v is None for v in local):return rows,None
 # Static orthogonal-idempotent composition: independent component certificates;
 # not a runtime mixed-radix reconstruction.
 total=prod(mods);terms={}
 for m,C in zip(mods,local):
  idemp=(total//m)*pow(total//m,-1,m)%total
  for ex,v in C.items():terms[ex]=(terms.get(ex,0)+v*idemp)%total
 return rows,{ex:v for ex,v in terms.items() if v}
def evaluate_certificate(d,m,vals,cert):
 # Independent convolution evaluator in the actual cyclotomic residue ring.
 R=CyclotomicResidueRing(d,m);u=R.one();z=R.zero()
 A=[[c%m for c in a] for a in vals]
 cache={(0,0,0):u}
 def val(e):
  if e in cache:return cache[e]
  j=next(j for j,x in enumerate(e) if x);e0=list(e);e0[j]-=1
  v=R.mul(val(tuple(e0)),A[j]);cache[e]=v;return v
 for e,c in cert.items():z=R.add(z,R.scale(c,val(e)))
 return z
def encode(C):return [[*e,c] for e,c in sorted(C.items())] if C is not None else None
def main():
 orders=sorted(set([d for d in range(9,151,2) if not is_prime(d)]+[169,231,299,365]))
 chosen=(9,15,21,25,27,33,35,39,45,49,55,65,73,77,91,105,121,143,169,231,299,365)
 # Full split-field scan: first three split primes per composite order.
 # Independent scalar series and GCD on the four user-named composite orders.
 split=[];collisions=[];triple_fail=[];gc=0;sc=0;cases=0
 for d in orders:
  vals=[lap(d,k) for k in NAMES];assert all(v==direct_odd(d,k) for v,k in zip(vals,NAMES))
  phi=cyclotomic_poly(d)
  for p in first_split(d,3):
   z=roots(d,p);obs=[tuple(evalv(a,x,p) for a in vals) for x in z]
   n=len(z);hist=[len(set(w[:k] for w in obs)) for k in (1,2,3)]
   row={'d':d,'p':p,'degree':n,'distinct':hist,'pair_unique':sum(v==1 for v in Counter(w[:2] for w in obs).values())}
   split.append(row);cases+=n
   if hist[1]<n:collisions.append(row)
   if hist[2]<n:triple_fail.append(row)
   if d in (45,55,65,77):
    for y,w in zip(z,obs):
     assert scalar_direct(d,p,y)==w;sc+=1
     for k in (1,2,3):
      n0,x=field_read(phi,vals[:k],w[:k],p)
      expected=sum(a[:k]==w[:k] for a in obs)
      assert n0==expected and (n0!=1 or x==y);gc+=1
 print('split cases',len(split),cases,'pair collision fields',len(collisions),'triple collision fields',len(triple_fail),'independent direct',sc,'gcd',gc,flush=True)
 # Full coefficient modulus compilation. Selected prime powers are included
 # as building blocks for coprime composite-order factor transduction.
 chosen=sorted(set(chosen)|{q for d in chosen for q in prime_powers(d)})
 full=[];certs={};fail=[]
 for d in chosen:
  vals=[lap(d,k) for k in NAMES]
  rows,C=compile_certificate(d,vals)
  row={'d':d,'degree':len(vals[0]),'lanes':rows,'full_inverse':C is not None}
  if C is not None:
   R=CyclotomicResidueRing(d,P)
   assert evaluate_certificate(d,P,vals,C)==R.x_pow(1)
   row['terms']=len(C);row['degree_max']=max(map(sum,C))
   certs[str(d)]=encode(C)
  else:fail.append(row)
  full.append(row)
  print('order',d,'degree',row['degree'],'full inverse',row['full_inverse'],'bad lanes',[(r['modulus'],r['pair_rank'],r['triple_rank']) for r in rows if r['triple_rank']<r['degree']],flush=True)
 # Factor read: project order d to pairwise-coprime prime-power orders, then
 # assemble the root by a fixed exponent product. Verify in full ring P for
 # every selected composite with certified component readers.
 factor_results=[]
 for d in chosen:
  f=prime_powers(d)
  if len(f)<2 or any(str(q) not in certs for q in f):continue
  R=CyclotomicResidueRing(d,P);v=R.one()
  for q in f:
   x=R.x_pow(d//q);e=pow(d//q,-1,q)
   # Evaluate component observation polynomials at this subgroup coordinate.
   comp=[lap(q,k) for k in NAMES]
   def ev(a):
    s=R.zero()
    for c in reversed(a):s=R.add(R.mul(s,x),R.const(c))
    return s
   reads=[ev(a) for a in comp]
   # Evaluate certificate in the ambient ring, not a reconstructed scalar.
   got=R.zero();cache={(0,0,0):R.one()}
   def mono(t):
    if t in cache:return cache[t]
    j=next(j for j,b in enumerate(t) if b);u=list(t);u[j]-=1
    v0=R.mul(mono(tuple(u)),reads[j]);cache[t]=v0;return v0
   for a,b,c,w in certs[str(q)]:got=R.add(got,R.scale(w,mono((a,b,c))))
   assert got==x,(d,q)
   a=R.one();b=got
   while e:
    if e&1:a=R.mul(a,b)
    b=R.mul(b,b);e>>=1
   v=R.mul(v,a)
  assert v==R.x_pow(1)
  factor_results.append(d)
 print('factor-composite root recovery',factor_results,flush=True)
 Path('root_results.json').write_text(json.dumps(dict(split_fields=split,split_root_checks=cases,scalar_direct_checks=sc,gcd_checks=gc,pair_collision_fields=collisions,triple_collision_fields=triple_fail,full_modulus=P,lanes=FACTORS,full_results=full,failed_orders=[r['d'] for r in fail],factor_recovered=factor_results),indent=2))
 Path('root_certificates.json').write_text(json.dumps(certs,indent=2))
if __name__=='__main__':main()
