"""Holte carry chain: n summands of iid uniform digits base M, carry c in {0..n-1}.
Stationary law pi_j = A(n,j)/n! (Eulerian). Current J_ij = pi_i P_ij - pi_j P_ji.
Exact integers: W_ij = n! M^n J_ij = A(n,i) T_ij - A(n,j) T_ji.
Reading note: status words are not verdicts; every result stays active."""
from math import comb, factorial
from fractions import Fraction
import sys, time

def eulerian(n):
    E = [[0]*(n+1) for _ in range(n+1)]; E[1][0] = 1
    for m in range(2, n+1):
        for j in range(m):
            E[m][j] = (j+1)*E[m-1][j] + (m-j)*(E[m-1][j-1] if j else 0)
    return E[n][:n]

def Fcount(n, M, s):   # #{(d_1..d_n) in [0,M)^n : sum <= s}
    if s < 0: return 0
    tot = 0
    for i in range(n+1):
        t = s - i*M
        if t < 0: break
        tot += (-1)**i * comb(n, i) * comb(t + n, n)
    return tot

def T(n, M):           # T[j][k] = #{digit tuples: floor((j+S)/M) = k}
    return [[Fcount(n, M, (k+1)*M - j - 1) - Fcount(n, M, k*M - j - 1) for k in range(n)] for j in range(n)]

def W(n, M):
    E, t = eulerian(n), T(n, M)
    return [[E[i]*t[i][j] - E[j]*t[j][i] for j in range(n)] for i in range(n)]

def rank(rows):
    rows = [[Fraction(x) for x in r] for r in rows]; rk = 0; ncol = len(rows[0]) if rows else 0
    for c in range(ncol):
        p = next((i for i in range(rk, len(rows)) if rows[i][c] != 0), None)
        if p is None: continue
        rows[rk], rows[p] = rows[p], rows[rk]
        for i in range(len(rows)):
            if i != rk and rows[i][c] != 0:
                f = rows[i][c] / rows[rk][c]
                rows[i] = [a - f*b for a, b in zip(rows[i], rows[rk])]
        rk += 1
    return rk

t0 = time.time()
print("== 1. n = 4: closed form J01 = J13 = -(M^2-1)/(144 M^3), J02 = J23 = +(M^2-1)/(144 M^3), J03 = J12 = 0")
Mmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
bad, zero = 0, 0
for M in range(2, Mmax+1):
    w = W(4, M); scale = factorial(4) * M**4
    c = Fraction(M*M - 1, 144 * M**3)
    J = lambda i, j: Fraction(w[i][j], scale)
    ok = (J(0,1) == -c and J(1,3) == -c and J(0,2) == c and J(2,3) == c and J(0,3) == 0 and J(1,2) == 0)
    bad += not ok
    zero += all(w[i][j] == 0 for i in range(4) for j in range(4))
print(f"  M = 2..{Mmax}: closed-form mismatches {bad}, M with all currents zero {zero}")
print(f"  circulation (M^2-1)/(36 M^3) at M=36: {Fraction(36*36-1, 36*36**3)}")
print("== 2. reversibility dichotomy: all currents zero? (M = 2..400)")
for n in range(2, 11):
    zs = [M for M in range(2, 401) if all(x == 0 for r in W(n, M) for x in r)]
    desc = 'every M in 2..400' if zs == list(range(2, 401)) else (zs if zs else 'none')
    print(f"  n={n:2d}: M with zero current: {desc}")
print("== 3. dimension of the span of the current vectors {J(M)} (upper triangle), vs floor((n-2)^2/4)")
for n in range(2, 11):
    vecs = [[W(n, M)[i][j] for i in range(n) for j in range(i+1, n)] for M in range(2, 2*n*n + 40)]
    d = rank(vecs)
    vp = [[W(n, M)[i][j] for i in range(n) for j in range(i+1, n)] for M in range(n, 2*n*n + 40)]
    dp = rank(vp)
    print(f"  n={n:2d}: span dim over M=2..{2*n*n+39} = {d}; over M>=n (polynomial regime) = {dp}; floor((n-2)^2/4) = {(n-2)**2//4}")
print("== 3b. the chain's currents satisfy J_ij = J_{n-1-i,n-1-j} (n=2..10, M=2..60)")
print("  violations:", sum(1 for n in range(2, 11) for M in range(2, 61) for w in [W(n, M)]
      for i in range(n) for j in range(n) if w[i][j] != w[n-1-i][n-1-j]))
print("== 4. dimension of the constraint space: antisymmetric J with zero row sums (stationarity),")
print("       centrosymmetry J_ij = J_{n-1-i,n-1-j}, and zero anti-diagonal J_{i,n-1-i} = 0")
mism4 = []
for n in range(2, 41):
    pairs = [(i, j) for i in range(n) for j in range(i+1, n)]
    idx = {p: k for k, p in enumerate(pairs)}
    def var(i, j):
        return (1, idx[(i, j)]) if i < j else (-1, idx[(j, i)])
    cons = []
    for i in range(n):                       # row sums
        row = [0]*len(pairs)
        for j in range(n):
            if j != i:
                sg, k = var(i, j); row[k] += sg
        cons.append(row)
    for (i, j) in pairs:                     # centrosymmetry
        a, b = n-1-i, n-1-j
        row = [0]*len(pairs); sg, k = var(i, j); row[k] += sg
        sg, k = var(a, b); row[k] -= sg
        cons.append(row)
    for i in range(n):                       # anti-diagonal
        j = n-1-i
        if i < j:
            row = [0]*len(pairs); row[idx[(i, j)]] = 1; cons.append(row)
    dim = len(pairs) - rank(cons) if cons else len(pairs)
    if dim != (n-2)**2//4: mism4.append(n)
    if n <= 10 or n % 10 == 0:
        print(f"  n={n:2d}: constraint-space dim = {dim}; cycle space (n-1)(n-2)/2 = {(n-1)*(n-2)//2}; floor((n-2)^2/4) = {(n-2)**2//4}")
print("  n = 2..40: n where constraint-space dim differs from floor((n-2)^2/4):", mism4 if mism4 else "none")
print(f"elapsed {time.time()-t0:.1f}s")
