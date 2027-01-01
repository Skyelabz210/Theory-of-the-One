"""Run 1 of the do-not list. See prereg.md. Exact integers only."""
import sys, os, hashlib, json, types
from math import gcd, lcm, prod
from itertools import combinations, product
from multiprocessing import Pool
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=open(HERE+'/contract_AGENTS.md').read()
S6=(2,3,5,7,11,13); M=30030; SCH=(260,365,584,819,242,1332); SEATS=(5*30029,13*30031); FULL=SCH+SEATS
RES={}
def rec(k,pred,obs,ok): RES[k]=dict(predicted=str(pred),observed=str(obs),match=bool(ok)); print(('  [as predicted] ' if ok else '  [MISS] ')+k+': '+str(obs)+('' if ok else '   predicted '+str(pred)),flush=True)
def parts(xs):
    if not xs: yield []; return
    a,*r=xs
    for P in parts(r):
        yield [[a]]+P
        for i in range(len(P)): yield P[:i]+[[a]+P[i]]+P[i+1:]
PACK=sorted((tuple(sorted(prod(b) for b in P)) for P in parts(list(S6))),key=lambda t:(-len(t),t))
def sub(s,a,b,n=1):
    assert s.count(a)==n,(a,s.count(a)); return s.replace(a,b)
def build(trays=None,rebuilt=None,inv=None,digits=False,fuse=False,fuse_ext=False):
    """The contract module with one declared patch."""
    s=SRC
    if rebuilt: s=sub(s,'S6 = (2, 3, 5, 7, 11, 13)','S6 = %r'%(rebuilt,)); s=sub(s,"self.lanes[11].val","next(r.val%11 for p,r in self.lanes.items() if p%11==0)")
    if trays:
        s=sub(s,"for p in S6 + cfg.extension}","for p in %r + cfg.extension}"%(trays,))
        s=sub(s,"for p in S6:                                         # primary","for p in %r: # primary"%(trays,))
        s=sub(s,"self.lanes[11].val","next(r.val%11 for p,r in self.lanes.items() if p%11==0)")
        s=sub(s,"tuple(x % p for p in S6) for x in range(M)","tuple(x % p for p in "+repr(trays)+") for x in range(M)")
    if inv=='fermat': s=sub(s,"pow(M // d, -1, a)","pow(M // d, a - 2, a)")
    if digits:
        s=sub(s,"lanes = {p: Reading(p, x, source, event) for p in S6 + cfg.extension}","lanes = {p: Reading(p, v, source, event) for p, v in zip(S6, DIG(x % M))}")
    if fuse: s=sub(s,"if b // gcd(M, b) == 1:","if True:")
    if fuse_ext: s=sub(s,"lanes = {p: Reading(p, x, source, event) for p in S6 + cfg.extension}","lanes = {p: Reading(p, x if p in S6 else x % M, source, event) for p in S6 + cfg.extension}")
    m=types.ModuleType('ct'); m.DIG=digs; exec(compile(s,'contract','exec'),m.__dict__); return m
def digs(x):
    v=[]
    for i,p in enumerate(S6):
        y=x%p
        for j in range(i): y=(y-v[j])*pow(S6[j],-1,p)%p
        v.append(y)
    return v
def admitted(ct,cfg,x):
    try: ct.State.ingest(cfg,x,'s',0); return True
    except ct.ContractViolation: return False
def nearest(ct,cfg,hi=60061):
    up=next((x for x in range(0,hi) if not admitted(ct,cfg,x)),None)
    dn=next((-x for x in range(1,hi) if not admitted(ct,cfg,-x)),None); return dn,up
