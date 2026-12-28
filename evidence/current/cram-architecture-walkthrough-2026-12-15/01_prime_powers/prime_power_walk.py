# prime_power_walk.py -- exact integers only (A1). No float, no Garner, no mixed radix,
# no Fermat inverse, no extended Euclid, no stored inverse. K is read lazily by one subtraction.
import random, sys, time
from math import gcd, isqrt
from itertools import combinations, product
random.seed(36037)
SAFE = [2, 3, 5, 7, 11, 13]
checks = breaks = 0
def chk(ok):
    global checks, breaks
    checks += 1
    if not ok: breaks += 1

# ---------------------------------------------------------------- S1
print("S1  Fermat inversion u^(m-2) on a prime-power lane m = p^k")
print("    law (proved): right on exactly p-1 of the p^(k-1)(p-1) units")
rows = []
for p in SAFE + [17, 19]:
    for k in (1, 2, 3, 4):
        m = p ** k
        if m > 30000: continue
        units = [u for u in range(1, m) if u % p]
        right = sum(1 for u in units if (u * pow(u, m - 2, m)) % m == 1)
        chk(right == p - 1 and len(units) == p ** (k - 1) * (p - 1))
        rows.append((m, p, k, right, len(units)))
for m, p, k, right, n in rows:
    if m in (4, 8, 9, 27, 25, 49, 121, 169, 1331, 11, 13):
        print("    lane %-5d = %d^%d : right on %d of %d units" % (m, p, k, right, n))
print("    lanes checked: %d, law held on all: %s" % (len(rows), all(r[3] == r[1] - 1 for r in rows)))

# ---------------------------------------------------------------- S2
def small_factor(n, bound=2000000):
    for d in range(2, min(isqrt(n), bound) + 1):
        if n % d == 0: return d
    return 0
