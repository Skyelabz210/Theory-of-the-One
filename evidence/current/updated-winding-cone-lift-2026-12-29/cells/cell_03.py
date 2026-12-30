# Cell 3 of the session notebook (notebook.ipynb in this folder).
# Ramanujan's third-order f on the three star points: compensated value at order 36, on-circle convergence at 37 and 73, radial approach on the real axis, packets as an operator
# Run run_a8f3dx7kh0qscpac328es9xzma, admitted 2026-12-28 17:48:06 UTC, 0.4 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import math, os, time
from fractions import Fraction
t0 = time.time()
LOG = []
def P(*a):
    s = " ".join(str(v) for v in a); print(s); LOG.append(s)

def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        if u:
            for j, v in enumerate(b): out[i + j] += u * v
    return out
def prem(a, m):                                  # remainder by a monic integer polynomial
    a = a[:]; dm = len(m) - 1
    for i in range(len(a) - 1, dm - 1, -1):
        c = a[i]
        if c:
            for j in range(dm + 1): a[i - dm + j] -= c * m[j]
    a = a[:dm]
    return a + [0] * (dm - len(a))
def pdiv_exact(a, m):
    a = a[:]; dm = len(m) - 1; q = [0] * (len(a) - dm)
    for i in range(len(a) - 1, dm - 1, -1):
        c = a[i]; q[i - dm] = c
        if c:
            for j in range(dm + 1): a[i - dm + j] -= c * m[j]
    assert not any(a)
    return q
_phi = {}
def Phi(h):                                      # cyclotomic polynomial by exact division of x^h - 1
    if h not in _phi:
        p = [-1] + [0] * (h - 1) + [1]
        for d in range(1, h):
            if h % d == 0: p = pdiv_exact(p, Phi(d))
        _phi[h] = p
    return _phi[h]
def vec(exps, h, sign=1):
    v = [0] * h
    for e in exps: v[e % h] += sign
    return v
def show(c): return "[" + ", ".join(str(v) for v in c) + "]"

P("== R1. f(q) = sum q^(n^2) / ((1+q)(1+q^2)...(1+q^n))^2 at even order 2k: the compensated radial value of the theorem quoted in the Volume 2 audit ==")
P("value = -4 sum_{n=0}^{k-1} z^(n+1) prod_{j=1}^{n} (1+z^j)^2, reduced modulo the cyclotomic polynomial of order 2k (coefficients of 1, z, z^2, ...)")
def for_value(k):
    h = 2 * k; ph = Phi(h); mul = lambda a, b: prem(pmul(a, b), ph)
    one = prem([1], ph); tot = [0] * (len(ph) - 1); prod = one
    for n in range(k):
        if n >= 1:
            fac = prem(vec([0, n], h), ph); prod = mul(mul(prod, fac), fac)
        tot = [u + v for u, v in zip(tot, mul(prem(vec([n + 1], h), ph), prod))]
    return [-4 * c for c in tot]
vals = {}
for k in (1, 2, 3, 6, 9, 18):
    vals[k] = for_value(k); P(f"order {2*k:2d} (k = {k:2d}): {show(vals[k])}")
P("checks against the audit's two values: order 2 gives 4:", vals[1] == [4], "; order 4 gives 4i:", vals[2] == [0, 4])
h = 36; ph = Phi(h); mul = lambda a, b: prem(pmul(a, b), ph)
P("cyclotomic polynomial of order 36:", show(ph), "(z^12 - z^6 + 1)")
norm = prem([1], ph)
for g in range(1, h):
    if math.gcd(g, h) == 1:
        conj = [0] * h
        for i, c in enumerate(vals[18]): conj[(g * i) % h] += c
        norm = mul(norm, prem(conj, ph))
P("product of the order-36 value over its 12 conjugates (z -> z^g, g prime to 36):", show(norm))
half = prem([1], ph)
for j in range(1, 19): half = mul(half, prem(vec([0, j], h), ph))
P("at order 36 the denominator (1+z)(1+z^2)...(1+z^18) reduces to:", show(half), "-> zero from n = 18 on (the factor 1 + z^18): the series has no value there and needs its compensation")

P("")
P("== R2. Odd orders (1, 3, 9, and the anchors 37, 73): the series converges on the circle itself ==")
P("for odd h: (1+z)(1+z^2)...(1+z^h) = 2 at a primitive h-th root, z^((n+h)^2) = z^(n^2), so each lap of h terms is the previous lap divided by 4: f(z) = (4/3) T_h, T_h = sum_{n=0}^{h-1} z^(n^2) / ((1+z)...(1+z^n))^2")
P("inverse used, exact with integer coefficients: 1/(1+y) = -(y + y^3 + ... + y^(h-2)) for y^h = 1, y != 1")
def odd_T(h):
    ph = Phi(h); mul = lambda a, b: prem(pmul(a, b), ph)
    one = prem([1], ph); T = one[:]; invP = one[:]; Pf = one[:]; invok = True
    for n in range(1, h):
        fac = prem(vec([0, n], h), ph)
        inv = prem(vec([n * i for i in range(1, h - 1, 2)], h, -1), ph)
        invok &= (mul(fac, inv) == one)
        invP = mul(invP, inv); Pf = mul(Pf, fac)
        T = [u + v for u, v in zip(T, mul(prem(vec([n * n], h), ph), mul(invP, invP)))]
    return T, (Pf == one), invok
