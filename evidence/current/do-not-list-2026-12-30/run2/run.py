import os,sys,hashlib,json,types
from math import gcd,lcm,prod
H=os.path.dirname(os.path.abspath(__file__)); SRC=open(H+'/contract_AGENTS.md').read()
S6=(2,3,5,7,11,13); M=30030; SCH=(260,365,584,819,242,1332); SEATS=(5*30029,13*30031)
RES={}
def rec(k,pred,obs,ok): RES[k]=dict(predicted=str(pred),observed=str(obs),match=bool(ok)); print(('  [as predicted] ' if ok else '  [MISS] ')+k+': '+str(obs)+('' if ok else '   predicted '+str(pred)),flush=True)
def mod(s=SRC):
    m=types.ModuleType('ct'); exec(compile(s,'c','exec'),m.__dict__); return m
N=20000
P=[1]+[0]*(N-1)
for n in range(1,N):
    s=0;k=1
    while True:
        a=k*(3*k-1)//2
        if a>n: break
        t=P[n-a]; b=a+k
        if b<=n: t+=P[n-b]
        s+= t if k%2 else -t; k+=1
    P[n]=s
def v(x,p):
    c=0
    while x%p==0 and x: x//=p;c+=1
    return c
print('prereg sha256',hashlib.sha256(open(H+'/prereg.md','rb').read()).hexdigest()); print('contract sha256',hashlib.sha256(SRC.encode()).hexdigest())
print('oracle p(200) =',P[200],'(Hardy-Ramanujan table: 3972999029388)')
print('\n== Q1 the step in his proof, per tray')
def sol(q,c): return [(a,b) for a in range(q) for b in range(q) if (a*a+c*b*b)%q==0]
z5={q:len(sol(q,2))==1 for q in S6}; z7={q:len(sol(q,1))==1 for q in S6}
rec('Q1 F5 = a^2+2b^2 only zero on',[5,13],[q for q in S6 if z5[q]],[q for q in S6 if z5[q]]==[5,13]); rec('Q1 F7 = a^2+b^2 only zero on',[3,7,11],[q for q in S6 if z7[q]],[q for q in S6 if z7[q]]==[3,7,11])
for q,c in ((25,2),(49,1),(169,2),(121,1),(9,1)):
    s=sol(q,c); p=int(q**0.5+0.5) if False else [r for r in S6 if q%r==0][0]
    ok=len(s)==q and all(a%p==0 and b%p==0 for a,b in s); rec(f'Q1 tray {q}: the solutions are exactly the pairs of multiples of {p}',(q,True),(len(s),ok),ok)
for q,c in ((35,1),(65,2),(15,2),(10,2)): print('    squarefree',q,'form',c,': solutions',len(sol(q,c)),'= product of lane counts',prod(len(sol(r,c)) for r in S6 if q%r==0))
print('    nonzero solutions, smallest per lane: F5',{q:[s for s in sol(q,2) if s!=(0,0)][:2] for q in S6 if not z5[q]},'F7',{q:[s for s in sol(q,1) if s!=(0,0)][:2] for q in S6 if not z7[q]})
print('\n== Q2 his conjecture through the contract, each delta as a sister')
ct=mod(); LAD=(5,25,125,625,7,49,343,2401,11,121,1331,35,385,1715)
def lam(d): return next(l for l in range(d) if (24*l-1)%d==0)
pred={343:(32,58),2401:(0,8),1715:(6,12)}
for d in LAD:
    cfg=ct.Config(SCH+SEATS+(d,)) ; ct.run_controls(cfg); l=lam(d); terms=list(range(l,N,d))
    adm=ex=z=0
    for n in terms:
        st=ct.State.ingest(cfg,P[n],'p',n); adm+=1; t=st.transduce(d); ex+= t==P[n]%d; z+= t==0
    want=pred.get(d,(len(terms),len(terms))); rec(f'Q2 delta {d} (lambda {l}): admitted, exact, zero, terms',(len(terms),len(terms),want[0],want[1]),(adm,ex,z,len(terms)),(adm,ex,z,len(terms))==(len(terms),len(terms),want[0],want[1]))
