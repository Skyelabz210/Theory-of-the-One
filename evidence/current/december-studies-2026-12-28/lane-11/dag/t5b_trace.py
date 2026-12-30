# Reading note: status words here are check states, not verdicts. Every result stays active.
"""T5b trace: per-step low digits and valuations of the fluid chart. Exact integers."""
import os, sys, json, importlib
sys.path.insert(0, sys.argv[1]); p=int(sys.argv[2]); T=int(sys.argv[3]); show=int(sys.argv[4])
os.environ['CRAM_P']=str(p); C=importlib.import_module('pchart')
c=C.Chart(252,4,(1,-1,0,0)); rows=[]
for t in range(T):
    if c.a<6 or c.contrast_depth<6: break
    d,j=C.full(c.x); ring=c.mod
    bg=0 if c.e>=c.cap else C.BACK*p**c.e
    rho=[(bg+x)%ring for x in d]; jr=[x%ring for x in j]
    r=[C.vp(x,c.cap) for x in rho]; s=[C.vp(x,c.cap) for x in jr]
    beta=max([0]+[v-2*u for v,u in zip(r,s)]) if t>0 else 0
    rows.append((t,c.e,[x%p for x in rho],[x%p for x in jr],r,s,beta))
    try: c.advance()
    except ArithmeticError as ex: break
for row in rows[:show]: print(row)
poles=[r[0] for r in rows if r[6]]
gaps=[b-a for a,b in zip(poles,poles[1:])]
from collections import Counter
print("p",p,"steps",len(rows),"poles",len(poles),"gap counts",sorted(Counter(gaps).items())[:20])
# fraction of steps where some momentum is 0 mod p, and some density is 0 mod p
print("steps with a density digit 0:",sum(1 for r in rows if 0 in r[2]),"; with a momentum digit 0:",sum(1 for r in rows if 0 in r[3]))
