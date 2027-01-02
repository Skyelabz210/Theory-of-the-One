"""Algebraic certificates for a stationary, uniform, independent digit carry chain.
Offline polynomial algebra and exact integer checks only. Run with assertions on."""
from itertools import product, combinations
from pathlib import Path
import json
import sympy as sp
from math import comb, factorial, prod
from fractions import Fraction as Fr
if not __debug__:raise RuntimeError("enable assertions")
b=sp.Symbol('b')
def counts(n):
    # Polynomial for all b>=2. Inactive terms with nonnegative top < n vanish.
    return sp.Matrix(n,n,lambda i,j: sp.expand(sum((-1)**h*comb(n+1,h)*
        prod((j+1-h)*b+n-1-i-t for t in range(n))/factorial(n) for h in range(j+1))))
def zero(M):
    assert all(sp.cancel(v)==0 for v in M)
C=counts(4)
e=sp.Matrix([1,11,11,1])
one=sp.ones(4,1)
zero(C*one-b**4*one)
zero(C.T*e-b**4*e)
J=sp.diag(*e)*C-C.T*sp.diag(*e)
assert sp.factor(J[0,1]+b*(b-1)*(b+1)/6)==0
certs=[]
for pairs,v in [([(0,3)],sp.Rational(1,9)), ([(1,2)],-1),
                ([(0,1),(2,3)],sp.Rational(1,4)), ([(0,2),(1,3)],sp.Rational(1,4))]:
    S=sp.diag(*e)
    for i,j in pairs:
        w=sp.eye(4)[:,i]-sp.eye(4)[:,j]
        S+=v*w*w.T
    zero(S*one-e)
    zero(S*C-C.T*S)
    certs.append((pairs,S))
# Enumerate restricted growth strings, one for every unlabelled partition.
def partitions(prefix=(0,)):
    if len(prefix)==4:yield prefix
    else:
        for t in range(max(prefix)+2):yield from partitions(prefix+(t,))
res=[]
for f in partitions():
    k=max(f)+1
    E=sp.Matrix(4,k,lambda i,j:int(f[i]==j))
    W=E.T*J*E
    ok=all(sp.expand(v)==0 for v in W)
    proof=next((i for i,(ps,S) in enumerate(certs) if all(f[a]==f[c] for a,c in ps)),None)
    assert ok==(proof is not None)
    if ok:
        for t in range(k):
            D=sp.diag(*[int(i==t) for i in f]);S0=certs[proof][1];zero(S0*D-D*S0)
    else:
        assert any(sp.cancel(v/J[0,1]) in (-1,1) for v in W)
    res.append(dict(grouping=''.join(map(str,f)),labels=k,reversible=ok,certificate=proof))
# Memoryless binary observation p_i = Pr(bit=1 | carry=i), conditionally independent.
# P0011-P1100 can be evaluated by the difference of two 3-point moments.
# The fourth-order moments agree since the pattern of all 4 ones is symmetric.
a=sp.symbols('a0:4')
D=sp.diag(*a)
def prob4(expr):
    return (e.T*expr*one)[0]/(24*b**12)
delta4=sp.factor(prob4(D*C*D*C**2*D-D*C**2*D*C*D))
assert sp.cancel(delta4+(a[0]-a[3])*(a[1]-a[2])*(a[0]-a[1]-a[2]+a[3])*(b**4-1)/(288*b**8))==0
m,n=sp.symbols('m n')
Z=sp.diag(m,n,-n,-m)
delta5=sp.factor((e.T*Z*(C*Z*C*Z*C**2-C**2*Z*C*Z*C)*Z*one)[0]/(24*b**16))
assert sp.cancel(delta5+m*n*(m-n)*(m+n)*(b**2-1)/(36*b**9))==0
C5=counts(5)
e5=sp.Matrix([1,26,66,26,1])
zero(C5.T*e5-b**5*e5)
D=sp.diag(1,1,0,0,0)
E=sp.eye(5)-D
delta5add=sp.factor((e5.T*(E*C5*E*C5*D*C5*D-D*C5*D*C5*E*C5*E)*sp.ones(5,1))[0]/(120*b**15))
assert sp.cancel(delta5add-(b-1)**3*(b+1)**2*(b*b+1)/(2880*b**11))==0
# Independent enumerations without the count formula.
def integer_counts(B,N):
    arr=[1]
    for _ in range(N):
        new=[];window=0
        for j in range(len(arr)+B-1):
            if j<len(arr):window+=arr[j]
            if j>=B:window-=arr[j-B]
            new.append(window)
        arr=new
    return [[sum(arr[max(0,j*B-i):max(0,(j+1)*B-i)]) for j in range(N)] for i in range(N)]
def words(C,e,p,depth,den=1):
    N=len(e);w={'':e}
    for h in range(depth):
        u={}
        for s,vec in w.items():
            row=[sum(x*y for x,y in zip(vec,col)) for col in zip(*C)] if h else vec
            for bit in (0,1):
                u[s+str(bit)]=[x*(v if bit else den-v) for x,v in zip(row,p)]
        w=u
    return {s:sum(v) for s,v in w.items()}
samples=0;arb=0
for B in [2,3,4,5,7,11,13,36,37,73,121,260,30030]:
    c=integer_counts(B,4);c5=integer_counts(B,5)
    assert sp.Matrix(c)==C.subs(b,B) and sp.Matrix(c5)==C5.subs(b,B)
    for bits in product((0,1),repeat=4):
        w=words(c,[1,11,11,1],bits,9)
        assert all(w[s]==w[s[::-1]] for s in w);samples+=len(w)
    for p in product(range(4),repeat=4):
        w=words(c,[1,11,11,1],p,5,3)
        isrev=any(all(p[i]==p[j] for i,j in ps) for ps,_ in certs)
        assert isrev==all(w[s]==w[s[::-1]] for s in w)
        d4=Fr(sum(w['0011'+z]-w['1100'+z] for z in '01'),sum(w.values()))
        assert d4==Fr(-(p[0]-p[3])*(p[1]-p[2])*(p[0]-p[1]-p[2]+p[3])*(B**4-1),27*288*B**8)
        arb+=1
    v=words(c5,[1,26,66,26,1],[1,1,0,0,0],4)
    assert Fr(v['0011']-v['1100'],sum(v.values()))==delta5add.subs(b,B)
out={'symbolic_count_matrix':[[str(sp.factor(v)) for v in row] for row in C.tolist()],
 'S':[[[str(v) for v in row] for row in A.tolist()] for _,A in certs],
 'partitions':res,'binary_words_checked':samples,'probabilistic_sensors_checked':arb,
 'gap_0011':str(delta4),'centered_gap_0124_minus_0234':str(delta5),'gap_0011_five_addends':str(delta5add),
 'four_addends_b2_sensor_0_0_half_1':str(delta4.subs({b:2,a[0]:0,a[1]:0,a[2]:sp.Rational(1,2),a[3]:1}))}
Path('carry_observer.json').write_text(json.dumps(out,indent=2))
print({k:v for k,v in out.items() if k not in ['symbolic_count_matrix','S']})
