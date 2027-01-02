"""Layer diagnostic and report figures. Descriptive statistics are offline, not CRAM state."""
import csv,json,math,statistics
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
L=873080
def read(name):return list(csv.DictReader(open(name)))
def primes(n):
 a=bytearray(b'\1')*(n+1);a[:2]=b'\0\0'
 for p in range(2,math.isqrt(n)+1):
  if a[p]:a[p*p::p]=b'\0'*len(range(p*p,n+1,p))
 return [p for p in range(3,n+1) if a[p]]
Q=primes(199)
def classify(v,qs,base):
 # Input is only a ratio curve and candidate prime addresses. No layer flags.
 b=statistics.median(v[d] for d in base)
 return b,{q:(v[q]/b-1)*(q-2) for q in qs}
def rms(v):return math.sqrt(statistics.mean((x-1)**2 for x in v))
A=defaultdict(dict);B=defaultdict(dict);R=defaultdict(dict)
for r in read('lag_results.csv'):
 w=r['window'];cut=int(r['cutoff']);d=int(r['lag']);o=int(r['observed']);e=float(r['expected'])
 R[w,cut][d]=o/e
 if w=='holdout_wide':A[cut][d]=(o,e)
for r in read('replicate_lags.csv'):B[int(r['cutoff'])][int(r['lag'])]=(int(r['observed']),float(r['expected']))
C={k:{d:(o+B[k][d][0],e+B[k][d][1]) for d,(o,e) in v.items()} for k,v in A.items()}
D=[];summary=[]
for name,Z in [('100–300m',A),('300–600m',B),('pooled',C)]:
 for cut,v0 in Z.items():
  v={d:o/e for d,(o,e) in v0.items()}
  bg,s=classify(v,Q,[1,2,4,8,16,32,64,128])
  errors=[]
  for q,score in s.items():
   prediction=score>.5
   true=q>cut and L%q!=0
   if prediction!=true:errors.append(q)
   D.append([name,cut,q,score,int(prediction),int(true)])
  summary.append(dict(window=name,cutoff=cut,background=bg,rms_percent=100*rms(v.values()),tested=len(s),detected=sum(a>.5 for a in s.values()),errors=errors))
with open('diagnostic.csv','w') as f:
 w=csv.writer(f);w.writerow(['window','registered_through','prime_lag','score','predicted_missing','true_missing']);w.writerows(D)
# Control layouts: exact local factors, product truncated at 1m. The omitted
# baseline logarithmic tail is bounded by the sum over all integers >1m.
P=primes(1000000);controls=defaultdict(dict)
for r in read('control_moduli.csv'):controls[int(r['period'])][int(r['lag'])]=float(r['ratio'])
cts=[];plot_control={}
for b,v in controls.items():
 const=math.exp(sum(math.log1p(-1/(q-1)**2) for q in P if b%q))
 predicted={d:const*math.prod((q-1)/(q-2) for q in Q if q<=d and d%q==0 and b%q) for d in v}
 bg,s=classify(v,[q for q in Q if q<=37],[1,2,4,8,16,32])
 err=[q for q,a in s.items() if (a>.5)!=(b%q!=0)]
 cts.append(dict(period=b,baseline=const,local_factor_relative_rms_percent=100*rms([v[d]/predicted[d] for d in v]),detected_missing=[q for q,a in s.items() if a>.5],errors=err))
 plot_control[b]=(v,predicted)
high=read('higher_order.csv');ht=[]
for cut in [0,3,11,37,97,199,257]:
 for k in [3,4]:
  a=[r for r in high if int(r['cutoff'])==cut and int(r['order'])==k]
  pos=[r for r in a if int(r['obstructing_prime'])==0]
  ht.append(dict(cutoff=cut,order=k,patterns=len(a),exact_zero=sum(int(r['obstructing_prime'])!=0 for r in a),admissible_ratio_rms_percent=100*rms([float(r['ratio']) for r in pos])))
sh=[]
for cut in [0,11,97]:
 a=[r for r in read('shuffle_results.csv') if int(r['cutoff'])==cut]
 v=[float(x['tv']) for x in a];g=[float(x['lag1']) for x in a]
 sh.append(dict(cutoff=cut,replicates=len(a),tv_median=statistics.median(v),tv_range=[min(v),max(v)],rho_range=[min(g),max(g)],rho_median=statistics.median(g)))
