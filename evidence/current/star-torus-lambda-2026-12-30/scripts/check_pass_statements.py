from fractions import Fraction as F
import itertools
def lap(v):
    L=[[0]*v for _ in range(v)]
    for i in range(v):
        L[i][i]-=2; L[i][(i-1)%v]+=1; L[i][(i+1)%v]+=1
    return L
def det_mod(A,p):
    n=len(A);M=[[x%p for x in r] for r in A];d=1
    for c in range(n):
        pv=next((r for r in range(c,n) if M[r][c]),None)
        if pv is None:return 0
        if pv!=c:M[c],M[pv]=M[pv],M[c];d=-d
        d=d*M[c][c]%p;inv=pow(M[c][c],-1,p)
        for r in range(c+1,n):
            if M[r][c]:
                f=M[r][c]*inv%p
                M[r]=[(a-f*b)%p for a,b in zip(M[r],M[c])]
    return d%p
def inertia(A):
    # exact signature by symmetric rational elimination (LDL^T with 2x2 fallback by congruence)
    n=len(A);M=[[F(x) for x in r] for r in A];pos=neg=0;idx=list(range(n))
    while idx:
        p=next((i for i in idx if M[i][i]!=0),None)
        if p is None:
            pr=next(((i,j) for i in idx for j in idx if i<j and M[i][j]!=0),None)
            if pr is None:break
            i,j=pr
            for k in idx:M[i][k]+=M[j][k]
            for k in idx:M[k][i]+=M[k][j]
            continue
        d=M[p][p];pos+=d>0;neg+=d<0;idx.remove(p)
        nz=[k for k in idx if M[p][k]!=0]
        for i in nz:
            f=M[i][p]/d
            for j in nz:M[i][j]-=f*M[p][j]
    return pos,neg,n-pos-neg
print("A. M(L -+ cI) mod (cM -+ 1): which right side, ML-I or ML+I?")
for M in (36,30030):
  for c in (1,2,3):
    for s,name in ((1,'lower cM-1'),(-1,'upper cM+1')):
      N=c*M-s; V=7; L=lap(V)
      lhs=[[M*(L[i][j]-(s*c if i==j else 0))%N for j in range(V)] for i in range(V)]
      mi=[[(M*L[i][j]-(1 if i==j else 0))%N for j in range(V)] for i in range(V)]
      pl=[[(M*L[i][j]+(1 if i==j else 0))%N for j in range(V)] for i in range(V)]
      print(f"M={M} c={c} {name}={N}: lhs==ML-I {lhs==mi} | lhs==ML+I {lhs==pl}")
print("\nB. signature (pos,neg,zero) of L_- - lam*I on Z/V, V=36c-1 and 36c+1, lam=+c and -c")
for c in (1,2,3,4,5):
  for V in (36*c-1,36*c+1):
    L=lap(V)
    for lam in (c,-c):
      print(f"c={c} V={V} lam={lam:+d}:",inertia([[L[i][j]-(lam if i==j else 0) for j in range(V)] for i in range(V)]))
print("\nC. V where L_- + cI is singular on Z/V, 3<=V<=48")
for c in range(1,6):
  print("c=",c,[V for V in range(3,49) if inertia([[x+(c if i==j else 0) for j,x in enumerate(r)] for i,r in enumerate(lap(V))])[2]])
print("\nD. L_+ - (1/V)I on Z/V: number of negative eigenvalues (constant mode only =1)")
for V in range(34,46):
  L=lap(V);print(V,inertia([[-V*L[i][j]-(1 if i==j else 0) for j in range(V)] for i in range(V)]))
print("\nE. wave identity as Laurent polynomials, M=2..200")
def ok(M):
  from collections import Counter
  l=Counter({});
  for e,k in ((1,1),(-1,1),(M,-1),(-M,-1)):l[e]+=k
  r=Counter()
  for a,ka in ((M-1,1),(0,-1)):
    for b,kb in ((M+1,1),(0,-1)):r[a+b-M]-=ka*kb
  return {k:v for k,v in l.items() if v}=={k:v for k,v in r.items() if v}
print(all(ok(M) for M in range(2,201)), ok(30030))