print()
print("S2  Star tower: P(t+1) = P(t)*(P(t)+1), anchor A(t) = P(t)+1, K read as (r - v) mod A")
LIMIT_BITS = 1200000
VIEW_P = SAFE + [17, 19]
VIEW_K = (1, 2, 6, 64)
for seed in (36, 30030):
    P = seed; t = 0; t0 = time.time(); views = 0; reads = 0; composite_seen = []
    while True:
        A = P + 1
        chk(gcd(P, A) == 1)                      # adjacency gives coprimality
        if A < 4 * 10 ** 12:
            f = small_factor(A)
            composite_seen.append((t, A, f))
        X = random.randrange(P * A)              # anywhere in this rung's window
        r = X % P; v = X % A                     # the two readings
        K = (r - v) % A                          # inverse of P mod A is -1, read off
        chk(K == X // P); reads += 1
        for p in VIEW_P:
            for k in VIEW_K:
                q = p ** k                       # prime-power view, read from (r, K) only
                chk((r % q + (K % q) * (P % q)) % q == X % q); views += 1
        bits = P.bit_length()
        if bits > LIMIT_BITS: break
        P = P * A; t += 1
    print("    seed %-5d: rungs 0..%d, top modulus %d bits, %d lazy K reads, %d prime-power views, %ds"
          % (seed, t, bits, reads, views, int(time.time() - t0)))
    for tt, A, f in composite_seen:
        print("        anchor A(%d) = %d : %s" % (tt, A, ("composite = %d * %d" % (f, A // f)) if f else "prime"))

# ---------------------------------------------------------------- S3
def det(Mx):
    n = len(Mx); a = [row[:] for row in Mx]; sign = 1; prev = 1
    for i in range(n - 1):
        if a[i][i] == 0:
            for j in range(i + 1, n):
                if a[j][i] != 0:
                    a[i], a[j] = a[j], a[i]; sign = -sign; break
            else: return 0
        for j in range(i + 1, n):
            for c in range(i + 1, n):
                a[j][c] = (a[j][c] * a[i][i] - a[j][i] * a[i][c]) // prev
        prev = a[i][i]
    return sign * a[n - 1][n - 1]
N = 8
H = [[0] * N for _ in range(N)]
for i in range(N):
    H[i][i] = 3; H[i][(i + 1) % N] = 1; H[i][(i - 1) % N] = 1
D = det(H)
def factor(n):
    out = []; d = 2
    while d * d <= n:
        e = 0
        while n % d == 0: n //= d; e += 1
        if e: out.append((d, e))
        d += 1
    if n > 1: out.append((n, 1))
    return out
print()
print("S3  Heat stencil [1,3,1], dimension 8, periodic: one exact determinant")
print("    det = %d = %s" % (D, " * ".join("%d^%d" % pe for pe in factor(D))))
lanes = [2, 3, 5, 7, 11, 13, 17, 19, 998244353]
sing = [p for p in lanes if D % p == 0]; rev = [p for p in lanes if D % p]
print("    singular lanes  = %s   (V7 arrow test: [3, 5, 7])" % sing)
print("    reversible lanes = %s" % rev)
chk(sing == [3, 5, 7] and rev == [2, 11, 13, 17, 19, 998244353])
# invariant factors from gcds of k x k minors
dk = [1]
for k in range(1, N + 1):
    g = 0
    for R in combinations(range(N), k):
        for C in combinations(range(N), k):
            g = gcd(g, det([[H[i][j] for j in C] for i in R]))
            if g == 1: break
        if g == 1: break
    dk.append(g)
inv = [dk[k] // dk[k - 1] for k in range(1, N + 1)]
print("    invariant factors = %s" % inv)
def fiber(m):
    L = 1
    for d in inv: L *= gcd(d, m)
    return L
for m in (2, 3, 4, 5):                           # brute-force kernel count against the formula
    cnt = 0
    for vec in product(range(m), repeat=N):
        if all((3 * vec[i] + vec[(i + 1) % N] + vec[(i - 1) % N]) % m == 0 for i in range(N)): cnt += 1
    chk(cnt == fiber(m))
print("    states merged per output (fiber size L) at each view of a one-way prime:")
for p in (3, 5, 7):
    print("        p=%d : " % p + ", ".join("lane %d -> L=%d" % (p ** k, fiber(p ** k)) for k in (1, 2, 3, 4)))
print("    reversible prime powers: " + ", ".join("lane %d -> L=%d" % (m, fiber(m)) for m in (4, 8, 121, 169, 11 ** 6)))

# ---------------------------------------------------------------- S4
print()
print("S4  Uploaded V7 note, eq (1.5): a target lane emitted without K is off by M*K mod q")
TARGETS = [17, 19, 998244353, 4, 8, 9, 25, 27, 49, 121, 169, 11 ** 6, 39, 1147, 30030]
def run(M, xs):
    A = M + 1; bad = 0; law = 0; fixed = 0; n = 0
    for X in xs:
        r = X % M; v = X % A; K = (r - v) % A
        for q in TARGETS:
            n += 1
            plain = r % q                         # canonical-range emission, no K
            if plain != X % q: bad += 1
            if (plain != X % q) == ((M * (X // M)) % q != 0): law += 1
            if (plain + (K % q) * (M % q)) % q == X % q: fixed += 1
    chk(law == n and fixed == n)
    return n, bad, law, fixed
n, bad, law, fixed = run(36, range(36 * 37))
print("    shell 36, anchor 37, every X in [0,1332): %d lane reads; without K %d not authentic; "
      "defect law held %d; with K read from the anchor %d authentic" % (n, bad, law, fixed))
n, bad, law, fixed = run(30030, [random.randrange(30030 * 30031) for _ in range(60000)] + [0, 30029, 30030, 30030 * 30031 - 1])
print("    Safe Basis 30030, anchor 30031, %d sampled X in [0, 901830930): %d lane reads; without K %d not authentic; "
      "defect law held %d; with K read from the anchor %d authentic" % (60004, n, bad, law, fixed))
print()
print("TOTAL checks=%d breaks=%d" % (checks, breaks))