print('\n== Q3 the same moduli as primary lanes, shell kept')
for d in (25,49,121,343):
    p=[r for r in S6 if d%r==0][0]; T=tuple(d if r==p else r for r in S6)
    s=SRC.replace("for p in S6 + cfg.extension}","for p in "+repr(T)+" + cfg.extension}").replace("for p in S6:                                         # primary","for p in "+repr(T)+": # primary")
    c=mod(s); cf=c.Config(SCH+SEATS); l=lam(d); terms=list(range(l,N,d)); a=0; form=True
    for n in terms:
        try: c.State.ingest(cf,P[n],'p',n); ok=True
        except c.ContractViolation: ok=False
        a+=ok; form&= ok==(((P[n]//M)*M)%d==0)
    rec(f'Q3 lane {p} -> {d}: partition sources admitted iff K*M = 0 mod {d}',True,(a,len(terms),form),form)
print('\n== Q4 ladder moduli as flank seats')
for d in (5,25,7,49,343,11,121,35,385):
    seats=(d*30029,d*30031); cfg=ct.Config(SCH+seats); ct.run_controls(cfg); l=lam(d); terms=list(range(l,N,d)); ex=0
    for n in terms: st=ct.State.ingest(cfg,P[n],'p',n); ex+= st.transduce(d)==P[n]%d
    sq=all(d%(r*r) for r in S6); insp=all(pow(M//gcd(M,a),-1,a//gcd(M,a))==(-e*1*gcd(M,a))%(a//gcd(M,a)) for a,e in ((seats[0],-1),(seats[1],1)))
    rec(f'Q4 seats {d} x 30029, {d} x 30031: controls pass, read exact, inverse by inspection iff squarefree',(len(terms),sq),(ex,insp),ex==len(terms) and insp==sq)
print('\n== Q5 where the 7 shortfall sits')
for p,b_ in ((5,5),(7,5),(11,3)):
    row=[]
    for b in range(1,b_+1):
        d=p**b; l=lam(d); vs=[v(P[n],p) for n in range(l,N,d)]; row.append((b,min(vs) if vs else None,len(vs)))
    print(f'    lane {p}: (power b, least valuation on the progression, terms):',row); RES[f'Q5 valuations {p}']=dict(recorded=row)
row=[(b,mn) for b,mn,_ in [(b,min(v(P[n],7) for n in range(lam(7**b),N,7**b)),0) for b in range(1,6)]]
ok=all(mn==b//2+1 for b,mn in row); rec('Q5 least valuation on 7^b equals floor(b/2)+1, b = 1..5',True,row,ok)
cfg=ct.Config(SCH+SEATS+(343,)); r1=r2=fl=0; split=[]
for n in range(lam(343),N,343):
    st=ct.State.ingest(cfg,P[n],'p',n); r=st.g.val; q,a=st.K_overlap(343); x=(r%343+189*q)%343
    r1+= st.lanes[7].val==0; r2+= x%49==0; 
    if x: fl+=1; split.append((n,r%343,q,x))
rec('Q5 sister 343: lane 7 reads 0, reading mod 49 is 0, failing terms',(58,58,26),(r1,r2,fl),(r1,r2,fl)==(58,58,26))
print('    first failing terms (n, r mod 343, q = K mod 49, X mod 343):',split[:4],'; M mod 343 =',M%343,'= 27 x 7')
ms=[m for m in range(0,N) if 343*m+243<N]; ok=all((P[343*m+243]//49-5*(P[7*m+5]//7))%7==0 for m in ms); rec('Q5 his record: p(343m+243)/49 = 5 p(7m+5)/7 (mod 7)',(len(ms),True),(len(ms),ok),ok)
for p,b in ((5,3),(11,2),(7,2)):
    d=p**b; l=lam(d); d0=p**(b-1); l0=lam(d0)
    rel={}
    for m in range(0,N):
        if d*m+l>=N: break
        A=P[d*m+l]//d % p; 
        rel.setdefault(m%p,set()).add(A)
    print(f'    lane {p}, depth {b}: next digit p({d}m+{l})/{d} mod {p} by m mod {p}:',{k:sorted(s) for k,s in sorted(rel.items())})
print('\n== Q6 lanes that carry no congruence')
tab={}
for q in (2,3,13,17,19,23,5,7,11):
    z=[sum(P[n]%q==0 for n in range(c,N,q))*1000//len(range(c,N,q)) for c in range(q)]; tab[q]=z
    print(f'    q {q}: zero per mille by class n mod q:',z)
none=[q for q in (2,3,13,17,19,23) if max(tab[q])==1000]; rec('Q6 no class at 1000 per mille for 2, 3, 13, 17, 19, 23',[],none,none==[])
allnz=all(any(P[n]%q for n in range(c,N,q)) for q in (2,3,13) for c in range(q)); rec('Q6 every class nonzero at least once (2, 3, 13)',True,allnz,allnz)
for a,c in ((5,4),(7,5),(11,6)):
    dist={q:[sum(P[n]%q==t for n in range(c,N,a)) for t in range(q)] for q in (2,3,13)}; print(f'    on the progression {a}n+{c}: counts of p mod 2, 3, 13 by residue:',dist)
    RES[f'Q6 dist {a}n+{c}']=dict(recorded=dist)
ok=all(all(x>0 for x in v_) for a,c in ((5,4),(7,5),(11,6)) for v_ in RES[f'Q6 dist {a}n+{c}']['recorded'].values()); rec('Q6 every residue of 2, 3, 13 appears on each congruence progression',True,ok,ok)
cls={m:[c for c in range(m) if all(P[n]%m==0 for n in range(c,min(N,12000),m))] for m in range(2,61)}
have=[m for m in cls if cls[m]]; rec('Q6 moduli m <= 60 with a class where m | p(mn+c), n < 12000',[5,7,11,25,35,49,55],have,have==[5,7,11,25,35,49,55]); print('    classes:',{m:cls[m] for m in have})
print('\n== Q7 controls that must fail')
ok=all(P[343*m+243]%343==0 for m in ms); rec('Q7 claim 343 | p(343m+243) for all m',False,ok,ok is False)
h=sum(P[n]%13==0 for n in range(6,2600,13)); print('    13 | p(13n+6), n < 2600: hits',h,'of',len(range(6,2600,13)),'(source: 21 of 200)'); RES['Q7 13']=dict(recorded=[h,len(range(6,2600,13))])
miss=[k for k,x in RES.items() if x.get('match') is False]; print('\npredictions met',sum(x.get('match') is True for x in RES.values()),'missed',len(miss),miss)
json.dump(RES,open(H+'/result.json','w'),indent=1,default=str)
