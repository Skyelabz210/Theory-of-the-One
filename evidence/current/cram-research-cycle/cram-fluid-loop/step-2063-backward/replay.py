import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from chart import Chart, P, full, vp
def lane(chart, cap, w):
    charts = {}
    q = chart(cap,4)
    while q.t <= 2062:
        t=q.t
        if t>=2017:
            d,j=full(q.x)
            r=[vp(v+10000*P**q.e,cap) for v in d]
            s=[vp(v,cap) for v in j]
            B=max([0]+[x-2*y for x,y in zip(r,s)])
            L=max([0]+[2*(x-y)-B for x,y in zip(r,s)])
            charts[t]=(q.x[:],q.e,q.a,q.basis[:],r,s,B,L)
        q.advance()
    assert q.a==w-1
    def direct(x,start,width):
        for t in range(start,2062):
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
        return x[0]
    rows=[]
    for t in range(2017,2063):
        W=w+1+sum(charts[k][-1] for k in range(t,2062))
        if W>cap: continue
        x,e,a,b,*_=charts[t]
        direct0=direct([v%P**W for v in x],t,W)
        for k,delta in enumerate(b):
            try:
                direct1=direct([(v+P**a*z)%P**W for v,z in zip(x,delta)],t,W)
            except AssertionError:
                continue
            dx=(direct1-direct0)%P**(w+1)
            if dx and dx%P**w==0:
                rows.append([t,a,W,k,dx//P**w])
                break
    return rows
for cap,w in [(252,6),(390,144)]:
    found=lane(Chart,cap,w)
    assert len(found)==46
    print(json.dumps(dict(cap=cap,target=w,witnesses=found)),flush=True)
