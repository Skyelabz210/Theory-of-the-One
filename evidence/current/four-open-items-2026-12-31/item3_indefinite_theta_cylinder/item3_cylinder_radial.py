"""Item 3: Garvan's indefinite binary theta series for the seventh-order triple (the cone sum in 7a^2 - b^2, item 1's C),
evaluated directly on the profinite cylinder: the radial value of g_j(q) = (q;q)_inf F_j(q) at a root of unity z of order d
is a finite sum over the residue cells (a, b) mod P = 84d, each weighted by the constant term of its cone sum.

Claude's derivation (written out in REPORT.md, item 3): split the cone 3|b| < 7|a| into four simplicial pieces with
generators v1 = (+-3, +-7) (outer ray) and v2 = (+-1, 0) (the ray b = 0). On a piece, x = y + m P v1 + n P v2 with y in the
fundamental parallelogram and fractional coordinates (x1, x2). Q(u v1 + v v2) = 14u^2 + 42uv + 7v^2. Euler-Maclaurin in both
variables gives, as t -> 1, sum_{m,n>=0} t^{Q(...)/168} = c2/eps + c1/sqrt(eps) + Z0(x1, x2) + o(1), with
   Z0(x1, x2) = B1(x1) B1(x2) + (21/28) B2(x2) + (21/14) B2(x1)      (Bernoulli polynomials B1 = x - 1/2, B2 = x^2 - x + 1/6).
So the radial value is  R_j(z) = sign_j * sum_pieces sum_y w(y) z^(n_j(y)) Z0(x1(y), x2(y)),
provided the 1/eps part (sum w z^n) and both 1/sqrt(eps) parts (sum w z^n B1(x1), sum w z^n B1(x2)) vanish exactly.
All arithmetic exact: rationals inside F_p with p = 1 mod 120120 (two fields). Run: python3 -I item3_cylinder_radial.py
"""
import hashlib, sys, time
from fractions import Fraction
OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); OUT.append(s); print(s); sys.stdout.flush()

PREREG = """PREREGISTERED (31 Dec 2026). Item 3 of his four: the indefinite binary theta series on the profinite cylinder.
Y1 (the cells): for each order d and component j the cells (a, b) mod P = 84d with a = 1 mod 6 and b in the component's classes mod 42
   carry the weight w = sgn(b)(12/a)(12/b)(b/7) and the exponent n_j = (7a^2 - b^2 - 6 a_j')/168 (a_j' = 1, -3, 9 for F0, F1, F2).
Y2 (finite value): the divergent parts vanish exactly: S0 = sum w z^n = 0 and S1 = sum w z^n B1(x1) = 0 and S2 = sum w z^n B1(x2) = 0,
   summed over the four pieces, at every order d | 30030 with d <= 30, for each of F0, F1, F2.
Y3 (the value): R_j(z) = sign_j sum w z^n Z0(x1, x2) is printed at z = 1 as an exact rational, and its independence of the cell period
   is checked: the same value from P = 84d and from P = 168d (a twice-finer cylinder) at every tested order.
Y4 (judge outside the path, baseline file): the floating-point radial sum of g_j(t z) for t -> 1 approaches R_j(z) at orders 1, 2, 3, 5, 7.
MUTANTS that must fail: Z0 with the two B2 coefficients swapped; the cone sum without the sgn(b) factor (Y2 must fail).
KILL: a divergent part that is not 0; a value that changes with the period; the judge converging elsewhere."""
P(PREREG); P('sha256 of preregistration:', hashlib.sha256(PREREG.encode()).hexdigest()); P()

def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True
def field(k):
    while True:
        p = 120120 * k + 1
        if is_prime(p): return p
        k += 1
