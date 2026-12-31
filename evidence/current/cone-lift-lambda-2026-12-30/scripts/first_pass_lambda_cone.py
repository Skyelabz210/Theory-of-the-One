"""Einstein's lambda on the Safe Basis lanes, every site a source seated on the cone lift: 5*(cM-1) below, 13*(cM+1) above. Exact, in two judge fields."""
import random
S=(2,3,5,7,11,13); M=V=30030; rng=random.Random(20261230)
def isp(n):
    d,s=n-1,0
    while d%2==0: d//=2; s+=1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x=pow(a,d,n)
        if x in (1,n-1): continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
e={p:(M//p)*pow(M//p,-1,p)%M for p in S}
def dft(f,q,w,inv=False):
    f=f[:]
    for p in S:
        z=pow(w,V//p,q); z=pow(z,-1,q) if inv else z; W=[pow(z,k,q) for k in range(p)]; out=[0]*V
        for x in range(V):
            if x%p==0:
                idx=[(x+j*e[p])%M for j in range(p)]; vals=[f[i] for i in idx]
                for k in range(p): out[idx[k]]=sum(vals[j]*W[j*k%p] for j in range(p))%q
        f=out
    return f
def seat(X,c): lo,up=c*M-1,c*M+1; return X%M,X%(5*lo),X%(13*up)
def read(t,c):
    g,a,b=t; lo,up=c*M-1,c*M+1
    if (a-g)%5 or (b-g)%13: raise ValueError('lane lock')
    k1=c*(a-g)%lo; k2=c*(g-b)%up
    if k1!=k2: raise ValueError('flanks disagree')
    return g,k1
for c in (1,2,27):
    ok=st=one=0; ref=[0]*4
    for g in range(M):
        K=rng.randrange(c*M-1 if c==1 else 30000); X=g+M*K; t=seat(X,c); ok+=read(t,c)==(g,K)
        for i,bad in enumerate(((t[0],(t[1]+1)%(5*(c*M-1)),t[2]),(t[0],t[1],(t[2]+13)%(13*(c*M+1))),((t[0]+e[7])%M,t[1],t[2]),(t[0],)+seat(X+M,c)[1:2]+(t[2],))):
            try: read(bad,c)
            except ValueError: ref[i]+=1
    print(f'c={c}: trays {5*(c*M-1):,} and {13*(c*M+1):,}; both reads exact {ok} of {M}; refused: lower stepped alone {ref[0]}, upper stepped by its lane {ref[1]}, wrong lane 7 {ref[2]}, lower one winding ahead {ref[3]}')
qs=[]; k=rng.randrange(10**5,10**6)
while len(qs)<2:
    k+=1
    if isp(k*V+1): qs.append(k*V+1); k+=1000
for q in qs:
    while 1:
        w=pow(rng.randrange(2,q),(q-1)//V,q)
        if all(pow(w,V//p,q)!=1 for p in S): break
    lam=pow(V,-1,q); mu=[0]*V
    for p in S:
        for x in range(V):
            r=x%p; h=pow(w,V//p*r,q); mu[x]=(mu[x]+2-h-pow(h,-1,q))%q if r else mu[x]
    # lane 2 steps to the same neighbour both ways, so its +1 and -1 are two edges, as in the record
    delta=[1]+[0]*(V-1)
    phi=[v*lam%q for v in dft([pow(-(m+lam)%q,-1,q) for m in mu],q,w,True)]
    G=[v*lam%q for v in dft([0 if x==0 else pow(-mu[x]%q,-1,q) for x in range(V)],q,w,True)]
    def L(f,x): return (sum(f[(x+e[p])%M]+f[(x-e[p])%M] for p in S)-12*f[x])%q
    a=sum((L(phi,x)-lam*phi[x]-delta[x])%q==0 for x in range(V)); b=sum((L(G,x)-delta[x]+lam)%q==0 for x in range(V))
    mean=sum(phi)*lam%q; d=sum((L(phi,x)-L(G,x)-lam*(phi[x]-mean))%q==0 for x in range(V))
    m0=sum((L(phi,x)-delta[x])%q==0 for x in range(V))
    marg=0
    for p in S:
        f=[sum(phi[x] for x in range(t,V,p))%q for t in range(p)]
        marg+=sum((f[(t+1)%p]+f[t-1]-2*f[t]-lam*f[t]-(t==0))%q==0 for t in range(p))
    print(f'judge field {q}: (L - 1/V) phi = delta at {a} of {V}; background form at {b}; mean phi = -1: {mean==q-1}; L(phi-G) = lambda(phi-mean) at {d}; each lane alone keeps the same equation {marg} of 41; mutant lambda = 0: {m0}')
