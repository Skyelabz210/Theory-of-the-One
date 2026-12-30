# Reading note: status words here are check states, not verdicts. Every result stays active.
"""Exact, no-fuse evolution of the N=32 ABC run (NS-3D-solver_n32-ntt6 ns_v5 @005b7f1 operator).

Values live in K = Q(zeta32), zeta^16 = -1. Each sister lane is a prime p = 1 (mod 32) with one
of the 16 embeddings zeta -> g^t (t odd). Every lane evolves independently with exact modular
arithmetic; no lane is ever fused. Divisions are public inverses (p is coprime to 2, 5, N and every
|k|^2 <= 768). Readout happens only at a typed boundary: per coordinate (basis 1, zeta, ..., zeta^15),
direct weighted CRT across primes of D * coordinate, D a public denominator, accepted only when it
is unchanged after adding more primes.

Operator = the solver's ns_step with every division kept exact, no clamp, no Garner, and Biot-Savart
normalised once by N^-3 (intt3d already applies N^-3; the extra garner4/N^6 is not applied).
Exact initial field: a*(sin z + cos y, sin x + cos z, sin y + cos x), a = 1000, angle 2*pi*i/32."""
import sys, json, numpy as np
from math import isqrt
from fractions import Fraction as Fr
N=32; SCALE=10000; A=1000
NU=16666666; DT=1024          # NsParams::cfl_max(NS_SCALE*NS_SCALE/6), printed by the solver
def primes_1_mod_32(count, start=(1<<27)):
    out=[]; c=start - (start % 32) + 1
    while len(out)<count:
        if c>3 and all(c % q for q in range(3,isqrt(c)+1,2)): out.append(c)
        c+=32
    return out
def prim_root32(p):
    # element of exact order 32: x^((p-1)/32) with x^16 != 1
    for x in range(2,p):
        g=pow(x,(p-1)//32,p)
        if pow(g,16,p)!=1: return g
cf=np.array([k if k<=N//2 else k-N for k in range(N)],dtype=np.int64)
KX,KY,KZ=np.meshgrid(cf,cf,cf,indexing='ij'); KSQ=KX*KX+KY*KY+KZ*KZ
class Lane:
    def __init__(s,p,t,iota_pow):
        s.p=p; g=prim_root32(p); s.z=pow(g,t,p)                  # image of zeta
        idx=range(N)
        s.W=np.array([[pow(s.z,(k*j)%N,p) for j in idx] for k in idx],dtype=np.int64)       # forward z^{+kj}
        s.Wi=np.array([[pow(s.z,(-k*j)%N,p) for j in idx] for k in idx],dtype=np.int64)    # inverse z^{-kj}
        s.ninv3=pow(N**3,-1,p); s.iota=pow(s.z,iota_pow,p)
        nz=KSQ>0
        lut={int(v):pow(int(v),-1,p) for v in np.unique(KSQ[nz])}
        s.invk=np.vectorize(lambda v: lut.get(int(v),0))(KSQ).astype(np.int64)
        s.KX,s.KY,s.KZ=[(K%p) for K in (KX,KY,KZ)]
        s.c_adv=N*pow(4*SCALE,-1,p)%p; s.c_str=N*pow(2*SCALE,-1,p)%p
        s.c_dif=NU*pow(SCALE*SCALE,-1,p)%p; s.c_dt=DT*pow(N*N,-1,p)%p
        s.inv2=pow(2,-1,p)
    def m(s,a,b): return (a*b)%s.p
    def axis(s,f,M,ax):
        f=np.moveaxis(f,ax,0); out=np.tensordot(M,f,axes=(1,0))%s.p; return np.moveaxis(out,0,ax)
    def dft3(s,f,M):
        for ax in (2,1,0): f=s.axis(f,M,ax)
        return f
    def sinz(s,i):  # sin(2 pi i/32) = (z^i - z^-i)/(2 iota)
        p=s.p; zi=pow(s.z,i%N,p); zmi=pow(s.z,(-i)%N,p)
        return (zi-zmi)*pow(2*s.iota,-1,p)%p
    def cosz(s,i):
        p=s.p; return (pow(s.z,i%N,p)+pow(s.z,(-i)%N,p))*s.inv2%p
    def abc(s):
        p=s.p; sn=np.array([s.sinz(i) for i in range(N)],dtype=np.int64); cs=np.array([s.cosz(i) for i in range(N)],dtype=np.int64)
        I,J,K=np.meshgrid(np.arange(N),np.arange(N),np.arange(N),indexing='ij')
        wx=A*(sn[K]+cs[J])%p; wy=A*(sn[I]+cs[K])%p; wz=A*(sn[J]+cs[I])%p
        return np.stack([wx,wy,wz])
    def bs(s,w):
        p=s.p; wh=[s.dft3(c,s.W) for c in w]
        wx,wy,wz=[(c*s.invk)%p for c in wh]
        cx=(s.m(s.KY,wz)-s.m(s.KZ,wy))%p; cy=(s.m(s.KZ,wx)-s.m(s.KX,wz))%p; cz=(s.m(s.KX,wy)-s.m(s.KY,wx))%p
        return np.stack([s.dft3((s.iota*c)%p,s.Wi)*s.ninv3%p for c in (cx,cy,cz)])
    def sh(s,f,ax,d): return np.roll(f,-d,axis=ax)   # f[i+d]
    def lap(s,f): return (sum(s.sh(f,a,1)+s.sh(f,a,-1) for a in range(3))-6*f)%s.p
    def step(s,w):
        p=s.p; u=s.bs(w); out=[]
        for l in range(3):
            f=w[l]; raw_a=np.zeros_like(f); raw_s=np.zeros_like(f)
            for d in range(3):
                fp,fm=s.sh(f,d,1),s.sh(f,d,-1); ud=u[d]
                raw_a=(raw_a+ud*((fp-fm)%p)+ (s.sh(ud,d,1)*fp - s.sh(ud,d,-1)*fm))%p
                raw_s=(raw_s+w[d]*((s.sh(u[l],d,1)-s.sh(u[l],d,-1))%p))%p
            rhs=(s.c_dif*s.lap(f) - s.c_adv*raw_a + s.c_str*raw_s)%p
            out.append((f + s.c_dt*rhs)%p)
        return np.stack(out), u
