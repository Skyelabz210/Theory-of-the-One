"""New dual-shadow test from the 36/37 seam and lifted star root separation."""
from run import *

def test():
    d=36; assert d*(d+1)-1==11**3
    assert 3*d*d-1==23*13**2
    assert (2*d+1)**2-4*11**3==5 # identity given d*(d+1)-1, not an independent relation
    c=config("dual shadows",[M,21024,1331,1332,37,169,23])
    # Root of 3d^2 = 1 gives the spacing of the two lifted star-zero residues.
    a=((1-d)*pow(2,-1,169))%169;b=((1+d)*pow(2,-1,169))%169
    st=State.ingest(c,a,"star13 lifted",0)
    check(star(st.transduce(169))%169==0,"root a")
    st=st.step_add(d,1)
    check(st.transduce(169)==b and star(st.transduce(169))%169==0,"root b")
    for v in (-1,1):
        check(star(st.step_add(v,2).transduce(169))%169!=0,"root negative control")
    st=st.step_add(-d,3);check(st.transduce(169)==a,"inverse")
    print("SEAM root pair",a,b,"separation",d,"star values",star(a),star(b),"relation",3*d*d-1)

    H=lcm(M,9565920,1332,37)
    # Keep the newly declared 23 source observation fixed as well.
    H=lcm(H,23)
    A=13*H; B=121*H
    print("DUAL fixed step H",H,"axis11",A,"axis13",B)
    check(vp(A,11)==1 and A%169==0,"11 axis")
    check(B%1331==0 and vp(B,13)==1,"13 axis")
    st=State.ingest(c,-119,"dual motion",0)
    def visible(s):
        return (s.g.val,s.sheet11(),normalized_signature(s),s.transduce(1332),s.transduce(36),s.transduce(37),s.transduce(23))
    fixed=visible(st);cal11=st.transduce(1331);cal13=st.transduce(169)
    def read_counts(s):
        u=(s.transduce(1331)-cal11)%1331;v=(s.transduce(169)-cal13)%169
        check(u%11==0 and v%13==0,"calibration class")
        return ((u//11)*pow(A//11,-1,121)%121,(v//13)*pow(B//13,-1,13)%13)
    visited=set(); t=0
    for j in range(13):
        for i in range(121):
            check(visible(st)==fixed,"visible changed")
            check(read_counts(st)==(i,j),"dual read")
            visited.add((st.transduce(1331),st.transduce(169)))
            t+=1;st=st.step_add(A,t)
        t+=1;st=st.step_add(B,t)
    check(len(visited)==1573 and read_counts(st)==(0,0),"joint phase closure")
    # Inverse every step, no simultaneous state reconstruction.
    for j in range(13):
        t+=1;st=st.step_add(-B,t)
        for i in range(121):
            t+=1;st=st.step_add(-A,t)
    check(st.boundary_X()==-119,"inverse")
    # Commutator from arbitrary signed origin: +A,+B,-A,-B.
    for x in (-10**30-7,0,10**30+9):
        s=State.ingest(c,x,"commutator",0)
        for i,v in enumerate((A,B,-A,-B)):s=s.step_add(v,i+1)
        check(s.boundary_X()==x,"commutator")
    print("DUAL PASS",len(visited),"distinct shadow cells","transitions",t,"+ 12 commutator checks",flush=True)
    # Calibration: not just that d=36 is a solution; count simultaneous modular solutions in a declared finite horizon.
    candidates=[x for x in range(1,10001) if (x*(x+1)-1)%1331==0 and (3*x*x-1)%169==0]
    print("SEAM bounded search 1..10000",candidates)

if __name__=="__main__":test()
