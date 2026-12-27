"""Exact comparison of the partner series Psi0, Psi1 with U_5 of Ramanujan's sixth order sigma (exact ints).
Chen-Garvan Lemma 3.11: N_sigma(n) == (-1)^(n+1) H(12n-1) (mod 4). With 12(5m)-1 = 60m-1 and 12(5m+1)-1 = 60m+11:
   target0(m) = (-1)^(m+1) N_sigma(5m),   target1(m) = (-1)^m N_sigma(5m+1)    (both == H(M) mod 4 by their lemma)
D_i = target_i - Psi_i. Report: D_i == 0 mod 4 ?, and the first coefficients of D_i / 4.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
L = int(sys.argv[1]) if len(sys.argv) > 1 else 300
NS = 5*L + 2
# sigma(q) = sum_{n>=0} q^((n+1)(n+2)/2) (-q;q)_n / (q;q^2)_{n+1}
def mulpoly(a, b, N):
    s = [0]*(N+1)
    for i, x in enumerate(a):
        if x == 0: continue
        for j in range(0, N+1-i):
            y = b[j]
            if y: s[i+j] += x*y
    return s
def mul_1pk(a, k, sign, N):   # a * (1 + sign q^k)
    s = a[:]
    for i in range(N, k-1, -1): s[i] += sign*a[i-k]
    return s
def div_1mk(a, k, N):         # a / (1 - q^k)
    s = a[:]
    for i in range(k, N+1): s[i] += s[i-k]
    return s
sigma = [0]*(NS+1)
n = 0
while (n+1)*(n+2)//2 <= NS:
    t = [0]*(NS+1); t[(n+1)*(n+2)//2] = 1
    for i in range(1, n+1): t = mul_1pk(t, i, +1, NS)
    for i in range(0, n+1): t = div_1mk(t, 2*i+1, NS)
    sigma = [x+y for x, y in zip(sigma, t)]
    n += 1
# Psi0, Psi1 exact: numerator cone sums / theta4
N = L
def cone_partner(which):
    S = [0]*(N+1); n = 1 if which == 0 else 0
    while True:
        js = range(-n, n) if which == 0 else range(-n, n+1)
        base = n*(5*n-1)//2 if which == 0 else n*(5*n+3)//2
        sh = n if which == 0 else 2*n+1
        if min(base - j*(3*j+1)//2 for j in js) > N: break
        sn = 1 if n % 2 == 0 else -1
        for j in js:
            e = base - j*(3*j+1)//2
            if e <= N: S[e] += sn
            if e + sh <= N: S[e+sh] += (-sn if which == 0 else sn)
        n += 1
    return S
th4 = [0]*(N+1); th4[0] = 1
k = 1
while k*k <= N: th4[k*k] += 2*(-1)**k; k += 1
def div_series(a, b):
    s = [0]*(N+1)
    for i in range(N+1):
        v = a[i] - sum(b[j]*s[i-j] for j in range(1, i+1) if b[j])
        s[i] = v   # b[0] = 1
    return s
Psi0 = div_series(cone_partner(0), th4); Psi1 = div_series(cone_partner(1), th4)
t0 = [(-1)**(m+1)*sigma[5*m] for m in range(N+1)]
t1 = [(-1)**m*sigma[5*m+1] for m in range(N+1)]
for name, t, P, m0 in (("psi0", t0, Psi0, 1), ("psi1", t1, Psi1, 0)):
    D = [t[m] - P[m] for m in range(N+1)]
    bad = [m for m in range(m0, N+1) if D[m] % 4]
    print(name, "D = target - Psi: nonzero mod 4 at", bad[:10], "count", len(bad))
    print(name, "first D/4 (m from", m0, "):", [D[m]//4 if D[m] % 4 == 0 else ('*', D[m]) for m in range(m0, min(N, m0+40)+1)])
    print(name, "Psi first:", P[m0:m0+16]); print(name, "target first:", t[m0:m0+16])
