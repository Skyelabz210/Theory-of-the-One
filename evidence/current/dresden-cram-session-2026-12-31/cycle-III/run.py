"""Report mining experimental cycle III; exact integer arithmetic.
Reference CRAM snapshot unchanged. Output counts and boundary comparisons are test harness.
"""
from math import gcd, lcm, prod, comb, factorial
from itertools import combinations
from collections import Counter
from fractions import Fraction
from sympy import cyclotomic_poly, Symbol
from functools import lru_cache
from inputs.latest_contract import M,S6,Config,State,Reading,ContractViolation,sister_for,run_controls
from cram_phase import quotient_observation, normalized_signature

def check(cond, label):
    if not cond: raise AssertionError(label)

def config(label, sisters):
    c=Config(tuple(dict.fromkeys(sisters)))
    print("CONTROLS", label, c.sisters, run_controls(c), flush=True)
    return c

def refuses(f, expected):
    try: f()
    except ContractViolation as e:
        check(expected in str(e),str(e)); return
    raise AssertionError("expected refusal: "+expected)

def vp(n,p):
    assert n>0
    a=0
    while n%p==0: n//=p; a+=1
    return a

def odd_products():
    return sorted(prod(s) for k in range(1,6) for s in combinations(S6[1:],k))

def star(n): return 6*n*(n-1)+1

def pent(n): return n*(3*n-1)//2

def pent_read(st,n):
    # 2n read retains parity for even n too. For odd n this is not needed,
    # but one uniform declared query gives the same exact known-factor quotient.
    j=st.transduce(2*n)
    return pent(j)%n

Z=Symbol('z')
@lru_cache(None)
def cycl_taps(n):
    coeff=[int(z) for z in reversed(cyclotomic_poly(n,Z,polys=True).all_coeffs())]
    return len(coeff)-1,[(j,v) for j,v in enumerate(coeff[:-1]) if v]

def reduce_cycl(a,n):
    # Exact monic polynomial remainder from integer list, no complex approximation.
    degree,taps=cycl_taps(n)
    a=list(a)+[0]*max(0,degree-len(a))
    for i in range(len(a)-1,degree-1,-1):
        v=a[i]
        if v:
            for j,c in taps: a[i-degree+j]-=v*c
    return a[:degree]

def conv(a,b,n):
    c=[0]*n
    aa=[(i,v) for i,v in enumerate(a) if v]; bb=[(i,v) for i,v in enumerate(b) if v]
    for i,v in aa:
        for j,w in bb: c[(i+j)%n]+=v*w
    return c

def monomial(n,k,c):
    a=[0]*n; a[k%n]=c; return a

