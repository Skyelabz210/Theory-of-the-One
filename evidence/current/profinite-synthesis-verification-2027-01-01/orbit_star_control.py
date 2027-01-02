"""Post-observation control of the 1332=36*37 cardinality match.
The tested representative interval is [0,15015), not an intrinsic lift."""
import json
from collections import Counter
P=15015
xs=[x for x in range(P) if x%11==0 and (4**6*x-x)%P==0 and (4**3*x-x)%P and (4**2*x-x)%P]
assert len(xs)==1332
out={}
for name,c in [('direct_x',Counter(x%1332 for x in xs)),('sheet_quotient',Counter((x//11)%1332 for x in xs)),('direct_x_mod36',Counter(x%36 for x in xs)),('direct_x_mod37',Counter(x%37 for x in xs))]:
    out[name]={'occupied':len(c),'min_occupied_multiplicity':min(c.values()),'max_multiplicity':max(c.values()),'multiplicities':dict(Counter(c.values()))}
assert out['direct_x']['occupied']==out['sheet_quotient']['occupied']==1300
print(out)
json.dump(out,open('orbit_star_control.json','w'),indent=2)
