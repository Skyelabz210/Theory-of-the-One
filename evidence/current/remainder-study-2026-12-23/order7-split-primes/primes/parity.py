import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from lib import lift
import numpy as np, json
for x in ('G0','G1','G2'):
    a=lift(x); odd=np.nonzero(a%2)[0]
    print(x,'len',len(a),'odd-coefficient count',len(odd),'first odd n:',odd[:8].tolist(),'values there',a[odd[:8]].tolist(),'max|a|',int(np.abs(a).max()))
o=json.load(open('scan_split.json'))
print('split cells (all X,Y,t,s):',sum(len(e['all']) for e in o),'cells with an odd D value:',sum(1 for e in o for c in e['all'] if not c['allvals_even']))
