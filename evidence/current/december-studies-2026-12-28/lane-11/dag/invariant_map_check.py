# Reading note: status words here are check states, not verdicts. Every result stays active.
"""Exact checks of the computable claims in Acid's invariant map (2026-12-13)."""
import numpy as np
from math import gcd, prod
import random
print("== 1. Signed anchor identity, M = -1 mod A ==")
M,A=36,37
print("v_37 at N=36,72,108,144:",[ (N%A) for N in (36,72,108,144)], " (A-K) mod A:",[(A-K)%A for K in (1,2,3,4)])
bad=sum(1 for N in range(0,M*A*3) if N%A != ((N%M)-(N//M))%A); print("v_A = (r-K) mod A for N in [0,3*M*A): mismatches",bad)
print("star inverses: M^-1 mod (M+1) =",pow(M,-1,M+1),"(= -1 ->",(M+1)-1,")  M^-1 mod (M-1) =",pow(M,-1,M-1))
print("S6 star: 30030^-1 mod 30031 =",pow(30030,-1,30031),"; mod 30029 =",pow(30030,-1,30029))
print("== 2. Fifth operator transduction, signed X, M = 30030 ==")
M=30030; bad=0; rnd=random.Random(11)
for _ in range(200000):
    X=rnd.randrange(-10**30,10**30); b=rnd.randrange(1,10**6)
    r=X%M; K=(X-r)//M; h=b//gcd(M,b); q=K%h
    if X%b != ((r%b)+(M%b)*q)%b: bad+=1
print("X mod b = (r mod b + (M mod b) q) mod b with q = K mod h_b, 200000 signed X up to 1e30: mismatches",bad)
print("in-basis b | M gives h_b = 1:",all(b//gcd(M,b)==1 for b in (2,3,5,6,7,10,11,13,77,143,2730,30030)))
print("== 3. Additive lanes and Sqr (exact enumeration) ==")
for p in (11,13):
    # d = (c + S) mod p, S uniform independent of c: joint counts over (c,S)
    joint=np.zeros((p,p),dtype=int)
    for c in range(p):
        for S in range(p): joint[c,(c+S)%p]+=1
    print(f"p={p}: additive d uniform for every carry c: {bool((joint==1).all())}")
    img=sorted({r*r%p for r in range(1,p)}); fib=[sum(1 for r in range(1,p) if r*r%p==v) for v in img]
    print(f"p={p}: Sqr image on nonzero = {len(img)} of {p-1} classes, preimage sizes {set(fib)}; shadow floor(r^2/p) counts",
          sorted({v:[r*r//p for r in range(p)].count(v) for v in set(r*r//p for r in range(p))}.items()))
print("== 4. Garner cascade on S8 lanes vs direct weighted CRT (op model) ==")
L=[2,3,5,7,11,13,17,19]; k=len(L)
writes=sum(k-1-i for i in range(k-1)); print("cascade register writes (k=8):",writes, " = C(8,2) =",k*(k-1)//2)
Mall=prod(L); X=np.arange(Mall,dtype=np.int64)
w=[X%m for m in L]; synth=np.zeros(Mall,dtype=np.int64)
for i in range(k-1):
    d=w[i].copy()
    for j in range(i+1,k):
        w[j]=((w[j]-d)%L[j])*pow(L[i],-1,L[j])%L[j]
        synth+= (w[j]!=X%L[j])
print("mean non-semantic writes over all X in [0, 9699690):", synth.sum(),"/",Mall,"=",synth.sum()/Mall)
