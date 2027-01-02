import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
pop=list(csv.DictReader(open('composite_population.csv')))
x=json.load(open('composite_lag_results.json'))['stages']
w=json.load(open('winding_composites.json'))['sisters']
r=json.load(open('root_results.json'))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.labelcolor':'#263746','text.color':'#102b3d','axes.edgecolor':'#a0abb1'})
fig,axs=plt.subplots(2,2,figsize=(12,8.3),layout='constrained')
ax=axs[0,0]
q=[int(z['Omega']) for z in pop if 1<=int(z['Omega'])<=10]
p=[z for z in pop if 1<=int(z['Omega'])<=10]
ax.bar(np.array(q)-.18,[int(z['torus_units']) for z in p],width=.36,label='Four-ring units',color='#0d7295')
ax.bar(np.array(q)+.18,[max(0,int(z['full_units'])) for z in p],width=.36,label='Full CRAM units',color='#009475')
ax.set_yscale('log');ax.set_xticks(q);ax.set_xlabel('Prime factor multiplicity Ω(n)');ax.set_ylabel('Population through 10 million');ax.set_title('A. Composite depth on unit rails');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
ax=axs[0,1];labels=[str(s['cutoff']) if s['cutoff'] else 'None' for s in x]
for k,lab,col,mark in [('pure_pooled','Prime lag 199','#0d7295','o'),('detour398','Composite lag 398','#cc6d26','s'),('detour597','Composite lag 597','#009475','^')]:
 ax.plot(range(len(x)),[float(s['q199'][k]) for s in x],marker=mark,color=col,label=lab)
ax.axhline(.5,ls='--',color='#888',label='Decision boundary');ax.axhline(0,ls=':',color='#aaa')
ax.set_xticks(range(len(x)),labels);ax.set_xlabel('Registered through');ax.set_ylabel('Missing-layer score for 199');ax.set_title('B. Composite detours corroborate atom registration');ax.legend(fontsize=8);ax.grid(alpha=.2)
ax=axs[1,0];sel=[9,45,55,65,77,121,231,365]
W=[next(z for z in w if z['sister']==c) for c in sel]
ax.bar(range(len(sel)),[z['sister'] for z in W],color='#cbdce4',label='Sister modulus')
ax.bar(range(len(sel)),[z['reduced_winding'] for z in W],color='#0d7295',label='Independent winding capacity')
ax.set_xticks(range(len(sel)),[str(c) for c in sel]);ax.set_yscale('log');ax.set_xlabel('Composite sister');ax.set_ylabel('Modulus / reduced capacity');ax.set_title('C. Shared factors reduce independent resolution');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
ax=axs[1,1];a=[z for z in r['full_results'] if z['d'] in [45,55,65,77,169,231,299,365]]
X=np.arange(len(a));ax.bar(X,[z['degree'] for z in a],color='#0d7295',label='Cyclotomic dimension')
ax.plot(X,[z['terms'] for z in a],'o--',color='#cc6d26',label='Compiled inverse terms')
ax.set_xticks(X,[z['d'] for z in a]);ax.set_xlabel('Composite root order');ax.set_ylabel('Dimension / term count');ax.set_title('D. Full CRAM ring inverse certificates');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
fig.suptitle('CRAM composite extension — factors, phase, depth and inverse',weight='bold',fontsize=16)
fig.savefig('CRAM_Composite_Layer_Observables.png',dpi=170)