for h in (1, 3, 9, 37, 73):
    T, lap, invok = odd_T(h)
    P(f"order {h}: every inverse checked: {invok}; (1+z)...(1+z^(h-1)) = 1 (so the lap product is 2): {lap}; T_{h} has {len(T)} integer coefficients, largest in size {max(abs(c) for c in T)}")
    P(f"   T_{h} = {show(T)}")
P("orders of the eigenvalues of the engine step (N-th roots of unity): number with odd order = odd part of N")
for N in (36, 30030, 97236, 510510):
    odd = N
    while odd % 2 == 0: odd //= 2
    P(f"   N = {N}: {odd} of {N} eigenvalues have odd order (f converges on them), {N - odd} have even order (compensation needed)")

P("")
P("== R3. Approach along the radius at the order-1 point: exact enclosures of f(t), t -> 1, against (4/3) T_1 = 4/3 ==")
P("tail bound (mine): each factor t^(2j-1)/(1+t^j)^2 = (1/t)(t^j/(1+t^j))^2 <= 1/(4t), so term n <= (1/(4t))^n; terms are positive, so f lies in [S_N, S_N + rho^(N+1)/(1-rho)], rho = 1/(4t)")
def fl(fr, k=20):
    q = (fr.numerator * 10**k) // fr.denominator; s = str(q).rjust(k + 1, "0"); return s[:-k] + "." + s[-k:]
for t in (Fraction(1, 2), Fraction(3, 4), Fraction(9, 10), Fraction(99, 100), Fraction(999, 1000)):
    tot = Fraction(0); den = Fraction(1); Nn = 80
    for n in range(Nn + 1):
        if n >= 1: den *= (1 + t**n) ** 2
        tot += t ** (n * n) / den
    rho = 1 / (4 * t); hi = tot + rho ** (Nn + 1) / (1 - rho)
    P(f"t = {t}: f(t) in [{fl(tot)}, {fl(hi)}...]; 4/3 - f(t) in [{fl(Fraction(4, 3) - hi)}, {fl(Fraction(4, 3) - tot)}]; enclosure width below 10^-20: {hi - tot < Fraction(1, 10**20)}")

P("")
P("== R4. The series as an operator on the ring: packets of f_N(tU) in the position basis, values f_N(t z^k) on the eigenvectors (ring Z_4, t = 1/2, 6 terms) ==")
N = 4; t = Fraction(1, 2); terms = 6
def cmul(a, b):
    out = [Fraction(0)] * N
    for i, u in enumerate(a):
        if u:
            for j, v in enumerate(b): out[(i + j) % N] += u * v
    return out
def cinv_1py(a, n):                               # inverse of 1 + a u^n in Q[u]/(u^N - 1)
    y = [Fraction(0)] * N; y[n % N] = -a
    acc = [Fraction(1)] + [Fraction(0)] * (N - 1); s = acc[:]
    for _ in range(N - 1):
        acc = cmul(acc, y); s = [p + q for p, q in zip(s, acc)]
    return [v / (1 - (-a) ** N) for v in s]
Fp = [Fraction(0)] * N; invden = [Fraction(1)] + [Fraction(0)] * (N - 1)
for n in range(terms):
    if n >= 1:
        iv = cinv_1py(t ** n, n); invden = cmul(cmul(invden, iv), iv)
    mono = [Fraction(0)] * N; mono[(n * n) % N] = t ** (n * n)
    Fp = [p + q for p, q in zip(Fp, cmul(mono, invden))]
P("packets (first column of the circulant f_N(tU)):", [str(v) for v in Fp])
def gmul(a, b): return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])
def ginv(a):
    nn = a[0] * a[0] + a[1] * a[1]; return (a[0] / nn, -a[1] / nn)
ipow = [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)), (Fraction(-1), Fraction(0)), (Fraction(0), Fraction(-1))]
allok = True
for k in range(4):
    ev = (Fraction(0), Fraction(0))
    for r in range(N):
        z = ipow[(k * r) % 4]; ev = (ev[0] + Fp[r] * z[0], ev[1] + Fp[r] * z[1])
    q = (t * ipow[k][0], t * ipow[k][1]); direct = (Fraction(0), Fraction(0)); dn = (Fraction(1), Fraction(0)); qp = (Fraction(1), Fraction(0)); qpows = [qp]
    for n in range(1, terms * terms): qp = gmul(qp, q); qpows.append(qp)
    for n in range(terms):
        if n >= 1:
            f1 = (1 + qpows[n][0], qpows[n][1]); dn = gmul(dn, gmul(f1, f1))
        term = gmul(qpows[n * n], ginv(dn)); direct = (direct[0] + term[0], direct[1] + term[1])
    allok &= (ev == direct)
    P(f"   eigenvector k = {k} (eigenvalue i^{k}): from the packets {ev[0]} + ({ev[1]}) i ; computed directly at q = i^{k}/2: equal {ev == direct}")
P("packets reproduce the value on every eigenvector:", allok)

cache = os.path.join(os.environ.get("CS_WORKDIR", os.getcwd()), ".cache"); os.makedirs(cache, exist_ok=True)
open(os.path.join(cache, "log_ramanujan.txt"), "w").write("\n".join(LOG))
print("\n-- lines of the star log cut from the earlier display --")
s = open(os.path.join(cache, "log_star.txt")).read().split("\n")
i0 = next(i for i, l in enumerate(s) if l.startswith("winding classes visible")); i1 = next(i for i, l in enumerate(s) if l.startswith("tray 36 corrupted"))
for line in s[i0:i1 + 1]: print(line)
print("elapsed s", int(time.time() - t0))
