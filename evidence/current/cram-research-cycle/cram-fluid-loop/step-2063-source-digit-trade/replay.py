import sys
from pathlib import Path
from hashlib import sha256
if __name__=='__main__' and 'Chart' not in globals():
    sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
    from chart import Chart, P, full, vp, update
import json

def pack(c, cWidth):
    D=6*c.cap+16*c.k
    assert cWidth==((P**D-1).bit_length()+7)//8
    v = [(z,c.cap) for z in (*c.x,*c.contrast)]
    v += [(z,c.k) for a in c.basis for z in a]
    v += [(0,c.k)]*(16-4*len(c.basis))
    packed = 0
    for z,k in v:
        assert 0 <= z < P**k
        packed = packed*P**k+z
    return packed.to_bytes(cWidth,"big")

def reload(c, packed, rank):
    n=int.from_bytes(packed,'big')
    vv=[]
    for k in reversed([c.cap]*6+[c.k]*16):
        n,z=divmod(n,P**k)
        vv.append(z)
    assert n==0
    vv=vv[::-1]
    c.x=vv[:4]
    c.contrast=tuple(vv[4:6])
    c.basis=[vv[6+4*j:10+4*j] for j in range(rank)]
    return c

def advance_direct(x,e,width,first=False):
    # Fixed known source and modular referee, independent of the uncertainty chart.
    d,j=full(x)
    rho=[z+10_000*P**e for z in d]
    r=[vp(z,width) for z in rho]
    s=[vp(z,width) for z in j]
    assert max(r)<width
    beta=0 if first else max(0,*(R-2*S for R,S in zip(r,s)))
    loss=0 if first else max(0,*(2*R-beta for R in r))
    width-=loss
    assert width>0,(r,s,beta,width)
    m=P**width
    bump=P**beta
    g=[0]*3 if first else [
        (bump*J*J//P**R)*pow(2*(D//P**R),-1,m)%m
        for R,J,D in zip(r,j,rho)]
    assert first or all(bump*J*J%P**R==0 for R,J in zip(r,j))
    # Write the recurrence directly, with a separately arranged component map.
    h=pow(2,-1,m)
    k=pow(6,-1,m)
    U,V,W=g
    A,B,C=d
    I,J,K=j
    y=[bump*h*(A+K-J)+W+V-2*U,
       bump*h*(B+I-K)+U+W-2*V,
       bump*k*(C-B)-bump*h*I+W-V,
       bump*k*(A-C)-bump*h*J+U-W]
    return [z%m for z in y], (U-W,V-W), e+beta, width, (r,s,beta,loss)

def alias(x,e,a,basis,cap,target):
    width=min(cap,a+6)
    c0,pressure0,e0,_,tags0=advance_direct(x,e,width)
    m=P**target
    b=P**(target-1)
    for i,g in enumerate(basis):
        z=[u+P**a*v for u,v in zip(x,g)]
        c1,pressure1,e1,_,tags1=advance_direct(z,e,width)
        assert tags0==tags1 and e0==e1
        diff=[(v-u)%m for u,v in zip(c0+list(pressure0),c1+list(pressure1))]
        if any(diff):
            assert all(v%b==0 for v in diff)
            return [i,a, [v//b for v in diff],tags0]
    return None

def replay(cap,target,aDigit,shape,widen,reference):
    c=Chart(cap+widen,shape)
    c.x[0]+=(aDigit*P**cap)
    assert aDigit==0 or widen==1
    score=6*c.cap+16*shape
    payload=((P**score-1).bit_length()+7)//8
    m=P**target
    b=P**(target-1)
    packed_checks=0
    obs_checks=0
    cmp_checks=0
    hashes=[]
    X=[c.x[0],-1,0,0]; E=0; W=1100
    for t in range(2400):
        old=(c.x[:],c.e,c.a,c.basis[:])
        oldc=(c.x[:],c.contrast,c.basis[:])
        packed=pack(c,payload)
        reload(c,packed,len(c.basis))
        assert oldc==(c.x,c.contrast,c.basis)
        packed_checks+=1
        try: c.advance()
        except ArithmeticError as err: raise AssertionError((cap,target,t,err))
        if c.a<target or c.contrast_depth<target:
            refused=c.t
            witness=alias(*old,c.cap,target)
            assert witness is not None,(cap,target,t,aDigit)
            break
        out=[z%m for z in c.x]+[z%m for z in c.contrast]
        if reference:
            X,Pres,E,W,tags=advance_direct(X,E,W,first=t==0)
            assert out==[z%m for z in X+list(Pres)] and c.e==E
            cmp_checks+=7
        if c.t in [2050,2053,2062,2063,2075]:
            hashes.append([c.t,c.a,c.e,sha256(','.join(map(str,out)).encode()).hexdigest()[:16]])
        if c.t==2063: out2063=out
    out={"cap":cap,"target":target,"shape":shape,"widen":widen,"digit":aDigit,"packedBytes":payload,"packedChecks":packed_checks,"independentChecks":cmp_checks,"refusal":refused,"depth":c.a,"scale":c.e,"alias":witness,"checkpoints":hashes}
    return out,(out2063 if refused>2063 else None)
if __name__=='__main__':
    for cap,w in [(252,6),(390,144)]:
        base,_=replay(cap,w,0,4,0,True)
        control,_=replay(cap,w,0,3,0,False)
        wide4,_=replay(cap,w,0,4,1,False)
        tuned,v0=replay(cap,w,0,3,1,True)
        assert (base["refusal"],control["refusal"],wide4["refusal"],tuned["refusal"])==(2063,2063,2076,2076)
        print(json.dumps([base,control,wide4,tuned]),flush=True)
        limbs=[]
        for d in range(11):
            s,v=replay(cap,w,d,3,1,False)
            m=P**w;b=P**(w-1)
            delta=[(i-j)%m for i,j in zip(v,v0)]
            assert all(z%b==0 for z in delta)
            assert [z//b for z in delta]==[(d*z)%11 for z in [4,9,0,9,9,0]]
            limbs.append([d,s["refusal"],[z//b for z in delta]])
        print(json.dumps(limbs),flush=True)

