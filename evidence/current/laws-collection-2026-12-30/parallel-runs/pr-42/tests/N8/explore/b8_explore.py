# exploration only (disclosed in prereg): B8 numbers
import numpy as np, itertools, time
from math import gcd, prod
S6=(2,3,5,7,11,13); EXT=(17,19); L8=S6+EXT; M=30030
# 1. agree-set analysis: for D in [1,M-1], lanes dividing D
best=0; hist={}
for D in range(1,M):
    k=sum(1 for p in L8 if D%p==0)
    hist[k]=hist.get(k,0)+1
print("agree-set size histogram over D in [1,30029]:",sorted(hist.items()))
print("d_min = 8 - max agree =", 8-max(hist))
# counts of single/double fault classes
cls1=sum(p-1 for p in L8); cls2=sum((p-1)*(q-1) for p,q in itertools.combinations(L8,2))
print("single classes",cls1,"double pair-classes",cls2,"words",cls1*M, cls2*M, (cls1+cls2)*M)
# 2. codeword table
x=np.arange(M,dtype=np.int64)
W=np.stack([x%p for p in L8],axis=1).astype(np.uint8)  # 30030 x 8
# ball inversion for B8: all single-fault words
def ball_counts(lanes_idx):
    # lanes_idx: list of lane columns used (e.g. all 8, or drop lane 19)
    cols=list(lanes_idx)
    ps=[L8[c] for c in cols]
    n=len(cols)
    keys=[];par=[]
    for a,c in enumerate(cols):
        p=ps[a]
        for dl in range(1,p):
            Wc=W[:,cols].copy()
            Wc[:,a]=(Wc[:,a].astype(np.int64)+dl)%p
            keys.append(Wc); par.append(x)
    return keys,par
def pack(Wc):
    # reinterpret bytes (n lanes <=8) as uint64 without arithmetic
    n=Wc.shape[1]
    B=np.zeros((Wc.shape[0],8),dtype=np.uint8); B[:,:n]=Wc
    return np.ascontiguousarray(B).view(np.uint64).ravel()
t=time.time()
# B8 all lanes
cols8=list(range(8))
keys,par=ball_counts(cols8)
K=np.concatenate([pack(k) for k in keys]); P=np.concatenate(par)
print("B8 single-fault words",K.size,"distinct",np.unique(K).size, "time",round(time.time()-t,1))
# codewords as keys too
Kc=pack(W)
allk=np.concatenate([K,Kc]); print("B8: single-fault words colliding with a codeword:", np.intersect1d(K,Kc).size)
# B7: drop lane 19 (col 7)
cols7=list(range(7))
keys7,par7=ball_counts(cols7)
K7=np.concatenate([pack(k) for k in keys7]); P7=np.concatenate(par7)
Kc7=pack(W[:,cols7])
print("B7 single-fault words",K7.size,"; words by parent lane class...")
# for each B7 single-fault word, number of distinct codewords within distance 1:
# candidates = {parent X} U {codewords at distance 0 -> same key as codeword} U {other parents with same key}
order=np.argsort(K7,kind='stable'); Ks=K7[order]; Ps=P7[order]
# group boundaries
uniq,idx,cnt=np.unique(Ks,return_index=True,return_counts=True)
print("B7 distinct single-fault words",uniq.size,"; multiplicity histogram:",np.unique(cnt,return_counts=True))
# a word key that equals a codeword key is at distance 0 from that codeword
inC=np.isin(uniq,Kc7)
print("B7 single-fault words that are themselves B7 codewords:",inC.sum())
# Classification per (X,class) case: ambiguous iff its key has multiplicity>=2 (two different parents) or key in codewords
mult=np.zeros(K7.size,dtype=np.int64)
pos=np.searchsorted(uniq,K7)
mult=cnt[pos]
isc=np.isin(K7,Kc7)
unique_ok=(mult==1)&(~isc)
print("B7 single-fault cases:",K7.size,"uniquely healable:",unique_ok.sum(),"ambiguous-or-not-unique:",(~unique_ok).sum())
# by lane
n_per_class=[]
off=0
for a,c in enumerate(cols7):
    p=L8[c]
    ok=0; tot=0
    for dl in range(1,p):
        seg=unique_ok[off:off+M]; ok+=seg.sum(); tot+=M; off+=M
    print("  lane",p,"cases",tot,"unique",ok)
# T10m reading A: population all 2,072,070 single faults of B8; lane 19 faults invisible => count as healed
print("reading A: 2072070 - (unique S6/17 cases) - lane19 cases(540540) =", 2072070 - unique_ok.sum() - 18*M)
print("reading B: population B7 singles:", K7.size, "not unique:", (~unique_ok).sum())
