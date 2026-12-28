"""Small exact-rational LP (dense simplex, Bland's rule). minimize c.x  s.t.  A x >= b,  x >= 0.  Fractions only."""
from fractions import Fraction as Fr
def lp_min(c, A, b):
    m, n = len(A), len(c)
    # standard form: A x - s + art = b (b made >= 0 by row sign), phase 1 then phase 2
    rows = []
    for i in range(m):
        row = [Fr(x) for x in A[i]] + [Fr(0)]*m
        row[n + i] = Fr(-1)
        bi = Fr(b[i])
        if bi < 0: row = [-x for x in row]; bi = -bi
        rows.append(row + [bi])
    N = n + m
    # artificial variables
    T = [r[:N] + [Fr(1) if j == i else Fr(0) for j in range(m)] + [r[-1]] for i, r in enumerate(rows)]
    basis = [N + i for i in range(m)]
    def pivot(T, r, col):
        p = T[r][col]; T[r] = [x / p for x in T[r]]
        for i in range(len(T)):
            if i != r and T[i][col] != 0:
                f = T[i][col]; T[i] = [a - f*bb for a, bb in zip(T[i], T[r])]
    def simplex(T, basis, cost, nvars):
        while True:
            # reduced costs
            z = [Fr(0)]*(len(T[0]) - 1)
            for i, bvar in enumerate(basis):
                cb = cost[bvar]
                if cb: z = [zz + cb*t for zz, t in zip(z, T[i][:-1])]
            red = [cost[j] - z[j] for j in range(nvars)]
            col = next((j for j in range(nvars) if red[j] < 0), None)
            if col is None: return
            ratios = [(T[i][-1] / T[i][col], basis[i], i) for i in range(len(T)) if T[i][col] > 0]
            if not ratios: raise ValueError("unbounded")
            r = min(ratios)[2]
            pivot(T, r, col); basis[r] = col
    cost1 = [Fr(0)]*N + [Fr(1)]*m
    simplex(T, basis, cost1, N + m)
    if sum(T[i][-1] for i, bv in enumerate(basis) if bv >= N) != 0: return None
    cost2 = [Fr(x) for x in c] + [Fr(0)]*m + [Fr(10**9)]*m
    simplex(T, basis, cost2, N + m)
    x = [Fr(0)]*N
    for i, bv in enumerate(basis):
        if bv < N: x[bv] = T[i][-1]
    return x[:n], sum(Fr(c[j])*x[j] for j in range(n))
