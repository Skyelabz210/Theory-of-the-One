import numpy as np, itertools, time
from math import prod, gcd
S6=(2,3,5,7,11,13); L8=S6+(17,19); M=30030
# tower digits
P=M; A=[]
for t in range(6):
    A.append(P+1); P=P*(P+1)
print("digits of A_0..A_5:",[len(str(a)) for a in A])
print("A_0",A[0],"A_1",A[1])
print("M*A_t digits",[len(str(M*a)) for a in A])
# 4-block leave-one-out
B=(38,51,65,77); tot=prod(B); print("prod blocks",tot, "leave-one-out",[tot//b for b in B], "min",min(tot//b for b in B))
# B7 variants blocks
for drop,blocks in ((19,(2,51,65,77)),(17,(38,3,65,77))):
    print("drop",drop,"blocks",blocks,"leave-one-out",[prod(blocks)//b for b in blocks])
# alias barrier: for Y in [30030, 2*510510+30030), is word(Y) within distance 1 of a legit codeword? use structure: Y-X multiple of 7-lane product
x=np.arange(M,dtype=np.int64)
W=np.stack([x%p for p in L8],axis=1).astype(np.int16)
# address table S6
ADDR=np.full((2,3,5,7,11,13),-1,dtype=np.int32)
ADDR[x%2,x%3,x%5,x%7,x%11,x%13]=x.astype(np.int32)
assert (ADDR>=0).all()
def within1(Y):
    """for array Y (int64), return count of hypotheses passing (including none) -> exact via 70 hypotheses"""
    w={p:(Y%p).astype(np.int16) for p in L8}
    cnt=np.zeros(Y.shape,dtype=np.int16); cand=np.full(Y.shape,-1,dtype=np.int64)
    def nf(wd):
        a=ADDR[wd[2],wd[3],wd[5],wd[7],wd[11],wd[13]].astype(np.int64)
        return (a%17==wd[17])&(a%19==wd[19]), a
    ok,a=nf(w); cnt+=ok; cand=np.where(ok,a,cand)
    for p in L8:
        for dl in range(1,p):
            wd=dict(w); wd[p]=((w[p].astype(np.int32)-dl)%p).astype(np.int16)
            ok,a=nf(wd); cnt+=ok; cand=np.where(ok,a,cand)
    return cnt,cand
t=time.time()
Y=np.arange(30030,510510,dtype=np.int64)
c,_=within1(Y); print("Y in [30030,510510): words with >=1 passing hypothesis:",int((c>0).sum()),"of",Y.size,"time",round(time.time()-t,1))
Y2=np.arange(510510,510510+30030+5,dtype=np.int64)
c2,cd2=within1(Y2); print("Y in [510510,540545): passing>0:",int((c2>0).sum()),"first Y passing:",int(Y2[np.argmax(c2>0)]),"cand for first:",int(cd2[np.argmax(c2>0)]))
# first aliasing Y>=30030 overall up to 1.1M
Y3=np.arange(30030,1100000,dtype=np.int64)
c3,_=within1(Y3); idx=np.flatnonzero(c3>0); print("first Y>=30030 within distance<=1 of a legit codeword:",int(Y3[idx[0]]),"count in [30030,1.1M):",idx.size)
# double fault miscorrection counts (exhaustive over classes)
# single-fault word set keys
def pack(Wc):
    n=Wc.shape[1]; Bm=np.zeros((Wc.shape[0],8),dtype=np.uint8); Bm[:,:n]=Wc
    return np.ascontiguousarray(Bm).view(np.uint64).ravel()
sing=[]
for a,p in enumerate(L8):
    for dl in range(1,p):
        Wc=W.copy(); Wc[:,a]=(Wc[:,a].astype(np.int32)+dl)%p; sing.append(pack(Wc.astype(np.uint8)))
singk=np.sort(np.concatenate(sing)); Kc=np.sort(pack(W.astype(np.uint8)))
mis=0; det=0; cls=0
for (a,p),(b,q) in itertools.combinations(list(enumerate(L8)),2):
    for dp in range(1,p):
        for dq in range(1,q):
            Wc=W.copy(); Wc[:,a]=(Wc[:,a].astype(np.int32)+dp)%p; Wc[:,b]=(Wc[:,b].astype(np.int32)+dq)%q
            k=pack(Wc.astype(np.uint8))
            pos=np.searchsorted(singk,k); pos[pos==singk.size]=singk.size-1
            hit=(singk[pos]==k)
            mis+=int(hit.sum()); cls+=1
print("double-fault classes",cls,"words",cls*M,"miscorrected (within distance 1 of another codeword)",mis,"detected-uncorrectable",cls*M-mis)
# closed form: pairs at distance exactly 3
N3=0
for D in range(1,M):
    if sum(1 for p in L8 if D%p==0)==5: N3+=M-D
print("unordered pairs at distance 3:",N3,"ordered:",2*N3,"3*ordered:",3*2*N3)
