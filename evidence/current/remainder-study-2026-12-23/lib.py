"""Remainder study, orders 5 and 7. Pure integer arithmetic on signed Q:X coefficients (no residue lanes, no K)."""
import numpy as np, os
from fractions import Fraction as Fr
HERE=os.path.dirname(os.path.abspath(__file__))
D4M=os.path.join(HERE,'data','data4m','')
D14=os.path.join(HERE,'data','data1400k','')
P1,P2=2147145001,2147024881
D={'f0':Fr(1,40),'f1':Fr(9,40),'psi0':Fr(1,40),'psi1':Fr(9,40),
   'F0':Fr(1,30),'F1':Fr(19,30),'chi0':Fr(1,30),'chi1':Fr(19,30),'phi0':Fr(1,30),'phi1':Fr(-11,30),
   'G0':Fr(1,28),'G1':Fr(-3,28),'G2':Fr(9,28)}
FAM={'f0':'A','f1':'A','psi0':'A','psi1':'A','F0':'B','F1':'B','chi0':'B','chi1':'B','phi0':'C','phi1':'C','G0':'G','G1':'G','G2':'G'}
_c={}
def lift(name):
    if name in _c: return _c[name]
    d=D4M if os.path.exists(D4M+f'{name}.P1.u32') else D14
    a=np.fromfile(d+f'{name}.P1.u32',dtype='<u4').astype(np.int64); b=np.fromfile(d+f'{name}.P2.u32',dtype='<u4').astype(np.int64)
    la=np.where(a>P1//2,a-P1,a); lb=np.where(b>P2//2,b-P2,b)
    assert (la==lb).all(), name
    _c[name]=la; return la
def isp(n): return n>1 and all(n%d for d in range(2,int(n**.5)+1))
def leg(a,p):
    a%=p; return 0 if a==0 else (1 if pow(a,(p-1)//2,p)==1 else -1)
def present(fam,l):
    if fam=='A': return leg(10,l)==-1
    if fam=='B': return leg(5,l)==-1
    if fam=='C': return leg(5,l)==-1 and l%24 not in (7,13)
    if fam=='G': return leg(7,l)==-1
def rt(F,G,l):
    """smallest t in {0,1} with r = l^2 (t+d_G) - d_F a non-negative integer; None if not integer"""
    for t in (0,1):
        r=l*l*(t+D[G])-D[F]
        if r.denominator==1 and r>=0: return int(r),t
    return None
def remainder(F,G,l,r,t,s):
    A=lift(F); B=lift(G)
    K=min((len(A)-1-r)//(l*l)+1, len(B)-t)
    n=np.arange(K)
    return n, F_D(A,B,l,r,t,s,n)
def F_D(A,B,l,r,t,s,n): return A[l*l*n+r]-s*B[n+t]
