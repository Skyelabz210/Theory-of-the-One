"""Fixed-capacity residue chart for the balanced three-plane pulse. No trace input."""
import argparse
import json

import os
P = int(os.environ.get('CRAM_P', '11'))
BACK = int(os.environ.get('CRAM_BASE', '10000'))
AXES = [[int(i == j) for i in range(4)] for j in range(4)]


def vp(x, limit):
    if not x:
        return limit
    n = 0
    while x % P == 0 and n < limit:
        n += 1
        x //= P
    return n


def full(x):
    d, e, j, k = x
    return [d, e, -d-e], [j, k, -j-k]


def update(d, j, flux, bump, mod):
    half, sixth = pow(2, -1, mod), pow(6, -1, mod)
    den, mom = [], []
    for i in (0, 1):
        l, r = (i-1)%3, (i+1)%3
        den.append((bump*(d[i]+j[l]-j[r])*half + flux[l]+flux[r]-2*flux[i]) % mod)
        mom.append((bump*((d[l]-d[r])*sixth-j[i]*half)+flux[l]-flux[r]) % mod)
    return den+mom


def columns(gens, modulus, digits):
    """Column elimination over Z/11^digits; row coordinates keep their meaning."""
    gens = [[v % modulus for v in col] for col in gens]
    basis = []
    while gens:
        k, i = min(((k,i) for k in range(len(gens)) for i in range(4)),
                   key=lambda ki: vp(gens[ki[0]][ki[1]], digits))
        g=gens.pop(k)
        v=vp(g[i],digits)
        if v == digits:
            break
        h=P**v
        unit=pow(g[i]//h,-1,modulus)
        g=[x*unit % modulus for x in g]
        basis.append(g)
        new=[]
        for z in gens:
            assert z[i] % h == 0
            coeff=z[i]//h
            new.append([(x-coeff*y)%modulus for x,y in zip(z,g)])
        gens=new
    assert len(basis)<=4
    return basis


class Chart:
    def __init__(self, cap, shape, seed=(1, -1, 0, 0)):
        if cap < shape+4 or shape < 1 or cap>4096:
            raise ValueError("capacity must admit the shape guard (maximum 4096)")
        self.cap, self.k, self.mod = cap, shape, P**cap
        self.e, self.t = 0, 0
        d0, d1, j0, j1 = seed
        if any(BACK + d == 0 for d in (d0, d1, -d0-d1)):
            raise ValueError('initial physical density is zero')
        self.initial_rest = j0 == 0 and j1 == 0
        self.x = [v % self.mod for v in seed]
        self.a, self.basis = cap, AXES
        self.contrast=(0,0)
        self.contrast_depth=cap
        self.last_beta=0

    def advance(self):
        if self.t>=65535:
            raise ArithmeticError("step tag exhausted")
        d,j=full(self.x)
        if self.t==0 and self.initial_rest:
            # Exact seed J=0 at all sites. All nonlinear pressures vanish.
            self.x=update(d,j,[0]*3,1,self.mod)
            self.t=1
            return
        cap,k,a=self.cap,self.k,self.a
        ring=self.mod
        background=0 if self.e>=cap else BACK*P**self.e
        rho=[(background+x)%ring for x in d]
        jr=[x%ring for x in j]
        r=[vp(x,cap) for x in rho]
        s=[vp(x,cap) for x in jr]
        if max(r)>=a:
            raise ArithmeticError("valuation unresolved")
        beta=max([0]+[v-2*u for v,u in zip(r,s)])
        if self.e+beta>65535:
            raise ArithmeticError("scale tag exhausted")
        loss=max([0]+[2*(v-u)-beta for v,u in zip(r,s)])
        if a-loss<=0 or cap-max(r)<k+1 or cap-loss<k+1:
            raise ArithmeticError("residue precision exhausted")
        bump=P**beta
        base=a-loss
        # A center is a chosen integer representative. Its image can be evaluated
        # modulo the original ring even when the physical state loses precision.
        # The tangent images and remainder below still enclose that physical loss.
        center_depth=cap
        out=P**center_depth
        shape_mod=P**(k+1)
        g, gd, gj=[], [], []
        for D,J,v,u in zip(d,j,r,s):
            # True unit of the chosen balanced integer center, reduced in the
            # original ring. Divide the public scale before shifting it.
            if self.e>=v:
                assert D%P**v==0
                shift=self.e-v
                ru=(D//P**v + (0 if shift>=cap else BACK*P**shift))%ring
            else:
                total=D+BACK*P**self.e
                assert total%P**v==0
                ru=(total//P**v)%ring
            assert ru%P
            assert J%P**u==0
            ju=J//P**u
            h=beta+2*u-v
            if h>=center_depth:
                g.append(0)
            else:
                unitmod=P**(center_depth-h)
                g.append(P**h*(ju*ju%unitmod)*pow(2*ru,-1,unitmod)%out)
            # Derivatives of 11^beta * J²/(2*rho), cleared by 11^loss.
            # If momentum has no known unit digit here, the whole derivative
            # term vanishes at shape precision. Otherwise guard unit reads.
            for order, arr in ((2,gd),(1,gj)):
                shift=loss+beta+order*(u-v)
                assert shift>=0
                if shift>=k+1:
                    arr.append(0)
                else:
                    need=k+1-shift
                    assert cap-v>=need and cap-u>=need
                    m=P**need
                    ratio=ju*pow(ru,-1,m)%m
                    coeff=ratio if order==1 else -ratio*ratio*pow(2,-1,m)
                    arr.append(P**shift*coeff%shape_mod)
        tangent=[]
        for axis in AXES:
            dd,dj=full(axis)
            dg=[(x*y+z*w)%shape_mod for x,y,z,w in zip(gd,dd,gj,dj)]
            tangent.append(update(dd,dj,dg,P**(loss+beta),shape_mod))
        # Uncertainty enclosure: 11^a*(span(basis) + 11^k Z_11^4).
        # Linear image is in units of 11^(a-loss).
        images=[[sum(tangent[i][j]*c[i] for i in range(4))%shape_mod
                 for j in range(4)] for c in self.basis]
        images += [[P**k*x%shape_mod for x in c] for c in tangent]
        # Exact quadratic remainder (v-J*u/rho)^2/[2*(rho+u)] times bump.
        C=max([0]+[v-beta+2*max(0,v-u) for v,u in zip(r,s)])
        depth=min(center_depth,2*a-C)
        if depth<base:
            raise ArithmeticError("quadratic guard")
        if depth-base <= k:
            images += [[P**(depth-base)*v for v in z] for z in AXES]
        gain=int(all(y%P==0 for c in images for y in c))
        if base+gain > cap:
            gain=0
        new_a=base+gain
        small=P**k
        self.basis=columns([[v//(P**gain)%small for v in c] for c in images],small,k)
        self.a=new_a
        self.x=update(d,j,g,bump,out)
        # For the 3-plane map, the two pressure contrasts are determined by
        # old linear terms and next momenta at their common certified width.
        self.contrast_depth=min(center_depth,a+beta,new_a)
        self.contrast=tuple((g[i]-g[2])%out for i in (0,1))
        self.last_beta=beta
        self.e+=beta
        self.t+=1

    def fields(self,w):
        if self.a<w:
            raise ArithmeticError("target outside certified state")
        d,j=full(self.x)
        return [v%(P**w) for pair in zip(d,j) for v in pair]


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("cap",type=int)
    ap.add_argument("width",type=int)
    ap.add_argument("--shape",type=int,default=4)
    ap.add_argument("--steps",type=int,default=2048)
    ap.add_argument("--trace")
    args=ap.parse_args()
    c=Chart(args.cap,args.shape)
    poles=0
    snapshots=[]
    f=open(args.trace,"w") if args.trace else None
    try:
        while True:
            if c.a<args.width or c.contrast_depth<args.width:
                break
            vals=c.fields(args.width)
            if f:
                f.write(json.dumps([c.t,c.e,[str(v) for v in vals],c.last_beta,
                            [str(v%P**args.width) for v in c.contrast],c.a])+'\n')
            poles+=int(c.last_beta>0)
            if c.t in (256,259,260,512,1024,2048,2049,2050,2053,2062):
                snapshots.append([c.t,c.a,poles])
            if c.t>=args.steps:
                break
            c.advance()
    finally:
        if f: f.close()
    print(json.dumps(dict(cap=args.cap,target=args.width,shape=args.shape,step=c.t,
                          certified_depth=c.a,contrast_depth=c.contrast_depth,
                          poles=poles,snapshots=snapshots)))


if __name__=="__main__":
    main()
