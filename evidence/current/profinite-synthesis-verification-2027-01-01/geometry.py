"""Exact alternative adjacency, flux, unitary and observation controls."""
from fractions import Fraction as Q
from math import comb,gcd,lcm
from collections import Counter
import json
from pathlib import Path
def solve(A,b):
    a=[[Q(v) for v in row]+[Q(y)] for row,y in zip(A,b)]
    n=len(a)
    for k in range(n):
        i=next(i for i in range(k,n) if a[i][k])
        a[k],a[i]=a[i],a[k]
        div=a[k][k];a[k]=[x/div for x in a[k]]
        for i in range(n):
            if i!=k and a[i][k]:
                d=a[i][k];a[i]=[x-d*y for x,y in zip(a[i],a[k])]
    return [row[-1] for row in a]
def matvec(A,x):return [sum(a*b for a,b in zip(row,x)) for row in A]
def matrix(N,steps,weights):
    L=[[0]*N for _ in range(N)]
    for x in range(N):
        for s,w in zip(steps,weights):
            L[x][(x+s)%N]+=w;L[x][(x-s)%N]+=w;L[x][x]-=2*w
    return L
V=30
graphs=[]
sets=[{0},set(range(5)),{x for x in range(30) if x%2==0 and x%3 in (0,1) and x%5 in (0,1,2)}]
for steps,weights in [([1],[1]),([15,10,6],[1,1,1]),([15,10,6],[1,2,3])]:
    L=matrix(V,steps,weights)
    rhs=[Q(int(x==0))-Q(1,V) for x in range(V)]
    # Fix gauge phi(0)=0. Other 29 equations uniquely determine the solution.
    phi=[Q(0)]+solve([row[1:] for row in L[1:]],rhs[1:])
    assert matvec(L,phi)==rhs
    rows=[]
    for B in sets:
        flux=[]
        for s,w in zip(steps,weights):
            flux.append(sum((w*(phi[(x+e*s)%V]-phi[x]) for x in B for e in (-1,1) if (x+e*s)%V not in B),Q(0)))
        cut=sum(1 for x in B for s in steps for e in (-1,1) if (x+e*s)%V not in B)
        assert sum(flux)==1-Q(len(B),V)
        rows.append(dict(B=sorted(B),flux_by_direction=list(map(str,flux)),total=str(sum(flux)),edges=cut,mean=str(sum(flux)/cut)))
    graphs.append(dict(steps=steps,weights=weights,delta_phi_1=str(phi[1]),delta_phi_6=str(phi[6]),phi=list(map(str,phi)),boxes=rows))
assert len({g['delta_phi_1'] for g in graphs})==3
# Uniform-over-one-complete-joint-period conditional tray probabilities.
M=30030;counts=[]
for A in [36,37,73,11,121,242,1332,260,819,30031,77]:
    g=gcd(M,A);P=lcm(M,A)
    q=0;r=1 % M
    # Sample residue r: authentic values along its fiber in a full period, count compatible outcomes.
    c=Counter((r+M*k)%A for k in range(P//M))
    assert len(c)==A//g and set(c.values())=={1}
    assert all((s-r)%g==0 for s in c)
    counts.append(dict(A=A,g=g,count=len(c),uniform_weight=str(Q(1,len(c)))))
# Finite observations determine no unbounded quotient, nor missing modulus 17.
obs=[]
P=36
for j in range(7):
    A=P+1;R=lcm(M,P,A);a=1;b=a+R
    assert (a%M,a%P,a%A)==(b%M,b%P,b%A)
    assert a%17!=b%17
    obs.append(dict(j=j,A_mod17=A%17,period_mod17=R%17,collision_targets=[a%17,b%17]))
    P*=A
# H^k is the signed binomial winding sum for H=2I-S-S^-1.
# New comparative check on both odd/even cycles and large k.
walkchecks=0
for N in [7,11,13,36,37,73,101]:
    row=[1]+[0]*(N-1)
    for k in range(1,201):
        row=[2*row[j]-row[(j-1)%N]-row[(j+1)%N] for j in range(N)]
        if k in (1,2,7,36,73,127,200):
            expected=[0]*N
            for e in range(-k,k+1):expected[e%N]+=(-1 if e%2 else 1)*comb(2*k,k+e)
            assert row==expected;walkchecks+=N
# A rational Cayley unitary for the same self-adjoint H:
# U = R+iI=(I-iH)^2/(I+H^2); no numerical floats used.
def mm(A,B):return [[sum(x*y for x,y in zip(a,b)) for b in zip(*B)] for a in A]
def transpose(A):return list(map(list,zip(*A)))
def plus(A,B,sg=1):return [[a+sg*b for a,b in zip(x,y)]for x,y in zip(A,B)]
def scale(A,k):return [[k*x for x in row]for row in A]
unitary=[]
for N in (7,11,13):
    E=[[int(i==j) for j in range(N)] for i in range(N)]
    H=scale(matrix(N,[1],[1]),-1);H2=mm(H,H);P=plus(E,H2)
    inverse=transpose([solve(P,row) for row in E])
    R=mm(plus(E,H2,-1),inverse);I=scale(mm(H,inverse),-2)
    assert plus(mm(transpose(R),R),mm(transpose(I),I))==E
    assert plus(mm(transpose(R),I),mm(transpose(I),R),-1)==scale(E,0)
    unitary.append(dict(N=N,H_squared_norm=sum(v*v for v in H[0]),Cayley_row_norm=str(sum(x*x+y*y for x,y in zip(R[0],I[0])))))
# Existing partition/coverage statements checked as logical consequences.
p=[2,3,5,7,11,13]
def prime(n):return n>1 and all(n%j for j in range(2,__import__('math').isqrt(n)+1))
leaks=[x for x in range(2,289) if not prime(x) and gcd(x,2*3*5*7)==1]
assert leaks and all(gcd(x,M)>1 for x in leaks)
assert (369%5,369%7,369%11)==(4,5,6)
# No finite root truncation at q=1: f(1)=sum 4^-n.
tail=[]
for N in (36,1332,15015,30030):
    # symbolic tail exponent; confirm finite geometric identity via integer numerators,
    # avoiding huge decimal strings (only bit lengths kept).
    v=4**N;assert Q(4*(v-1),3*v)+Q(4,3*v)==Q(4,3)
    tail.append([N,2*N+1])
data=dict(graphs=graphs,conditional_weights=counts,finite_observation_collisions=obs,walk_checks=walkchecks,
          Cayley=unitary,four_lane_coverage_leaks=leaks,tail_exponents=tail)
print('graphs',[(g['steps'],g['weights'],g['delta_phi_1'],g['boxes'][0]['flux_by_direction']) for g in graphs])
print('winding binomial entries',walkchecks,'Cayley',unitary,'4-lane composite escapes',leaks)
Path('geometry.json').write_text(json.dumps(data,indent=2))
