"""Node D1, batch A, part 2.  Paper 18, rows not run before:
 - the error term E(r,s) of (56) and his statements (53), (93)-(97), (108), (109), with c_p;
 - his formulas for the coefficients Psi_alpha(n) of x f(x^(24/alpha))^alpha, alpha = 1, 2, 3, 4, 6, 8;
 - the table of f_2s(q) (sums of 2s squares, s = 1..12) with (130)-(135), and e_10, e_12, e_16.
Loaded after d1_paper18_part1.py; uses B, Z, T, half_zeta, S_scaled, SS, BR, lambert, custom, primes_upto."""
from math import isqrt


# ------------------------------------------------------------------ E(r,s)
def E_consts(r, t):
    A = Fr(r + t + 2) * BR[r + 1] * BR[t + 1] / (2 * (r + 1) * (t + 1) * BR[r + t + 2])   # Gamma and zeta factor of (56)
    zr = lambda k: Fr(-1, 2) if k == 1 else Fr(0)                                          # zeta(1 - k), k odd
    Bc = (zr(r) + zr(t)) / (r + t)
    cr, ct = half_zeta(r), half_zeta(t)
    E1 = cr + ct - A - Bc                                                                  # E(r,s)(1), since sigma(1) = 1
    D = lcm(cr.denominator * ct.denominator, A.denominator, Bc.denominator)
    return A, Bc, E1, D


