# exploration only (disclosed in prereg): H1, H2, seven-lane variants, mutants, timing
import numpy as np, time, itertools
S6=(2,3,5,7,11,13); L8=S6+(17,19); M=30030
x=np.arange(M,dtype=np.int64)
ADDR6=np.empty((2,3,5,7,11,13),dtype=np.int32); ADDR6[x%2,x%3,x%5,x%7,x%11,x%13]=x
assert (ADDR6>=0).all()
W=np.stack([x%p for p in L8],axis=1).astype(np.int16)
def cols_of(Wr, lanes=L8): return {p:Wr[:,i].astype(np.int32) for i,p in enumerate(lanes)}
def nf(c, check):
    a=ADDR6[c[2],c[3],c[5],c[7],c[11],c[13]].astype(np.int64)
    ok=np.ones(a.shape,dtype=bool)
    for q in check: ok&=(a%q==c[q])
    return ok,a
def h1(Wr, lanes=L8, check=(17,19), nofault=True, halve=False):
    c=cols_of(Wr,lanes); n=Wr.shape[0]
    npass=np.zeros(n,dtype=np.int16); first=np.full(n,-1,dtype=np.int64); outs=[]
    cand_min=np.full(n,10**9,dtype=np.int64); cand_max=np.full(n,-1,dtype=np.int64)
    hyps=[(None,0)] if nofault else []
    for p in lanes:
        top=(p-1)//2 if halve else p-1
        for d in range(1,top+1): hyps.append((p,d))
    for (p,d) in hyps:
        cc=dict(c)
        if p is not None: cc[p]=((c[p]-d)%p).astype(np.int32)
        ok,a=nf(cc,check)
        npass+=ok
        first=np.where(ok&(first<0),a,first)
        cand_min=np.where(ok,np.minimum(cand_min,a),cand_min); cand_max=np.where(ok,np.maximum(cand_max,a),cand_max)
    return npass,first,cand_min,cand_max
# fault words per class
def single_class(p,d):
    i=L8.index(p); Wc=W.copy(); Wc[:,i]=(Wc[:,i].astype(np.int32)+d)%p; return Wc
t=time.time()
tot=dict(correct=0,wrong=0,amb=0,empty=0)
for p in L8:
    for d in range(1,p):
        Wc=single_class(p,d); npass,first,cmin,cmax=h1(Wc)
        corr=(npass==1)&(first==x)
        tot['correct']+=int(corr.sum()); tot['empty']+=int((npass==0).sum()); tot['amb']+=int((npass>1).sum())
        tot['wrong']+=int(((npass==1)&(first!=x)).sum())
print("H1 B8 singles",tot,"time",round(time.time()-t,1))
# clean words
npass,first,_,_=h1(W); print("clean: npass==1:",int((npass==1).sum()),"first==x:",int((first==x).sum()))
npass,first,_,_=h1(W,nofault=False); print("clean without nofault: empty",int((npass==0).sum()))
# halved mutant
t=time.time(); e=0
for p in L8:
    for d in range(1,p):
        Wc=single_class(p,d); npass,first,_,_=h1(Wc,halve=True); e+=int((npass==0).sum())
print("halved: empty",e,"time",round(time.time()-t,1))
# seven lanes {2..17}: lane19 dropped
L7=S6+(17,)
W7=W[:,:7]
t=time.time(); stat=dict(amb=0,empty=0,uniq_ok=0,wrong=0); per={}
firstwrong=0
for p in L7:
    a_=0
    for d in range(1,p):
        Wc=W7.copy(); i=L7.index(p); Wc[:,i]=(Wc[:,i].astype(np.int32)+d)%p
        npass,first,cmin,cmax=h1(Wc,lanes=L7,check=(17,))
        stat['amb']+=int((npass>1).sum()); stat['empty']+=int((npass==0).sum())
        u=(npass==1); stat['uniq_ok']+=int((u&(first==x)).sum()); stat['wrong']+=int((u&(first!=x)).sum())
        a_+=int((npass!=1).sum())
    per[p]=a_
