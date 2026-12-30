# Reading note: status words here are check states, not verdicts. Every result stays active.
"""T5 follow-up: the linear part of the chart update (flux = 0, bump = 1) as an exact
rational 4x4 matrix, its characteristic polynomial, and its order mod p."""
from fractions import Fraction as F
def upd(x):
    d=[x[0],x[1],-x[0]-x[1]]; j=[x[2],x[3],-x[2]-x[3]]
    den=[];mom=[]
    for i in (0,1):
        l,r=(i-1)%3,(i+1)%3
        den.append((d[i]+j[l]-j[r])*F(1,2)); mom.append((d[l]-d[r])*F(1,6)-j[i]*F(1,2))
    return den+mom
L=[upd([int(i==k) for i in range(4)]) for k in range(4)]  # columns
L=[[L[c][r] for c in range(4)] for r in range(4)]
print("L =",[[str(v) for v in row] for row in L])
# characteristic polynomial via Faddeev-LeVerrier (exact)
n=4; I=[[F(int(i==j)) for j in range(n)] for i in range(n)]
def mm(A,B): return [[sum(A[i][k]*B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
M=I; c=[F(1)]
for k in range(1,n+1):
    AM=mm(L,M); ck=-sum(AM[i][i] for i in range(n))/k; c.append(ck)
    M=[[AM[i][j]+(ck if i==j else 0) for j in range(n)] for i in range(n)]
print("char poly coeffs (x^4 ..):",[str(v) for v in c])
def order_mod(p):
    Lp=[[v.numerator*pow(v.denominator,-1,p)%p for v in row] for row in L]
    A=[[int(i==j) for j in range(n)] for i in range(n)]
    for k in range(1,p**4):
        A=[[sum(A[i][t]*Lp[t][j] for t in range(n))%p for j in range(n)] for i in range(n)]
        if A==[[int(i==j) for j in range(n)] for i in range(n)]: return k
    return None
def charpoly_roots(p):
    cp=[v.numerator*pow(v.denominator,-1,p)%p for v in c]
    return [x for x in range(p) if sum(cp[i]*pow(x,4-i,p) for i in range(5))%p==0]
for p in (5,7,11,13,17,19,23,29,31,37,41,43):
    print(f"p={p}: order of L mod p = {order_mod(p)}, roots of char poly mod p = {charpoly_roots(p)}, 10000 mod p = {10000%p}")
