"""Replay the 18 matched prime/chart panels; depths use base-p digits."""
import sys,os,json
from pathlib import Path
# Standalone folder works; in the evidence tree use the pinned sibling sweeps.
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"sweeps"))
import sweep as S
import oracle as O
import exact as X
p=S.P
seeds=[(1,-1,0,0),(3,-2,0,0),(2,-1,0,0)]
expected={11:[[2063,2050],[2005,1992],[675,672]],13:[[3600,3600]]*3,29:[[3276,3276],[3313,3310],[2466,2456]]}
assert p in expected
w=6; M=p**w; i2=pow(2,-1,M); i6=pow(6,-1,M)
for k,seed in enumerate(seeds):
 for l,cap in enumerate((252,251)):
  res=S.run_chart(cap,w,seed,3600,keep=True); rows=res.pop("rows"); last=len(rows)-1
  assert res["refusal"]==expected[p][k][l],(p,seed,cap,res)
  refs=[O.run(p,seed,W,last) for W in (420,436)]
  assert all(len(rr)==len(rows) and rr[-1] is not None for rr in refs)
  exact=X.run(p,seed,8)
  minagr=420; poles=0
  for i,(t,e,vals,beta,con,a) in enumerate(rows):
   assert i==t
   (e1,v1),(e2,v2)=[rr[i] for rr in refs]
   assert e==e1==e2
   assert all((sum(v[:3])%p**W,sum(v[3:])%p**W)==(0,0) for W,v in ((420,v1),(436,v2)))
   agr=O.agree(v1,v2,p,420); minagr=min(minagr,agr)
   assert agr>=8
   assert vals==[v1[j]%M for j in (0,3,1,4,2,5)]
   if i<9:
    E,V=exact[i]
    assert E==e and vals==[X.modp(V[j],p,w) for j in (0,3,1,4,2,5)]
   if i:
    poles+=bool(beta)
    assert e-rows[i-1][1]==beta
    B=p**beta
    for rr in refs:
     _,old=rr[i-1]; _,new=rr[i]
     D=[(new[3+j]-B*(i6*(old[(j-1)%3]-old[(j+1)%3])-i2*old[3+j]))%M for j in range(3)]
     assert sum(D)%M==0 and con==[D[1],(-D[0])%M]
  print(json.dumps(dict(p=p,seed=seed,cap=cap,**res,states=len(rows),short_exact=len(exact),pair_transitions=last,bumps=poles,nested_agreement_min=minagr)),flush=True)
