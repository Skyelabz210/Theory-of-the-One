# Reading note: status words here are check states, not verdicts. Every result stays active.
"""T5b: the fluid chart's mirror mode and the golden-ratio pole condition. Exact integers.
Mirror mode (axis plane i): densities (a at both sides, -2a on the axis), momenta (0 on axis, +b/-b).
With background = 0 mod p (scale e >= 1) and a non-pole step, the update is homogeneous of degree 1:
   a' = a (1 + x - x^2)/2,   x' = b'/a' = -(1 + x + x^2)/(1 + x - x^2),   x = b/a.
A pole (all three densities divisible by p) occurs exactly when 1 + x - x^2 = 0 mod p,
i.e. x is a root of x^2 - x - 1 (the golden-ratio polynomial), which has roots
iff p = +-1 mod 5 or p = 5 (at p = 5 the discriminant is 0 and x = 3 is a repeated root)."""
import os, sys, importlib
from collections import Counter
def f(x,p):
    if x is None: return p-1                       # x = oo maps to -(x^2)/(-x^2)... limit = -1*(-1)?  handled below
    num=(-(1+x+x*x))%p; den=(1+x-x*x)%p
    return None if den==0 else num*pow(den,-1,p)%p
def finf(p):  # x -> oo: -(x^2)/( -x^2) -> 1
    return 1
def analyse(p):
    roots=[x for x in range(p) if (x*x-x-1)%p==0]
    # functional graph on F_p (None = pole)
    hits=[x for x in range(p) if f(x,p) is None]
    # cycles
    cyc=set()
    for x0 in range(p):
        seen=[];x=x0
        while x is not None and x not in seen: seen.append(x); x=f(x,p)
        if x is not None: cyc|=set(seen[seen.index(x):])
    reach=[x for x in range(p) if (lambda x: any(True for _ in iter(lambda:None,1)) )(x) and False]
    to_pole=0
    for x0 in range(p):
        x=x0;n=0
        while x is not None and n<=p: x=f(x,p);n+=1
        to_pole+= x is None
    return roots,hits,sorted(cyc),to_pole
for p in (5,7,11,13,17,19,23,29,31,37,41,43):
    roots,hits,cyc,tp=analyse(p)
    print(f"p={p:2d} p mod 5={p%5} golden roots={roots} pole-preimages={hits} cycle points={cyc} start points reaching a pole={tp}/{p}")
if len(sys.argv)>1:
    sys.path.insert(0,sys.argv[1])
    for p in [int(v) for v in sys.argv[2].split(',')]:
        os.environ['CRAM_P']=str(p)
        if 'pchart' in sys.modules: del sys.modules['pchart']
        C=importlib.import_module('pchart'); c=C.Chart(252,4,(1,-1,0,0)); xs=[]; checks=[0,0]
        for t in range(2100):
            if c.a<6 or c.contrast_depth<6: break
            d,j=C.full(c.x); bg=0 if c.e>=c.cap else C.BACK*p**c.e
            rho=[(bg+v)%p for v in d]; jj=[v%p for v in j]
            x=None
            for i in range(3):
                l,r=(i-1)%3,(i+1)%3
                if rho[l]==rho[r] and jj[i]==0 and (jj[l]+jj[r])%p==0 and (rho[i]+2*rho[l])%p==0 and rho[l]:
                    x=jj[r]*pow(rho[r],-1,p)%p; break
            xs.append(x)
            try: c.advance()
            except ArithmeticError: break
        mir=[v for v in xs if v is not None]
        # check the reduced map on consecutive mirror steps (when both mirror and next not a pole)
        for a,b in zip(xs,xs[1:]):
            if a is not None and b is not None:
                checks[0]+=1; checks[1]+= (f(a,p)==b)
        print(f"trace p={p}: steps={len(xs)} mirror-mode steps={len(mir)} late x values={Counter(mir[-200:]).most_common(6)} reduced-map agreement {checks[1]}/{checks[0]}")
