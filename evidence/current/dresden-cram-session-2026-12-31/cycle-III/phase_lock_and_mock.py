"""PhaseLock22 winding and the order-7 cone closure."""
from math import isqrt
from run import *

def test():
    c=config("PhaseLock22 and order7",[1365,22])
    P=1365;A=22; assert P%A==1
    checks=0
    for start in (-10**30-3,-1366,-1,0,1364,10**30+7):
        st=State.ingest(c,start,"payload",0)
        primary=st.transduce(P)
        seen=set()
        for i in range(A):
            a=st.transduce(A)
            k=(a-primary)%A
            check(st.transduce(P)==primary,"payload moving")
            check(k==(start//P+i)%A,"winding difference")
            check(k==quotient_observation(st,P,A),"direct read")
            seen.add((st.transduce(2),st.transduce(11)));checks+=1
            st=st.step_add(P,i+1)
        check(len(seen)==22 and st.g.val==start%M,"22 closure")
        for i in range(A):st=st.step_add(-P,A+i+1)
        check(st.boundary_X()==start,"inverse")
    print("PHASELOCK22 PASS",checks,"reads 22 parity-shadow tuple phases per origin")
    def prime(n):return n>=2 and not any(n%p==0 for p in range(2,isqrt(n)+1))
    def leg(a,p):
        r=a%p
        return 0 if r==0 else (1 if r in {k*k%p for k in range(1,p)} else -1)
    split=[p for p in range(3,400) if prime(p) and leg(7,p)==1]
    rows=[]
    for ell in split:
        reps=[]
        for y in range(1,ell+1):
            s=ell*ell+7*y*y;x=isqrt(s)
            if x*x==s and x>7*y:
                reps.append((x,y))
        check(len(reps)<=1,"more than one conjugate pair")
        st=State.ingest(c,ell,"split prime",ell)
        chi=leg(st.transduce(7),7)
        if reps:
            x,y=reps[0];sx=State.ingest(c,x,"cone X",ell);sy=State.ingest(c,y,"cone y",ell)
            kappa=(1 if sy.transduce(2)==0 else -1)*leg(sx.transduce(7),7)
            rows.append((ell,x,y,chi,kappa,chi+2*kappa))
    check(len(split)==36 and [r[0] for r in rows]==[31,109,167,251,283,317],"split prime correction set")
    print("ORDER7 PASS",len(split),"split primes; nonzero closure rows",rows)
    print("PRIMORIAL+1",[(p,prod(S6[:i+1])+1,prime(prod(S6[:i+1])+1)) for i,p in enumerate(S6)])
if __name__=="__main__":test()
