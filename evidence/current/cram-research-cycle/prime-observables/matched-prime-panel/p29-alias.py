"""Local exact six-digit alias search at actual p29 chart boundaries, not a same-seed test."""
import sys
from pathlib import Path
import hashlib,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"sweeps"))
import pchart as C
import oracle as O
p=29
assert C.P==p
M=p**12
def v(x):
 if x==0:return None
 r=0
 while x%p==0:
  x//=p
  r+=1
 return r
def read(x,e):
 d=(x[0],x[1],-x[0]-x[1]); j=(x[2],x[3],-x[2]-x[3])
 rho=[10000*p**e+t for t in d]
 assert min(rho)>0
 rr=[v(z) for z in rho]
 s=[v(z) for z in j]
 b=max([0]+[r-2*a for r,a in zip(rr,s) if a is not None])
 f=[]
 for R,J,r in zip(rho,j,rr):
  N=p**b*J*J; a,rem=divmod(N,p**r); assert rem==0
  f.append(a*pow(2*(R//p**r),-1,M)%M)
 return b,[(f[k]-f[2])%M for k in (0,1)]
rf=O.run(p,(1,-1,0,0),420,3276)
for cap in (252,251):
 x=C.Chart(cap,4,(1,-1,0,0))
 while x.t<3275:
  assert x.a>=6
  x.advance()
 a,e,basis=x.a,x.e,x.basis
 y=read(x.x,e)
 cand=[]
 for h,a0 in enumerate(basis+[[p**x.k*c for c in z] for z in C.AXES]):
  d=[p**a*z for z in a0]
  z=[u+w for u,w in zip(x.x,d)]
  assert all((u-w)%(p**a)==0 for u,w in zip(x.x,z))
  q=read(z,e)
  if q[0]==y[0] and q!=y:
   delta=[(u-w)%M for u,w in zip(q[1],y[1])]
   cand.append((h,delta,[v(u) for u in delta]))
 assert cand[0][2]==[a+2,a-2]
 # All 29 first missing digits individually realized by one admitted direction.
 B=p**2; (_,u),(_,u1)=rf[-2:]
 J=[(u1[3+i]-B*(pow(6,-1,M)*(u[(i-1)%3]-u[(i+1)%3])-pow(2,-1,M)*u[3+i]))%M for i in range(3)]
 true_ref=[J[1],-J[0]%M]; assert [((z-q)%(p**w)) for z,q,w in zip(y[1],true_ref,(a+2,a-2))]==[0,0]
 digits=[set(),set()]
 for h in range(p):
  z=[u+h*p**a*k for u,k in zip(x.x,basis[0])]
  b,rr=read(z,e); assert b==y[0]
  for i,w in enumerate((a+2,a-2)):
   delta=(rr[i]-y[1][i])%M; assert delta%(p**w)==0
   digits[i].add(delta//p**w%p)
 assert all(d==set(range(p)) for d in digits)
 rho=[10000*p**e+x.x[0],10000*p**e+x.x[1],10000*p**e-x.x[0]-x.x[1]]
 j=[*x.x[2:],-x.x[2]-x.x[3]]
 packet_hash=hashlib.sha256(json.dumps(dict(x=x.x,e=e,a=a,basis=basis),separators=(',',':')).encode()).hexdigest()
 x.advance()
 assert x.t==3276 and x.a<6
 print(dict(cap=cap,input_a=a,input_e=e,basis=basis,output_a=x.a,base_beta=y[0],density_valuations=[v(R) for R in rho],momentum_valuations=[v(J) for J in j],packet_sha256=packet_hash,pressure_center=[u % p**w for u,w in zip(y[1],(a+2,a-2))],first_missing_digits=[len(x) for x in digits],changing_directions=cand))
