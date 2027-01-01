# Ramanujan's partition moduli (P25, 1919: delta = 5^a 7^b 11^c, 24*lam = 1 mod delta)
# read against the do-not list gates. Exact integers only. p(n) reduced mod L once.
N=20000
L=5**5*7**4*11**3*2*3*13*17*19*23
p=[0]*N; p[0]=1
for n in range(1,N):
    s=0;k=1
    while True:
        g1=k*(3*k-1)//2
        if g1>n: break
        sg=1 if k%2 else -1
        s+=sg*p[n-g1]
        g2=k*(3*k+1)//2
        if g2<=n: s+=sg*p[n-g2]
        k+=1
    p[n]=s%L
def cls(d): return pow(24,-1,d)
print("A. composites of distinct atoms: his congruence read lane by lane")
for d,lanes in [(35,(5,7)),(55,(5,11)),(77,(7,11)),(385,(5,7,11))]:
    lam=cls(d); ns=range(lam,N,d)
    comp=sum(p[n]%d==0 for n in ns); lw=sum(all(p[n]%q==0 for q in lanes) for n in ns)
    print(f"  delta {d}: class {lam} mod {d}; zero mod {d}: {comp}/{len(ns)}; every lane {lanes} zero: {lw}/{len(ns)}; same terms: {all((p[n]%d==0)==all(p[n]%q==0 for q in lanes) for n in ns)}")
print("B. prime-power ladder: terms that hold, and the failing readings in their own tray")
for q,top in [(5,5),(7,4),(11,3)]:
    for e in range(1,top+1):
        d=q**e; lam=cls(d); ns=list(range(lam,N,d))
        bad=[n for n in ns if p[n]%d]
        nil=[n for n in bad if pow(p[n]%d,e,d)==0]
        unit=[n for n in bad if (p[n]%d)%q]
        v=[]
        for n in ns:
            x=p[n]%d; t=0
            while t<e and x%q==0: x//=q; t+=1
            v.append(t)
        ex=f"; first failing n {bad[0]}: p mod {d} = {p[bad[0]]%d}" if bad else ""
        print(f"  {q}^{e}={d}: holds {len(ns)-len(bad)}/{len(ns)}; failing {len(bad)}, nonzero readings that power to 0 in the tray {len(nil)}/{len(bad)}, units {len(unit)}; least power of {q} dividing p: {min(v)}{ex}")
print("C. mixed composite carrying 7^3")
for d in (5*343,11*343,5*7*11*49):
    lam=cls(d); ns=range(lam,N,d)
    print(f"  delta {d}: holds {sum(p[n]%d==0 for n in ns)}/{len(ns)}")
print("D. his 'no other primes': classes c mod q where q | p(qn+c) for every n < 5000")
for q in (2,3,5,7,11,13,17,19,23):
    hits=[c for c in range(q) if all(p[n]%q==0 for n in range(c,5000,q))]
    print(f"  q={q}: {hits}")