def DE(s, r, t):
    """D * E(r,s)(n) as an integer source (address 0 is not part of the statement)"""
    def build():
        A, Bc, E1, D = E_consts(r, t)
        v = SS(s, r, t) * (D // (half_zeta(r).denominator * half_zeta(t).denominator)) - s.Phi(0, r + t + 1) * int(D * A)
        if Bc:
            v = v - s.Phi(1, r + t) * int(D * Bc)
        return v
    return s.keep(f'DE{r},{t}', build)


def tauser(s):
    return s.keep('tauser', lambda: s.f24.shift(1))


PAIRS = {w: [(r, w - r) for r in range(1, w // 2 + 1, 2)] for w in (2, 4, 6, 8, 12, 10, 14, 16, 18, 20, 24)}


def coprime_pairs(N):
    from math import gcd
    out = [(m, n) for m in range(2, isqrt(N) + 1) for n in range(m + 1, (N - 1) // m + 1) if gcd(m, n) == 1]
    return out


def hecke_structure(B, ids, text, zv, tv, w, unit=1, two=None, note=''):
    """zv, tv: the same integer sequence on the judge and on the trays, with value `unit` at address 1.
    Checks, at every address they reach: g(m) g(n) = unit g(mn) for coprime m, n; for odd primes p,
    unit g(p^(k+1)) = g(p) g(p^k) - p^w unit g(p^(k-1)); and g(2^k) unit^(k-1) = two^k unit^k when `two` is given."""
    N = B.N
    cp = coprime_pairs(N)
    pp = [(p, k) for p in primes_upto(N) if p > 2 for k in range(1, 12) if p ** (k + 1) < N]
    a = zv.a
    bad = sum(1 for m, n in cp if a[m] * a[n] != unit * a[m * n])
    bad += sum(1 for p, k in pp if unit * a[p ** (k + 1)] != a[p] * a[p ** k] - p ** w * unit * a[p ** (k - 1)])
    tw = [k for k in range(1, 11) if 2 ** k < N] if two is not None else []
    bad += sum(1 for k in tw if a[2 ** k] * unit ** (k - 1) != two ** k * unit ** k)
    tb = 0
    mi = np.array([m for m, n in cp]); ni = np.array([n for m, n in cp]); mn = mi * ni
    for mod, c in tv.c.items():
        u = unit % mod
        tb += int(np.count_nonzero((c[mi] * c[ni] % mod - u * c[mn]) % mod))
        for p, k in pp:
            lhs = u * int(c[p ** (k + 1)]) % mod
            rhs = (int(c[p]) * int(c[p ** k]) - (p ** w % mod) * u % mod * int(c[p ** (k - 1)])) % mod
            tb += int(lhs != rhs)
        for k in tw:
            tb += int((int(c[2 ** k]) * pow(u, k - 1, mod) - (two ** k % mod) * pow(u, k, mod)) % mod != 0)
    return custom(B, ids, text + f'   [{len(cp)} coprime pairs, {len(pp)} prime-power steps' + (f', {len(tw)} powers of 2' if tw else '') + ']',
                  len(cp) + len(pp) + len(tw), bad, tb, note=note, kind='multiplicative structure')


def run_part2_E(B):
    N = B.N
    zs, ts = B.zns, B.tns
    # (53) / first line of R18-0113 / R18-0189: E(r,s)(n) = 0 when r + s = 2, 4, 6, 8, 12
    for w in (2, 4, 6, 8, 12):
        for r, t in PAIRS[w]:
            B.run(f'R18-0107 (53), R18-0113, R18-0189 [r = {r}, s = {t}]', f'E({r},{t})(n) = 0: Sigma({r},{t})(n) is exactly the two divisor-sum terms of (56)   [times {E_consts(r, t)[3]}]',
                  lambda s, r=r, t=t: (DE(s, r, t), s.zero), lo=1)
    # (94): r + s = 10
    for r, t in PAIRS[10]:
        A, Bc, E1, D = E_consts(r, t)
        B.run(f'R18-0194 (94) [r = {r}, s = {t}]', f'E({r},{t})(n) = E({r},{t})(1) tau(n), with E({r},{t})(1) = {E1}   [times {D}]',
              lambda s, r=r, t=t, k=int(D * E1): (DE(s, r, t), tauser(s) * k), lo=1)
    # (93), (95): r + s = 14, 16, 18, 20, 24
    for w in (14, 16, 18, 20, 24):
        k = w - 11
        ck = half_zeta(k)
        for r, t in PAIRS[w]:
            A, Bc, E1, D = E_consts(r, t)
            def fn(s, r=r, t=t, k=k, m=int(D * E1)):
                tS = s.keep(f'tauS{k}', lambda: tauser(s) * S_scaled(s, k)[1])
                return DE(s, r, t) * ck.numerator, tS * m
            B.run(f'R18-0193 (93), R18-0196 (95) [r = {r}, s = {t}]',
                  f'sigma_{k}(0) E({r},{t})(n) = E({r},{t})(1) (sigma_{k}(0) tau(n) + sigma_{k}(1) tau(n-1) + ... + sigma_{k}(n-1) tau(1)), sigma_{k}(0) = {ck}, E(1) = {E1}', fn, lo=1)
    # (96): E(r,s)(n) E(r',s')(1) = E(r,s)(1) E(r',s')(n) when r + s = r' + s'
    for w in (10, 14, 16, 18, 20, 24):
        ps = PAIRS[w]
        for (r, t), (r2, t2) in zip(ps, ps[1:]):
            c1, c2 = E_consts(r, t), E_consts(r2, t2)
            B.run(f'R18-0198 (96) [({r},{t}) and ({r2},{t2})]', f'E({r},{t})(n) E({r2},{t2})(1) = E({r},{t})(1) E({r2},{t2})(n)',
                  lambda s, r=r, t=t, r2=r2, t2=t2, k1=int(c1[3] * c1[2]), k2=int(c2[3] * c2[2]): (DE(s, r, t) * k2, DE(s, r2, t2) * k1), lo=1)
    # (97): E(r,s)(m) E(r',s')(n) = E(r,s)(n) E(r',s')(m), at every pair of addresses 1 <= m < n <= 60
    for w in (10, 14, 24):
        (r, t), (r2, t2) = PAIRS[w][0], PAIRS[w][-1]
        za, zb = DE(zs, r, t).a[1:61], DE(zs, r2, t2).a[1:61]
        bad = sum(1 for i in range(60) for j in range(i + 1, 60) if za[i] * zb[j] != za[j] * zb[i])
        tb = 0
        for mod in TRAYS:
            a, b = DE(ts, r, t).c[mod][1:61], DE(ts, r2, t2).c[mod][1:61]
            M1 = np.outer(a, b) % mod
            tb += int(np.count_nonzero(np.triu((M1 - M1.T) % mod, 1)))
        custom(B, f'R18-0199 (97) [({r},{t}) and ({r2},{t2})]', f'E({r},{t})(m) E({r2},{t2})(n) = E({r},{t})(n) E({r2},{t2})(m)   [1770 pairs m < n <= 60]', 1770, bad, tb, kind='pointwise products')
    # (108), R18-0224, R18-0223, (109): the Euler product of E(r,s)(n)/E(r,s)(1), with 2 c_p E(1) = E(p)
    d = SIGT[0]
    for w, (r, t) in ((10, (5, 5)), (14, (7, 7)), (16, (7, 9)), (18, (9, 9)), (20, (9, 11)), (24, (11, 13))):
        A, Bc, E1, D = E_consts(r, t)
        u = int(D * E1)
        zv, tv = DE(zs, r, t), DE(ts, r, t)
        hecke_structure(B, f'R18-0222 (108), R18-0224 [r = {r}, s = {t}]',
                        f'E({r},{t})(n)/E({r},{t})(1) has the Euler product with factors 1/(1 - 2 c_p p^(-t) + p^({w + 1}-2t)), 2 c_p E(1) = E(p)', zv, tv, w + 1, unit=u)
        pr = [p for p in primes_upto(N - 1)]
        bad = sum(1 for p in pr if zv.a[p] ** 2 > 4 * u * u * p ** (w + 1))
        custom(B, f'R18-0223 [r = {r}, s = {t}]', f'c_p^2 <= p^{w + 1} for every prime p below {N}   [as E(p)^2 <= 4 E(1)^2 p^{w + 1}]', len(pr), bad, None, kind='integer inequality (judge)')
        bad = sum(1 for n in range(1, N) if zv.a[n] ** 2 > u * u * n ** (w + 1) * d[n] ** 2)
        custom(B, f'R18-0226 (109) [r = {r}, s = {t}]', f'|E({r},{t})(n)/E({r},{t})(1)| <= n^({w + 1}/2) d(n) for 1 <= n < {N}   [squared]', N - 1, bad, None, kind='integer inequality (judge)')
    bad = sum(1 for n in range(1, N) if tauser(zs).a[n] ** 2 > n ** 11 * d[n] ** 2)
    custom(B, 'R18-0349', f'|tau(n)| <= n^(11/2) d(n) for 1 <= n < {N}   [squared]', N - 1, bad, None, kind='integer inequality (judge)')


# ------------------------------------------------------------------ Psi_alpha
def spf_table(N):
    spf = list(range(N))
    for i in range(2, isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def mult_seq(N, local):
    """the multiplicative sequence whose value at p^k is local(p, k)"""
    spf = spf_table(N)
    g = [0] * N
    g[1] = 1
    for n in range(2, N):
        p = spf[n]; m = n; k = 0
        while m % p == 0:
            m //= p; k += 1
        g[n] = local(p, k) * g[m]
    return g


def cheb(a1, q):
    """value at p^k of a factor 1/(1 - a1 p^(-s) + q p^(-2s))"""
    memo = {0: 1, 1: a1}
    def f(k):
        if k not in memo:
            memo[k] = a1 * f(k - 1) - q * f(k - 2)
        return memo[k]
    return f


def two_squares(p):
    """p = a^2 + b^2 with a odd, b even (p = 1 mod 4)"""
    for a in range(1, isqrt(p) + 1, 2):
        b2 = p - a * a
        b = isqrt(b2)
        if b * b == b2 and b % 2 == 0:
            return a, b


def eisenstein_form(p):
    """p = 3 u^2 + w^2 with u > 0 and w = 1 (mod 3) (p = 1 mod 3): his p = 3u^2 + (1 +- 3v)^2"""
    for u in range(1, isqrt(p // 3) + 1):
        w2 = p - 3 * u * u
        w = isqrt(w2)
        if w * w == w2 and w % 3:
            return u, (w if w % 3 == 1 else -w)


def psi_locals():
    memo = {}
    def keep(key, th):
        if key not in memo:
            memo[key] = th()
        return memo[key]
    def L1(p, k):                                    # (114)
        if p in (2, 3) or k % 2:
            return 0
        return (1 if p % 12 in (1, 11) else -1) ** (k // 2)
    def L3(p, k):                                    # (115)
        if p == 2 or k % 2:
            return 0
        return ((1 if p % 4 == 1 else -1) * p) ** (k // 2)
    def L2(p, k):                                    # (118)-(120); the sign for p = 1 (mod 12) by the form of p (mine): + for a^2 + 36 b^2
        if p in (2, 3):
            return 0
        if p % 12 == 1:
            a, b = two_squares(p)
            eps = 1 if b % 6 == 0 else -1
            return (k + 1) * eps ** k
        if k % 2:
            return 0
        return (-1 if p % 12 == 5 else 1) ** (k // 2)
    def L6(p, k):                                    # (123): c_p = u^2 - (2v)^2, p = u^2 + (2v)^2
        if p == 2:
            return 0
        if p % 4 == 3:
            return 0 if k % 2 else p ** k
        a, b = two_squares(p)
        return keep(('6', p), lambda: cheb(2 * (a * a - b * b), p * p))(k)
    def L4(p, k):                                    # (127): p = 3u^2 + (1 +- 3v)^2
        if p in (2, 3):
            return 0
        if p % 3 == 2:
            return 0 if k % 2 else (-p) ** (k // 2)
        u, w = eisenstein_form(p)
        return keep(('4', p), lambda: cheb(2 * w, p))(k)
    def L8(p, k):                                    # (128): the same angle, three times
        if p == 3:
            return 0
        if p == 2 or p % 3 == 2:
            return 0 if k % 2 else (-p ** 3) ** (k // 2)
        u, w = eisenstein_form(p)
        return keep(('8', p), lambda: cheb(2 * (w ** 3 - 9 * w * u * u), p ** 3))(k)
    return {1: L1, 2: L2, 3: L3, 4: L4, 6: L6, 8: L8}


PSI_IDS = {1: 'R18-0234 (114)', 3: 'R18-0235 (115)',
           2: 'R18-0239 (118), R18-0240, R18-0241, R18-0242, R18-0243 (119), R18-0244 (120)',
           6: 'R18-0248 (123), R18-0249, R18-0250, R18-0251, R18-0252, R18-0253, R18-0254 (124), R18-0255, R18-0256',
           4: 'R18-0262, R18-0263 (127), R18-0264, R18-0265, R18-0266',
           8: 'R18-0268, R18-0269 (128), R18-0270'}
PSI_TEXT = {1: 'Psi_1(n) from the product 1/((1+5^-2s)(1+7^-2s)(1-11^-2s)(1-13^-2s)...)',
            3: 'Psi_3(n) from the product 1/((1+3^(1-2s))(1-5^(1-2s))(1+7^(1-2s))(1+11^(1-2s))...)',
            2: 'Psi_2(n) from Pi_1 Pi_2: squares of 5, 7, 11, 17, ... with signs -, +, +, -; (1 + a_p) for p = 13, 37, 61, 73, ... with signs -, +, +, -; 0 elsewhere',
            6: 'Psi_6(n) from Pi_1 Pi_2: p^2 at squares of p = 3 (mod 4); 2 c_p with c_p = u^2 - (2v)^2, p = u^2 + (2v)^2; 0 elsewhere   [(124) in its recurrence form]',
            4: 'Psi_4(n): (-p) at squares of p = 2 (mod 3); 2(1 +- 3v) at p = 3u^2 + (1 +- 3v)^2; 0 elsewhere   [(127) in its recurrence form]',
            8: 'Psi_8(n): (-p^3) at squares of 2 and of p = 2 (mod 3); twice the real part of (1 +- 3v + u sqrt(-3))^3 at p = 3u^2 + (1 +- 3v)^2; 0 elsewhere   [(128) in its recurrence form]'}


def psi_series(s, al):
    return s.keep(f'psi{al}', lambda: (s.f.dil(24 // al) ** al).shift(1))


def run_part2_psi(B):
    N = B.N
    loc = psi_locals()
    seqs = {al: mult_seq(N, loc[al]) for al in loc}
    for al in (1, 3, 2, 6, 4, 8):
        B.run(PSI_IDS[al] + f' [alpha = {al}]', f'x f(x^{24 // al})^{al} = sum Psi_{al}(n) x^n with ' + PSI_TEXT[al],
              lambda s, al=al: (psi_series(s, al), s.E.fn(lambda n: seqs[al][n])))
    zs = B.zns
    # his listed signs for alpha = 2, and the rule used for the primes he does not list
    z2 = psi_series(zs, 2).a
    listed = {13: -1, 37: 1, 61: 1, 73: -1}
    bad = sum(1 for p, e in listed.items() if z2[p] != 2 * e)
    p12 = [p for p in primes_upto(N - 1) if p % 12 == 1]
    plus = [p for p in p12 if z2[p] == 2]
    custom(B, 'R18-0241 [the listed primes]', 'in Pi_2 the factors at 13, 37, 61, 73 carry the signs +, -, -, + (so Psi_2 = -2, 2, 2, -2 there)', 4, bad, None,
           note=f'{len(p12)} primes 1 (mod 12) below {N}: Psi_2(p) = 2 at {len(plus)} of them, each of the form a^2 + 36 b^2; -2 at the other {len(p12) - len(plus)}, each 4a^2 + 9b^2 (the rule for the primes he does not list is mine)', kind='arithmetic')
    d = SIGT[0]
    z1, z3, z6 = psi_series(zs, 1).a, psi_series(zs, 3).a, psi_series(zs, 6).a
    custom(B, 'R18-0236 (116), R18-0237 (117)', '|Psi_1(n)| <= 1 and |Psi_3(n)| <= sqrt(n), with equality wherever they are not 0   [squared]', 2 * (N - 1),
           sum(1 for n in range(1, N) if abs(z1[n]) > 1 or (z1[n] and abs(z1[n]) != 1)) + sum(1 for n in range(1, N) if z3[n] ** 2 > n or (z3[n] and z3[n] ** 2 != n)), None, kind='integer inequality (judge)')
    custom(B, 'R18-0245 (121)', '|Psi_2(n)| <= d(n)', N - 1, sum(1 for n in range(1, N) if abs(z2[n]) > d[n]), None, kind='integer inequality (judge)')
    custom(B, 'R18-0257 (125)', '|Psi_6(n)| <= n d(n)', N - 1, sum(1 for n in range(1, N) if abs(z6[n]) > n * d[n]), None, kind='integer inequality (judge)')


# ------------------------------------------------------------------ sums of 2s squares
def alt(v):
    """the same series with x replaced by -x"""
    if isinstance(v, Z):
        return Z([(-u if n & 1 else u) for n, u in enumerate(v.a)])
    sg = np.where(np.arange(T.N) % 2 == 1, -1, 1)
    return T({m: (a * sg) % m for m, a in v.c.items()})


def eta_term(s, a, b):
    """q^((2a+b)/24) times {(1-q^2)(1-q^4)...}^a times {(1+q)(1-q^2)(1+q^3)...}^b:
    his f^a(q^2) f^b(-q) with f(q) = q^(1/24)(1-q)(1-q^2)..., the sign of q changed inside the product only (my reading)"""
    assert (2 * a + b) % 24 == 0
    def build():
        f2 = s.keep('f(q^2)', lambda: s.f.dil(2))
        fm = s.keep('f(-q)', lambda: alt(s.f))
        v = s.one
        for base, e, nm in ((f2, a, 'f2'), (fm, b, 'fm')):
            if e:
                w = s.keep(f'{nm}^{abs(e)}', lambda base=base, e=e: base ** abs(e))
                v = v * (w if e > 0 else s.keep(f'{nm}^-{abs(e)}', lambda w=w: w.inv()))
        return v.shift((2 * a + b) // 24)
    return s.keep(f'eta{a},{b}', build)


def lam(s, c, b=1, eps=1, sel=None):
    """sum of c(n) q^n/(1 - eps(n) q^(b n)): on the trays summed as written; on the judge by its coefficients"""
    if s.E is T:
        return lambert(s, c, 1, b, eps, sel)
    out = [0] * s.N
    for n in range(1, s.N):
        if sel is not None and not sel(n):
            continue
        w = c(n); e = eps(n) if callable(eps) else eps
        m = n
        while m < s.N:
            out[m] += w; m += b * n; w *= e
    return Z(out)


EULER = {1: 1, 3: 1, 5: 5, 7: 61, 9: 1385, 11: 50521}


def c_delta(sx):
    return Fr(EULER[sx]) if sx % 2 else (2 ** sx - 1) * BR[sx]


def G_delta(s, sx):
    """c_s times sum delta_2s(n) q^n, from (130)-(134)"""
    def build():
        odd = lambda n: n % 2 == 1
        sgn = lambda n: (1 if n % 4 == 1 else -1) * n ** (sx - 1)
        if sx == 1:
            return lam(s, sgn, sel=odd) * 2                                                     # (130)
        if sx % 4 == 0:
            return lam(s, lambda n: n ** (sx - 1), eps=lambda n: (-1) ** n) * sx                # (131)
        if sx % 4 == 2:
            return lam(s, lambda n: n ** (sx - 1), eps=lambda n: -((-1) ** n)) * sx             # (132)
        main = lam(s, lambda n: n ** (sx - 1), b=2, eps=-1) * 2 ** sx
        tail = lam(s, sgn, sel=odd) * 2
        return main + tail if sx % 4 == 1 else main - tail                                      # (133), (134)
    return s.keep(f'G{sx}', build)


F_TABLE = {5: (5, [(16, 14, -4)]), 6: (1, [(8, 12, 0)]), 7: (61, [(728, 10, 4)]), 8: (17, [(256, 8, 8)]),
           9: (1385, [(24416, 6, 12), (-256, 30, -12)]), 10: (31, [(616, 4, 16), (-128, 28, -8)]),
           11: (50521, [(1103272, 2, 20), (-821888, 26, -4)]), 12: (691, [(16576, 0, 24), (-32768, 24, 0)])}
DELTA_ID = {0: 'R18-0275 (131)', 2: 'R18-0276 (132)', 1: 'R18-0277 (133)', 3: 'R18-0278 (134)'}


def run_part2_squares(B):
    N = B.N
    phi = lambda s: s.keep('phi', lambda: theta_sq(s))
    php = lambda s, k: s.keep(f'phi^{k}', lambda: phi(s) ** k)
    for sx in range(1, 13):
        c = c_delta(sx)
        K, terms = F_TABLE.get(sx, (1, []))
        def fn(s, sx=sx, c=c, K=K, terms=terms):
            L = (php(s, 2 * sx) - 1) * (K * c.numerator) - G_delta(s, sx) * (2 * K * c.denominator)
            Rr = s.zero
            for coef, a, b in terms:
                Rr = Rr + eta_term(s, a, b) * (2 * c.numerator * coef)
            return L, Rr
        rhs = ' + '.join(f'{coef} f^{a}(q^2) f^{b}(-q)' for coef, a, b in terms) or '0'
        line = 1 if sx <= 4 else (sx - 1) // 2 if sx % 2 else None
        ids = (f'R18-0299 [f_{2 * sx}], R18-0283 (137)' if sx <= 4 else f'R18-0299 [f_{2 * sx}], R18-0298 (147)') + f', R18-0282 (136), R18-0296 (145), {DELTA_ID[sx % 4] if sx > 1 else "R18-0274 (130)"}'
        B.run(ids, f'{K} f_{2 * sx}(q) = {rhs}, with f_{2 * sx} = sum (r_{2 * sx}(n) - delta_{2 * sx}(n)) q^n, delta from his Lambert series, c = {c}   [cleared of denominators]', fn,
              note=('the web copy of (133) drops the minus sign between its first two odd terms; run with the alternating signs of (134)' if sx % 4 == 1 and sx > 1 else ''))
    # (135): (2^s - 1) B_s delta_2s(n) = s (sigma_(s-1)(n) - 2^s sigma_(s-1)(n/4))
    probe = {}
    for sx in (4, 8, 12):
        zs = B.zns
        L, Rr = G_delta(zs, sx), (zs.Phi(0, sx - 1) - zs.Phi(0, sx - 1).dil(4) * 2 ** sx) * sx
        probe[sx] = sum(1 for n in range(1, N) if L.a[n] != Rr.a[n])
    for sx in (2, 6, 10):
        B.run(f'R18-0281 (135) [s = {sx}]', f'(2^{sx} - 1) B_{sx} delta_{2 * sx}(n) = {sx} (sigma_{sx - 1}(n) - 2^{sx} sigma_{sx - 1}(n/4))',
              lambda s, sx=sx: (G_delta(s, sx), (s.Phi(0, sx - 1) - s.Phi(0, sx - 1).dil(4) * 2 ** sx) * sx), lo=1,
              note=f'the same form where s is a multiple of 4 differs at {probe[4]}, {probe[8]}, {probe[12]} of {N - 1} addresses for s = 4, 8, 12 (the row gives no range of s)')
    # R18-0322: the four products rewritten as powers of the unary pieces
    def fn322(s):
        f2 = s.keep('f(q^2)', lambda: s.f.dil(2)); fm = s.keep('f(-q)', lambda: alt(s.f))
        m3, t3 = fm ** 3, f2 ** 3
        u = fm ** 5 * (f2 ** 2).inv()            # f^5(-q)/f^2(q^2)
        v = f2 ** 5 * (fm ** 2).inv()            # f^5(q^2)/f^2(-q)
        L = [fm ** 12 * f2 ** 6, f2 ** 30 * (fm ** 12).inv(), fm ** 16 * f2 ** 4, f2 ** 28 * (fm ** 8).inv()]
        Rr = [m3 ** 4 * t3 ** 2, v ** 6, u ** 4 * v ** 2 * f2 ** 2, v ** 4 * t3 ** 2 * f2 ** 2]
        return L[0] + L[1].shift(1) + L[2].shift(2) + L[3].shift(3), Rr[0] + Rr[1].shift(1) + Rr[2].shift(2) + Rr[3].shift(3)
    B.run('R18-0322', 'the four products of f(-q) and f(q^2) equal the stated powers of f^3(-q), f^3(q^2), f^5(-q)/f^2(q^2), f^5(q^2)/f^2(-q)   [the four lines added with shifts 0..3]', fn322)
    # e_10, e_12, e_16
    zs, ts = B.zns, B.tns
    def L10(p, k):
        if p == 2:
            return (-4) ** k
        if p % 4 == 3:
            return 0 if k % 2 else p ** (2 * k)
        a, b = two_squares(p)
        u, v4 = a * a - b * b, 2 * a * b
        return cheb(2 * (u * u - v4 * v4), p ** 4)(k)
    seq10 = mult_seq(N, L10)
    B.run('R18-0326 (155), R18-0327, R18-0328, R18-0329, R18-0330, R18-0331, R18-0332 (156), R18-0333, R18-0335',
          'e_10(n)/e_10(1) from 1/(1 + 2^(2-s)) Pi_1 Pi_2: (-4)^k at 2^k; p^4 at squares of p = 3 (mod 4); 2 c_p with c_p = u^2 - (4v)^2, u^2 + (4v)^2 = p^2; 0 elsewhere   [(156) in its recurrence form]',
          lambda s: (eta_term(s, 14, -4), s.E.fn(lambda n: seq10[n])))
    d = SIGT[0]
    z10, z12, z16 = eta_term(zs, 14, -4), eta_term(zs, 12, 0), eta_term(zs, 8, 8)
    custom(B, 'R18-0336 (157)', '|e_10(n)/e_10(1)| <= n^2 d(n)   [squared]', N - 1, sum(1 for n in range(1, N) if z10.a[n] ** 2 > n ** 4 * d[n] ** 2), None, kind='integer inequality (judge)')
    hecke_structure(B, 'R18-0339 (159)', 'e_12(n)/e_12(1) has the Euler product with factors 1/(1 + 2 c_p p^(-s) + p^(5-2s))', z12, eta_term(ts, 12, 0), 5,
                    note='the factor at 2 is 1: the series has odd addresses only')
    pr = [p for p in primes_upto(N - 1) if p > 2]
    custom(B, 'R18-0340', 'c_p^2 <= p^5   [as (e_12(p)/e_12(1))^2 <= 4 p^5, odd primes]', len(pr), sum(1 for p in pr if z12.a[p] ** 2 > 4 * p ** 5), None, kind='integer inequality (judge)')
    custom(B, 'R18-0341 (160)', '|e_12(n)/e_12(1)| <= n^(5/2) d(n)   [squared]', N - 1, sum(1 for n in range(1, N) if z12.a[n] ** 2 > n ** 5 * d[n] ** 2), None, kind='integer inequality (judge)')
    hecke_structure(B, 'R18-0343 (162)', 'e_16(n)/e_16(1) has the Euler product 1/(1 + 2^(3-s)) times factors 1/(1 + 2 c_p p^(-s) + p^(7-2s))', z16, eta_term(ts, 8, 8), 7, two=-8)
    custom(B, 'R18-0344', 'c_p^2 <= p^7   [as (e_16(p)/e_16(1))^2 <= 4 p^7, odd primes]', len(pr), sum(1 for p in pr if z16.a[p] ** 2 > 4 * p ** 7), None, kind='integer inequality (judge)')
    custom(B, 'R18-0345 (163)', '|e_16(n)/e_16(1)| <= n^(7/2) d(n)   [squared]', N - 1, sum(1 for n in range(1, N) if z16.a[n] ** 2 > n ** 7 * d[n] ** 2), None, kind='integer inequality (judge)')
