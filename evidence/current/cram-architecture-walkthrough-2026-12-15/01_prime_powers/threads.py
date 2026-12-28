# exact integers only
from math import gcd
from itertools import combinations
def absorb(seed, p, cap=400):
    x = seed % p; seen = {}
    t = 0
    while x not in seen and t < cap:
        if (x + 1) % p == 0: return ("rung %d" % t)
        if x == 0: return "in shell"
        seen[x] = t; x = (x * (x + 1)) % p; t += 1
    return "never"
primes = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73]
print("T1  When does prime p first divide an anchor of the star tower? (orbit of the seed under x -> x(x+1) mod p; finite, so 'never' is proved)")
for seed in (36, 30030):
    print("    seed %d: " % seed + "; ".join("%d %s" % (p, absorb(seed, p)) for p in primes))
def det(Mx):
    n = len(Mx); a = [r[:] for r in Mx]; s = 1; prev = 1
    for i in range(n - 1):
        if a[i][i] == 0:
            for j in range(i + 1, n):
                if a[j][i] != 0: a[i], a[j] = a[j], a[i]; s = -s; break
            else: return 0
        for j in range(i + 1, n):
            for c in range(i + 1, n):
                a[j][c] = (a[j][c] * a[i][i] - a[j][i] * a[i][c]) // prev
        prev = a[i][i]
    return s * a[n - 1][n - 1]
N = 8
H = [[0]*N for _ in range(N)]
for i in range(N): H[i][i] = 3; H[i][(i+1)%N] = 1; H[i][(i-1)%N] = 1
def mul(A, B): return [[sum(A[i][k]*B[k][j] for k in range(N)) for j in range(N)] for i in range(N)]
def invf(Mx):
    dk = [1]
    for k in range(1, N + 1):
        g = 0
        for R in combinations(range(N), k):
            for C in combinations(range(N), k):
                g = gcd(g, det([[Mx[i][j] for j in C] for i in R]))
                if g == 1: break
            if g == 1: break
        dk.append(g)
    return [dk[k] // dk[k-1] for k in range(1, N + 1)]
print("T2  Folded heat operator H^n: invariant factors, then states merged per output at prime and prime-power views")
Hn = H
for n in (1, 2, 3):
    f = invf(Hn)
    def L(m):
        o = 1
        for d in f: o *= gcd(d, m)
        return o
    print("    n=%d: last two invariant factors %s | lane 3:%d 9:%d 27:%d | lane 5:%d 25:%d 125:%d | lane 7:%d 49:%d 343:%d | lane 121:%d"
          % (n, f[-2:], L(3), L(9), L(27), L(5), L(25), L(125), L(7), L(49), L(343), L(121)))
    Hn = mul(Hn, H)
