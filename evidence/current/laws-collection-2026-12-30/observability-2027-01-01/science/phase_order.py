"""A controlled cross-register update under the pinned CRAM reference contract.
Only the oracle enumerates states. Step sizes come from same-event calibrated views.
The choice of maps is experimental. No natural force law is assumed.
"""
from math import lcm
import hashlib,json
from pathlib import Path
from collections import Counter
from itertools import product
from types import ModuleType
here=Path(__file__).resolve()
root=next(p for p in here.parents if (p/'AGENTS.md').is_file())
raw=(root/'AGENTS.md').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea', 're-audit contract before replay'
cr=ModuleType('contract')
exec(compile(raw,'AGENTS.md','exec'),cr.__dict__)
if not __debug__:raise RuntimeError('enable assertions')
cfg=cr.Config((260,365,584,819,242,13432,10800,1331,169,11960,1332,23))
controls=cr.run_controls(cfg)
H0=89546577120
visible=(30030,260,365,584,11960,13432,10800,1332,23)
H=lcm(H0,*visible)
assert H==15*H0 and H0%10800==7920
A=13*H; B=121*H
look11={i*A%1331:i for i in range(121)}
look13={j*B%169:j for j in range(13)}
assert len(look11)==121 and len(look13)==13 and A%169==B%1331==0
def U(s):
 x,y=s
 return (x+y)%121,y
def V(s):
 x,y=s
 return x,(y+x)%13
def F(s):return V(U(s))
def G(s):return U(V(s))
states=list(product(range(121),range(13)))
def check_origin(origin):
 # Boundaries are independent test inputs. The internal update reads only the
 # declared channels and applies one translation to every tray via step_add.
 tags=tuple(origin%m for m in visible)
 def decode(t):
  assert tuple(t.transduce(m) for m in visible)==tags
  return look11[(t.transduce(1331)-origin)%1331],look13[(t.transduce(169)-origin)%169]
 def step(t,op,event):
  i,j=decode(t)
  return t.step_add({'U':A*j,'V':B*i,'u':-A*j,'v':-B*i}[op],event)
 for x,y in states:
  src=origin+A*x+B*y
  t=cr.State.ingest(cfg,src,'calibration',0)
  assert decode(t)==(x,y)
  for word,fn in [('UVvu',F),('VUuv',G)]:
   a=t
   for k,op in enumerate(word,1):
    a=step(a,op,k)
    if k==2:assert decode(a)==fn((x,y))
   assert decode(a)==(x,y) and a.boundary_X()==src
for origin in (-119,10**30+37,-10**30-73):check_origin(origin)
def orbits(fn):
 left=set(states);lengths=[]
 while left:
  s=next(iter(left));d=0
  while s in left:left.remove(s);d+=1;s=fn(s)
  lengths.append(d)
 return sorted(lengths,reverse=True)
assert set(map(F,states))==set(map(G,states))==set(states)
assert all(F(V(s))==V(G(s)) and G(U(s))==U(F(s)) for s in states)
assert all(G((s[0],(s[1]-s[0])%13))==(F(s)[0],s[1]) for s in states)
same=[s for s in states if F(s)==G(s)]
assert len(same)==11 and sum(F(F(s))==G(G(s)) for s in same)==10
def signatures(fn,proj):
 w=[() for _ in states];t=states[:];prev=0
 for h in range(1,40):
  w=[z+(proj(s),) for z,s in zip(w,t)];c=Counter(w)
  yield h,c
  if len(c)==len(states) or len(c)==prev:break
  prev=len(c);t=[fn(s) for s in t]
summary={}
for name,proj in [('x',lambda s:s[0]),('y',lambda s:s[1]),('x_mod11',lambda s:s[0]%11),('x_mod11_y_parity',lambda s:(s[0]%11,s[1]%2)),('joint',lambda s:s)]:
 row=[]
 for (d,u),(_,v) in zip(signatures(F,proj),signatures(G,proj)):
  if name in ('x','y','x_mod11'):assert u==v
  row.append([d,len(u),max(u.values()),sum((u-v).values())])
 summary[name]=row
assert [summary[n][-1][1] for n in summary]==[1573,1564,1573,1573,1573]
assert [summary[n][-1][0] for n in ('x','x_mod11','x_mod11_y_parity')]==[2,5,3]
out=dict(contract_controls=controls,H=H,origins=3,full_register_steps=3*len(states)*8,cycles=orbits(F),same_one_step=same,
 calibrated_probe={'start':[1,0],'UV':F((1,0)),'VU':G((1,0))},columns=['samples','words_F','maximum_fiber_F','positive_word_excess_F_over_G'],tables=summary)
Path('phase_order.json').write_text(json.dumps(out,indent=2)+'\n')
print('states',len(states),'cycles',out['cycles'],'agreement',same)
