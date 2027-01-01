"""Ramanujan's third-order f(q) = sum_n q^{n^2} / (-q;q)_n^2 at odd-order roots of unity.
For odd m, prod_{j=1}^{m} (1 + z^j) = 2 at a primitive m-th root z, and z^{(n+m)^2} = z^{n^2}, so
term(n+m) = term(n)/4 and the n-series converges to
        f(z) = (4/3) * sum_{n=0}^{m-1} z^{n^2} / (-z;z)_n^2 .
The value is computed exactly in Q(z) = Q[x]/Phi_m(x) with integer/Fraction coefficients.
Reading note: status words are not verdicts; every result stays active."""
from fractions import Fraction as Fr
import math

_CYC = {}
def cyclotomic(m):
    if m in _CYC: return _CYC[m]
    # Phi_m via x^m - 1 = prod_{d|m} Phi_d, exact integer polynomial division (coeffs low -> high)
    phis = {}
    for d in range(1, m+1):
        if m % d: continue
        num = [-1] + [0]*(d-1) + [1]
        for e in range(1, d):
            if d % e == 0: num = pdiv(num, phis[e])[0]
        phis[d] = num
    _CYC[m] = phis[m]
    return phis[m]

def trim(p):
    while len(p) > 1 and p[-1] == 0: p = p[:-1]
    return p

def pdiv(a, b):
    a = [Fr(x) for x in a]; b = trim([Fr(x) for x in b]); q = [Fr(0)]*max(1, len(a)-len(b)+1)
    while len(trim(a)) >= len(b) and any(a):
        a = trim(a); s = len(a)-len(b); c = a[-1]/b[-1]; q[s] = c
        for i, x in enumerate(b): a[i+s] -= c*x
    return q, trim(a) if a else [Fr(0)]

def pmul(a, b, mod):
    r = [Fr(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): r[i+j] += x*y
    return pdiv(r, mod)[1]

def pinv(a, mod):    # extended Euclid over Q
    r0, r1 = [Fr(x) for x in mod], trim([Fr(x) for x in a]); s0, s1 = [Fr(0)], [Fr(1)]
    while not (len(r1) == 1 and r1[0] == 0):
        q, r = pdiv(r0, r1)
        r0, r1 = r1, r
        qs = [Fr(0)]*(len(q)+len(s1)-1)
        for i, x in enumerate(q):
            for j, y in enumerate(s1): qs[i+j] += x*y
        n = max(len(s0), len(qs)); s0, s1 = s1, trim([(s0[i] if i < len(s0) else 0) - (qs[i] if i < len(qs) else 0) for i in range(n)])
    c = r0[0]
    return pdiv([x/c for x in s0], mod)[1]

def xpow(k, mod):
    p = [Fr(0)]*(k+1); p[k] = Fr(1); return pdiv(p, mod)[1]

def f_exact(m, a=1):     # f at z = zeta_m^a as a vector in the power basis 1, x, ..., x^{phi(m)-1}, x = zeta_m
    mod = cyclotomic(m); tot = [Fr(0)]; prod = [Fr(1)]
    for n in range(m):
        if n:
            prod = pmul(prod, [Fr(1)] + [Fr(0)]*0, mod)
            prod = pmul(prod, pdiv([1] + [0]*((a*n) % m - 1) + [1] if (a*n) % m else [2], mod)[1], mod)
        term = pmul(xpow((a*n*n) % m, mod), pinv(pmul(prod, prod, mod), mod), mod)
        tot = [ (tot[i] if i < len(tot) else 0) + (term[i] if i < len(term) else 0) for i in range(max(len(tot), len(term)))]
    v = [Fr(4, 3)*x for x in tot]
    d = len(mod) - 1
    return v + [Fr(0)]*(d - len(v)), mod

m = 7
print("== 1. f at the primitive 7th roots, exact coordinates in the basis 1, z, ..., z^5 (z = e^{2 pi i/7})")
vals = {}
for a in range(1, 7):
    v, mod = f_exact(m, a); vals[a] = v
    print(f"  f(z^{a}) = [" + ", ".join(str(c) for c in v) + "]")
den = sorted({c.denominator for v in vals.values() for c in v})
print("  denominators that occur:", den)
print("== 2. Galois action sigma_a: z -> z^a, as an integer 6x6 matrix on the power basis; check f(z^a) = sigma_a(f(z))")
mod = cyclotomic(m)
def sigma(a):
    cols = [xpow((a*i) % m, mod) for i in range(6)]
    return [[ (cols[j][i] if i < len(cols[j]) else 0) for j in range(6)] for i in range(6)]
ok = True
for a in range(1, 7):
    S = sigma(a); img = [sum(S[i][j]*vals[1][j] for j in range(6)) for i in range(6)]
    ok &= img == vals[a]
    if a == 3: print("  sigma_3 (a generator of (Z/7)^*):"); [print("   ", [int(x) for x in row]) for row in S]
print("  f(z^a) == sigma_a(f(z)) for a = 1..6:", ok)
# exact trace: Tr(z^i) = 6 if i == 0 else -1
trace = sum(c * (6 if i == 0 else -1) for i, c in enumerate(vals[1]))
print("  exact trace Tr f(z) = sum_a f(z^a) =", trace)
print("== 3. exact: two periods of the defining n-series equal (1 + 1/4) times one period, at every 7th root")
for a in range(1, 7):
    md = cyclotomic(m); tot1 = [Fr(0)]; tot2 = [Fr(0)]; prod = [Fr(1)]
    for n in range(2*m):
        if n:
            k = (a*n) % m
            prod = pmul(prod, [Fr(1)] + [Fr(0)]*(k-1) + [Fr(1)] if k else [Fr(2)], md)
        term = pmul(xpow((a*n*n) % m, md), pinv(pmul(prod, prod, md), md), md)
        add = lambda u, v: [(u[i] if i < len(u) else 0) + (v[i] if i < len(v) else 0) for i in range(max(len(u), len(v)))]
        if n < m: tot1 = add(tot1, term)
        tot2 = add(tot2, term)
    print(f"  a={a}: series(2m) == (5/4) series(m) exactly: {trim(tot2) == trim([Fr(5, 4)*x for x in tot1])}")
print("== 4. exact period identity prod_(j=1..m)(1 + x^j) = 2 in Z[x]/Phi_m, every odd m = 3..301")
print("  (cyclic product in Z[x]/(x^m - 1), then reduced by Phi_m; z^((n+m)^2) = z^(n^2) since (n+m)^2 = n^2 mod m)")
bad = []
for mm in range(3, 302, 2):
    v = [0]*mm; v[0] = 1
    for j in range(1, mm+1):
        k = j % mm
        v = [v[i] + v[(i - k) % mm] for i in range(mm)]      # multiply by (1 + x^k) mod x^m - 1
    rem = pdiv(v, cyclotomic(mm))[1]
    if trim(rem) != [Fr(2)]: bad.append(mm)
print("  odd m where the identity does not hold:", bad if bad else "none", f"({len(range(3, 302, 2))} orders checked)")
print("  Galois carries the a = 1 identity to every primitive root of each order.")
