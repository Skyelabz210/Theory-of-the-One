"""Exact pentagonal/chirp and mock parity-locus cross test."""
from run import *

def unsigned_chirp():
    ns=sorted(set(odd_products()+[9,37,73,121,169,1331]))
    c=config("pentagonal chirp",[M,9,37,73,121,169,1331])
    count=0
    for n in ns:
        st=State.ingest(c,0,"pentagonal-chirp",0)
        a=[0]*n
        for j in range(n):
            a[pent_read(st,n)]+=1
            st=st.step_add(1,j+1)
        if n%3==0:
            check(not any(reduce_cycl(a,n)),"3-adic extinction")
            print("PENT CHIRP",n,"vanishes")
        else:
            phase=-pow(12,-1,n)%n
            target=monomial(n,phase,n if n%4==1 else -n)
            check(reduce_cycl(conv(a,a,n),n)==reduce_cycl(target,n),"phase-twisted Gauss square")
            print("PENT CHIRP",n,"square",n if n%4==1 else -n,"phase exponent",phase)
        count+=n
    print("PENT CHIRP PASS",len(ns),count,"live states")

def mock_locus():
    # The equality of the two counts 1512 does not establish equality of supports.
    # Enumerate the seventh-order parity-locus indices exactly through CRAM.
    n=15015; N=4000000
    c=config("mock locus",[M])
    P={pent(k)%n for k in range(n)}
    QR={x*x%n for x in range(n)}
    check(len(P)==1512,"pentagonal class count")
    st=State.ingest(c,0,"mock-index",0)
    possible={v:set() for v in (1,-3,9)}
    for j in range(n):
        r=st.transduce(n)
        for v in possible:
            if (28*r+v)%n in QR:possible[v].add(r)
        st=st.step_add(1,j+1)
    for v,A in possible.items():
        # Exact integer square index at boundary, separate source.
        B=set();counter=0;k=0
        while k*k<=28*N+v:
            delta=k*k-v
            if delta>=0 and delta%28==0:
                t=delta//28
                assert t<=N
                s=State.ingest(c,t,"square-index",(v,k))
                r=s.transduce(n);check(r in A,"square outside local screen")
                B.add(r);counter+=1
            k+=1
        print("MOCK",v,"local candidates",len(A),"exact squares",counter,"distinct observed indices",len(B),"overlap of local support with pentagonal",len(A&P),"overlap of observed residues with pentagonal",len(B&P))
        check(counter==1512,"prior parity count")
        check(A!=P,"not an equal support")
    print("MOCK LOCUS PASS")

if __name__=="__main__":
    unsigned_chirp();mock_locus()
