"""A direct picture of the ring-aware shear; dimensionless test oracle only."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from math import gcd
import json
L=873080;m=231
r=np.genfromtxt('cells.csv',delimiter=',',names=True,dtype=int)['r']
s=np.genfromtxt('sheets.csv',delimiter=',',names=True,dtype=int)[:-1]
K=len(s);a=np.unpackbits(np.fromfile('full_sheet_bitmap.bin',dtype=np.uint8).reshape(K,-1),axis=1,bitorder='little').astype(bool)
c=np.bincount(r%m,minlength=m)
allowed=np.array([gcd(u,m)==1 for u in range(m)])
O=np.array([np.bincount(r[row]%m,minlength=m) for row in a])
forbidden=np.array([~np.roll(allowed,-k*L%m) for k in range(K)])
# prime exceptions at q=3,7,11 in sheet zero, none elsewhere.
exceptions=np.zeros_like(O);exceptions[0,3]=exceptions[0,7]=exceptions[0,11]=1
assert np.all((O-exceptions)[forbidden]==0)
# Shear by x mod231, keeping winding index.
ob=np.array([np.roll(row,k*L%m) for k,row in enumerate(O-exceptions)])
cb=np.array([np.roll(c,k*L%m) for k in range(K)])
assert np.all(ob[:,~allowed]==0)
rates=ob.sum(axis=1)/cb[:,allowed].sum(axis=1)
ratio=ob/(cb*rates[:,None])
pred=~forbidden
raw=O-exceptions
raw_ratio=raw/(c[None,:]*rates[:,None])
result=dict(full_sheets=K,external_sister=231,allowed_columns=int(allowed.sum()),forbidden_columns=int((~allowed).sum()),all_forbidden_prime_exceptions=int(exceptions.sum()),forbidden_hits_after_exceptions=int(ob[:,~allowed].sum()),allowed_nonempty_cells=int((ob[:,allowed]>0).sum()),allowed_cells=K*int(allowed.sum()),min_allowed_hits=int(ob[:,allowed].min()),max_allowed_hits=int(ob[:,allowed].max()))
Path('shear.json').write_text(json.dumps(result,indent=2));print(result)
fig,axs=plt.subplots(1,3,figsize=(14,5),layout='constrained')
for ax,z,title,xlabel in zip(axs,[pred,raw_ratio,ratio],['A. Exact forbidden / allowed lanes','B. Actual prime hits','C. After CRAM phase shear'],['Torus address mod 231','Torus address mod 231','Source phase mod 231']):
    im=ax.imshow(z,aspect='auto',interpolation='nearest',origin='lower',cmap='viridis',vmin=0,vmax=1.25 if title[0]!='A' else 1)
    ax.set_title(title,fontsize=11,weight='bold');ax.set_xlabel(xlabel);ax.set_ylabel('Winding sheet')
    ax.set_xticks([0,57,115,173,230])
    if title[0]!='A':fig.colorbar(im,ax=ax,orientation='horizontal',shrink=.85,label='Hit rate / sheet eligible mean')
    else:fig.colorbar(im,ax=ax,orientation='horizontal',shrink=.85,ticks=[0,1],label='Allowed (1) or forbidden (0)')
fig.suptitle('The wrapped diagonal prime exclusions become vertical phase bands',fontsize=16,weight='bold')
fig.savefig('CRAM_Prime_Phase_Shear.png',dpi=170)
