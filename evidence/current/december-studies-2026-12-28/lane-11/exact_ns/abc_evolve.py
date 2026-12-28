# Reading note: status words here are check states, not verdicts. Every result stays active.
# Exact no-fuse evolution of N=32 ABC, per lane, 20 steps. No truncation, no fusing.
import sys; import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np, exact_abc as E
from multiprocessing import Pool
STEPS=20; NP=int(sys.argv[1])
ps=E.primes_1_mod_32(NP)
def run(p):
    res=[]
    for t in range(1,32,2):
        L=E.Lane(p,t,8); w=L.abc(); w0=w.copy()
        mu_ok=all(bool(((L.lap(c)-0)%p==((L.cosz(1)*2-2)%p*c)%p).all()) for c in w0)
        cell=(0,0,8,8) if False else None
        # scalar ratio from a cell where w0 != 0
        idx=tuple(np.argwhere(w0[0]%p!=0)[0]); inv0=pow(int(w0[0][idx]),-1,p)
        lam_pows=[]; nl_zero=True; prop=True
        for n in range(1,STEPS+1):
            wl=(w+L.c_dt*(L.c_dif*np.stack([L.lap(c) for c in w])))%p   # linear (diffusion) part
            w,u=L.step(w)
            nl_zero&=bool(((w-wl)%p==0).all())
            r=int(w[0][idx])*inv0%p
            prop&=bool(((w-(r*w0)%p)%p==0).all())
            lam_pows.append(r)
        res.append((t,mu_ok,nl_zero,prop,lam_pows))
    return p,res
if __name__=='__main__':
    with Pool(4) as pool: out=pool.map(run,ps)
    import pickle; pickle.dump(out,open(os.path.join(HERE,f'abc_evolve_{NP}.pkl'),'wb'))
    for p,res in out:
        print(p,"lap eigen ok:",all(r[1] for r in res),"nonlinear zero 20 steps:",all(r[2] for r in res),"w_n prop w0:",all(r[3] for r in res))
