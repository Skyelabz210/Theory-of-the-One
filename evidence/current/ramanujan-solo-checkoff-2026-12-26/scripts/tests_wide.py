"""The other solo papers, each in the form the lock needs (both sides exact integers at an address).
Papers 18, 17, 4, 21, 20, 1, 3, 5, 6, 24 and the prime-power lines of 25 and 28 as digit reads.
Loaded after cram_ramanujan.py and tests_core.py; uses B, Z, T."""
from fractions import Fraction as Fr
import csv as _csv, re as _re

LEDGER = '/home/claude/ram/out/ramanujan_solo_equations.csv'
ROWS = {r['id']: r for r in _csv.DictReader(open(LEDGER, encoding='utf-8'))}


# ---------------------------------------------------------------- helpers on both engines
def pmul(a, b):
    if isinstance(a, Z):
        return Z([u * v for u, v in zip(a.a, b.a)])
    return T({m: (a.c[m] * b.c[m]) % m for m in a.c})


def dconv(a, b):
    """Dirichlet product: (a*b)(n) = sum over d | n of a(d) b(n/d), n = 1..N-1 (address 0 unused)."""
    N = a.N
    if isinstance(a, Z):
        out = [0] * N
        for d in range(1, N):
            ad = a.a[d]
            if ad:
                for k in range(1, (N - 1) // d + 1):
                    out[d * k] += ad * b.a[k]
        return Z(out)
    res = {}
    for m in a.c:
        out = np.zeros(N, dtype=np.int64); A = a.c[m]; Bm = b.c[m]
        for d in np.flatnonzero(A):
            d = int(d)
            if d == 0:
                continue
            k = (N - 1) // d
            out[d::d] = (out[d::d] + int(A[d]) * Bm[1:k + 1]) % m
        res[m] = out
    return T(res)


def gather(a, idx):
    """the sequence a(idx[0]), a(idx[1]), ... as a new sequence (padded with 0)"""
    N = a.N
    if isinstance(a, Z):
        return Z([a.a[i] for i in idx] + [0] * (N - len(idx)))
    ii = np.array(idx, dtype=np.int64)
    d = {}
    for m, arr in a.c.items():
        w = np.zeros(N, dtype=np.int64); w[:len(idx)] = arr[ii]; d[m] = w
    return T(d)


def lambert(s, c, a=1, b=1, eps=1, sel=None):
    """sum over n >= 1 (n in sel) of c(n) x^(a n) / (1 - eps(n) x^(b n)), summed as written"""
    tot = s.zero
    n = 1
    while a * n < s.N:
        if sel is None or sel(n):
            e = eps(n) if callable(eps) else eps
            tot = tot + s.one.divc(b * n, e).shift(a * n) * c(n)
        n += 1
    return tot


def theta_sq(s, a=1):
    """1 + 2x^a + 2x^(4a) + 2x^(9a) + ...  (sum over all integers n of x^(a n^2))"""
    def f(k):
        if k == 0:
            return 1
        if k % a:
            return 0
        r = isqrt(k // a)
        return 2 if r * r == k // a else 0
    return s.E.fn(f)


def psi_tri(s):
    """1 + x + x^3 + x^6 + ..."""
    def f(k):
        r = isqrt(8 * k + 1)
        return 1 if r * r == 8 * k + 1 else 0
    return s.E.fn(f)


def mobius_table(N):
    mu = [1] * (N + 1); mu[0] = 0
    for p in primes_upto(N):
        for k in range(p, N + 1, p):
            mu[k] = -mu[k]
        for k in range(p * p, N + 1, p * p):
            mu[k] = 0
    return mu


def custom(B, ids, text, addresses, judge_bad, tray_bad=None, note='', kind='pointwise'):
    r = dict(ids=ids, text=text, kind=kind, lo=0, hi=addresses, note=note, judge_mismatch=judge_bad,
             tray_mismatch=(0 if tray_bad is None else tray_bad), trays=(0 if tray_bad is None else len(TRAYS)),
             addresses=addresses, nonzero=addresses, holds=(judge_bad == 0 and not tray_bad), seconds=0)
    B.rows.append(r)
    B.log(B.fmt(r))
    return r


def register_wide(B):
    run = B.run
    N = B.N
    MU = mobius_table(N)
    PR = primes_upto(N)
    SIG = B.zns.SIG
    sgn4 = lambda n: (0, 1, 0, -1)[n % 4]            # the character of 1 - 3^-s + 5^-s - ...
    issq = lambda n: 1 if isqrt(n) ** 2 == n else 0

    # ============================================================ paper 18 (Trans. Camb. Phil. Soc. 1916)
    def eqs18():
        run('R18-0090 (45)', '{(1-x)(1-x^2)(1-x^3)...}^3 = 1 - 3x + 5x^3 - 7x^6 + 9x^10 - ...', lambda s: (s.f ** 3, s.j3))
        run('R18-0091 (46)', 'Q^3 - R^2 = 1728 x (1 - 3x + 5x^3 - 7x^6 + ...)^8', lambda s: (s.D, (1728 * s.j3 ** 8).shift(1)))
        run('R18-0093 (47)', 'x (1 + x + x^3 + x^6 + ...)^8 = 1^3 x/(1-x^2) + 2^3 x^2/(1-x^4) + 3^3 x^3/(1-x^6) + ...',
            lambda s: ((psi_tri(s) ** 8).shift(1), lambert(s, lambda n: n ** 3, 1, 2)))
        # Table IV (R18-0116): sum_{r,s}(n) with sigma_r(0) = zeta(-r)/2; each line cleared of its denominators
        half_zeta = {1: (-1, 24), 3: (1, 240), 5: (-1, 504), 7: (1, 480), 9: (-1, 264), 11: (691, 65520)}
        table = [(1, 1, 5, -6, 12), (1, 3, 7, -10, 80), (3, 3, 1, 0, 120), (1, 5, 10, -21, 252), (3, 5, 11, 0, 5040),
                 (1, 7, 11, -30, 480), (5, 7, 1, 0, 10080), (3, 9, 1, 0, 2640), (1, 11, 691, -2730, 65520)]
        for i, (r, t, a, b, c) in enumerate(table, 1):
            nr, dr = half_zeta[r]; nt, dt = half_zeta[t]
            run(f'R18-0116 line {i}; R18-0002 (1)',
                f'sum_({r},{t})(n) = ({a} sigma_{r+t+1}(n) {b:+d} n sigma_{r+t-1}(n))/{c}   [cleared: times {c * dr * dt}]',
                lambda s, r=r, t=t, a=a, b=b, c=c, nr=nr, dr=dr, nt=nt, dt=dt:
                    (c * ((nr + dr * s.Phi(0, r)) * (nt + dt * s.Phi(0, t))),
                     dr * dt * (a * s.Phi(0, r + t + 1) + b * s.Phi(1, r + t))), lo=1)
        run('R18-0117 (58)', 'sigma_1(1)sigma_3(n) + sigma_1(3)sigma_3(n-1) + ... + sigma_1(2n+1)sigma_3(0) = sigma_5(2n+1)/240   [times 240]',
            lambda s: (s.E.fn(lambda k: SIG[1][2 * k + 1] if 2 * k + 1 <= s.N else 0) * s.Q,
                       s.E.fn(lambda k: SIG[5][2 * k + 1] if 2 * k + 1 <= s.N else 0)), hi=N // 2)
        run('R18-0118 (59)', '1^5 x/(1-x) + 3^5 x^2/(1-x^3) + 5^5 x^3/(1-x^5) + ... = Q (x/(1-x) + 3x^2/(1-x^3) + 5x^3/(1-x^5) + ...)',
            lambda s: (oddlam(s, 5), s.Q * oddlam(s, 1)))
        run('R18-0132 (66)', 'phi^2(q) + phi^2(-q) = 2 phi^2(q^2)',
            lambda s: (theta_sq(s) ** 2 + alt(theta_sq(s)) ** 2, 2 * theta_sq(s, 2) ** 2))
        # (65): the four series, each in its own address unit (24n+1, 8n+1, 24n+1, 3n+1)
        run('R18-0128 (65) line 1; R18-0232 (112)', 'f(q) = q^(1/24) - q^(25/24) - q^(49/24) + q^(121/24) + ...   [q -> x^24: x f(x^24) = x^1 - x^25 - x^49 + x^121 ...]',
            lambda s: (s.f.dil(24).shift(1), unary(s, 24, lambda m: (0, 1, 0, 0, 0, -1, 0, -1, 0, 0, 0, 1)[m % 12])))
        run('R18-0128 (65) line 2; R18-0233 (113)', 'f^3(q) = q^(1/8) - 3q^(9/8) + 5q^(25/8) - 7q^(49/8) + ...   [q -> x^8]',
            lambda s: ((s.f ** 3).dil(8).shift(1), unary(s, 8, lambda m: (0, m, 0, -m)[m % 4])))
        run('R18-0128 (65) line 3', 'f^5(q)/f^2(q^2) = q^(1/24) - 5q^(25/24) + 7q^(49/24) - 11q^(121/24) + ...   [q -> x^24]',
            lambda s: ((s.f ** 5 * s.p.dil(2) ** 2).dil(24).shift(1), unary(s, 24, lambda m: m if m % 6 == 1 else (-m if m % 6 == 5 else 0))),
            note='in the repository as the all-degree Lean theorem CrankCompose.all_degree_crank_shadow')
        run('R18-0128 (65) line 4', 'f^5(q^2)/f^2(-q) = q^(1/3) - 2q^(4/3) + 4q^(16/3) - 5q^(25/3) + ...   [q -> x^3; f(-q) read as prod(1-(-q)^n)]',
            lambda s: ((s.f.dil(2) ** 5 * alt(s.p) ** 2).dil(3).shift(1), unary(s, 3, lambda m: (0, m, -m)[m % 3])))
        T_ = lambda s: s.keep('tau', lambda: s.f24.shift(1))
        run('R18-0200 (98)', 'sum n tau(n) x^n = P sum tau(n) x^n', lambda s: (T_(s).theta(), s.P * T_(s)))
        run('R18-0203 (100)', '(n-1)tau(n) - 3(n-10)tau(n-1) + 5(n-28)tau(n-3) - 7(n-55)tau(n-6) + ... = 0   [as series: f^3 (theta T - T) = 8 (theta f^3) T]',
            lambda s: (s.j3 * (T_(s).theta() - T_(s)), 8 * s.j3.theta() * T_(s)))
        run('R18-0274 (130)', 'sum delta_2(n) q^n = 2(q/(1-q) - q^3/(1-q^3) + q^5/(1-q^5) - ...) = 2(q/(1+q^2) + q^2/(1+q^4) + q^3/(1+q^6) + ...)',
            lambda s: (2 * lambert(s, lambda n: (0, 1, 0, -1)[n % 4], 1, 1, 1, lambda n: n % 2 == 1), 2 * lambert(s, lambda n: 1, 1, 2, -1)))
        run('R18-0272 (129) with R18-0283 (137), s = 1', 'phi^2(q) = 1 + 2 sum delta_2(n) q^n',
            lambda s: (theta_sq(s) ** 2, 1 + 4 * lambert(s, lambda n: 1, 1, 2, -1)))
        run('R18-0276 (132), s = 2, with (129), (137)', 'phi^4(q) = 1 + 2 sum delta_4(n) q^n,  (2^2-1) B_2 delta_4 = 2(q/(1-q) + 2q^2/(1+q^2) + 3q^3/(1-q^3) + ...)   [B_2 = 1/6]',
            lambda s: (theta_sq(s) ** 4, 1 + 8 * lambert(s, lambda n: n, 1, 1, lambda n: 1 if n % 2 else -1)))
        run('R18-0275 (131), s = 4, with (129), (137)', 'phi^8(q) = 1 + 2 sum delta_8(n) q^n,  (2^4-1) B_4 delta_8 = 4(q/(1+q) + 2^3 q^2/(1-q^2) + 3^3 q^3/(1+q^3) + ...)   [B_4 = 1/30]',
            lambda s: (theta_sq(s) ** 8, 1 + 16 * lambert(s, lambda n: n ** 3, 1, 1, lambda n: -1 if n % 2 else 1)))
        run('R18-0278 (134), s = 3, with (129), (137)', 'phi^6(q) = 1 + 2 sum delta_6(n) q^n,  E_3 delta_6 = 2^3(1^2 q/(1+q^2) + 2^2 q^2/(1+q^4) + ...) - 2(1^2 q/(1-q) - 3^2 q^3/(1-q^3) + ...)   [E_3 = 1]',
            lambda s: (theta_sq(s) ** 6, 1 + 16 * lambert(s, lambda n: n * n, 1, 2, -1)
                       - 4 * lambert(s, lambda n: (0, 1, 0, -1)[n % 4] * n * n, 1, 1, 1, lambda n: n % 2 == 1)))
        run('R18-0300 (148) with (131) at s = 12 and (136)', '(691/64) e_24(n) = (-1)^(n-1) 259 tau(n) - 512 tau(n/2),  r_24 = delta_24 + e_24   [B_12 = 691/2730; times 691]',
            lambda s: (691 * theta_sq(s) ** 24,
                       691 + 16 * lambert(s, lambda n: n ** 11, 1, 1, lambda n: -1 if n % 2 else 1) + 128 * (-259 * alt(T_(s)) - 512 * T_(s).dil(2))))
        # (103) and (101): tau is multiplicative; the Euler factor gives tau(p^(k+1)) = tau(p) tau(p^k) - p^11 tau(p^(k-1))
        zt, tt = T_(B.zns), T_(B.tns)
        pairs = [(a, b) for a in range(2, N) for b in range(a + 1, (N - 1) // a + 1) if gcd(a, b) == 1]
        jb = sum(1 for a, b in pairs if zt.a[a * b] != zt.a[a] * zt.a[b])
        ia = np.array([a for a, b in pairs]); ib = np.array([b for a, b in pairs]); iab = ia * ib
        tb = int(sum(np.count_nonzero((tt.c[m][ia] * tt.c[m][ib]) % m != tt.c[m][iab]) for m in TRAYS))
        custom(B, 'R18-0209 (103)', 'tau(n n\') = tau(n) tau(n\') for n, n\' prime to each other   [every such pair with n n\' < N; product taken on each tray]',
               len(pairs), jb, tb)
        pp = [(p, k) for p in PR for k in range(1, 12) if p ** (k + 1) < N]
        jb = sum(1 for p, k in pp if zt.a[p ** (k + 1)] != zt.a[p] * zt.a[p ** k] - p ** 11 * zt.a[p ** (k - 1)])
        tb = 0
        for m in TRAYS:
            for p, k in pp:
                if (int(tt.c[m][p]) * int(tt.c[m][p ** k]) - pow(p, 11, m) * int(tt.c[m][p ** (k - 1)])) % m != int(tt.c[m][p ** (k + 1)]):
                    tb += 1
        custom(B, 'R18-0205 (101)', 'sum tau(n)/n^t = prod_p 1/(1 - tau(p) p^-t + p^(11-2t))   [the same statement at the address: tau(p^(k+1)) = tau(p)tau(p^k) - p^11 tau(p^(k-1)), with (103)]',
               len(pp), jb, tb)
        # (104)-(106): |tau(p)| against 2 p^(11/2), in squares: tau(p)^2 <= 4 p^11 (an integer inequality; magnitude read by K where admitted)
        jb = sum(1 for p in PR if zt.a[p] ** 2 > 4 * p ** 11)
        custom(B, 'R18-0214..0216 (104)-(106)', '|tau(p)| <= 2 p^(11/2)   [in squares: tau(p)^2 <= 4 p^11, every prime p < N]', len(PR), jb, None, kind='inequality')

    def oddlam(s, k):
        """1^k x/(1-x) + 3^k x^2/(1-x^3) + 5^k x^3/(1-x^5) + ..."""
        tot = s.zero
        j = 0
        while j + 1 < s.N:
            tot = tot + s.one.div1m(2 * j + 1).shift(j + 1) * ((2 * j + 1) ** k)
            j += 1
        return tot

    def alt(t):
        """t(-q)"""
        if isinstance(t, Z):
            return Z([-u if n % 2 else u for n, u in enumerate(t.a)])
        sg = np.where(np.arange(t.N) % 2 == 1, -1, 1)
        return T({m: (a * sg) % m for m, a in t.c.items()})

    def unary(s, unit, coef):
        """sum over m >= 1 of coef(m) x^(m^2): a series living on the squares (address unit 'unit')"""
        def f(k):
            r = isqrt(k)
            return coef(r) if r * r == k and r > 0 else 0
        return s.E.fn(f)

    # ============================================================ paper 17 (Messenger 1916): Dirichlet series as products at the address
    def eqs17():
        af = lambda s, f: s.E.fn(lambda n: f(n) if n else 0)
        d = lambda s: s.keep('d', lambda: af(s, lambda n: SIG[0][n]))
        one = lambda s: s.keep('u', lambda: af(s, lambda n: 1))
        sq = lambda s: s.keep('sq', lambda: af(s, issq))
        chi = lambda s: s.keep('chi4', lambda: af(s, sgn4))
        run('R17-0001 (1) (A)', 'zeta^4(s)/zeta(2s) = sum d^2(n) n^-s   [at the address: d^2 * [square] = 1*1*1*1]',
            lambda s: (dconv(pmul(d(s), d(s)), sq(s)), dconv(d(s), d(s))), lo=1)
        run('R17-0002 (2)', 'eta^4(s)/((1-2^-2s) zeta(2s)) = 1^-s d^2(1) - 3^-s d^2(3) + 5^-s d^2(5) - ...',
            lambda s: (dconv(pmul(chi(s), pmul(d(s), d(s))), af(s, lambda n: issq(n) * (n % 2))), dconv(dconv(chi(s), chi(s)), dconv(chi(s), chi(s)))), lo=1)
        run('R17-0006 (4) (C)', 'd^3(delta) summed over the divisors of n = {d(delta) summed over the divisors of n}^2',
            lambda s: (dconv(pmul(d(s), pmul(d(s), d(s))), one(s)), pmul(dconv(d(s), one(s)), dconv(d(s), one(s)))), lo=1)
        for a, b in ((1, 1), (1, 3), (2, 3), (0, 1)):
            run(f'R17-0030 (15) [a = {a}, b = {b}]', 'zeta(s)zeta(s-a)zeta(s-b)zeta(s-a-b)/zeta(2s-a-b) = sum sigma_a(n) sigma_b(n) n^-s',
                lambda s, a=a, b=b: (dconv(pmul(af(s, lambda n: SIG[a][n]), af(s, lambda n: SIG[b][n])), af(s, lambda n: issq(n) * isqrt(n) ** (a + b))),
                                     dconv(dconv(one(s), af(s, lambda n: n ** a)), dconv(af(s, lambda n: n ** b), af(s, lambda n: n ** (a + b))))), lo=1)
        for a, b in ((1, 1), (1, 2)):
            run(f'R17-0031 (16) [a = {a}, b = {b}]', 'eta(s)eta(s-a)eta(s-b)eta(s-a-b)/((1-2^(-2s+a+b)) zeta(2s-a-b)) = sum over odd n of (-1)^((n-1)/2) sigma_a(n) sigma_b(n) n^-s',
                lambda s, a=a, b=b: (dconv(pmul(chi(s), pmul(af(s, lambda n: SIG[a][n]), af(s, lambda n: SIG[b][n]))), af(s, lambda n: issq(n) * (n % 2) * isqrt(n) ** (a + b))),
                                     dconv(dconv(chi(s), af(s, lambda n: sgn4(n) * n ** a)), dconv(af(s, lambda n: sgn4(n) * n ** b), af(s, lambda n: sgn4(n) * n ** (a + b))))), lo=1)
        r4 = lambda s: s.keep('r4', lambda: dconv(one(s), chi(s)))
        run('R17-0044, R17-0045 (K)', '(1/2 + q + q^4 + q^9 + ...)^2 = 1/4 + sum r(n) q^n,  zeta(s) eta(s) = sum r(n) n^-s   [times 4]',
            lambda s: (theta_sq(s) ** 2 - 1, 4 * r4(s)), lo=1)
        run('R17-0046 (21)', 'zeta^2(s) eta^2(s)/((1+2^-s) zeta(2s)) = sum r^2(n) n^-s',
            lambda s: (dconv(pmul(r4(s), r4(s)), af(s, lambda n: issq(n) + (issq(n // 2) if n % 2 == 0 else 0))), dconv(r4(s), r4(s))), lo=1)
        # (F) d(uv) = sum mu(delta) d(u/delta) d(v/delta): every pair u, v <= 44
        U = 44
        prs = [(u, v) for u in range(1, U + 1) for v in range(1, U + 1)]

        def sideF(s):
            L = gather(d(s), [u * v for u, v in prs])
            R = s.zero
            for dl in range(1, U + 1):
                if MU[dl] == 0:
                    continue
                R = R + pmul(gather(d(s), [u // dl if (u % dl == 0 and v % dl == 0) else 0 for u, v in prs]),
                             gather(d(s), [v // dl if (u % dl == 0 and v % dl == 0) else 0 for u, v in prs])) * MU[dl]
            return L, R
        run('R17-0019 (11) (F)', 'd(uv) = sum over delta of mu(delta) d(u/delta) d(v/delta)   [all pairs u, v <= 44; address = the pair]', sideF, hi=len(prs))
        # (G) D_v(n) = sum mu(delta) d(v/delta) D_1(n/delta), D_v(n) = d(v) + d(2v) + ... + d(nv): pairs v, n <= 44 with n v < N
        prs2 = [(v, n) for v in range(1, U + 1) for n in range(1, U + 1) if v * n < N]
        dz = [SIG[0][k] for k in range(N)]
        D1 = [0] * (U + 1)
        for k in range(1, U + 1):
            D1[k] = D1[k - 1] + dz[k]
        jb = 0
        for v, n in prs2:
            L = sum(dz[j * v] for j in range(1, n + 1))
            R = sum(MU[dl] * dz[v // dl] * D1[n // dl] for dl in range(1, v + 1) if v % dl == 0)
            jb += (L != R)
        custom(B, 'R17-0022 (12) (G)', 'D_v(n) = sum over delta | v of mu(delta) d(v/delta) D_1(n/delta), D_v(n) = d(v) + d(2v) + ... + d(nv)', len(prs2), jb, None)

    # ============================================================ paper 4 (J. Indian Math. Soc. 1913)
    def eqs4():
        af = lambda s, f: s.E.fn(lambda n: f(n) if n else 0)
        one = lambda s: s.keep('u', lambda: af(s, lambda n: 1))
        sq = lambda s: s.keep('sq', lambda: af(s, issq))
        d = lambda s: s.keep('d', lambda: af(s, lambda n: SIG[0][n]))
        OM = [0] * N
        for p in PR:
            pk = p
            while pk < N:
                for k in range(pk, N, pk):
                    OM[k] += 1
                pk *= p
        eps = lambda s: af(s, lambda n: 1 if n == 1 else 0)
        run('R04-0004 (3)', '(1 - 1/2^n)(1 - 1/3^n)(1 - 1/5^n)... = 1/S_n   [at the address: mu * 1 = unit]',
            lambda s: (dconv(af(s, lambda n: MU[n]), one(s)), eps(s)), lo=1)
        run('R04-0005 (4); R04-0015 (11)', '(1 + 1/2^n)(1 + 1/3^n)(1 + 1/5^n)... = S_n/S_2n = 1 + 1/2^n + 1/3^n + 1/5^n + 1/6^n + ...   [[squarefree] * [square] = 1]',
            lambda s: (dconv(af(s, lambda n: MU[n] * MU[n]), sq(s)), one(s)), lo=1)
        run('R04-0010', '1/2^n + 1/3^n + 1/5^n + 1/7^n + 1/8^n + 1/11^n + 1/12^n + ... = (S_n^2 - S_2n)/(2 S_n)   [numbers with an odd count of prime divisors; times 2 S_n]',
            lambda s: (2 * dconv(af(s, lambda n: OM[n] % 2), one(s)), d(s) - sq(s)), lo=1)
        run('R04-0016 (12)', '1/2^n + 1/3^n + 1/5^n + ... + 1/30^n + 1/31^n + ... = (S_n^2 - S_2n)/(2 S_n S_2n)   [squarefree, odd count of prime divisors]',
            lambda s: (2 * dconv(dconv(af(s, lambda n: (OM[n] % 2) * MU[n] * MU[n]), one(s)), sq(s)), d(s) - sq(s)), lo=1)
        run('R04-0019 (15)', '1/4^n + 1/8^n + 1/9^n + 1/12^n + ... = S_n (S_2n - 1)/S_2n   [not squarefree]',
            lambda s: (dconv(af(s, lambda n: 1 - MU[n] * MU[n]), sq(s)), dconv(one(s), sq(s) - eps(s))), lo=1)
        # the values in pi: S_2 = pi^2/6, S_4 = pi^4/90, S_8 = pi^8/9450; each line is an equality of rational multipliers of one power of pi
        S = {2: Fr(1, 6), 4: Fr(1, 90), 8: Fr(1, 9450)}
        bern = bernoulli_ramanujan(10)
        fact = lambda k: 1 if k < 2 else k * fact(k - 1)
        bad = sum(1 for k in (2, 4, 8) if Fr(2 ** k) * bern[k] / (2 * fact(k)) != S[k])
        custom(B, 'R04-0008 with R01-0053', 'S_2 = pi^2/6, S_4 = pi^4/90, S_8 = pi^8/9450   [rational multiplier of pi^n from B_n = 2 n!/(2 pi)^n S_n]', 3, bad, None, kind='multiplier of pi^n')
        vals = [('R04-0006 (5)', '(1+1/2^2)(1+1/3^2)(1+1/5^2)... = 15/pi^2', S[2] / S[4], Fr(15)),
                ('R04-0007 (6)', '(1+1/2^4)(1+1/3^4)(1+1/5^4)... = 105/pi^4', S[4] / S[8], Fr(105)),
                ('R04-0011 (7)', '1/2^2 + 1/3^2 + 1/5^2 + 1/7^2 + 1/8^2 + ... = pi^2/20', (S[2] ** 2 - S[4]) / (2 * S[2]), Fr(1, 20)),
                ('R04-0012 (8)', '1/2^4 + 1/3^4 + 1/5^4 + 1/7^4 + 1/8^4 + ... = pi^4/1260', (S[4] ** 2 - S[8]) / (2 * S[4]), Fr(1, 1260)),
                ('R04-0017 (13)', '1/2^2 + 1/3^2 + 1/5^2 + ... = 9/(2 pi^2)', (S[2] ** 2 - S[4]) / (2 * S[2] * S[4]), Fr(9, 2)),
                ('R04-0018 (14)', '1/2^4 + 1/3^4 + 1/5^4 + ... = 15/(2 pi^4)', (S[4] ** 2 - S[8]) / (2 * S[4] * S[8]), Fr(15, 2))]
        for ids, text, got, want in vals:
            custom(B, ids, text + f'   [multiplier computed {got}]', 1, int(got != want), None, kind='multiplier of pi^n')

    # ============================================================ paper 21 (Trans. Camb. Phil. Soc. 1918)
    def eqs21():
        def cq(q, n):
            g = gcd(q, n)
            return sum(MU[q // dd] * dd for dd in range(1, g + 1) if g % dd == 0)
        # the trigonometrical sum itself, on each lane that holds the q-th roots of unity (q divides l - 1)
        lanes = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
        cells = bad = 0
        for l in lanes:
            g = next(g for g in range(2, l) if all(pow(g, (l - 1) // p, l) != 1 for p in primes_upto(l) if (l - 1) % p == 0))
            for q in range(1, l):
                if (l - 1) % q:
                    continue
                z = pow(g, (l - 1) // q, l)          # a root of unity of exact order q on lane l
                for n in range(0, 3 * q + 1):
                    tr = sum(pow(z, lam * n, l) for lam in range(1, q + 1) if gcd(lam, q) == 1) % l
                    cells += 1
                    bad += (tr != cq(q, n) % l)
        custom(B, 'R21 (1.1)-(1.3) with R21-0018 (2.7)', 'c_q(n) = sum of the n-th powers of the primitive q-th roots of unity = sum over delta | (q,n) of mu(q/delta) delta   [the roots taken on each lane l with q | l-1; lanes 5..37]',
               cells, bad, None, note='the trigonometrical sum is the lane\'s own arithmetic there', kind='lane roots of unity')
        U = 44
        prs = [(q, n) for q in range(1, U + 1) for n in range(1, U + 1)]
        bad = sum(1 for q, n in prs if sum(cq(dl, n) for dl in range(1, q + 1) if q % dl == 0) != (q if n % q == 0 else 0))
        custom(B, 'R21-0017 (2.6)', 'eta_s(n) = sum over delta | s of c_delta(n)   [eta_s(n) = s when s | n, else 0; all s, n <= 44]', len(prs), bad, None)
        HI = 160

        def sumprod(s, tt, w):
            """sum over q of c_q(n) times w(q, n): each c_q and each weight is a written sequence; products and the sum are taken on each tray"""
            tot = s.zero
            for q in range(1, HI + tt + 1):
                tot = tot + pmul(s.E.fn(lambda n, q=q: cq(q, n) if n else 0), s.E.fn(lambda n, q=q: w(q, n) if n else 0))
            return tot
        for tt, lab in ((0, 't = n'), (7, 't = n + 7')):
            run(f'R21-0060 (5.6) [{lab}]', 'sigma(n) = c_1(n)[t] + c_2(n)[t/2] + c_3(n)[t/3] + ...   (t any number not less than n)',
                lambda s, tt=tt: (s.E.fn(lambda n: SIG[1][n] if n else 0), sumprod(s, tt, lambda q, n: (n + tt) // q)), lo=1, hi=HI)
        run('R21-0053 (5.2) [s = 3, t = n]', 'sigma_s(n) = c_1(n) sum_(nu<=t) nu^(s-1) + c_2(n) sum_(nu<=t/2) (2 nu)^(s-1) + ...',
            lambda s: (s.E.fn(lambda n: SIG[3][n] if n else 0), sumprod(s, 0, lambda q, n: sum((q * v) ** 2 for v in range(1, n // q + 1)))), lo=1, hi=HI)
        run('R21-0147 (11.5)', 'sum delta_2(n) x^n = 4(x/(1-x) - x^3/(1-x^3) + x^5/(1-x^5) - ...) = 4(x/(1+x^2) + x^2/(1+x^4) + x^3/(1+x^6) + ...)',
            lambda s: (4 * lambert(s, lambda n: (0, 1, 0, -1)[n % 4], 1, 1, 1, lambda n: n % 2 == 1), 4 * lambert(s, lambda n: 1, 1, 2, -1)))
        run('R21-0200 (15.1) with (11.5), s = 1', '(1 + 2x + 2x^4 + 2x^9 + ...)^2 = 1 + sum delta_2(n) x^n', lambda s: (theta_sq(s) ** 2, 1 + 4 * lambert(s, lambda n: 1, 1, 2, -1)))
        run('R21-0205 (15.4)', '1/((1-x)(1-x^2)(1-x^3)...) = sum p(n) x^n   [p by the recurrence of the product against the product inverted]',
            lambda s: (s.p, s.one.div1m(1) * prodinv_from(s, 2)), hi=400)

    def prodinv_from(s, a):
        r = s.one
        for n in range(a, 400):
            r = r.div1m(n)
        return r

    # ============================================================ paper 20 (Proc. Camb. Phil. Soc. 1917)
    def eqs20():
        tex = ROWS['R20-0035']['tex']
        forms = [tuple(int(v) for v in m) for m in _re.findall(r'(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', tex)]
        zt = {a: theta_sq(B.zns, a) for a in sorted({v for f in forms for v in f} | {1, 2, 3, 4, 5})}
        ttb = {a: theta_sq(B.tns, a) for a in zt}
        fails = []
        readbad = 0
        for fm in forms:
            zr = zt[fm[0]] * zt[fm[1]] * zt[fm[2]] * zt[fm[3]]
            tr = ttb[fm[0]] * ttb[fm[1]] * ttb[fm[2]] * ttb[fm[3]]
            miss = [n for n in range(1, N) if zr.a[n] == 0]
            # the count is read on the trays by K (every count here sits inside the first star window)
            for n in (list(range(1, 60)) + miss[:3]):
                rung, X = B.admit_read(tr, n, 'L')
                if rung is None or X != zr.a[n]:
                    readbad += 1
            if miss:
                fails.append((fm, miss[:5]))
        custom(B, 'R20-0035 (the list of forms)', f'each of the {len(forms)} forms a x^2 + b y^2 + c z^2 + d u^2 in the list represents every positive integer   [n < {N}; the count of representations read by K]',
               len(forms), len(fails), readbad, note='forms that miss a number: ' + ('; '.join(f'{f} misses {m}' for f, m in fails) if fails else 'none'), kind='count > 0')
        tern = [('R20-0037, R20-0038 (3.1), (3.11)', (1, 1, 1), lambda n: strip(n, 4) % 8 == 7, '4^lambda (8 mu + 7)'),
                ('R20-0039, R20-0045 (3.2), (3.21)', (1, 1, 2), lambda n: strip(n, 4) % 16 == 14, '4^lambda (16 mu + 14)'),
                ('R20-0040, R20-0046 (3.3), (3.31)', (1, 1, 3), lambda n: strip(n, 9) % 9 == 6, '9^lambda (9 mu + 6)'),
                ('R20-0041, R20-0047 (3.4), (3.41)', (1, 2, 2), lambda n: strip(n, 4) % 8 == 7, '4^lambda (8 mu + 7)'),
                ('R20-0042, R20-0048 (3.5), (3.51)', (1, 2, 3), lambda n: strip(n, 4) % 16 == 10, '4^lambda (16 mu + 10)'),
                ('R20-0043, R20-0049 (3.6), (3.61)', (1, 2, 4), lambda n: strip(n, 4) % 16 == 14, '4^lambda (16 mu + 14)'),
                ('R20-0044, R20-0050 (3.7), (3.71)', (1, 2, 5), lambda n: strip(n, 25) % 25 in (10, 15), '25^lambda (25 mu + 10) or 25^lambda (25 mu + 15)')]
        for ids, fm, excl, txt in tern:
            zr = zt[fm[0]] * zt[fm[1]] * zt[fm[2]]
            bad = sum(1 for n in range(1, N) if (zr.a[n] == 0) != bool(excl(n)))
            custom(B, ids, f'x^2 + {fm[1]}y^2 + {fm[2]}z^2 represents every number except those of the form {txt}', N - 1, bad, None, kind='count = 0 exactly there')

    def strip(n, b):
        while n % b == 0:
            n //= b
        return n

    # ============================================================ paper 1 (J. Indian Math. Soc. 1911): Bernoulli numbers as integer pairs
    def eqs1():
        K = 60
        Bn = bernoulli_ramanujan(K)                      # Ramanujan's: B_2 = 1/6, B_4 = 1/30, ... all positive
        ev = list(range(2, K + 1, 2))
        # the printed table
        tab = [(int(a), Fr(int(b), int(c))) for a, b, c in _re.findall(r'B_\{?(\d+)\}?\s*=\s*\\myfrac\{(\d+)\}\{(\d+)\}', ROWS['R01-0030']['tex'])]
        bad = [n for n, v in tab if Bn[n] != v]
        custom(B, 'R01-0030', f'the printed values B_2 ... B_40 ({len(tab)} of them, B_12 = 691/2730 among them)', len(tab), len(bad), None, note=f'differ at {bad}' if bad else '')
        lines = [(8, [(Fr(-1, 3), 2)], Fr(-1, 45)), (10, [(Fr(-5, 2), 4)], Fr(-1, 132)), (12, [(Fr(-11), 6)], Fr(-4, 455)),
                 (14, [(Fr(-143, 4), 8), (Fr(1, 5), 2)], Fr(1, 120)), (16, [(Fr(-286, 3), 10), (Fr(4), 4)], Fr(1, 306)),
                 (18, [(Fr(-221), 12), (Fr(204, 5), 6)], Fr(3, 665)), (20, [(Fr(-3230, 7), 14), (Fr(1938, 7), 8), (Fr(-1, 7), 2)], Fr(-1, 231)),
                 (22, [(Fr(-3553, 4), 16), (Fr(7106, 5), 10), (Fr(-11, 2), 4)], Fr(-1, 552))]
        bad = [n for n, terms, rhs in lines if Bn[n] + sum(c * Bn[k] for c, k in terms) != rhs]
        custom(B, 'R01-0029', 'B_8 - B_2/3 = -1/45;  B_10 - (5/2)B_4 = -1/132;  B_12 - 11 B_6 = -4/455;  ...  B_22 - (3553/4)B_16 + (7106/5)B_10 - (11/2)B_4 = -1/552', len(lines), len(bad), None,
               note=f'differ at {bad}' if bad else '')
        isprime = is_prime_big
        num14 = {n: (Bn[n] / n).numerator for n in ev[:20]}
        f14 = [n for n in ev[:20] if num14[n] > 1 and not isprime(num14[n])]
        one14 = [n for n in ev[:20] if num14[n] == 1]
        custom(B, 'R01-0031 (14)', 'the numerator of B_n/n in its lowest terms is a prime number   [n = 2..40; the numerator is 1 at n = ' + ', '.join(map(str, one14)) + ']', 20, len(f14), None,
               note='composite at n = ' + ', '.join(f'{n} ({num14[n]})' for n in f14) if f14 else '', kind='the author\'s statement under test')
        custom(B, 'R01-0032 (15)', 'the denominator of B_n contains each of the factors 2 and 3 once and only once   [n = 2..60]', len(ev),
               sum(1 for n in ev if not (Bn[n].denominator % 2 == 0 and Bn[n].denominator % 4 and Bn[n].denominator % 3 == 0 and Bn[n].denominator % 9)), None)
        custom(B, 'R01-0033 (16)', '2^n (2^n - 1) B_n/n is an integer, and 2(2^n - 1) B_n is an odd integer   [n = 2..60]', len(ev),
               sum(1 for n in ev if (Fr(2 ** n * (2 ** n - 1)) * Bn[n] / n).denominator != 1 or (2 * (2 ** n - 1) * Bn[n]).denominator != 1 or (2 * (2 ** n - 1) * Bn[n]).numerator % 2 == 0), None,
               note='lane 2 reads 1 on 2(2^n - 1)B_n')
        def pow2(n):
            k = 1
            while n % (2 * k) == 0:
                k *= 2
            return k
        custom(B, 'R01-0034 (17)', 'the denominator of 2(2^n - 1)B_n/n is the greatest power of 2 dividing n; if 4 does not divide n, 4(2^n - 1)B_n/n is an odd integer', len(ev),
               sum(1 for n in ev if (2 * (2 ** n - 1) * Bn[n] / n).denominator != pow2(n) or (n % 4 and ((4 * (2 ** n - 1) * Bn[n] / n).denominator != 1 or (4 * (2 ** n - 1) * Bn[n] / n).numerator % 2 == 0))), None)
        def gm(n, den):                                   # the greatest divisor of n prime to den
            g = n
            while gcd(g, den) > 1:
                g //= gcd(g, den)
            return g
        f18a = [n for n in ev if Bn[n].numerator % gm(n, Bn[n].denominator)]
        q18 = {n: Bn[n].numerator // gm(n, Bn[n].denominator) for n in ev[:20]}
        f18b = [n for n in ev[:20] if q18[n] > 1 and not isprime(q18[n])]
        custom(B, 'R01-0035 (18) first half', 'the numerator of B_n is divisible by the greatest measure of n prime to the denominator   [n = 2..60]', len(ev), len(f18a), None)
        custom(B, 'R01-0035 (18) second half', '... and the quotient is a prime number   [n = 2..40]', 20, len(f18b), None,
               note='composite at n = ' + ', '.join(f'{n} ({q18[n]})' for n in f18b) if f18b else '', kind='the author\'s statement under test')
        def vs(n):
            r = 1
            for p in primes_upto(n + 1):
                if n % (p - 1) == 0:
                    r *= p
            return r
        custom(B, 'R01-0036 (19)', 'the denominator of B_n is the product of the primes which are the next numbers to the factors of n   [n = 2..60]', len(ev),
               sum(1 for n in ev if Bn[n].denominator != vs(n)), None,
               note='on the Safe Basis: lane p reads 0 on the denominator exactly when p - 1 divides n; n = 12 gives 2,730 = 30,030/11')
        custom(B, 'R01-0047 (20)', 'the fractional part of B_n = (-1)^(n/2) {sum of reciprocals of the prime factors of the denominator} - (-1)^(n/2)   [B_n - (-1)^(n/2) sum 1/p is an integer]', len(ev),
               sum(1 for n in ev if (Bn[n] - (-1) ** (n // 2) * sum(Fr(1, p) for p in primes_upto(n + 1) if n % (p - 1) == 0)).denominator != 1), None)
        frac = lambda v: v - (v.numerator // v.denominator)
        ex = [(16, Fr(47, 510)), (22, Fr(17, 138)), (28, Fr(59, 870))]
        custom(B, 'R01-0048', 'the fractional parts of B_16, B_22, B_28 are 47/510, 17/138, 59/870', 3, sum(1 for n, v in ex if frac(Bn[n]) != v), None)
        prs = [(m, n) for m in ev[:30] for n in ev[:30]]
        def ok21(m, n):
            dm, dn = Bn[m].denominator, Bn[n].denominator
            G = gcd(dm, dn); L = dm * dn // G
            return (Bn[m] - (-1) ** (abs(m - n) // 2) * Bn[n]).denominator == L // G
        custom(B, 'R01-0049 (21)', 'G the G.C.M., L the L.C.M. of the denominators of B_m and B_n: L/G is the denominator of B_m - (-1)^((m-n)/2) B_n   [m, n = 2..60]', len(prs),
               sum(1 for m, n in prs if not ok21(m, n)), None)
        f22 = [n for n in ev if (n % 4 == 0 and (Bn[n] - Fr(1, 30)).numerator % 20) or (n % 4 and (Bn[n] / n - Fr(1, 12)).numerator % 5)]
        custom(B, 'R01-0050 (22)', 'n a multiple of 4: the numerator of B_n - 1/30 is divisible by 20; otherwise the numerator of B_n/n - 1/12 is divisible by 5   [n = 2..60]', len(ev), len(f22), None,
               note=f'fails at n = {f22}' if f22 else '')
        # (19) on the lanes: the Safe Basis zero pattern of the denominators repeats with period 60 in n
        pat = lambda n: tuple(int(Bn[n].denominator % p == 0) for p in S6)
        custom(B, 'R01-0036 (19) read on the Safe Basis', 'lanes on which the denominator of B_n reads 0: 2 and 3 always, 5 when 4 | n, 7 when 6 | n, 11 when 10 | n, 13 when 12 | n', len(ev),
               sum(1 for n in ev if pat(n) != (1, 1, int(n % 4 == 0), int(n % 6 == 0), int(n % 10 == 0), int(n % 12 == 0))), None, kind='zero lanes')

    # ============================================================ paper 3 (1912) and paper 5 (1913)
    def eqs35():
        want = [2, 3, 16, 31, 103, 235, 674, 1669, 4526, 11595]
        run('R03-0009..0012', '(2 + t + 3t^2 + 2t^3 + t^4)/(1 - t - 5t^2 + t^3 + 3t^4 - t^5) = 2 + 3t + 16t^2 + 31t^3 + 103t^4 + 235t^5 + 674t^6 + 1669t^7 + 4526t^8 + 11595t^9 + ...',
            lambda s: (s.E.fn(lambda n: (2, 1, 3, 2, 1)[n] if n < 5 else 0) * s.E.fn(lambda n: (1, -1, -5, 1, 3, -1)[n] if n < 6 else 0).inv(),
                       s.E.fn(lambda n: want[n] if n < 10 else 0)), hi=10)
        # the solution R03-0013 in pairs a + b sqrt(5): 10x, 10y, 10z, 10u, 10v and 2p, 2q, 2r, 2s, 2t are pairs of integers
        X = [(-6, 0), (18, 1), (18, -1), (-5, -8), (-5, 8)]
        Y = [(-2, 0), (3, 1), (3, -1), (-1, 1), (-1, -1)]
        def pm(a, b, m=None):
            c = (a[0] * b[0] + 5 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])
            return c if m is None else (c[0] % m, c[1] % m)
        def lhs(k, m=None):
            tot = (0, 0)
            for xx, yy in zip(X, Y):
                t = xx if m is None else (xx[0] % m, xx[1] % m)
                for _ in range(k):
                    t = pm(t, yy, m)
                tot = (tot[0] + t[0], tot[1] + t[1]) if m is None else ((tot[0] + t[0]) % m, (tot[1] + t[1]) % m)
            return tot
        jb = sum(1 for k in range(10) if lhs(k) != (10 * 2 ** k * want[k], 0))
        tb = sum(1 for m in TRAYS for k in range(10) if lhs(k, m) != ((10 * 2 ** k * want[k]) % m, 0))
        custom(B, 'R03-0013 with R03-0009', 'x = -3/5, p = -1; y = (18 + sqrt5)/10, q = (3 + sqrt5)/2; ... satisfy x p^k + y q^k + z r^k + u s^k + v t^k = a_k, k = 0..9   [pairs a + b sqrt5 on every tray; times 10 . 2^k]',
               10, jb, tb, kind='pairs over sqrt(5)')
        # paper 5: every length in squares, in units of d^2
        PR2 = Fr(1); RS2 = Fr(5, 36); PS2 = PR2 - RS2; PK2 = PS2 / 4; PL2 = PS2 / 9
        RK2 = PR2 - PK2; RL2 = PR2 + PL2; RC2 = Fr(9, 16); RD2 = RC2 * RL2 / RK2
        chk = [PS2 == Fr(31, 36), PK2 == Fr(31, 144), PL2 == Fr(31, 324), RK2 == Fr(113, 144), RL2 == Fr(355, 324),
               RK2 / RL2 == Fr(9, 4) * Fr(113, 355), RD2 == Fr(1, 4) * Fr(355, 113)]
        custom(B, 'R05-0005..0012', 'RS^2 = 5d^2/36, PS^2 = 31d^2/36, PK^2 = 31d^2/144, PL^2 = 31d^2/324, RK^2 = 113d^2/144, RL^2 = 355d^2/324, RK/RL = (3/2)sqrt(113/355), RD = (d/2)sqrt(355/113)   [every length squared]',
               len(chk), sum(1 for c in chk if not c), None, kind='squares of lengths')

    # ============================================================ paper 6 (Quart. J. 1914): the printed digits, by exact enclosures
    def eqs6():
        D = 60
        S = 10 ** D
        def atan_inv(x):                                   # enclosure of S*arctan(1/x), integers
            lo = hi = 0; k = 0; term = S * 10 ** 6 // x; x2 = x * x; sign = 1
            while term:
                t_lo = term // (2 * k + 1); t_hi = t_lo + 1
                if sign > 0:
                    lo += t_lo; hi += t_hi
                else:
                    lo -= t_hi; hi -= t_lo
                term //= x2; k += 1; sign = -sign
            return lo - 4 * k - 4, hi + 4 * k + 4             # slack for the floors taken in 'term' and in each quotient
        a5, a239 = atan_inv(5), atan_inv(239)
        pi_lo = (16 * a5[0] - 4 * a239[1]) // 10 ** 6 - 1
        pi_hi = (16 * a5[1] - 4 * a239[0]) // 10 ** 6 + 1
        def sq(fr, up):                                    # enclosure bound of sqrt(fr) scaled by S
            v = isqrt(fr.numerator * S * S // fr.denominator)
            return v + 1 if up else v
        def digs(lo, hi, k):
            a, b = str(lo).rjust(D + 1, '0'), str(hi).rjust(D + 1, '0')
            return a[:k], b[:k]
        rows = [('R06-0107 line 1', '(19/16) sqrt7 = 3.14180...', lambda r: Fr(19, 16) * r, Fr(7), '314180'),
                ('R06-0107 line 2', '(7/3)(1 + sqrt3/5) = 3.14162...', lambda r: Fr(7, 3) * (1 + r / 5), Fr(3), '314162'),
                ('R06-0107 line 3', '(99/80)(7/(7 - 3 sqrt2)) = 3.14159274...', lambda r: Fr(99, 80) * 7 / (7 - 3 * r), Fr(2), '314159274'),
                ('R06-0107 line 4', '(63/25)((17 + 15 sqrt5)/(7 + 15 sqrt5)) = 3.14159265380...', lambda r: Fr(63, 25) * (17 + 15 * r) / (7 + 15 * r), Fr(5), '314159265380'),
                ('R06-0110', '9/5 + sqrt(9/5) = 3.14164...', lambda r: Fr(9, 5) + r, Fr(9, 5), '314164'),
                ('R06-0144', '1103/99^2 = .11253953678...', lambda r: Fr(1103, 9801) + 0 * r, Fr(1), '011253953678')]
        for ids, text, f, rad, want in rows:
            v1 = f(Fr(sq(rad, False), S)); v2 = f(Fr(sq(rad, True), S))
            lo = min(v1, v2); hi = max(v1, v2)
            lo_i = lo.numerator * S // lo.denominator; hi_i = hi.numerator * S // hi.denominator + 1
            a, b = digs(lo_i, hi_i, len(want))
            custom(B, ids, text + f'   [enclosure digits {a}]', 1, int(not (a == b == want)), None, kind='printed digits')
        a, b = digs(pi_lo, pi_hi, 12)
        custom(B, 'R06-0108', f'pi = 3.14159265358...   [enclosure digits {a}; Machin\'s arctangents in integers]', 1, int(not (a == b == '314159265358')), None, kind='printed digits')
        # (9^2 + 19^2/22)^(1/4): fourth root by two integer square roots
        v = Fr(81) + Fr(361, 22)
        r1 = isqrt(v.numerator * S ** 4 // v.denominator); lo4 = isqrt(r1); hi4 = isqrt(r1 + 1) + 1
        a, b = digs(lo4, hi4, 12)
        custom(B, 'R06-0111', f'(9^2 + 19^2/22)^(1/4) = 3.14159265262...   [enclosure digits {a}]', 1, int(not (a == b == '314159265262')), None, kind='printed digits')
        # in the form the lock takes: 22 pi^4 against the integer 2143 (an interval statement)
        p4lo, p4hi = 22 * pi_lo ** 4, 22 * pi_hi ** 4
        custom(B, 'R06-0111 as an interval statement', f'22 pi^4 lies between 2143 and 2143 + 3/10^6   [22 pi^4 = {str(p4lo // (S ** 4 // 10 ** 12))[:4]}.{str(p4lo // (S ** 4 // 10 ** 12))[4:]}...]', 1,
               int(not (2143 * S ** 4 < p4lo and p4hi < 2143 * S ** 4 + 3 * S ** 4 // 10 ** 6)), None, kind='interval')
        v = Fr(355, 113) * (1 - Fr(3, 10000) / 3533)
        lo_i = v.numerator * S // v.denominator
        a, b = digs(lo_i, lo_i + 1, 17)
        custom(B, 'R06-0112', f'(355/113)(1 - .0003/3533) = 3.1415926535897943...   [digits {a}]', 1, int(not (a == b == '31415926535897943')), None, kind='printed digits')
        # the series (44) and (39): partial sums against the enclosure of pi (how many digits each term adds)
        def odd_over_even(n, step):                         # 1.3.5...(2n-1) / (2.4...(2n)) with step 2;  1.3...(4n-1)/(4^2 8^2...(4n)^2) with step 4
            num = den = 1
            if step == 2:
                for j in range(1, n + 1):
                    num *= 2 * j - 1; den *= 2 * j
            else:
                for j in range(1, 2 * n + 1):
                    num *= 2 * j - 1
                for j in range(1, n + 1):
                    den *= (4 * j) ** 2
            return Fr(num, den)
        # (44): 1/(2 pi sqrt2) = sum (1103 + 26390 n)/99^(4n+2) . (1.3..(2n-1))/(2.4..(2n)) . (1.3..(4n-1))/(4^2 8^2..(4n)^2)
        s2lo, s2hi = isqrt(2 * S * S), isqrt(2 * S * S) + 1
        tgt_lo = Fr(S * S, 2 * pi_hi * s2hi); tgt_hi = Fr(S * S, 2 * pi_lo * s2lo)
        acc = Fr(0); got = []
        for n in range(4):
            acc += Fr(1103 + 26390 * n, 99 ** (4 * n + 2)) * odd_over_even(n, 2) * odd_over_even(n, 4)
            gap = max(abs(tgt_lo - acc), abs(tgt_hi - acc))
            got.append(len(str(int(1 / gap))) - 1)
        custom(B, 'R06-0143 (44)', f'1/(2 pi sqrt2) = 1103/99^2 + (27493/99^6)(1/2)(1.3/4^2) + (53883/99^10)(1.3/(2.4))(1.3.5.7/(4^2 8^2)) + ...   [digits agreeing after 1, 2, 3, 4 terms: {got}]',
               4, int(not all(g >= 7 + 8 * i - 1 for i, g in enumerate(got))), None, kind='interval')
        tgt_lo = Fr(4 * S, pi_hi); tgt_hi = Fr(4 * S, pi_lo)
        acc = Fr(0); got = []
        for n in range(4):
            acc += (-1) ** n * Fr(1123 + 21460 * n, 882 ** (2 * n + 1)) * odd_over_even(n, 2) * odd_over_even(n, 4)
            gap = max(abs(tgt_lo - acc), abs(tgt_hi - acc))
            got.append(len(str(int(1 / gap))) - 1)
        custom(B, 'R06-0138 (39)', f'4/pi = 1123/882 - (22583/882^3)(1/2)(1.3/4^2) + (44043/882^5)(1.3/(2.4))(1.3.5.7/(4^2 8^2)) - ...   [digits agreeing after 1, 2, 3, 4 terms: {got}]',
               4, int(not all(g >= 5 + 5 * i for i, g in enumerate(got))), None, kind='interval')

    # ============================================================ paper 24 (1919)
    def eqs24():
        LIM = 200000
        pr = primes_upto(LIM)
        ind = bytearray(LIM + 1)
        for p in pr:
            ind[p] = 1
        pi = [0] * (LIM + 1)
        for k in range(1, LIM + 1):
            pi[k] = pi[k - 1] + ind[k]
        diff = [pi[x] - pi[x // 2] for x in range(LIM + 1)]
        want = [2, 11, 17, 29, 41]
        bad = 0
        for k, rk in enumerate(want, 1):
            if any(diff[x] < k for x in range(rk, LIM + 1)) or diff[rk - 1] >= k:
                bad += 1
        custom(B, 'R24-0022 (18)', f'pi(x) - pi(x/2) >= 1, 2, 3, 4, 5 if x >= 2, 11, 17, 29, 41   [every integer x up to {LIM}; each bound is the least that works]', 5, bad, None, kind='integer inequality')

    # ============================================================ prime-power lines of papers 25 and 28: digit reads of the exact integer
    def digits():
        zp = B.zns.p.a
        def zeros(v, l):
            k = 0
            while v % l == 0:
                v //= l; k += 1
            return k
        for ids, l, dpt, st, a in (('R25-0001 (4); R25-0008; R28-0004', 5, 2, 25, 24), ('R25-0001 (6); R25-0009; R28-0005 [47]', 7, 2, 49, 47),
                                   ('R28-0005 [19]', 7, 2, 49, 19), ('R28-0005 [33]', 7, 2, 49, 33), ('R28-0005 [40]', 7, 2, 49, 40),
                                   ('R25-0001 (9); R28-0006', 11, 2, 121, 116), ('R25-0001 (10)', 5, 3, 125, 99)):
            ks = list(range(a, N, st))
            bad = sum(1 for n in ks if zeros(zp[n], l) < dpt)
            custom(B, ids, f'p({st}n + {a}) = 0 (mod {l}^{dpt})   [the last {dpt} base-{l} digits of the exact integer are 0; no tray of modulus {l}^{dpt} is built]', len(ks), bad, None, kind='digit read')
        # R25-0004: p(lambda + n delta) = 0 (mod delta), delta = 5^a 7^b 11^c, 24 lambda = 1 (mod delta): the first prime-power cases in range
        out = []
        for l in (5, 7, 11):
            dpt = 1
            while l ** dpt < N:
                dl = l ** dpt
                lam = next(x for x in range(dl) if (24 * x - 1) % dl == 0)
                ks = list(range(lam, N, dl))
                least = min(zeros(zp[n], l) for n in ks)
                out.append((l, dpt, lam, len(ks), least))
                dpt += 1
        fails = [(l, dpt, lam) for l, dpt, lam, cnt, least in out if least < dpt]
        custom(B, 'R25-0004 with 24 lambda = 1 (mod delta)', 'p(lambda), p(lambda + delta), p(lambda + 2 delta), ... = 0 (mod delta) for delta = 5^a, 7^b, 11^c   [digit reads; ' +
               '; '.join(f'{l}^{dpt}: least {least} zero digits on {cnt} terms' for l, dpt, lam, cnt, least in out) + ']',
               len(out), len(fails), None, note='fewer zero digits than the power at ' + ', '.join(f'{l}^{dpt}' for l, dpt, lam in fails) if fails else '',
               kind='the author\'s statement under test')

    return dict(p18=eqs18, p17=eqs17, p4=eqs4, p21=eqs21, p20=eqs20, p1=eqs1, p35=eqs35, p6=eqs6, p24=eqs24, digits=digits)


def is_prime_big(n):
    """deterministic Miller-Rabin for n below 3.3e24 (bases 2..37); a judge-side check only"""
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2; r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def bernoulli_ramanujan(K):
    """B_2, B_4, ... in Ramanujan's convention (all positive: B_2 = 1/6, B_4 = 1/30, B_6 = 1/42, ...), exact."""
    from math import comb
    b = [Fr(1)]
    for m in range(1, K + 1):
        b.append(-sum(comb(m + 1, k) * b[k] for k in range(m)) / (m + 1))
    return {n: abs(b[n]) for n in range(2, K + 1, 2)}
