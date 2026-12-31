"""Ramanujan's third-order f(q) = sum_n q^{n^2} / (-q;q)_n^2 at odd-order roots of unity.
For odd m, prod_{j=1}^{m} (1 + z^j) = 2 at a primitive m-th root z, and z^{(n+m)^2} = z^{n^2}, so
term(n+m) = term(n)/4 and the n-series converges to
        f(z) = (4/3) * sum_{n=0}^{m-1} z^{n^2} / (-z;z)_n^2 .
The value is computed exactly in Q(z) = Q[x]/Phi_m(x) with integer/Fraction coefficients.
Reading note: status words are not verdicts; every result stays active."""
from fractions import Fraction as Fr
import cmath, math

def cyclotomic(m):
    # Phi_m via x^m - 1 = prod_{d|m} Phi_d, exact integer polynomial division (coeffs low -> high)
    phis = {}
    for d in range(1, m+1):
        if m % d: continue
        num = [-1] + [0]*(d-1) + [1]
        for e in range(1, d):
            if d % e == 0: num = pdiv(num, phis[e])[0]
        phis[d] = num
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

def evaluate(v, m, a=1):
    z = cmath.exp(2j*math.pi*1/m)
    return sum(complex(float(c))*z**i for i, c in enumerate(v))

def f_series(z, terms):  # the defining n-series, numerically
    s, prod = 0, 1
    for n in range(terms):
        if n: prod *= (1 + z**n)
        s += z**(n*n) / prod**2
    return s

def f_qseries_radial(z, t, N=4000):
    q = t*z; s, prod = 0, 1
    for n in range(N):
        if n: prod *= (1 + q**n)
        term = q**(n*n) / prod**2; s += term
        if abs(term) < 1e-18 and n > 10: break
    return s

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
tr = sum(evaluate(vals[a], m).real for a in range(1, 7))
# exact trace: Tr(z^i) = 6 if i == 0 else -1
trace = sum(c * (6 if i == 0 else -1) for i, c in enumerate(vals[1]))
print("  exact trace Tr f(z) = sum_a f(z^a) =", trace, "  float check", round(tr, 12))
print("== 3. closed form vs the defining n-series (numeric, 3*7 and 30*7 terms)")
for a in range(1, 7):
    z = cmath.exp(2j*math.pi*a/m); exact = evaluate(vals[a], m)
    # evaluate exact vector at z^a: vals[a] is in basis of x = zeta_7, so evaluate at zeta_7
    print(f"  a={a}: closed form {exact:.12f}  series(210 terms) {f_series(z, 210):.12f}  |diff| {abs(exact - f_series(z, 210)):.2e}")
print("== 4. radial approach |f(t z) - f(z)| for z = e^{2 pi i/7}")
z = cmath.exp(2j*math.pi/m); fz = evaluate(vals[1], m)
for t in [0.9, 0.99, 0.999, 0.9999]:
    print(f"  t={t}: |f(tz) - f(z)| = {abs(f_qseries_radial(z, t) - fz):.3e}")
print("== 5. every odd order m = 3..301, every primitive root (mpmath, 60 digits): period identity and closed form")
print("  exact: z^j (j=1..m) runs over all m-th roots w, so prod(1+w) = (-1)^m((-1)^m - 1) = 2 for odd m;")
print("  with z^((n+m)^2) = z^(n^2) this gives term(n+m) = term(n)/4 and the closed form, for every odd m.")
import mpmath
mpmath.mp.dps = 60
worstP = worstS = mpmath.mpf(0); count = 0
for mm in range(3, 302, 2):
    w = [mpmath.expjpi(mpmath.mpf(2*k)/mm) for k in range(mm)]
    for a in range(1, mm):
        if math.gcd(a, mm) != 1: continue
        s, prod = mpmath.mpc(0), mpmath.mpc(1)
        for n in range(2*mm):
            if n: prod *= (1 + w[(a*n) % mm])
            s += w[(a*n*n) % mm]/prod**2
            if n == mm - 1: closed = 4*s/3
            if n == mm: worstP = max(worstP, abs(prod - 2))
        worstS = max(worstS, abs(s - (1 - mpmath.mpf(4)**-2)*closed)/abs(closed)); count += 1
print(f"  {count} primitive roots; max |prod_(j=1..m)(1+z^j) - 2| = {mpmath.nstr(worstP, 5)}; max relative |series(2m) - (15/16) closed| = {mpmath.nstr(worstS, 5)}")
print("== 6. exact period identity in Q[x]/Phi_m for every odd m = 3..61 (a = 1; Galois carries it to every primitive root)")
bad = []
for mm in range(3, 62, 2):
    md = cyclotomic(mm); P = [Fr(1)]
    for j in range(1, mm+1):
        P = pmul(P, pdiv([1] + [0]*(j % mm - 1) + [1] if j % mm else [2], md)[1], md)
    if trim(P) != [Fr(2)]: bad.append(mm)
print("  odd m in 3..61 where prod_(j=1..m)(1+x^j) mod Phi_m != 2:", bad if bad else "none")