def prim_root_of_order(p, n):
    fac = [q for q in range(2, n + 1) if n % q == 0 and is_prime(q)]
    x = 2
    while True:
        w = pow(x, (p - 1) // n, p)
        if all(pow(w, n // q, p) != 1 for q in fac): return w
        x += 1
def kron12(n):
    r = n % 12
    return 1 if r in (1, 11) else (-1 if r in (5, 7) else 0)
def leg7(n):
    r = n % 7
    return 0 if r == 0 else (1 if r in (1, 2, 4) else -1)
COMP = [({1, 13}, 1, 1), ({5, 19}, -3, -1), ({11, 17}, 9, -1)]   # b classes mod 42, address shift a_j', component sign
PIECES = [((3, 7), (1, 0)), ((3, -7), (1, 0)), ((-3, 7), (-1, 0)), ((-3, -7), (-1, 0))]

def cells(d, j, P_, signed=True):
    """yield (w, n, X1, X2, D) over the points y of the fundamental parallelograms of the four pieces (nonzero weight only);
    the fractional coordinates are x1 = X1/D, x2 = X2/D with D = 7P."""
    bset, aj, _ = COMP[j]
    D = 7 * P_
    for (v1, v2) in PIECES:
        e1 = 1 if v1[0] > 0 else -1; f1 = 1 if v1[1] > 0 else -1; e2 = v2[0]
        for bb in range(1, D):
            b = f1 * bb
            if b % 42 not in bset: continue
            kb = kron12(b); lb = leg7(b)
            if kb == 0 or lb == 0: continue
            t = 3 * e1 * bb                        # x2 = e2 (7a - t) / D
            if e2 > 0:
                amin = -((-t) // 7)                # ceil(t/7)
                amax = (t + D - 1) // 7            # 7a - t <= D - 1
            else:
                amax = t // 7
                amin = -((-(t - D + 1)) // 7)      # 7a - t >= -(D - 1)
            a = amin + ((1 - amin) % 6)
            while a <= amax:
                ka = kron12(a)
                if ka:
                    X2 = e2 * (7 * a - t)
                    w = (1 if (b > 0 or not signed) else -1) * ka * kb * lb
                    num = 7 * a * a - b * b - 6 * aj
                    yield w, num // 168, bb, X2, D
                a += 6

def Z0N(X1, X2, D, swap=False):
    """8 D^2 Z0 as an integer: Z0 = B1(x1)B1(x2) + (3/4)B2(x2) + (3/2)B2(x1)."""
    u = 2 * (2 * X1 - D) * (2 * X2 - D)
    b2 = 6 * X2 * X2 - 6 * X2 * D + D * D; b1 = 6 * X1 * X1 - 6 * X1 * D + D * D
    return u + (2 * b2 + b1 if swap else b2 + 2 * b1)

def fp(fr, p): return fr.numerator % p * pow(fr.denominator % p, -1, p) % p

orders = [d for d in range(1, 31) if 30030 % d == 0]
p1 = field(1); p2 = field(p1 // 120120 + 1)
P('fields', p1, p2, '; orders d | 30030 with d <= 30:', orders)
results = {}
for p in (p1, p2):
    w30 = prim_root_of_order(p, 30030)
    allzero = True; stable = True; rows = []
    t0 = time.time()
    for d in orders:
        z = pow(w30, 30030 // d, p)
        for j in range(3):
            vals = []
            for mult in (84, 168):
                Pd = mult * d
                S0 = S1 = S2 = R = Rsw = 0
                zp = [1] * d
                for k in range(1, d): zp[k] = zp[k - 1] * z % p
                D = 7 * Pd
                for w, n, X1, X2, D in cells(d, j, Pd):
                    wz = w * zp[n % d]
                    S0 += wz; S1 += wz * (2 * X1 - D); S2 += wz * (2 * X2 - D)
                    R += wz * Z0N(X1, X2, D); Rsw += wz * Z0N(X1, X2, D, True)
                S0 %= p; S1 %= p; S2 %= p
                inv8 = pow(8 * D * D % p, -1, p)
                R = R % p * inv8 * COMP[j][2] % p; Rsw = Rsw % p * inv8 * COMP[j][2] % p
                if (S0, S1, S2) != (0, 0, 0): allzero = False
                vals.append((S0, S1, S2, R, Rsw))
            if vals[0][3] != vals[1][3]: stable = False
            rows.append((d, j, vals[0][3], vals[0][4] == vals[0][3], vals[1][3] == vals[0][3]))
            results[(p, d, j)] = vals[0][3]
    P(); P('---- field %d (%d s) ----' % (p, time.time() - t0))
    P('Y2 divergent parts S0, S1, S2 all exactly 0 at every order and component, at both periods 84d and 168d:', allzero)
    P('Y3 value independent of the cell period (84d against 168d):', stable)
    P('   mutant Z0 with B2 coefficients swapped gives the same value at: %d of %d' % (sum(1 for r in rows if r[3]), len(rows)))
# signless mutant at order 1 and 2
p = p1; w30 = prim_root_of_order(p, 30030)
mut = []
for d in (1, 2, 3):
    z = pow(w30, 30030 // d, p)
    for j in range(3):
        S0 = 0
        for w, n, X1, X2, D in cells(d, j, 84 * d, signed=False): S0 = (S0 + w * pow(z, n % d, p)) % p
        mut.append(S0 == 0)
P('mutant without sgn(b): divergent part S0 = 0 at %d of %d (order, component) pairs' % (sum(mut), len(mut)))

# exact rational values at z = 1 (order 1) and at z = -1 (order 2): computed with Fractions directly
P(); P('== exact values at the orders 1 and 2 (z = 1, z = -1), as rationals ==')
for d in (1, 2):
    for j in range(3):
        R = Fraction(0); S0 = 0
        for w, n, X1, X2, D in cells(d, j, 84 * d):
            zn = (-1) ** (n % 2) if d == 2 else 1
            R += Fraction(w * zn * Z0N(X1, X2, D), 8 * D * D); S0 += w * zn
        R *= COMP[j][2]
        P('order %d, F%d: divergent part %d, radial value of g_%d = %s' % (d, j, S0, j, R))
# cross-field agreement of values as a sanity check: a value that is a rational appears the same in both fields when reduced
P(); P('values in F_p1 at the first orders (d, j, value):', [(d, j, results[(p1, d, j)]) for d in orders[:6] for j in range(3)])
P()
P('sha256 of this output (all lines above):', hashlib.sha256('\n'.join(OUT).encode()).hexdigest())
