# exploration only (disclosed in prereg): cascade series, Table 3, Table VI, Theorem 9, lane laws
from fractions import Fraction as F
from math import comb, gcd
import time
t0 = time.time()
N = 90
def smul(a, b, n=N):
    r = [0]*n
    for i, x in enumerate(a):
        if x == 0 or i >= n: continue
        for j, y in enumerate(b):
            if i+j >= n: break
            r[i+j] += x*y
    return r
def sinv(a, n=N):
    b = [0]*n; b[0] = a[0]
    for k in range(1, n):
        s = 0
        for m in range(1, k+1):
            if m < len(a): s += a[m]*b[k-m]
        b[k] = -s*a[0]
    return b
def spow(a, e, n=N):
    if e < 0: a = sinv(a, n); e = -e
    r = [1]+[0]*(n-1); base = (a+[0]*n)[:n]
    while e:
        if e & 1: r = smul(r, base, n)
        e >>= 1
        if e: base = smul(base, base, n)
    return r
def theta(n=N, sign=1):
    r = [0]*n
    k = 0
    while k*k < n:
        r[k*k] += (1 if k == 0 else 2*(sign**k))
        k += 1
    return r
th3 = theta(N, 1); th4 = theta(N, -1)
A = smul(th3, th3)
# r_2 oracle
r2 = [0]*N
for x in range(-10, 11):
    for y in range(-10, 11):
        if x*x+y*y < N: r2[x*x+y*y] += 1
print('A = theta^2 == r2 by brute force:', A == r2)
# eta quotient form (repo style)
def euler_prod(n, m, sg):
    # prod_{k>=1} (1 - (sg*q)^(m k))
    r = [1]+[0]*(n-1)
    k = 1
    while m*k < n:
        fac = [0]*n; fac[0] = 1; fac[m*k] -= sg**(m*k)
        r = smul(r, fac, n); k += 1
    return r
fmq = euler_prod(N, 1, -1); fq2 = euler_prod(N, 2, 1)
A2 = smul(spow(fmq, 4), spow(fq2, -2))
print('A == fmq^4/fq2^2:', A2 == A)
# theta-based t: t = q S^4 th4^4 / th3^8, S = sum_{n>=0} q^{n(n+1)}
S = [0]*N; k = 0
while k*(k+1) < N: S[k*(k+1)] += 1; k += 1
num = smul(spow(S, 4), spow(th4, 4))
tA = [0]+smul(num, spow(th3, -8))[:N-1]
tB = [0]+smul(spow(fq2, 24), spow(fmq, -24))[:N-1]
print('t(theta-based) == t(eta-based):', tA == tB, tA[:6])
t = tA
# powers of t
TP = [None, t]
for j in range(2, N): TP.append(smul(TP[-1], t))
def in_t(F_, J):
    # expand series F_ (list) in powers of t: F_ = sum u_j t^j
    rem = F_[:]
    u = [0]*(J+1)
    for j in range(1, J+1):
        u[j] = rem[j]   # coefficient of q^j; t^j = q^j + ...
        if u[j]:
            for m in range(N): rem[m] -= u[j]*TP[j][m]
    return u
def ucol(s, J):
    Ams = spow(A, -s)
    return in_t([0]+Ams[:N-1], J)
for s in (11, 15, 9, 0, 6, 13):
    u = ucol(s, 8)
    print('s', s, u[2:9])
T3 = {0: [24, 852, 35744, 1645794, 80415216, 4094489992, 214888573248],
      6: [0, 12, 576, 27450, 1357248, 69416728, 3648839040],
      9: [-12, -192, -6208, -249570, -11213352, -539261216, -27153163776],
      11: [-20, -248, -7904, -315770, -14138936, -678476272, -34111822528],
      13: [-28, -240, -7936, -319442, -14348232, -689687744, -34712141440],
      15: [-36, -168, -6816, -283626, -12917976, -625709456, -31645014336]}
print('Table3 all 42:', all(ucol(s, 8)[2:9] == v for s, v in T3.items()))
print('u17', ucol(17, 6)[1:7])
# mod 4 of u_n(11)
u11 = ucol(11, 12)
print('u_n(11) mod 4, n=2..12:', [u11[n] % 4 for n in range(2, 13)], 'mod 2:', [u11[n] % 2 for n in range(2, 13)])
# Eisenstein and k
def euler_nums(m):
    E = [1]
    for k in range(1, m+1):
        E.append(-sum(comb(2*k, 2*i)*E[i] for i in range(k)))
    return E
def chi(n): return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
def divs(n): return [d for d in range(1, n+1) if n % d == 0]
def Vn(s, n):
    E = euler_nums((s-1)//2)[(s-1)//2]
    Ns = F(abs(E), 2)
    a = sum(chi(d)*d**(s-1) for d in divs(n)) + (-1)**((s-1)//2)*2**(s-1)*sum(chi(n//d)*d**(s-1) for d in divs(n))
    Es = F(4, E)*a
    As = spow(A, s)
    return Ns*(As[n]) - Ns*Es, Ns, E
for s, kk in ((11, (1109416, -944768)), (15, (5980796664, -42401497344, 1224439808))):
    d = (s-1)//4
    As = spow(A, s)
    V = {}
    for n in range(1, 61):
        V[n], Ns, E = Vn(s, n)
        assert V[n].denominator == 1, (s, n)
    c = lambda n, j: smul(As, TP[j])[n]
    cache = {j: smul(As, TP[j]) for j in range(1, d+1)}
    ok = all(V[n] == sum(cache[j][n]*kk[j-1] for j in range(1, d+1)) for n in range(1, 61))
    print('s', s, 'd', d, 'cascade identity n<=60:', ok, 'N_s', Ns, 'E', E)
    # solve k myself
    ks = []
    for n in range(1, d+1):
        ks.append(V[n] - sum(cache[j][n]*ks[j-1] for j in range(1, n)))
    print('  solved k:', [int(x) for x in ks])
    # Theorem 9
    u = ucol(s, 60)
    for e1 in (6144, 7):
        kp = [kk[j-1] + e1*u[j] for j in range(1, d+1)]
        R = {n: V[n] - sum(cache[j][n]*kp[j-1] for j in range(1, d+1)) for n in range(1, 40)}
        pred = {n: (-e1 if n == 1 else (0 if n <= d else e1*sum(smul(As, TP[j])[n]*u[j] for j in range(d+1, n+1)))) for n in range(1, 40)}
        print('  e1', e1, 'Thm9 holds n<40:', R == pred, 'R1', R[1], 'gcd R_{d+1..8}', __import__('functools').reduce(gcd, [abs(int(R[n])) for n in range(d+1, 9)]), 'gcd R_{d+1..9}', __import__('functools').reduce(gcd, [abs(int(R[n])) for n in range(d+1, 10)]))
print('time', round(time.time()-t0, 1))
