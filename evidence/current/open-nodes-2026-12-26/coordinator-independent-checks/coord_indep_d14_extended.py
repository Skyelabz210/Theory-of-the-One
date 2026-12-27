"""Coordinator check of ramB node D14, own code, exact integers and Fractions only (no floating point anywhere).
Method: phi(q)^(2s) = alpha E_A + beta E_B + (cusp part), E_A and E_B the two Eisenstein series of weight s on Gamma_0(4) with the character of -4
(E_A = L(1-s, chi) + 2 sum_n sum_{m|n} chi(m) m^(s-1) q^n ; E_B = 2 sum_n sum_{m|n} chi(n/m) m^(s-1) q^n ; L(1-s, chi) = E_(s-1)/2, Euler number).
The cusp part is fitted as a combination of the products q^n f^b(-q) f^a(q^2), n = 1..(s-1)/4, b = 4s-24n, a = 24n-2s, with beta unknown;
the fit uses the first (s-1)/4 + 1 addresses and every later address up to 2000 is a test of the identity.  Euler numbers are computed here
from sum_k C(2n,2k) E_2k = 0, not typed."""
import sys, time
from fractions import Fraction as Fr
from math import comb, gcd
t0 = time.perf_counter_ns()
N = 2001

def euler_numbers(top):
    E = {0: 1}
    for n in range(1, top // 2 + 1):
        E[2 * n] = -sum(comb(2 * n, 2 * k) * E[2 * k] for k in range(n))
    return E
EUL = euler_numbers(40)

def power_of_series(f, e):
    sq = sorted(f); c = [0] * N; c[0] = 1
    for n in range(1, N):
        s = 0
        for k in sq:
            if k > n: break
            s += ((e + 1) * k - n) * f[k] * c[n - k]
        assert s % n == 0
        c[n] = s // n
    return c

def eta_product(e_of_j):
    s = [0] * N
    for j in range(1, N):
        ej = e_of_j(j)
        if ej:
            for k in range(j, N, j):
                s[k] += j * ej
    g = [0] * N; g[0] = 1
    for n in range(1, N):
        t = -sum(s[k] * g[n - k] for k in range(1, n + 1))
        assert t % n == 0
        g[n] = t // n
    return g

def chi(m): return 0 if m % 2 == 0 else (1 if m % 4 == 1 else -1)

def product_pq(n_idx, b, a):
    ex = lambda j: -b if j % 2 else (a + 2 * b if j % 4 == 2 else a + b)
    return [0] * n_idx + eta_product(ex)[:N - n_idx]

def solve_exact(rows, rhs):
    n = len(rows); A = [[Fr(x) for x in r] + [Fr(y)] for r, y in zip(rows, rhs)]
    for i in range(n):
        p = next(r for r in range(i, n) if A[r][i] != 0)
        A[i], A[p] = A[p], A[i]
        A[i] = [x / A[i][i] for x in A[i]]
        for r in range(n):
            if r != i and A[r][i] != 0:
                A[r] = [x - A[r][i] * y for x, y in zip(A[r], A[i])]
    return [A[i][n] for i in range(n)]

def run(s):
    phi = {m * m: 2 for m in range(1, 50) if m * m < N}
    S = power_of_series(phi, 2 * s)
    nt = (s - 1) // 4
    sa = [0] * N; sb = [0] * N
    for m in range(1, N):
        for n in range(m, N, m):
            sa[n] += chi(m) * m ** (s - 1)
            sb[n] += chi(n // m) * m ** (s - 1)
    L = Fr(EUL[s - 1], 2)
    alpha = 1 / L
    EA = [Fr(1)] + [2 * alpha * sa[n] for n in range(1, N)]
    EB = [Fr(0)] + [Fr(2 * sb[n]) for n in range(1, N)]
    P = [product_pq(i, 4 * s - 24 * i, 24 * i - 2 * s) for i in range(1, nt + 1)]
    rows, rhs = [], []
    for n in range(1, nt + 2):
        rows.append([EB[n]] + [Fr(P[i][n]) for i in range(nt)]); rhs.append(Fr(S[n]) - EA[n])
    sol = solve_exact(rows, rhs); beta, ks = sol[0], sol[1:]
    bad = sum(1 for n in range(1, N) if Fr(S[n]) - EA[n] - beta * EB[n] != sum(ks[i] * P[i][n] for i in range(nt)))
    num = abs(EUL[s - 1])
    raw = [k * num for k in ks]
    assert all(r.denominator == 1 for r in raw), 'raw coefficients are not integers'
    raw = [int(r) for r in raw]
    g = gcd(*raw, 2 * num) if len(raw) > 1 else gcd(raw[0], 2 * num)
    return dict(s=s, nt=nt, beta=beta, ks=ks, bad=bad, num=num, left=2 * num // g, coefs=[r // g for r in raw], exps=[(4 * s - 24 * i, 24 * i - 2 * s) for i in range(1, nt + 1)])

printed = {5: (5, [16]), 9: (1385, [24416, -256])}      # his printed lines (R18-0299), as quoted in ramB's harness table F_TABLE
for s in (5, 9, 13, 17, 21, 25, 29):
    r = run(s)
    n = r['nt']
    line = f"{r['left']} f_{2*s}(q) = " + ' + '.join(f"{c} f^{b}(-q) f^{a}(q^2)" for c, (b, a) in zip(r['coefs'], r['exps']))
    print(f"s = {s} ({2*s} squares), {n} products, unknown beta = {r['beta']}, addresses 1..{N-1} failing the identity: {r['bad']}   [{(time.perf_counter_ns()-t0)//10**6} ms]")
    print('   ' + line)
    last, second = r['coefs'][-1], (r['coefs'][-2] if n > 1 else None)
    pred_last = -((-16) ** n)
    print(f"   last coefficient {last}; -(-16)^{n} = {pred_last}; equal: {last == pred_last}")
    if n > 1:
        pred_second = (-1) ** n * Fr(2) ** (s - 13) * (5 ** (s - 1) + 4 * s - 5)      # exact rational: 2^(s-13) is 1/16 at s = 9 (the first version skipped s < 13 and printed None, so s = 9 showed "equal: False" although the formula gives 24416)
        shown = pred_second.numerator if pred_second.denominator == 1 else pred_second
        print(f"   second-last coefficient {second}; ramB's fitted formula (-1)^n 2^(s-13) (5^(s-1) + 4s - 5) = {shown}; equal: {second == pred_second}")
    print(f"   beta = {r['beta']}; |last cusp coefficient| / left (raw k_last) = {abs(Fr(2 * r['coefs'][-1], 2 * r['left'])) if False else abs(r['ks'][-1])}; equal in size to beta: {abs(r['ks'][-1]) == r['beta']}; sign of k_last = {'+' if r['ks'][-1] > 0 else '-'}")
    sys.stdout.flush()
    if s in printed:
        print(f"   his printed line for s = {s}: left {printed[s][0]}, coefficients {printed[s][1]}; equal: {(r['left'], r['coefs']) == printed[s]}")
print(f"total {(time.perf_counter_ns()-t0)//10**6} ms")
