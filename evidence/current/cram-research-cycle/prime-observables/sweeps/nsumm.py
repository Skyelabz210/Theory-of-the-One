import json,sys
from fractions import Fraction
def load(f): return [json.loads(l) for l in open(f)]
for f in sys.argv[1:]:
    r=load(f)
    if not r: print(f,'empty'); continue
    caps=[x['cap'] for x in r]; ref=[x['refusal'] for x in r]
    print(f, 'n=',len(r), 'reasons', sorted(set(x['reason'] for x in r)))
    print(' N:',caps[:60]); print(' refusal:',ref[:60])
    d=[(b-a, d2-c) for (a,b),(c,d2) in zip(zip(ref,ref[1:]),zip(caps,caps[1:]))]
    steps=[Fraction(x,y) for x,y in d]
    print(' first diffs per N-step (Fraction):',[str(s) for s in steps[:30]])
    if len(r)>1:
        tot=Fraction(ref[-1]-ref[0],caps[-1]-caps[0]); print(' overall slope refusal/N:',tot,'=',tot.numerator//tot.denominator,'+',tot-tot.numerator//tot.denominator)
        print(' min/max per-N slope:',min(steps),max(steps))
