# Reading note: status words here are check states, not verdicts. Every result stays active.
import sys; import os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import numpy as np, exact_abc as E
ps=E.primes_1_mod_32(3); ok=True
for p in ps:
    for t in range(1,32,2):
        L=E.Lane(p,t,8); w0=L.abc(); w1,u0=L.step(w0)
        lin=(w0+L.c_dt*(L.c_dif*np.stack([L.lap(c) for c in w0])))%p
        z=bool(((w1-lin)%p==0).all()) and bool((u0==(-w0)%p).all()); ok&=z
    print("prime",p,"all 16 embeddings: nonlinear term zero and u0=-w0:",ok)
print("product of primes bits:", sum(p.bit_length() for p in ps))