def gauss():
    ns=sorted(set([2,22,36,37,72,73,840,1331,1332,30030]+odd_products()))
    c=config("circle",[1365,22,8,9,37,72,73,1331,1332])
    total=0
    for n in ns:
        a=[0]*n; parity=[0]*n
        st=State.ingest(c,0,"circle",0)
        for i in range(n):
            r=st.transduce(n); check(r==i,"orbit")
            a[r*r%n]+=1
            parity[r*r%n]+=1 if st.transduce(2)==0 else -1
            st=st.step_add(1,i+1)
        check(st.transduce(n)==0,"closure")
        if n%2: target=monomial(n,0,n if n%4==1 else -n)
        elif n%4==2: target=monomial(n,0,0)
        else: target=monomial(n,n//4,2*n)
        check(reduce_cycl(conv(a,a,n),n)==reduce_cycl(target,n),"Gauss square "+str(n))
        if n%4==2:
            check(not any(reduce_cycl(a,n)),"even vanishing")
            check(reduce_cycl(conv(parity,parity,n),n)==reduce_cycl(monomial(n,0,2*n if (n//2)%4==1 else -2*n),n),"parity twist")
        total+=n
        print("GAUSS",n,"square", "0" if n%4==2 else (str(2*n)+"i" if n%4==0 else str(n if n%4==1 else -n)), "twisted square "+str(2*n if (n//2)%4==1 else -2*n) if n%4==2 else "",flush=True)
    # payload and shadow factorization in one ambient cyclotomic ring.
    n=15015; a=1365; b=11
    def embedded(m):
        v=[0]*n
        for r in range(m): v[(n//m)*(r*r%m)]+=1
        return v
    full=embedded(n); split=conv(embedded(a),embedded(b),n)
    check(reduce_cycl(full,n)==reduce_cycl(split,n),"payload x 11 exact factor")
    print("GAUSS PASS",len(ns),"rings",total,"live phase transitions","G(15015)=G(1365)*G(11) exactly",flush=True)

def pentagonal():
    ns=sorted(set(odd_products()+[8,9,24,36,72,73,121,169,840,1331,1332]))
    c=config("pentagonal",[M,16,18,24,36,72*2,73,121,169,840*2,1331,1332*2])
    tests=0
    for n in ns:
        st=State.ingest(c,0,"pentagon",0)
        sign=[0]*n; hits=[0]*n
        for j in range(2*n):
            r=pent_read(st,n)
            check(r==pent(j)%n,"pent index")
            check((24*r+1-(6*j-1)**2)%n==0,"square identity")
            hits[r]+=1; sign[r]+=1 if st.transduce(2)==0 else -1
            st=st.step_add(1,j+1)
        support={i for i,v in enumerate(hits) if v}
        # n odd: remove exactly its power of 3; modulo 3^a the map is a bijection.
        if n%2:
            d=3**vp(n,3); m=n//d
            expected={0} if m==1 else {((s*s-1)*pow(24,-1,m))%m for s in range(m)}
            check(support=={r for r in range(n) if r%m in expected},"composite support")
            check(not any(sign),"odd signed cancellation")
        # for even n the exact signed cancellation may fail; report actual.
        print("PENT",n,"support",len(support),"of",n,"hit_counts",dict(sorted(Counter(hits).items())),"signed_nonzero",sum(v!=0 for v in sign),flush=True)
        tests+=2*n
    print("PENT PASS",len(ns),"moduli",tests,"live steps",flush=True)

def stars():
    c=config("star roots",[M,11**4,13**3])
    for p in S6:
        maxdepth=4 if p==11 else 3 if p==13 else 1
        for a in range(1,maxdepth+1):
            m=p**a; st=State.ingest(c,0,"star",0); roots=[]
            for j in range(m):
                r=st.transduce(m)
                if star(r)%m==0: roots.append(r)
                st=st.step_add(1,j+1)
            check(len(roots)==(2 if p in (11,13) else 0),"star roots")
            print("STAR",p,a,roots,flush=True)
    print("STAR PASS")

def hidden_beats():
    B=9565920; H=lcm(M,B,1332,37)
    # 1331 covers all p*121 for p in S6 without joining separate classes.
    c=config("hidden beats",[M,21024,1331,1332,37])
    pairs=list(combinations(S6,2))
    for p in S6:
        check(c.readable(p*121),"beat coverage")
    st=State.ingest(c,-119,"hidden",0)
    def fixed(st):
        return (st.g.val,st.sheet11(),normalized_signature(st),st.transduce(36),st.transduce(37),st.transduce(1332))
    def beats(st,mod):
        return tuple((quotient_observation(st,p,mod)-quotient_observation(st,q,mod))%mod for p,q in pairs)
    f0=fixed(st); s0=st.transduce(1331); phases=[set() for _ in pairs]
    b0=beats(st,121)
    for i in range(121):
        check(fixed(st)==f0,"visible phase moved")
        check(st.transduce(1331)==(s0+i*H)%1331,"cubic")
        bb=beats(st,121)
        for j,(p,q) in enumerate(pairs):
            delta=H//p-H//q
            check(bb[j]==(b0[j]+i*delta)%121,"beat delta")
            phases[j].add(bb[j])
            if gcd(delta,121)==1:
                check((bb[j]-b0[j])*pow(delta,-1,121)%121==i,"read hidden count")
        st=st.step_add(H,i+1)
    check(fixed(st)==f0 and beats(st,121)==b0 and st.transduce(1331)==s0,"loop")
    for j,(p,q) in enumerate(pairs):
        order=121//gcd(H//p-H//q,121)
        check(len(phases[j])==order,"beat orbit")
        print("BEAT",p,q,"delta",(H//p-H//q)%121,"period",order)
    for i in range(121): st=st.step_add(-H,122+i)
    check(st.boundary_X()==-119,"reverse")
    print("HIDDEN PASS",H,"shadow delta",H%1331,"121 forward and reverse")
    # N2: cyclic translation on the 17 extension, not a claim about the Hamiltonian.
    c=config("ring extension",[1365,22,17])
    st=State.ingest(c,0,"ring",0); phases=set()
    for i in range(17):
        check(st.g.val==0 and st.transduce(1365)==0 and st.transduce(22)==0,"basis changed")
        phases.add(st.transduce(510510))
        st=st.step_add(M,i+1)
    check(len(phases)==17 and st.transduce(510510)==0,"ring phase orbit")
    print("RING PASS 17 distinct lifted phases under +30030; basis fixed",flush=True)

def public_rung(bound):
    P=M
    while bound//P>=P//2: P*=P+1
    return P

def bind_computed(cfg, fn, bound, source, event):
    """Build all readings independently using the same ring formula. No X formed."""
    P=public_rung(bound)
    def r(m): return Reading(m,fn(m),source,event)
    st=State(cfg,{p:r(p) for p in S6},r(M),{m:r(m) for m in cfg.sisters},
             r(M+1),r(M-1),source,event,() if P==M else tuple(r(m) for m in (P,P+1,P-1)))
    st.admit();return st

def factorial_recovery():
    # 72 and its neighbor 73; 36*37-1=1331; 260 and 819 supply phase context.
    c=config("FD Dresden",[260,819,72,73,1331,13,1332])
    sparse=config("FD prior order57",[1166,46410])
    check(not sparse.readable(840),"old sisters wrongly cover mock level")
    refuses(lambda:State.ingest(sparse,7,"coverage",0).transduce(840),"readability")
    check(c.readable(840) and sister_for(840)==8,"72 must cover level 840")
    # A single 8 sister, not the old 53/17 sisters, suffices.
    for b in (24,60,120,168,840):
        print("LEVEL",b,"h",b//gcd(M,b),"old",sparse.covering(b),"Dresden",c.covering(b),"minimal",sister_for(b))
    # Route H direct via recurrence; FD direct per modulus; exact division only
    # by p^v after transduction, then invert the remaining public unit.
    maxn=60; maxk=40
    S=[[0]*(maxk+1) for _ in range(maxn+1)]; S[0][0]=1
    for n in range(1,maxn+1):
        for k in range(1,min(n,maxk)+1): S[n][k]=(S[n-1][k-1]+k*S[n-1][k])
    # Independently compute route H as a modular recurrence, not reduce the oracle.
    cache={}
    def h_table(m):
        if m not in cache:
            s=[[0]*(maxk+1) for _ in range(maxn+1)];s[0][0]=1%m
            for n in range(1,maxn+1):
                for k in range(1,min(n,maxk)+1):
                    s[n][k]=(s[n-1][k-1]+k*s[n-1][k])%m
            cache[m]=s
        return cache[m]
    recovered=Counter(); refused=Counter(); nativezero=Counter(); witness={}
    for k in range(1,maxk+1):
        f=factorial(k); weights=[(-1)**(k-j)*comb(k,j) for j in range(k+1)]
        for n in range(k,maxn+1):
            def fd(m): return sum(w*pow(j,n,m) for j,w in enumerate(weights))%m
            bound=(2**k)*(k**n)
            d=bind_computed(c,fd,bound,"FD-D",(n,k))
            h=bind_computed(c,lambda m:h_table(m)[n][k],k**n,"H-S",(n,k))
            check(h.boundary_X()==S[n][k] and d.boundary_X()==f*S[n][k],"oracle")
            for p in S6:
                v=vp(f,p)
                if v:
                    check(d.transduce(p)==0,"FD collapse")
                    nativezero[p]+=1
                # Test both one and two output digits when covered.
                for e in (1,2):
                    b=p**(v+e)
                    if not c.readable(b):
                        refuses(lambda:d.transduce(b),"readability");refused[p,e]+=1
                        continue
                    r=d.transduce(b)
                    check(r%p**v==0,"exact divide")
                    target=p**e
                    y=(r//p**v)*pow(f//p**v,-1,target)%target
                    check(y==h.transduce(target)==S[n][k]%target,"FD recovery")
                    recovered[p,e]+=1
                    if v and y: witness.setdefault((p,e),(n,k,y,b))
    for p in S6:
        depth=max(a for a in range(1,12) if c.readable(p**a))
        print("FD",p,"depth",depth,"collapse",nativezero[p],"recover e1,e2",recovered[p,1],recovered[p,2],"refused",refused[p,1],refused[p,2],"witnesses",witness.get((p,1)),witness.get((p,2)))
    print("FD PASS","pairs",sum(maxn-k+1 for k in range(1,maxk+1)),"recoveries",sum(recovered.values()),"refusals",sum(refused.values()),flush=True)

def partitions():
    c=config("partition",[M,8,9,1331,169,25,49])
    N=1200
    terms=sorted((pent(k),(-1)**(k%2+1)) for k in range(-N,N+1) if k and pent(k)<=N)
    mods=tuple(dict.fromkeys([*S6,M,*c.sisters,M+1,M-1]))
    # Independent ring recurrence.
    def euler(m):
        P=[0]*(N+1); P[0]=1
        for n in range(1,N+1):
            P[n]=sum(w*P[n-r] for r,w in terms if r<=n)%m
        return P
    lanes={m:euler(m) for m in mods}
    # Boundary-only independent unrestricted partition count via generating product.
    oracle=[0]*(N+1);oracle[0]=1
    for k in range(1,N+1):
        for n in range(k,N+1):oracle[n]+=oracle[n-k]
    checks=0
    for n,v in enumerate(oracle):
        st=State.ingest(c,v,"partition-oracle",n)
        for m in mods:
            check(st.transduce(m)==lanes[m][n],"partition recurrence")
            checks+=1
    for p in (5,7,11,13):
        zeros=[r for r in range(p) if all(lanes[p][n]==0 for n in range(r,N+1,p))]
        print("PARTITION",p,"unbroken zero classes",zeros)
    check(all(lanes[5][n]==0 for n in range(4,N+1,5)),"5")
    check(all(lanes[7][n]==0 for n in range(5,N+1,7)),"7")
    check(all(lanes[11][n]==0 for n in range(6,N+1,11)),"11")
    print("PARTITION PASS",N+1,"coefficients",checks,"lane/sister oracle comparisons",flush=True)

def holte_and_saturation():
    # Classical four-addend carry chain from digit count, independent exact arithmetic.
    def cdf(x,b):
        if x<0:return 0
        return sum((-1)**k*comb(4,k)*comb(x-k*b+4,4) for k in range(5) if x>=k*b)
    w=(1,11,11,1);b=M
    A=[[cdf((j+1)*b-i-1,b)-cdf(j*b-i-1,b) for j in range(4)] for i in range(4)]
    for row in A:check(sum(row)==b**4,"transition norm")
    for j in range(4):check(sum(w[i]*A[i][j] for i in range(4))==w[j]*b**4,"stationarity")
    J={(i,j):Fraction(w[i]*A[i][j]-w[j]*A[j][i],24*b**4) for i in range(4) for j in range(i+1,4)}
    print("HOLTE",J,"target",Fraction(b*b-1,144*b**3),flush=True)
    # Rigorous finite-horizon meaning: primes up to cutoff, only units of modulus.
    N=470000; sieve=bytearray(b"\x01")*(N+1);sieve[0:2]=b"\x00\x00"
    for p in range(2,N+1):
        if p*p>N:break
        if sieve[p]:sieve[p*p:N+1:p]=b"\x00"*((N-p*p)//p+1)
    primes=[p for p in range(2,N+1) if sieve[p]]
    rows={}
    for k in range(1,7):
        for ps in combinations(S6,k):
            m=prod(ps);phi=prod(p-1 for p in ps);seen=set();fill=None;n100=0
            for p in primes:
                if p in ps:continue
                seen.add(p%m)
                if p<=100000:n100=len(seen)
                if len(seen)==phi and fill is None:fill=p
            rows[ps]=(len(seen),phi,fill,n100)
    for ps in [(2,3,5,7,11),(3,7,11,13),S6,(5,7,11,13)]:
        print("SAT",ps,rows[ps])
    # Prime 2 IS a unit modulo odd products, and can affect early fill (counterexamples).
    diff=[]
    for ps,r in rows.items():
        if 2 not in ps:
            other=rows[(2,)+ps]
            if r[2]!=other[2]:diff.append((ps,r[2],other[2]))
    print("SAT fill differences when adding lane 2",diff)
    # all-odd prime comparison isolates the parity effect correctly.
    print("SAT PASS",len(primes),"primes",len(rows),"subsets")
    print("B12",Fraction(-691,2730)+sum((Fraction(1,p) for p in S6 if 12%(p-1)==0),Fraction(0)))
    print("B12 excluded",[p for p in S6 if 12%(p-1)],"other Bernoulli degrees excluding only 11",[k for k in range(2,121,2) if [p for p in S6 if k%(p-1)]==[11]])

if __name__=="__main__":
    import sys
    jobs=(gauss,pentagonal,stars,hidden_beats,factorial_recovery,partitions,holte_and_saturation)
    for f in jobs:
        if len(sys.argv)==1 or f.__name__ in sys.argv[1:]:f()
