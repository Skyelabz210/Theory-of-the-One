import json
from fractions import Fraction as Fr
o=json.load(open('scan_split.json')); lam={ (r['l'],r['X'],r['Y']):r for r in json.load(open('lam_split.json'))}
print('l | l%28 | l^2%28 | cell(X<-Y,t,s,r) | K | nz | nz/K | nz/U | vals | on(l|N) [l^2|N] | off | first_off (n,N,N/l^2) | nz*l/K (float, display)')
for e in o:
    best=[c for c in e['best'] if c['t']==1] or e['best']
    for c in best:
        U=lam[(c['l'],c['X'],c['Y'])]['U'] if c['t']==1 else None
        print(c['l'],c['lmod28'],c['l2mod28'],f"{c['X']}<-{c['Y']},t={c['t']},s={c['s']:+d},r={c['r']}",c['K'],c['nz'],str(Fr(c['nz'],c['K'])),
              str(Fr(c['nz'],U)) if U else '-',c['vals'],f"{c['on']} [{c['on_l2']}]",c['off'],c['first_off'],'%.2f'%(c['nz']*c['l']/c['K']),sep=' | ')
    ties0=[c for c in e['best'] if c['t']==0]
    if ties0: print('   (t=0 ties, index-shifted duplicates of t=1 cells: %s)'%', '.join(f"{c['X']}<-{c['Y']} s={c['s']:+d} nz={c['nz']}" for c in ties0))
