# exploration only: detect-only mutants, per-lane first-pass, 16-bit code sweeps (disclosed in prereg)
import numpy as np, itertools, time
S6=(2,3,5,7,11,13); L8=S6+(17,19); M=30030
x=np.arange(M,dtype=np.int64)
ADDR6=np.empty((2,3,5,7,11,13),dtype=np.int32); ADDR6[x%2,x%3,x%5,x%7,x%11,x%13]=x
W=np.stack([x%p for p in L8],axis=1).astype(np.int32)
def nfmask(Wr,check):
    a=ADDR6[Wr[:,0],Wr[:,1],Wr[:,2],Wr[:,3],Wr[:,4],Wr[:,5]].astype(np.int64)
    ok=np.ones(a.shape,dtype=bool)
    for q in check: ok&=(a%q==Wr[:,L8.index(q)])
    return ok
t=time.time()
flag={('both',):0,(17,):0,(19,):0,():0}; n1=0; n2=0; nclass=0; allcls=True
for chk in (((17,19)),(17,),(19,),()):
    pass
tot={'both':0,'only17':0,'only19':0,'none':0}
for p in L8:
    i=L8.index(p)
    for d in range(1,p):
        Wc=W.copy(); Wc[:,i]=(Wc[:,i]+d)%p
        tot['both']+=int((~nfmask(Wc,(17,19))).sum()); tot['only17']+=int((~nfmask(Wc,(17,))).sum()); tot['only19']+=int((~nfmask(Wc,(19,))).sum()); tot['none']+=int((~nfmask(Wc,())).sum()); n1+=M
sing=dict(tot); tot={'both':0,'only17':0,'only19':0,'none':0}
for (a,p),(b,q) in itertools.combinations(list(enumerate(L8)),2):
    for dp in range(1,p):
        for dq in range(1,q):
            Wc=W.copy(); Wc[:,a]=(Wc[:,a]+dp)%p; Wc[:,b]=(Wc[:,b]+dq)%q
            tot['both']+=int((~nfmask(Wc,(17,19))).sum()); tot['only17']+=int((~nfmask(Wc,(17,))).sum()); tot['only19']+=int((~nfmask(Wc,(19,))).sum()); tot['none']+=int((~nfmask(Wc,())).sum()); n2+=M
print("singles words",n1,"flagged",sing); print("doubles words",n2,"flagged",tot,"time",round(time.time()-t,1))
print("total flagged by both checks",sing['both']+tot['both'],"of",n1+n2)
print("missed: only17 singles",n1-sing['only17'],"doubles",n2-tot['only17'],"| only19 singles",n1-sing['only19'],"doubles",n2-tot['only19'])
# first-pass mutant per lane (7 lanes)
L7=S6+(17,); W7=W[:,:7]
def nf7(Wr):
    a=ADDR6[Wr[:,0],Wr[:,1],Wr[:,2],Wr[:,3],Wr[:,4],Wr[:,5]].astype(np.int64); return (a%17==Wr[:,6]),a
wr={}
for p in L7:
    i=L7.index(p); w_=0
    for d in range(1,p):
        Wc=W7.copy(); Wc[:,i]=(Wc[:,i]+d)%p
        done=np.zeros(M,dtype=bool); out=np.full(M,-1,dtype=np.int64)
        for (hp,hd) in [(None,0)]+[(pp,dd) for pp in L7 for dd in range(1,pp)]:
            cc=Wc.copy()
            if hp is not None: j=L7.index(hp); cc[:,j]=(cc[:,j]-hd)%hp
            ok,a=nf7(cc); take=ok&~done; out=np.where(take,a,out); done|=ok
        w_+=int((out!=x).sum())
    wr[p]=w_
print("first-pass mutant wrong per lane",wr,"total",sum(wr.values()))
# 16-bit sweeps: codeword membership via 7-lane table
N16=65536
def code16(lanes_extra):
    base=(2,3,5,7,11,13,17)
    big=2*3*5*7*11*13*17; y=np.arange(big,dtype=np.int64)
    T=np.empty((2,3,5,7,11,13,17),dtype=np.int32); T[y%2,y%3,y%5,y%7,y%11,y%13,y%17]=y
    return T
T7=code16(None)
def membership(Wr,lanes):
    a=T7[tuple(Wr[:,lanes.index(q)] for q in (2,3,5,7,11,13,17))].astype(np.int64)
    ok=(a<N16)
    for q in lanes:
        if q>17: ok&=(a%q==Wr[:,lanes.index(q)])
    return ok
x16=np.arange(N16,dtype=np.int64)
for lanes in (L8,L8+(23,)):
    W16=np.stack([x16%p for p in lanes],axis=1).astype(np.int32)
    assert membership(W16,lanes).all()
    n=len(lanes); undet1=0; undet2=0; ncl=0
    for a_ in range(n):
        for d in range(1,lanes[a_]):
            Wc=W16.copy(); Wc[:,a_]=(Wc[:,a_]+d)%lanes[a_]; undet1+=int(membership(Wc,lanes).sum())
    for (a_,p),(b_,q) in itertools.combinations(list(enumerate(lanes)),2):
        for dp in range(1,p):
            for dq in range(1,q):
                Wc=W16.copy(); Wc[:,a_]=(Wc[:,a_]+dp)%p; Wc[:,b_]=(Wc[:,b_]+dq)%q; undet2+=int(membership(Wc,lanes).sum()); ncl+=1
    print("16-bit lanes",lanes,"undetected singles",undet1,"undetected doubles",undet2,"classes",ncl,"words",ncl*N16)
    # ball disjointness
    keys=[]
    def pack(Wr):
        B=np.zeros((Wr.shape[0],16),dtype=np.uint8); B[:,:Wr.shape[1]]=Wr; return np.ascontiguousarray(B).view(np.uint64).reshape(-1,2)
    parts=[pack(W16)]
    for a_ in range(n):
        for d in range(1,lanes[a_]):
            Wc=W16.copy(); Wc[:,a_]=(Wc[:,a_]+d)%lanes[a_]; parts.append(pack(Wc))
    K=np.concatenate(parts); 
    # structured unique over 2 uint64 columns
    Kv=K.view([('a','<u8'),('b','<u8')]).ravel()
    u,cnt=np.unique(Kv,return_counts=True)
    print("   ball keys",Kv.size,"distinct",u.size,"multiplicity>1 words",int((cnt>1).sum()),"hist",dict(zip(*np.unique(cnt,return_counts=True))))
