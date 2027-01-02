"""Descriptive statistics and conditional placement controls (offline only).
Uses real integer ring events from independent double sieve. These are exploratory,
not tests for independent identically distributed primes or proofs of asymptotics.
"""
import numpy as np, json, csv, math
from pathlib import Path
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
L=873080
cells=np.genfromtxt('cells.csv',delimiter=',',names=True,dtype=np.int64)
sheets=np.genfromtxt('sheets.csv',delimiter=',',names=True,dtype=np.int64)
blocks=np.genfromtxt('blocks.csv',delimiter=',',names=True,dtype=np.int64)
r=cells['r']; s=sheets[:-1];K=len(s); assert K==114
bits=np.fromfile('full_sheet_bitmap.bin',dtype=np.uint8).reshape(K,-1)
actual=np.unpackbits(bits,axis=1,bitorder='little').astype(bool)
assert actual.shape==(K,len(r)) and np.all(actual.sum(axis=1)==s['primes'])
assert np.array_equal(actual[::2].sum(axis=0),cells['even_full_sheets'])
assert np.array_equal(actual[1::2].sum(axis=0),cells['odd_full_sheets'])
stages=[[],[3],[3,7,11],[3,7,11,17,19,29,31,37],[3,7,11,17,19,29,31,37,41,43,47,53,59,61,67,71,79,83,89,97]]
mask=np.ones(actual.shape,bool);done=set()
lags=np.arange(1,41)
obs=np.array([(actual[:-d]&actual[d:]).sum() for d in lags])
summ=[]; rows=[]
for stage in stages:
    for q in set(stage)-done:
        minus=(-(np.arange(K)*L))%q
        banned=(r%q)[None,:]==minus[:,None]
        # Keep q itself (if not a four-ring lane prime).
        banned[0,r==q]=False
        mask &= ~banned
        done.add(q)
    assert not np.any(actual & ~mask)
    n=mask.sum(axis=1);p=s['primes']/n
    # Condition on the observed number of events in each individual sheet, draw
    # uniformly among the allowed slots. This fixes the overall counting curve.
    a=actual.sum(axis=0)
    m=p@mask
    v=(p*(1-p))@mask
    E0=p[::2]@mask[::2];E1=p[1::2]@mask[1::2]
    u=actual[::2].sum(axis=0)-E0;w=actual[1::2].sum(axis=0)-E1
    # Sums use per-phase expected number and variance under sheet-conditioned null.
    var_actual=np.mean((a-m)**2)
    var_null=v.mean()
    exp=[]
    for d in lags:
        intersections=np.count_nonzero(mask[:-d]&mask[d:],axis=1)
        exp.append(np.dot(intersections,p[:-d]*p[d:]))
    exp=np.array(exp)
    ratio=obs/exp
    err=float(np.sqrt(np.mean((ratio-1)**2)))
    for d,o,e,t in zip(lags,obs,exp,ratio):rows.append([len(stage),int(d),int(o),float(e),float(t)])
    res=dict(external_primes=stage,eligible_positions=int(n.sum()),actual_hits=int(actual.sum()),
      residual_mean_square=float(var_actual),null_mean_variance=float(var_null),variance_ratio=float(var_actual/var_null),
      residual_even_odd_correlation=float(np.corrcoef(u,w)[0,1]),lag_ratio_rmse=err,
      lag_min=float(ratio.min()),lag_max=float(ratio.max()))
    summ.append(res);print(res,flush=True)
    if stage==[3,7,11]:join_exp=exp.copy()
    if not stage:four_exp=exp.copy()
    if len(stage)==len(stages[-1]):last_exp=exp.copy()
with open('lag_patterns.csv','w') as f:
    writer=csv.writer(f);writer.writerow(['external_count','lag','observed_pairs','null_expected_pairs','ratio']);writer.writerows(rows)
