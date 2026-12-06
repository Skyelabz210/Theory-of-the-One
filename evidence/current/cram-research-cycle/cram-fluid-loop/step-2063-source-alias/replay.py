import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from chart import Chart, P, full, vp, update
def lane(chart, cap, w):
    charts = {}
    q = chart(cap,4)
    while q.t <= 2062:
        t=q.t
        if t>=1:
            d,j=full(q.x)
            r=[vp(v+10000*P**q.e,cap) for v in d]
            s=[vp(v,cap) for v in j]
            B=max([0]+[x-2*y for x,y in zip(r,s)])
            L=max([0]+[2*(x-y)-B for x,y in zip(r,s)])
            charts[t]=(q.x[:],q.e,q.a,q.basis[:],r,s,B,L)
        q.advance()
    assert q.a==w-1
    def direct(x,start,width):
        for t in range(start,2063):
            center,e,a,cs,*_=charts[t]
            assert width>=a+4, (t,width,a)
            v=[(xi-ci)%P**(a+4) for xi,ci in zip(x,center)]
            assert all(vi%P**a==0 for vi in v), ('base',t)
            u=[vi//P**a for vi in v]
            sm=P**4
            for c in cs:
                i=min(range(4),key=lambda i:vp(c[i],4)); v=vp(c[i],4); unit=P**v
                assert u[i]%unit==0 and c[i]==unit, ('pivot',t,u,c,i)
                coeff=u[i]//unit
                u=[(z-coeff*y)%sm for z,y in zip(u,c)]
            assert not any(u), ('shape',t,u)
            if t==2062: selector=x[0]
            _,e,_,_,r,s,B,L=charts[t]
            d,j=full(x)
            R=[v+10000*P**e for v in d]
            assert [vp(v,width) for v in R]==r, ('r',t)
            assert [vp(v,width) for v in j]==s, ('s',t)
            width-=L
            m=P**width
            g=[]
            for i in range(3):
                N=P**B*j[i]**2
                f=P**r[i]
                assert N%f==0
                g.append(N//f*pow(2*(R[i]//f),-1,m)%m)
            U,V,W=g
            d0,d1,d2=d
            j0,j1,j2=j
            h,k=pow(2,-1,m),pow(6,-1,m)
            b=P**B
            x=[v%m for v in [b*h*(d0+j2-j1)+V+W-2*U,
                             b*h*(d1+j0-j2)+U+W-2*V,
                             b*(k*(d2-d1)-h*j0)+W-V,
                             b*(k*(d0-d2)-h*j1)+U-W]]
        return selector, x + [U-W, V-W]

    start=1
    W=max(w+1,charts[2062][2]+4)+sum(charts[t][-1] for t in range(start,2062))
    m=P**W
    def first(x):
        d,j=full(x)
        return update(d,j,[0]*3,1,m)
    h=P**cap*pow(1+P**W,-1,m)%m
    assert h==P**cap
    direct0,out0=direct(first([1,-1,0,0]),start,W)
    direct1,out1=direct(first([1+h,-1,0,0]),start,W)
    dx=(direct1-direct0)%P**(w+1)
    diffs=[(y-x)%P**w for x,y in zip(out0,out1)]
    assert all(d%P**(w-1)==0 for d in diffs)
    leading=[d//P**(w-1) for d in diffs]
    assert leading==[4,9,0,9,9,0]
    assert dx and dx%P**w==0
    print(json.dumps(dict(cap=cap,target=w,witness_start=0,witness_end=2062,verified_memberships=2*2062,initial_witness_budget=W,separating_digit=dx//P**w,output_2063_difference=leading)),flush=True)
for cap,w in [(252,6),(390,144)]:
    lane(Chart,cap,w)
