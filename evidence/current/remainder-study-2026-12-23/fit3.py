"""At absent primes: fit Q:X(l^2 n + r) = sum lambda_{Y,t} Q:Y(n+t) over family members Y with
l^2 (t + d_Y) - d_X = r. Exact: rational normal equations on the window, integer rounding, exact residual check."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from fractions import Fraction as Fr
import json
FAMS={'A':['f0','f1','psi0','psi1'],'B':['F0','F1','chi0','chi1'],'C':['phi0','phi1'],'G':['G0','G1','G2']}
def solve(M,v):  # exact Gauss on square Fraction system
    n=len(M); A=[row[:]+[v[i]] for i,row in enumerate(M)]
    for c in range(n):
        p=next((r for r in range(c,n) if A[r][c]!=0),None)
        if p is None: return None
        A[c],A[p]=A[p],A[c]
        for r in range(n):
            if r!=c and A[r][c]!=0:
                f=A[r][c]/A[c][c]; A[r]=[a-f*b for a,b in zip(A[r],A[c])]
    return [A[i][n]/A[i][i] for i in range(n)]
out=[]
for fam,mem in FAMS.items():
    den=max(D[x].denominator for x in mem)
    for X in mem:
        TX=lift(X)
        for l in [p for p in range(7,200) if isp(p) and den%p and not present(fam,p)]:
            byr={}
            for Y in mem:
                for t in (0,1):
                    r=l*l*(t+D[Y])-D[X]
                    if r.denominator==1 and r>=0: byr.setdefault(int(r),[]).append((Y,t))
            for r,basis in byr.items():
                K=min([(len(TX)-1-r)//(l*l)+1]+[len(lift(Y))-t for Y,t in basis])
                if K<12: continue
                n=np.arange(K); T=TX[l*l*n+r]
                B=[lift(Y)[n+t] for Y,t in basis]
                m=min(K,400)
                G=[[Fr(int(np.dot(B[i][:m],B[j][:m]))) for j in range(len(B))] for i in range(len(B))]
                h=[Fr(int(np.dot(B[i][:m],T[:m]))) for i in range(len(B))]
                lam=solve(G,h)
                if lam is None: continue
                li=[round(x) for x in lam]
                res=T-sum(c*b for c,b in zip(li,B))
                nz=np.nonzero(res)[0]
                out.append(dict(fam=fam,X=X,l=l,r=r,basis=[f"{Y}(n+{t})" for Y,t in basis],lam_exact=[str(x) for x in lam],lam=li,
                                K=int(K),res_nnz=int(len(nz)),res_first=[int(i) for i in nz[:8]],res_vals=[int(res[i]) for i in nz[:8]],maxres=int(abs(res).max())))
json.dump(out,open('fit3.json','w'),indent=0)
for o in out:
    if o['l']>110: continue
    print(f"{o['fam']} {o['X']:5s} l={o['l']:3d} r={o['r']:5d} K={o['K']:6d} T = {' + '.join(f'({c})*{b}' for c,b in zip(o['lam'],o['basis']))}  exact={o['lam_exact']}  residual nnz={o['res_nnz']} max={o['maxres']} first n={o['res_first'][:6]} vals={o['res_vals'][:6]}")