# Count distribution / gaps.
g=defaultdict(dict)
for d in csv.DictReader(open('gaps.csv')):g[d['type'],d['coord']][int(d['gap'])]=int(d['count'])
G={}
for (kind,coord),v in g.items():
    n=sum(v.values());H=-sum(z/n*math.log2(z/n) for z in v.values());mu=sum(i*z for i,z in v.items())/n
    G[kind+'_'+coord]=dict(n=n,entropy=H,mean=mu,sd=math.sqrt(sum((i-mu)**2*z for i,z in v.items())/n),gap2=v.get(2,0),gap6=v.get(6,0))
for kind in ('wheel_null','join_null'):
    for c in ('raw','wheel'):
        a=g['actual',c];b=g[kind,c];A=sum(a.values());B=sum(b.values())
        G[kind+'_'+c]['total_variation_to_actual']=sum(abs(a.get(i,0)/A-b.get(i,0)/B) for i in a.keys()|b.keys())/2
data=dict(total_primes=int(blocks['primes'].sum()),occupied_cells=int((cells['count']>0).sum()),min_hits=int(cells['count'].min()),max_hits=int(cells['count'].max()),stages=summ,gaps=G)
Path('statistics.json').write_text(json.dumps(data,indent=2))
# Plot the actual curve and observed torus-lag pattern against independent conditional placements.
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.labelcolor':'#263746','text.color':'#102b3d','axes.edgecolor':'#a0abb1'})
fig,axs=plt.subplots(2,2,figsize=(12,8.7),layout='constrained')
X=blocks['end']/1e6
ax=axs[0,0];ax.plot(X,blocks['primes']/1e4,'o-',color='#0d7295',label='All integers');ax.set_ylabel('Primes per 1,000 integers'); # count / 10000 correct: per 1000
ax.set_xlabel('Upper address (millions)');ax.set_title('A. The counting-density curve persists')
ax.grid(alpha=.18)
ax2=ax.twinx();ax2.spines['right'].set_visible(True);ax2.plot(X,100*blocks['primes']/blocks['wheel'],'s--',color='#cc6d26',label='Four-ring candidates');ax2.set_ylabel('Prime hit rate among candidates (%)',color='#cc6d26')
ax=axs[0,1]
vals=np.bincount(cells['count'])
ax.bar(np.arange(len(vals)),vals,color='#0d7295',width=.84);ax.set_xlabel('Prime hits per admissible address');ax.set_ylabel('Number of addresses');ax.set_title('B. Every admissible address is occupied')
ax.text(.98,.94,'304,128 / 304,128',transform=ax.transAxes,ha='right',va='top',weight='bold');ax.grid(axis='y',alpha=.18)
ax=axs[1,0]
ax.plot(lags,obs/four_exp,'o-',ms=3,label='Four rings only',color='#cc6d26')
ax.plot(lags,obs/join_exp,'o-',ms=3,label='+ 3, 7, 11',color='#0d7295')
ax.plot(lags,obs/last_exp,'o-',ms=3,label='+ primes through 97',color='#009475')
ax.axhline(1,color='#465b67',ls=':',lw=1);ax.set_xlabel('Separation in winding sheets');ax.set_ylabel('Observed / null expected same-address pairs');ax.set_title('C. Additional layers straighten the lag resonances')
ax.legend(fontsize=8);ax.grid(alpha=.18)
ax=axs[1,1]
d=np.arange(2,61,2)
for k,label,color,style in [('actual','Actual','#102b3d','-'),('wheel_null','Four-ring shuffle','#cc6d26','--'),('join_null','+ 3, 7, 11 shuffle','#009475',':')]:
    v=g[k,'raw'];n=sum(v.values());ax.plot(d,[100*v.get(i,0)/n for i in d],style,marker='.' if k=='actual' else None,color=color,label=label)
ax.set_xlabel('Prime gap');ax.set_ylabel('Frequency (%)');ax.set_title('D. Sister lanes explain much of the gap shape');ax.legend(fontsize=8);ax.grid(alpha=.18)
fig.suptitle('Four-ring torus: structure separated from the prime counting curve',fontsize=16,weight='bold')
fig.savefig('CRAM_Prime_Torus_Observables.png',dpi=170)
print('gap comparison',G,flush=True)