XS=[0,1,-1,29,-30030,30030,30031,12345,-54321,10**6+7,-10**8-3,4*10**8+1,10**12+39,-10**15-9,10**30+57]+[(i*7919*7919+13*i)%(2*M*M)-M*M for i in range(1,185)]
TG=(4,9,17*0+22,23*0+37,59,242,260,365,1332,30029,5*30029,13*30031,60060)
def one_pack(T):
    ct=build(trays=T); cfg=ct.Config(FULL); out=dict(T=T)
    try: ct.run_controls(cfg); out['controls']=True
    except ct.ContractViolation as v: out['controls']=str(v)
    ref=bad=f=fa=reg=rega=0
    E={t:(M//t)*pow(M//t,-1,t)%M if t<M else 1 for t in T}
    for n,x in enumerate(XS):
        try: st=ct.State.ingest(cfg,x,'s',0)
        except ct.ContractViolation: ref+=1; continue
        bad+= st.boundary_X()!=x or st.sheet11()!=(x%M)//2730
        for b in TG:
            if cfg.readable(b): bad+= st.transduce(b)!=x%b
        if n%20==0:
            for t in T:
                ds=range(1,t) if t<400 else range(1,t,max(1,t//200))
                for d in ds:
                    g=(st.g.val+d*E[t])%M
                    m=st.but(g=ct.Reading(M,g,'s',0),lanes={**st.lanes,t:ct.Reading(t,g,'s',0)}); f+=1
                    try: m.admit(); fa+=1
                    except ct.ContractViolation: pass
    out.update(refused=ref,wrong=bad,faults=f,fault_admitted=fa); return out
_D=None
def ring_chunk(lo,hi):
    global _D
    if _D is None: _D=np.array([digs(x) for x in range(M)],dtype=np.int16)
    D=_D; a=m=0; X=np.arange(M,dtype=np.int64)
    for y in range(lo,hi):
        s=D[(X+y)%M]; t=D[X*y%M]; oa=np.ones(M,bool); om=np.ones(M,bool)
        for i,p in enumerate(S6): oa&= (D[:,i]+D[y,i])%p==s[:,i]; om&= D[:,i]*D[y,i]%p==t[:,i]
        a+=int(oa.sum()); m+=int(om.sum())
    return a,m
def dmin_scan(U,hi):
    d=np.arange(1,hi,dtype=np.int64); c=np.zeros(hi-1,dtype=np.int16)
    for u in U: c+= (d%u!=0)
    return int(c.min()), int(d[int(c.argmin())])
def dmin_lcm(U,hi):
    """least number of units that must differ, over 0 < |difference| < hi"""
    U=list(U)
    for k in range(0,len(U)+1):
        for R in combinations(range(len(U)),k):
            L=lcm(*[u for i,u in enumerate(U) if i not in R]) if k<len(U) else 1
            if L<hi: return k
if __name__=='__main__':
    print('prereg sha256',hashlib.sha256(open(HERE+'/prereg.md','rb').read()).hexdigest()); print('contract module sha256',hashlib.sha256(SRC.encode()).hexdigest()); print('run.py sha256',hashlib.sha256(open(__file__,'rb').read()).hexdigest())
    pool=Pool(4)
    print('\n== setup: primary S6, M = 30030; sister : gcd : atoms guarded')
    for a in FULL: print('  ',a,gcd(M,a),[p for p in S6 if gcd(M,a)%p==0])
    print('  offsets: every source is a written state read directly; reads run: K by overlap, transduction, sheet, boundary')
    ct=build(); cfg=ct.Config(FULL)
    print('  controls on the atoms:',ct.run_controls(cfg))
    print('\n== R1 atoms, every address of two laps below and two above')
    ref=sum(not admitted(ct,cfg,x) for x in range(-M,M)); rec('R1 atoms: genuine states refused of 60060',0,ref,ref==0)
    r=one_pack(S6); rec('R1 atoms: controls, refused, wrong reads, faults admitted',(True,0,0,0),(r['controls'],r['refused'],r['wrong'],r['fault_admitted']),(r['controls'],r['refused'],r['wrong'],r['fault_admitted'])==(True,0,0,0)); print('   ',r)
    print('\n== R2 packings through the contract')
    R=pool.map(one_pack,PACK,chunksize=4)
    comp=[r for r in R if r['T']!=S6]
    rec('R2 packings with all four controls passed',(203,203),(sum(r['controls'] is True for r in R),len(R)),all(r['controls'] is True for r in R) and len(R)==203)
    rec('R2 genuine states refused, wrong reads, faults admitted',(0,0,0),tuple(sum(r[k] for r in R) for k in('refused','wrong','fault_admitted')),not any(r['refused']+r['wrong']+r['fault_admitted'] for r in R))
    print('    states per packing',len(XS),'; faults tried',sum(r['faults'] for r in R),'; targets',TG)
    for T,n in (((6,35,11),2310),((6,10,143),4290)):
        k=len({tuple(x%t for t in T) for x in range(M)}); rec(f'R2 must fail {T}: distinct addresses',n,k,k==n)
    print('\n== R3 coverage: counted by atoms, then by whole trays')
    ds=[gcd(M,a) for a in SCH]; by=[T for T in PACK if all(any(d%t==0 for d in ds) for t in T)]
    rec('R3 by atoms',203,sum(set(p for d in ds for p in S6 if d%p==0)==set(S6) for T in PACK),True)
    print('  by whole trays:',len(by),'of 203; composite ones',len([T for T in by if T!=S6]),'; fewest trays',by[-1] if by else None,'; all with 3 trays',[T for T in by if len(T)==3]); RES['R3 by whole trays']=dict(recorded=len(by),list=[list(t) for t in by])
    print('\n== R4, R5 prime powers in a primary lane')
    for p in S6:
        T=tuple(p*p if q==p else q for q in S6); c=build(trays=T); cf=c.Config(FULL); dn,up=nearest(c,cf)
        lap={k:admitted(c,cf,k*M+17) for k in range(-2*p,2*p+1)}; ok=all(v==(k%p==0) for k,v in lap.items())
        rec(f'R4 {p}->{p*p} shell kept: nearest refused genuine source; admitted iff K = 0 mod {p}',(-1,30030,True),(dn,up,ok),(dn,up,ok)==(-1,30030,True))
        x=30030; print(f'      X = 30030: shell reading 0, lane {p*p} holds {x%(p*p)}, the shell says {0%(p*p)}; as a sister lock mod gcd(M,{p*p}) = {gcd(M,p*p)} it agrees')
        c=build(rebuilt=T)
        try: cf=c.Config(FULL); 
        except c.ContractViolation as v: got=str(v)
        else:
            try: c.run_controls(cf); got='accepted, four controls pass'
            except c.ContractViolation as v: got='accepted, then '+str(v)
        want=p in(2,3,11); rec(f'R5 {p}->{p*p} shell rebuilt on {p}M','accepted' if want else 'refused',got,want==got.endswith('pass'))
    print('\n== R6 DynCRT')
    for p,q in ((13,17),(11,19),(2,23)):
        T=tuple(q if x==p else x for x in S6)
        c=build(trays=T) if p!=11 else None
        if p==11:   # sheet read has no lane 11 left; admission does not use it
            s=SRC; s=sub(s,"for p in S6 + cfg.extension}","for p in %r + cfg.extension}"%(T,)); s=sub(s,"for p in S6:                                         # primary","for p in %r: # primary"%(T,)); c=types.ModuleType('ct'); exec(compile(s,'c','exec'),c.__dict__)
        cf=c.Config(FULL); dn,up=nearest(c,cf); lap={k:admitted(c,cf,k*M+17) for k in range(-q-1,q+2)}; ok=all(v==(k%q==0) for k,v in lap.items())
        rec(f'R6 swap {p}->{q} shell kept: nearest refused, admitted iff K = 0 mod {q}',(-1,30030,True),(dn,up,ok),(dn,up,ok)==(-1,30030,True))
        s=sub(SRC,'S6 = (2, 3, 5, 7, 11, 13)','S6 = %r'%(T,)); c=types.ModuleType('ct'); exec(compile(s,'c','exec'),c.__dict__)
        try: c.Config(FULL); got='accepted'
        except c.ContractViolation as v: got=str(v)
        rec(f'R6 swap {p}->{q} shell rebuilt',f'missing [{q}]',got,f'missing [{q}]' in got)
        # can the swap be run backward: lanes only, then with the sisters still seated
        N=M//p*q; seen={}
        for x in range(0,M): seen.setdefault(tuple((x*q+5)%t for t in T),set()).add((x*q+5)%p)
        L=lcm(N,*SCH); print(f'      going back to lane {p}: from the new lanes alone one state meets up to {max(map(len,seen.values()))} different readings; from the seated sisters it is still read (some sister holds {p}: {[a for a in FULL if a%p==0]})')
    c=build(fuse_ext=True); cf=c.Config(FULL,(17,)); dn,up=nearest(c,cf); ok=all(admitted(c,cf,k*M+17)==(k%17==0) for k in range(-18,19))
    rec('R6 grow by a fused lane 17: nearest refused; admitted iff K = 0 mod 17',(-1,30030,True),(dn,up,ok),(dn,up,ok)==(-1,30030,True))
    c=build(); cf=c.Config(FULL,(17,)); n=sum(not admitted(c,cf,k*M+17) for k in range(-300,301)); rec('R6 lane 17 read from the source: refused of 601',0,n,n==0)
    print('\n== R7 Garner / mixed radix in the slots')
    c=build(digits=True); cf=c.Config(FULL); dn,up=nearest(c,cf); D=np.array([digs(x) for x in range(M)],dtype=np.int64); RR=np.array([[x%p for p in S6] for x in range(M)],dtype=np.int64)
    k=int((D==RR).all(axis=1).sum()); rec('R7 digits in the lanes: nearest refused above zero',1,up,up==1); print('    below zero',dn,'; sources whose digits happen to equal their lane readings',k,'of',M,'; X = 1: lanes',list(RR[1]),'digits',list(D[1])); RES['R7 digits equal lanes']=dict(recorded=k)
    rec('R7 digits are a one-to-one label',M,len({tuple(v) for v in D.tolist()}),len({tuple(v) for v in D.tolist()})==M)
    c=build(fuse=True); cf=c.Config(FULL,(17,))
    for b in (17,37,242,260):
        w=tot=0; first=None; form=True
        for K in range(-3,4):
            for r in range(0,M,1001):
                x=K*M+r; st=c.State.ingest(cf,x,'s',0); z=st.transduce(b)!=x%b; w+=z; tot+=1; form&= z==(K*M%b!=0)
        up=next(x for x in range(0,2*M+1) if (x%M)%b!=x%b); rec(f'R7 fused read of target {b}: wrong iff K*M nonzero mod {b}; nearest above',(True,30030),(form,up),form and up==30030); print(f'      wrong {w} of {tot}; at X = {up} the fuse gives {up%M%b}, the source reads {up%b}; at X = -1 it gives {(-1)%M%b}, the source reads {(-1)%b}')
    X=[x for x in range(M)]; back=sum(sum(int(v)*w for v,w in zip(D[x],(1,2,6,30,210,2310)))==x for x in X); print('    digits read once at the boundary, first lap: right',back,'of',M,'(15 subtract-multiply writes per read)'); RES['R7 boundary read']=dict(recorded=back)
    print('\n== R8 what a tray can undo')
    def tray(m):
        inv=[u for u in range(1,m) if gcd(u,m)==1]
        reg_bad=[]; steps=1; sil=0
        for u in range(1,m):
            g=gcd(u,m); im=m//g
            assert len({u*x%m for x in range(m)})==im
            rb=u%gcd(u*u,m)!=0
            if m<=60: assert rb==(not any(u*v*u%m==u for v in range(m)))
            if rb: reg_bad.append(u)
            a=u; s=0; last=m
            while True:
                im=m//gcd(a,m)
                if im==last: break
                last=im; s+=1; a=a*u%m
            steps=max(steps,s)
        return m-1-len(inv),reg_bad,steps
    pr=lambda n:n>1 and all(n%q for q in range(2,n) if q*q<=n); sqf=lambda n:all(n%(q*q) for q in range(2,n+1) if q*q<=n)
    t={m:tray(m) for m in range(2,401)}
    rec('R8 m = 2..400: every nonzero reading invertible iff prime',399,sum((t[m][0]==0)==pr(m) for m in t),all((t[m][0]==0)==pr(m) for m in t))
    rec('R8 m = 2..400: undo on what is left iff squarefree',399,sum((not t[m][1])==sqf(m) for m in t),all((not t[m][1])==sqf(m) for m in t))
    rec('R8 m = 2..400: a repeated multiplier loses at most once iff squarefree',399,sum((t[m][2]<=1)==sqf(m) for m in t),all((t[m][2]<=1)==sqf(m) for m in t))
    print('    tray | nonzero readings with no inverse | readings that cannot be undone on what is left | losses under repetition')
    for m in S6+(6,10,15,35,143,4,9,25,49,121,169,8,27,36,242): print('   ',m,t[m][0] if m in t else '-',len(t[m][1]) if m in t else '-',t[m][1][:4] if m in t else '-',t[m][2] if m in t else '-')
    ok=all(len(t[p*p][1])==p-1 and t[p*p][2]==2 for p in S6); rec('R8 p^2: p-1 readings cannot be undone, two losses',True,ok,ok)
    DV=[prod(c) for k in range(1,7) for c in combinations(S6,k)]; z={m:tray(m) for m in DV}; ok=all(not z[m][1] and z[m][2]<=1 for m in DV); rec('R8 all 63 divisors of M above 1 undo on what is left',True,ok,ok)
    print('    smallest cases: tray 6, u = 2: 2*x merges',sorted((x,(x+3)) for x in range(3)),'both to',[2*x%6 for x in range(3)],'; 2*2*2 mod 6 =',8%6,'; underneath lane 2 reads 0 and lane 3 reads 2. tray 4, u = 2: 2*2 mod 4 =',4%4,', and 2*v*2 mod 4 =',[4*v%4 for v in range(4)],'never 2')
    u=0
    for q in range(1,M): u+= gcd(q,M)>1
    print('    the same source-level multipliers merge whichever packing holds them:',u,'of',M-1,'on 30030; on the atoms the loss shows as a lane reading 0')
    print('\n== R9 Fermat')
    F=lambda m:sum(x*pow(x,m-2,m)%m!=1%m for x in range(1,m) if gcd(x,m)==1)
    cp=[m for m in DV if m not in S6]; w={m:F(m) for m in DV}
    rec('R9 atoms right on every unit',6,sum(w[p]==0 for p in S6),all(w[p]==0 for p in S6)); rec('R9 composite divisors right on every unit, of 57',0,sum(w[m]==0 for m in cp),not any(w[m]==0 for m in cp))
    print('    smallest: tray 6, x = 5: 5^4 mod 6 =',pow(5,4,6),', inverse is 5. Per tray wrong units:',{m:w[m] for m in (6,10,14,15,35,143,1001,30030)})
    zero=[pow(0,p-2,p) for p in S6]; rec('R9 atoms: what Fermat hands back as the inverse of 0',[1,0,0,0,0,0],zero,zero==[1,0,0,0,0,0])
    eu=0
    for p in S6:
        try: pow(0,-1,p)
        except ValueError: eu+=1
    rec('R9 atoms: extended Euclid refuses 0',6,eu,eu==6)
    pas=[m for m in range(2,1201) if F(m)==0]; np_=[m for m in pas if not pr(m)]; rec('R9 m = 2..1200: passes that are not prime',[561,1105],np_,np_==[561,1105] and all(m in pas for m in range(2,1201) if pr(m)))
    c=build(inv='fermat'); cf=c.Config(FULL)
    bad={}
    for a in FULL:
        n=0
        for x in XS:
            st=ct.State.ingest(cfg,x,'s',0); s2=c.State.ingest(cf,x,'s',0); n+= s2.K_overlap(a)!=st.K_overlap(a)
        bad[a]=n
    got=[a for a in FULL if bad[a]]; rec('R9 in the read: sisters that go wrong',[584,1332,390403],got,got==[584,1332,390403]); print('    wrong reads of',len(XS),':',bad,'; reduced moduli',{a:a//gcd(M,a) for a in FULL})
    try: c.run_controls(cf); got='passes'
    except c.ContractViolation as v: got=str(v)
    print('    the contract\'s own oracle with Fermat in the read:',got); RES['R9 controls with Fermat']=dict(recorded=got)
    st=[(cc,e,pow(M,cc*M+e-2,cc*M+e)==(-e*cc)%(cc*M+e)) for cc in range(1,41) for e in (-1,1)]
    rec('R9 bare star read: c = 1 both signs right, c = 2 upper wrong',(True,True,False),(st[0][2],st[1][2],st[3][2]),(st[0][2],st[1][2],st[3][2])==(True,True,False)); print('    c = 1..40, right on',sum(s[2] for s in st),'of 80:',[(s[0]*M+s[1]) for s in st if s[2]])
    print('\n== R10 digits as state')
    good=bad_=0; ma=0; Di=D.astype(np.int16); ps=np.array(S6,dtype=np.int16); idx=np.arange(M,dtype=np.int64)
    def chunk(lo,hi): return lo,hi
    A=pool.starmap(ring_chunk,[(i,min(i+1502,M)) for i in range(0,M,1502)]); add=sum(a for a,_ in A); mul=sum(b for _,b in A)
    rec('R10 digit-by-digit addition right, ordered pairs of 901,800,900',84324240,add,add==84324240); print('    digit-by-digit multiplication right',mul); RES['R10 mul']=dict(recorded=mul)
    print('    smallest: 1 + 1: digits (1,0,..) + (1,0,..) give',[0]*6,'; 2 has digits',digs(2))
    wr=sy=0; sp=[0]*7; n=0
    for x in range(M):
        v=[]
        for i,p in enumerate(S6):
            y=x%p
            for j in range(i): y=(y-v[j])*pow(S6[j],-1,p)%p; wr+=1; sy+= y!=x%p
            v.append(y)
    E={p:(M//p)*pow(M//p,-1,p)%M for p in S6}
    for p in S6:
        for d in range(1,p):
            y=(np.arange(M)+d*E[p])%M; h=(D[y]!=D).sum(axis=1); 
            for k_,v_ in zip(*np.unique(h,return_counts=True)): sp[int(k_)]+=int(v_)
    tot=sum(sp); print(f'    register writes that are not the source reading: {sy} of {wr}; digits changed by one wrong lane: {sp} by count 0..6, total {sum(i*s for i,s in enumerate(sp))} over {tot} faults; a lane reading changes 1'); RES['R10 writes']=dict(recorded=[sy,wr]); RES['R10 spread']=dict(recorded=sp)
    print('\n== R11 healing')
    q17=[dmin_scan(T+(17,19),M) for T in PACK]; l17=[dmin_lcm(T+(17,19),M) for T in PACK]; ok17=[T for T,a in zip(PACK,q17) if a[0]>=3]
    rec('R11 both methods agree, 17 and 19',203,sum(a[0]==b for a,b in zip(q17,l17)),all(a[0]==b for a,b in zip(q17,l17)))
    rec('R11 packings that still heal with 17, 19',6,len(ok17),len(ok17)==6 and all((T[-1]<=17)==(T in ok17) for T in PACK)); print('    they are',ok17)
    for T in ((6,35,143),(2,3,7,11,65),(2,5,11,13,21)): i=PACK.index(T) if T in PACK else None; print('    smallest confusable pair for',T,':',(0,q17[i][1]) if i is not None else None,'differ in',q17[i][0] if i is not None else None,'units')
    fl=[dmin_scan(T+(30029,30031),M) for T in PACK]; bad_f=[T for T,a in zip(PACK,fl) if a[0]<3]; rec('R11 packings that heal with the two flanks instead',(202,[(30030,)]),(203-len(bad_f),bad_f),bad_f==[(30030,)]); print('    least distance by packing size:',{k:min(a[0] for T,a in zip(PACK,fl) if len(T)==k) for k in range(1,7)},'; confusable pair for 30030:',(0,fl[PACK.index((30030,))][1]))
    al=[dmin_lcm(T+FULL,M*(M-1)) for T in PACK]; rec('R11 packings that heal with schedule and seats on the whole common range',203,sum(a>=3 for a in al),all(a>=3 for a in al)); print('    least distances',{k:al.count(k) for k in set(al)})
    print('    prime power lanes + 17, 19 on [0,30030):',{p*p:dmin_scan(tuple(p*p if q==p else q for q in S6)+(17,19),M)[0] for p in S6},' on their own [0,pM):',{p*p:dmin_scan(tuple(p*p if q==p else q for q in S6)+(17,19),p*M)[0] for p in S6})
    md=dmin_scan((2,3,5,7,11,17,19),M); print('    must fail, atom 13 dropped:',md); RES['R11 mutant drop 13']=dict(recorded=md)
    print('\n== R12 flank seats')
    dv=[1]+DV; n=0
    for d in dv:
        for cc in (1,2,8,27):
            for e in (-1,1): a=cc*M+e; n+= pow(M//d,-1,a)==(-e*cc*d)%a
    rec('R12 inverse by inspection on every seat',512,n,n==512); n=sum(lcm(a,b)==M for a in dv for b in dv); rec('R12 seat pairs that meet coverage alone, of 4096',729,n,n==729)
    n=0
    for p in S6:
        for cc in (1,2,8,27):
            for e in (-1,1):
                A=p*p*(cc*M+e); d=gcd(M,A); a=A//d   # the p^2 seat, its lock d = p and its reduced modulus a = p(cM+e)
                n+= (M//d*(-e*cc*d))%a==1           # the by-inspection value against the reduced modulus, as the contract reads it
    rec('R12 prime power seats: by-inspection value right on the reduced modulus, of 48',0,n,n==0)
    def conf(s,ext=()):
        try: cf=ct.Config(s,ext); ct.run_controls(cf); return 'four controls pass'
        except ct.ContractViolation as v: return str(v)
    for nm,s,want in (('his seats 5, 13 with the schedule',FULL,'pass'),('his seats alone',SEATS,'missing [2, 3, 7, 11]'),('seats 165 and 182 alone',(165*30029,182*30031),'pass'),('seats 30030 and 30030',(30030*30029,30030*30031),'pass'),('prime power seats 25 and 169 with the schedule',SCH+(25*30029,169*30031),'pass')):
        g=conf(s); rec('R12 contract, '+nm,want,g,want in g)
    lo,up=30029,30031; one=two=0; tot=0; seat5=0
    for i in range(0,2000):
        x=(i*450885+7*i)%(M*(M-1)); g=x%M
        for p in S6:
            for d in range(1,p):
                h=(g+d*E[p])%M; kl=(x%lo-h)%lo; ku=(h-x%up)%up; tot+=1; two+= kl!=ku; one+= (x%up-h)%gcd(M,up)!=0; seat5+= (x-h)%5!=0 or (x-h)%13!=0
    rec('R12 wrong primary value refused inside the lift: one-sided 30031, both flanks',(0,tot),(one,two),two==tot); print('    the older one-sided lift has one read of K and nothing to compare it with; the seat locks 5 and 13 alone see',seat5,'of',tot,'; must agree when nothing is wrong:',all((x%lo-x%M)%lo==(x%M-x%up)%up for x in range(0,M*(M-1),450899)))
    print('\n== R13 transform length')
    def plen(m):
        best=1
        for w_ in range(2,m):
            if gcd(w_,m)>1: continue
            a=w_; k=1
            while a!=1 and gcd(a-1,m)==1: a=a*w_%m; k+=1
            if a==1: best=max(best,k)
        return best
    small=[m for m in DV if m<=1001]; pl={m:plen(m) for m in small}; law={m:gcd(*[p-1 for p in S6 if m%p==0]) for m in small}
    rec('R13 length = gcd of p-1 over the atoms inside',len(small),sum(pl[m]==law[m] for m in small),pl==law); print('    ',{m:pl[m] for m in small if m<=143}); print('     prime powers:',{p*p:plen(p*p) for p in S6}); print('     primitive root exists (orders alone) on composites:',[m for m in small if m not in S6 and any(len({pow(w_,k,m) for k in range(1,m)})==sum(gcd(i,m)==1 for i in range(m)) for w_ in range(1,m) if gcd(w_,m)==1)])
    print('\n== R14 maps on tray 6'); n=sum(1 for f in product(range(6),repeat=6) if all((f[a]-f[b])%2==0 for a in range(6) for b in range(6) if (a-b)%2==0) and all((f[a]-f[b])%3==0 for a in range(6) for b in range(6) if (a-b)%3==0)); rec('R14 maps on tray 6 that keep lanes 2 and 3 separate, of 46656',108,n,n==108)
    def keeps(f): return all((f[a]-f[b])%2==0 for a in range(6) for b in range(6) if (a-b)%2==0) and all((f[a]-f[b])%3==0 for a in range(6) for b in range(6) if (a-b)%3==0)
    ok=all(keeps([(q*x*x+a*x+b)%6 for x in range(6)]) for q in range(6) for a in range(6) for b in range(6)); rec('R14 polynomial maps of degree up to 2 all keep them',True,ok,ok); print('    a map that does not: x -> x//2 on tray 6:',[x//2 for x in range(6)],keeps([x//2 for x in range(6)]))
    print('\n== R15 degree of the inverse')
    def deg(m):
        U=[u for u in range(m) if gcd(u,m)==1]; inv={u:pow(u,-1,m) for u in U}
        for k in range(0,12):
            if m**(k+1)>6*10**6: return '>%d'%(k-1)
            for co in product(range(m),repeat=k+1):
                if all(sum(c_*pow(u,i,m) for i,c_ in enumerate(co))%m==inv[u] for u in U): return k
    g={m:deg(m) for m in (3,5,7,6,10,15)}; law={m:max(p-2 for p in S6 if m%p==0 and p>2) for m in (3,5,7,6,10,14,15,35,143,30030)}
    rec('R15 least degree, brute force',{3:1,5:3,7:5,6:1,10:3,15:3},g,g=={3:1,5:3,7:5,6:1,10:3,15:3}); rec('R15 lane law (largest atom decides) equals brute force',True,all(g[m]==law[m] for m in g),all(g[m]==law[m] for m in g)); print('    by the lane law: 14 ->',law[14],', 35 ->',law[35],'(more than 2), 143 ->',law[143],', 30030 ->',law[30030],'; 6 ->',law[6],'(lane 2 needs degree 0, lane 3 degree 1)')
    miss=[k for k,v in RES.items() if v.get('match') is False]; print('\npredictions met',sum(v.get('match') is True for v in RES.values()),'missed',len(miss),miss)
    json.dump(RES,open(HERE+'/result.json','w'),indent=1,default=str)