print("7-lane H1':",stat,"per-lane non-unique",per,"total non-unique",sum(per.values()),"time",round(time.time()-t,1))
# first-passing mutant (lane ascending, no-fault first) on seven lanes
def h1_first(Wr,lanes,check):
    c=cols_of(Wr,lanes); n=Wr.shape[0]
    done=np.zeros(n,dtype=bool); out=np.full(n,-1,dtype=np.int64)
    hyps=[(None,0)]+[(p,d) for p in lanes for d in range(1,p)]
    for (p,d) in hyps:
        cc=dict(c)
        if p is not None: cc[p]=((c[p]-d)%p).astype(np.int32)
        ok,a=nf(cc,check); take=ok&~done; out=np.where(take,a,out); done|=ok
    return out
wrongc=0; tot7=0
for p in L7:
    for d in range(1,p):
        Wc=W7.copy(); i=L7.index(p); Wc[:,i]=(Wc[:,i].astype(np.int32)+d)%p
        o=h1_first(Wc,L7,(17,)); wrongc+=int((o!=x).sum()); tot7+=M
print("first-pass mutant on 7 lanes: wrong",wrongc,"of",tot7)
# H2 4-block
blocks=((2,19),(3,17),(5,13),(7,11)); bm=[a*b for a,b in blocks]
print("block moduli",bm)
# block residue tables by enumeration: RB[b][wa,wb] = y in [0,bm) with y%a==wa and y%b2==wb
RB=[]
for (a,b) in blocks:
    T=np.full((a,b),-1,dtype=np.int32)
    for y in range(a*b): T[y%a,y%b]=y
    RB.append(T)
# leave-one-out tables: for dropped block k: T3[res of 3 other blocks] = y in [0,prod)
LOO=[]
for k in range(4):
    others=[j for j in range(4) if j!=k]; mods=[bm[j] for j in others]; prod3=mods[0]*mods[1]*mods[2]
    T=np.full(tuple(mods),-1,dtype=np.int32); y=np.arange(prod3,dtype=np.int64)
    T[y%mods[0],y%mods[1],y%mods[2]]=y
    assert (T>=0).all(); LOO.append((others,T,prod3))
print("LOO products",[l[2] for l in LOO])
LANEIDX={p:i for i,p in enumerate(L8)}
def h2(Wr, filt=True):
    n=Wr.shape[0]; c=cols_of(Wr)
    res=[RB[j][c[blocks[j][0]],c[blocks[j][1]]] for j in range(4)]   # block residues of received word
    cands=[]; 
    for k in range(4):
        others,T,prod3=LOO[k]
        xb=T[res[others[0]],res[others[1]],res[others[2]]].astype(np.int64)
        ok=xb<M
        xs=np.where(ok,xb,0)
        if filt:
            diff=np.zeros(n,dtype=np.int16)
            for lane in blocks[k]:
                diff+=((xs%lane)!=c[lane])
            ok&=(diff<=1)
        cands.append((ok,xs))
    cnt=np.zeros(n,dtype=np.int16); mn=np.full(n,10**9,dtype=np.int64); mx=np.full(n,-1,dtype=np.int64)
    for ok,xs in cands:
        mn=np.where(ok,np.minimum(mn,xs),mn); mx=np.where(ok,np.maximum(mx,xs),mx)
    distinct=np.where(mx<0,0,np.where(mn==mx,1,2))   # 0 none, 1 one distinct, 2 >=2 distinct
    return distinct,mn
t=time.time(); tot=dict(correct=0,wrong=0,amb=0,empty=0); nfilt=dict(correct=0,wrong=0,amb=0,empty=0)
for p in L8:
    for d in range(1,p):
        Wc=single_class(p,d)
        dist,mn=h2(Wc); tot['correct']+=int(((dist==1)&(mn==x)).sum()); tot['empty']+=int((dist==0).sum()); tot['amb']+=int((dist==2).sum()); tot['wrong']+=int(((dist==1)&(mn!=x)).sum())
        dist,mn=h2(Wc,filt=False); nfilt['correct']+=int(((dist==1)&(mn==x)).sum()); nfilt['empty']+=int((dist==0).sum()); nfilt['amb']+=int((dist==2).sum()); nfilt['wrong']+=int(((dist==1)&(mn!=x)).sum())
print("H2 singles",tot,"| no-filter mutant",nfilt,"time",round(time.time()-t,1))
dist,mn=h2(W); print("H2 clean: one distinct candidate",int((dist==1).sum()),"equal x",int((mn==x).sum()))