stats=dict(holdout_rms=[dict(window=w,cutoff=c,rms_percent=100*rms(v.values())) for (w,c),v in R.items()],diagnostic=summary,control_moduli=cts,higher_order=ht,multi_seed_gap=sh,variance=read('variance.csv'),total_addresses=600000001,total_primes=16252325+15072378)
assert all(not x['errors'] for x in summary if x['window']=='pooled')
assert all(not x['errors'] for x in cts)
assert all(int(x['observed'])==0 for x in high if int(x['obstructing_prime']))
Path('insights.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
# Figure: decisive four components rather than generalized claims.
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.labelcolor':'#263746','text.color':'#102b3d','axes.edgecolor':'#a0abb1'})
fig,axs=plt.subplots(2,2,figsize=(12,8.5),layout='constrained')
ax=axs[0,0]
xs=[0,3,11,37,97]
for w,c,l,m in [('first100m','#87929b','0–100m','o'),('next100m','#0d7295','100–200m','s'),('third100m','#009475','200–300m','^')]:
 ax.plot(range(len(xs)),[100*rms(R[w,x].values()) for x in xs],marker=m,label=l,color=c)
ax.set_xticks(range(len(xs)),['None','3','11','37','97']);ax.set_yscale('log');ax.set_ylabel('Pair recurrence RMS (%)');ax.set_xlabel('Missing primes registered through');ax.set_title('A. Holdout blocks reproduce the collapse');ax.legend(fontsize=9);ax.grid(alpha=.2)
ax=axs[0,1]
for cut,col,lab,mark in [(97,'#cc6d26','Through 97','o'),(257,'#0d7295','Through 257','s')]:
 v={d:o/e for d,(o,e) in C[cut].items()};_,s=classify(v,Q,[1,2,4,8,16,32,64,128])
 ax.plot(list(s),list(s.values()),linestyle='none',marker=mark,ms=4,color=col,label=lab)
ax.axhline(.5,color='#77838c',ls='--',label='Decision boundary');ax.axhline(1,color='#ccc',ls=':');ax.axhline(0,color='#ccc',ls=':')
ax.set_xlabel('Candidate prime lag');ax.set_ylabel('Registration score');ax.set_title('B. Missing phases leave identifiable signatures');ax.legend(fontsize=8);ax.grid(alpha=.17)
ax=axs[1,0]
for b,col,mark in [(L,'#0d7295','o'),(L/5*3,'#009475','s'),(30030,'#cc6d26','^')]:
 b=int(b);obs,pred=plot_control[b]
 ax.plot(list(obs),list(obs.values()),marker=mark,linestyle='-',ms=3,color=col,label=f'{b:,}')
 ax.plot(list(pred),list(pred.values()),linestyle='none',marker='.',ms=3,color='#1d2930',alpha=.65)
ax.set_xlabel('Winding separation');ax.set_ylabel('Pair ratio');ax.set_title('C. Swapping the factor support changes the resonance');ax.legend(fontsize=8,title='Period');ax.grid(alpha=.18)
ax=axs[1,1]
for k,col,marker in [(3,'#0d7295','o'),(4,'#cc6d26','s')]:
 t=[x for x in ht if x['order']==k];ax.plot(range(len(t)),[x['admissible_ratio_rms_percent'] for x in t],marker=marker,color=col,label=f'{k}-point')
ax.set_xticks(range(7),[str(x) if x else 'None' for x in [0,3,11,37,97,199,257]]);ax.set_xlabel('Missing primes registered through');ax.set_yscale('log');ax.set_ylabel('Admissible pattern RMS (%)');ax.set_title('D. Higher-order phase structure also straightens');ax.legend();ax.grid(alpha=.2)
fig.suptitle('CRAM registration diagnostic — independent prime windows and composite controls',fontsize=15,weight='bold')
fig.savefig('CRAM_Atom_Registration_Observables.png',dpi=170)
print('pooled classification',sum(x['tested'] for x in summary if x['window']=='pooled'),'correct',sum(x['tested']-len(x['errors']) for x in summary if x['window']=='pooled'))
print('controls:',cts)
print('gap shuffles:',sh)
