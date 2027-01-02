"""Exact Fraction-only composite lag closure + composite-route layer diagnostic.
Inputs are integer overlap terms, never rounded ratio receipts. Decimal rendering
and RMS use integer-scaled rounding / integer square root.
"""
from fractions import Fraction as F
from math import gcd,isqrt
from pathlib import Path
from collections import defaultdict
import struct,statistics,json,csv
L=873080
SCALE=10**10
def isprime(q):return q>=2 and all(q%i for i in range(2,isqrt(q)+1))
Q=[q for q in range(3,200) if isprime(q)]
def pf(d):return [q for q in Q if d%q==0]
def scaled(a,scale=SCALE):
 sign=-1 if a<0 else 1;a=abs(a);return sign*((a.numerator*scale+a.denominator//2)//a.denominator)
def show(a,digits=8): # fixed decimal text only
 x=scaled(a,10**digits);sgn='-' if x<0 else '';x=abs(x)
 return f'{sgn}{x//10**digits}.{x%10**digits:0{digits}d}'
def rms_pct(a):
 z=[scaled(x) for x in a]
 return show(F(100*isqrt(sum(x*x for x in z)//len(z)),SCALE),6)
def bg(v):return statistics.median(v[d] for d in [1,2,4,8,16,32,64,128])
def contrast(a,b,q):return (q-2)*(a/b-1)
def flag(a):return 2*a.numerator>a.denominator
def read():
 z=defaultdict(dict)
 with open('exact_lag_terms.bin','rb') as f:
  while True:
   b=f.read(24)
   if not b:break
   cutoff,d,w,n,o=struct.unpack('<IIIIQ',b)
   data=f.read(n*16);assert len(data)==n*16
   E=sum((F(num,den) for den,num in struct.iter_unpack('<QQ',data)),F(0))
   assert E>0
   z[w,cutoff][d]=(o,E)
 return z
def main():
 x=read();stages=[0,11,97,127,199,257];results=[];scores=[]
 for cut in stages:
  # Pooled independent windows combine observed and expected counts, not scores.
  z={d:(o+x[1,cut][d][0],e+x[1,cut][d][1]) for d,(o,e) in x[0,cut].items()}
  v={d:F(o)/e for d,(o,e) in z.items()};b=bg(v)
  full={d:F(o)/e for d,(o,e) in x[2,cut].items()};bf=bg(full)
  proposed={q for q in Q if flag(contrast(v[q],b,q))}
  true={q for q in Q if q>cut and L%q}
  def pred(d):return F(1) if not pf(d) else __import__('functools').reduce(lambda a,q:a*F(q-1,q-2),(q for q in pf(d) if q in proposed),F(1))
  # The prediction uses only prime-lag detections, no fitted composite amplitudes.
  ds=[d for d in range(4,201) if not isprime(d)]
  rel=[v[d]/(b*pred(d))-1 for d in ds]
  closure=[v[a*b]*v[gcd(a,b)]/(v[a]*v[b])-1 for a in range(2,101) for b in range(a,200//a+1)]
  powers=[q for q in Q if q*q in full]
  dep=[full[q*q]/full[q]-1 for q in powers]
  full_rel=[full[d]/(bf*pred(d))-1 for d in full if d>=4 and not isprime(d)]
  wrong_detours=[];wrong_individual=[];n_routes=0
  for q in Q:
   methods=[]
   for m in (2,3,5,7):
    if gcd(m,q)==1 and m*q in full:
     s=contrast(full[m*q],full[m],q);methods.append(s);n_routes+=1
     if flag(s)!=(q in true):wrong_individual.append([q,m,show(s)])
     scores.append([cut,q,m,show(s),int(flag(s)),int(q in true)])
   med=statistics.median(methods)
   if flag(med)!=(q in true):wrong_detours.append([q,show(med)])
   scores.append([cut,q,0,show(med),int(flag(med)),int(q in true)])
  r=dict(cutoff=cut,pure_prime_labels=len(Q),pure_prime_errors=sorted(proposed^true),composite_lags=len(ds),composite_prediction_rms_percent=rms_pct(rel),full_composite_lags=len(full_rel),full_composite_prediction_rms_percent=rms_pct(full_rel),radical_closure_pairs=len(closure),closure_rms_percent=rms_pct(closure),prime_square_lags=len(dep),square_depth_ratio_rms_percent=rms_pct(dep),detour_routes=n_routes,detour_errors=wrong_individual,composite_median_labels=len(Q),composite_median_errors=wrong_detours,
   q199=dict(pure_pooled=show(contrast(v[199],b,199)),full_pure=show(contrast(full[199],bf,199)),detour398=show(contrast(full[398],full[2],199)),detour597=show(contrast(full[597],full[3],199))))
  results.append(r);print({k:v for k,v in r.items() if k not in ('detour_errors','composite_median_errors')},'detour individual errors',len(wrong_individual),'median errors',wrong_detours,flush=True)
 with open('composite_route_scores.csv','w') as f:
  w=csv.writer(f);w.writerow(['cutoff','prime','multiplier_0_is_median','score','flagged','actual_missing']);w.writerows(scores)
 def tails(a,b):
  z=F(1)
  for q in range(a,b+1):
   if isprime(q) and L%q:z*=F(q*(q-2),(q-1)**2)
  return z
 out=dict(stages=results,exact_expectation_rows=sum(len(a) for a in x.values()),tail_41_97=show(tails(41,97),12),tail_101_1999=show(tails(101,1999),12))
 assert all(not r['pure_prime_errors'] for r in results)
 Path('composite_lag_results.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
