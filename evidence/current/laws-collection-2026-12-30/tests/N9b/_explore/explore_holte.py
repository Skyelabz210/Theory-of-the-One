# exploration only (disclosed in prereg): Holte chain polynomials, root bounds, reflection forms
from fractions import Fraction as F
from math import gcd, factorial
import time

def euler_row(n):
    A = {(1, 0): 1}
    for m in range(2, n+1):
        for j in range(m):
            A[(m, j)] = (j+1)*A.get((m-1, j), 0) + (m-j)*A.get((m-1, j-1), 0)
    return [A[(n, j)] for j in range(n)]

def counts(n, M):
    # W[s] = number of n-tuples of digits in [0,M) with sum s
    W = [1]
    for _ in range(n):
        pre = [0]
        for v in W: pre.append(pre[-1]+v)
        L = len(W)+M-1
        W = [pre[min(s+1, len(W))] - pre[max(0, s-M+1)] for s in range(L)]
    C = [[0]*n for _ in range(n)]
    for i in range(n):
        for s, w in enumerate(W):
            C[i][(i+s)//M] += w
    return C

def interp(xs, ys):
    # Newton divided differences -> coefficient list (index=degree), exact
    n = len(xs)
    dd = [F(y) for y in ys]
    coef = [dd[0]]
    for k in range(1, n):
        dd = [(dd[i+1]-dd[i])/(xs[i+k]-xs[i]) for i in range(len(dd)-1)]
        coef.append(dd[0])
    # convert Newton form to monomial
    poly = [F(0)]
    for k in range(n-1, -1, -1):
        # poly = poly*(x - xs[k]) + coef[k]
        new = [F(0)]*(len(poly)+1)
        for i, c in enumerate(poly):
            new[i+1] += c
            new[i] -= c*xs[k]
        new[0] += coef[k]
        poly = new
    while len(poly) > 1 and poly[-1] == 0: poly.pop()
    return poly

def ev(poly, x):
    r = F(0)
    for c in reversed(poly): r = r*x + c
    return r

def padd(a, b, s=1):
    n = max(len(a), len(b)); r = [F(0)]*n
    for i, c in enumerate(a): r[i] += c
    for i, c in enumerate(b): r[i] += s*c
    while len(r) > 1 and r[-1] == 0: r.pop()
    return r

def neg_arg(p):  # p(-x)
    return [c if i % 2 == 0 else -c for i, c in enumerate(p)]

def divx(p):  # p/x requires p[0]==0
    assert p[0] == 0
    return p[1:] or [F(0)]

t0 = time.time()
for n in range(4, 13):
    pi = [F(a, factorial(n)) for a in euler_row(n)]
    xs = list(range(2, n+3))  # n+1 points
    hold = list(range(n+3, n+9))
    allx = xs + hold + [1]
    Cs = {M: counts(n, M) for M in allx}
    Nij = {}
    for i in range(n):
        for j in range(n):
            if i == j: continue
            ys = [pi[i]*Cs[M][i][j] - pi[j]*Cs[M][j][i] for M in xs]
            P = interp(xs, ys)
            ok = all(ev(P, M) == pi[i]*Cs[M][i][j] - pi[j]*Cs[M][j][i] for M in hold + [1])
            assert ok, (n, i, j)
            Nij[(i, j)] = P
    # p_ij = N_ij / x
    pij = {k: divx(v) for k, v in Nij.items() if v[0] == 0}
    nz0 = [k for k, v in Nij.items() if v[0] != 0]
    # reflection forms
    refl_neg = refl_same = 0; tot = 0
    for j in range(1, n-1):
        a = pij[(0, j)]; b = pij[(0, n-1-j)]
        sgn = (-1)**(n-1)
        lhs = a
        rn = [sgn*c for c in neg_arg(b)]
        rs = [sgn*c for c in b]
        tot += 1
        refl_neg += (lhs == rn); refl_same += (lhs == rs)
    # resonance: integer zeros of p_{0,n-2}
    q = pij[(0, n-2)]
    # cauchy bound
    lead = q[-1]
    B = 1 + max(abs(c/lead) for c in q[:-1])
    roots = [m for m in range(-int(B)-1 if False else 2, 3000) if ev(q, m) == 0]
    # M^2-1 divisibility
    divisible = all(ev(v, 1) == 0 and ev(v, -1) == 0 for v in Nij.values())
    # degrees
    maxdeg = max(len(v)-1 for v in Nij.values())
    # centrosym
    cen = all(Nij[(n-1-i, n-1-j)] == Nij[(i, j)] for (i, j) in Nij)
    anti = all(all(c == 0 for c in Nij[(i, n-1-i)]) for i in range(n) if (i, n-1-i) in Nij)
    print(n, 'N(0)!=0 count', len(nz0), 'refl(-M) %d/%d' % (refl_neg, tot), 'refl(same) %d/%d' % (refl_same, tot),
          'roots>=2', roots, 'cauchyB', int(B), 'M2-1', divisible, 'maxdeg', maxdeg, 'centro', cen, 'anti', anti, round(time.time()-t0, 1))
