"""Ramanujan's partition and q-series papers, equation by equation, on the CRAM instance.
Papers 25 (1919), 26 (1919), 28 (1920), 29 (1920), 30 (1921).  Each test names the ledger rows it covers.
Loaded by run_core.py after cram_ramanujan.py; uses B (the bench), Z, T, make_ns."""
import types


def make_ns(E, SIG):
    ns = types.SimpleNamespace()
    N = E.N
    ns.E = E; ns.N = N; ns.SIG = SIG
    ns.one = E.const(1); ns.zero = E.const(0)
    ns.f = E.fn(pent)                      # (1-x)(1-x^2)(1-x^3)...
    ns.p = ns.f.inv()                      # 1 + p(1)x + p(2)x^2 + ...
    ns.j3 = E.fn(tri3)                     # 1 - 3x + 5x^3 - 7x^6 + ...
    cache = {}

    def Phi(r, s):
        if (r, s) not in cache:
            cache[(r, s)] = E.fn(lambda n: (n ** r) * SIG[s - r][n] if n else 0)
        return cache[(r, s)]
    ns.Phi = Phi
    ns.P = 1 - 24 * Phi(0, 1)
    ns.Q = 1 + 240 * Phi(0, 3)
    ns.R = 1 - 504 * Phi(0, 5)
    ns.Q2 = ns.Q * ns.Q; ns.Q3 = ns.Q2 * ns.Q; ns.R2 = ns.R * ns.R
    ns.D = ns.Q3 - ns.R2                   # Q^3 - R^2
    ns.f24 = ns.f ** 24
    ns.P2 = ns.P * ns.P; ns.P3 = ns.P2 * ns.P
    ns.PQ = ns.P * ns.Q; ns.PR = ns.P * ns.R; ns.QR = ns.Q * ns.R
    memo = {}

    def keep(name, th):
        if name not in memo:
            memo[name] = th()
        return memo[name]
    ns.keep = keep
    return ns


# ---- Rogers-Ramanujan pieces (paper 26 writes them with two letters x and q; x is put on the line x = c q^j)
def G26(ns, c, j):
    """G(x), equation (1) of paper 26, at x = c q^j."""
    N = ns.N
    tot = ns.one; num = ns.one; nu = 1
    while True:
        e = 2 * nu * j + nu * (5 * nu - 1) // 2
        if e >= N:
            break
        if nu >= 2:
            num = num.mulbin(j + nu - 1, -c)
        num = num.div1m(nu)
        tot = tot + num.mulbin(j + 2 * nu, -c).shift(e) * ((-1) ** nu * c ** (2 * nu))
        nu += 1
    return tot


def G26b(ns, c, j):
    """G(x), equation (2) of paper 26, at x = c q^j."""
    N = ns.N
    tot = ns.zero; num = ns.one; nu = 0
    while True:
        e = 2 * nu * j + nu * (5 * nu + 1) // 2
        if e >= N:
            break
        if nu >= 1:
            num = num.mulbin(j + nu, -c).div1m(nu)
        tot = tot + num.mulbin(2 * j + 4 * nu + 2, -c * c).shift(e) * ((-1) ** nu * c ** (2 * nu))
        nu += 1
    return tot


def geo(ns, k, c):
    """1 / (1 - c q^k)"""
    return ns.one.divc(k, c)


def F26(ns, c, j):
    """F(x) = G(x) / ((1-xq)(1-xq^2)...) at x = c q^j."""
    def th():
        r = G26(ns, c, j)
        i = 1
        while j + i < ns.N:
            r = r.divc(j + i, c); i += 1
        return r
    return ns.keep(('F', c, j), th)


def F26series(ns, c, j):
    """1 + xq/(1-q) + x^2 q^4/((1-q)(1-q^2)) + ...  at x = c q^j   (equation (9))"""
    tot = ns.one; t = ns.one; n = 1
    while n * j + n * n < ns.N:
        t = t.div1m(n)
        tot = tot + t.shift(n * j + n * n) * (c ** n)
        n += 1
    return tot


def rr_sum(ns, lin):
    """sum of q^(n^2 + lin*n) / ((1-q)...(1-q^n))"""
    return F26series(ns, 1, lin)


def rr_prod(ns, res, mod=5):
    """1 / product of (1 - q^n), n in the residues res mod 5"""
    r = ns.one
    for n in range(1, ns.N):
        if n % mod in res:
            r = r.div1m(n)
    return r


def prod_over(ns, res, mod=5):
    """product of (1 - q^n), n in the residues res"""
    r = ns.one
    for n in range(1, ns.N):
        if n % mod in res:
            r = r.mulbin(n, -1)
    return r


def signed_pent5(ns, a):
    """1 - q^.. - q^.. + ...: sum over n of (-1)^n q^{n(5n + a)/2}, n over all integers"""
    d = {}
    n = 0
    while True:
        e1 = n * (5 * n + a) // 2; e2 = n * (5 * n - a) // 2
        if min(e1, e2) >= ns.N:
            break
        for e in {e1, e2}:
            if e < ns.N:
                d[e] = d.get(e, 0) + (-1) ** n
        n += 1
    return ns.E.fn(lambda k: d.get(k, 0))


def cfrac(ns, c, j):
    """K(x) = 1 + xq/(1 + xq^2/(1 + ...)) at x = c q^j, by the convergent recurrences."""
    A0, A1 = ns.one, ns.one; B0, B1 = ns.zero, ns.one
    n = 1
    deg = 0
    while deg < 2 * ns.N and n < 4 * ns.N:
        A0, A1 = A1, A1 + A0.shift(j + n) * c
        B0, B1 = B1, B1 + B0.shift(j + n) * c
        deg += j + n
        n += 1
    return A1 * B1.inv()


def register_core(B, zns, tns):
    run = B.run
    N = B.N

    # ============================== paper 30 (Math. Zeitschrift 1921) ==============================
    def eqs30():
        run('R30-0001..0003 (1.11)-(1.13)', 'P, Q, R as Lambert series = 1 -24 S sigma_1, 1 +240 S sigma_3, 1 -504 S sigma_5',
            lambda s: (1 - 24 * lam(s, 1), s.P), note='(1.11); (1.12),(1.13) below')
        run('R30-0002 (1.12)', 'Q = 1 + 240 (x/(1-x) + 2^3 x^2/(1-x^2) + ...)', lambda s: (1 + 240 * lam(s, 3), s.Q))
        run('R30-0003 (1.13)', 'R = 1 - 504 (x/(1-x) + 2^5 x^2/(1-x^2) + ...)', lambda s: (1 - 504 * lam(s, 5), s.R))
        run('R30-0005 (1.3)', 'f(x) = 1 - x - x^2 + x^5 + x^7 - ...  (product against the pentagonal series)',
            lambda s: (prod_over(s, range(5), 5), s.f))
        run('R30-0006 (1.4); R18-0089 (44)', 'Q^3 - R^2 = 1728 x (f(x))^24', lambda s: (s.D, (s.f24 * 1728).shift(1)))
        run('R30-0007 (1.51)', 'Phi_{r,s} = sum m^r n^s x^{mn} = sum n^r sigma_{s-r}(n) x^n  (r,s = 1,2)',
            lambda s: (dbl(s, 1, 2), s.Phi(1, 2)))
        run('R30-0013 (1.61)', 'Q^2 = 1 + 480 Phi_{0,7}', lambda s: (s.Q2, 1 + 480 * s.Phi(0, 7)))
        run('R30-0014 (1.62)', 'QR = 1 - 264 Phi_{0,9}', lambda s: (s.QR, 1 - 264 * s.Phi(0, 9)))
        run('R30-0015 (1.63)', '441 Q^3 + 250 R^2 = 691 + 65520 Phi_{0,11}',
            lambda s: (441 * s.Q3 + 250 * s.R2, 691 + 65520 * s.Phi(0, 11)))
        run('R30-0016 (1.71)', 'Q - P^2 = 288 Phi_{1,2}', lambda s: (s.Q - s.P2, 288 * s.Phi(1, 2)))
        run('R30-0017 (1.72)', 'PQ - R = 720 Phi_{1,4}', lambda s: (s.PQ - s.R, 720 * s.Phi(1, 4)))
        run('R30-0018 (1.73)', 'Q^2 - PR = 1008 Phi_{1,6}', lambda s: (s.Q2 - s.PR, 1008 * s.Phi(1, 6)))
        run('R30-0019 (1.74)', 'Q(PQ - R) = 720 Phi_{1,8}', lambda s: (s.Q * (s.PQ - s.R), 720 * s.Phi(1, 8)))
        run('R30-0020 (1.81)', '3PQ - 2R - P^3 = 1728 Phi_{2,3}', lambda s: (3 * s.PQ - 2 * s.R - s.P3, 1728 * s.Phi(2, 3)))
        run('R30-0021 (1.82)', 'P^2 Q - 2PR + Q^2 = 1728 Phi_{2,5}', lambda s: (s.P2 * s.Q - 2 * s.PR + s.Q2, 1728 * s.Phi(2, 5)))
        run('R30-0022 (1.83)', '2PQ^2 - P^2 R - QR = 1728 Phi_{2,7}',
            lambda s: (2 * s.P * s.Q2 - s.P2 * s.R - s.QR, 1728 * s.Phi(2, 7)))
        run('R30-0023 (1.91)', '6P^2 Q - 8PR + 3Q^2 - P^4 = 6912 Phi_{3,4}',
            lambda s: (6 * s.P2 * s.Q - 8 * s.PR + 3 * s.Q2 - s.P2 * s.P2, 6912 * s.Phi(3, 4)))
        run('R30-0024 (1.92)', 'P^3 Q - 3P^2 R + 3PQ^2 - QR = 3456 Phi_{3,6}',
            lambda s: (s.P3 * s.Q - 3 * s.P2 * s.R + 3 * s.P * s.Q2 - s.QR, 3456 * s.Phi(3, 6)))
        run('R30-0025 (1.93)', '15PQ^2 - 20P^2 R + 10P^3 Q - 4QR - P^5 = 20736 Phi_{4,5}',
            lambda s: (15 * s.P * s.Q2 - 20 * s.P2 * s.R + 10 * s.P3 * s.Q - 4 * s.QR - s.P3 * s.P2, 20736 * s.Phi(4, 5)))
        # ---- lane 5
        run('R30-0026', 'Q = 1 + 5J', lambda s: (s.Q, s.one), ('lane', 5))
        run('R30-0028', 'R = P + 5J', lambda s: (s.R, s.P), ('lane', 5))
        run('R30-0029', 'Q^3 - R^2 = Q - P^2 + 5J', lambda s: (s.D, s.Q - s.P2), ('lane', 5))
        run('R30-0030 (2.1)', '1728 x (f(x))^24 = 288 sum n sigma_1(n) x^n + 5J',
            lambda s: ((s.f24 * 1728).shift(1), 288 * s.Phi(1, 2)), ('lane', 5))
        run('R30-0031', '(1-x)^25 = 1 - x^25 + 5J', lambda s: (s.one.mulbin(1, -1) ** 25, s.one.mulbin(25, -1)), ('lane', 5))
        run('R30-0032', '(f(x))^25 = f(x^25) + 5J', lambda s: (s.f24 * s.f, s.f.dil(25)), ('lane', 5))
        run('R30-0033 (2.2)', '(f(x))^24 = f(x^25)/f(x) + 5J', lambda s: (s.f24, s.f.dil(25) * s.p), ('lane', 5))
        run('R30-0034', '1/f(x) = 1 + p(1)x + p(2)x^2 + ...', lambda s: (s.f * s.p, s.one))
        run('R30-0035 (2.3)', '1728 x f(x^25)(1 + p(1)x + ...) = 288 sum n sigma_1(n) x^n + 5J',
            lambda s: ((s.f.dil(25) * s.p * 1728).shift(1), 288 * s.Phi(1, 2)), ('lane', 5))
        run('R30-0036', '(x - x^26 - x^51 + x^126 + ...)(1 + p(1)x + ...) = sum n sigma_1(n) x^n + 5J',
            lambda s: ((s.f.dil(25) * s.p).shift(1), s.Phi(1, 2)), ('lane', 5))
        run('R30-0037 (2.4)', 'p(n-1) - p(n-26) - p(n-51) + p(n-126) + ... = n sigma_1(n)  (mod 5)',
            lambda s: (recur(s, 25, 1), s.Phi(1, 2)), ('lane', 5))
        run('R30-0040 (2.5); R30-0076; R25-0005 (1); R28-0001', 'p(5m - 1) = 0 (mod 5)', lambda s: (s.p, s.zero), ('class0', 5, 5, 4))
        # ---- lane 7
        run('R30-0041', 'R = 1 + 7J', lambda s: (s.R, s.one), ('lane', 7))
        run('R30-0043', 'Q^2 = P + 7J', lambda s: (s.Q2, s.P), ('lane', 7))
        run('R30-0044 (first line)', '(Q^3 - R^2)^2 = P^2 Q^2 - 2PQ + 1 + 7J', lambda s: (s.D * s.D, s.P2 * s.Q2 - 2 * s.PQ + 1), ('lane', 7))
        run('R30-0044 (last line, as the web copy prints it)', '... = P^2 - 2PQ + R + 7J', lambda s: (s.D * s.D, s.P2 - 2 * s.PQ + s.R), ('lane', 7),
            note='copy under test: prints P^2')
        run('R30-0044 (last line, with P^3)', '... = P^3 - 2PQ + R + 7J', lambda s: (s.D * s.D, s.P3 - 2 * s.PQ + s.R), ('lane', 7))
        run('R30-0045 (first line)', 'P^3 - 2PQ + R = 144 sum (5n sigma_3(n) - 12 n^2 sigma_1(n)) x^n',
            lambda s: (s.P3 - 2 * s.PQ + s.R, 144 * (5 * s.Phi(1, 4) - 12 * s.Phi(2, 3))))
        run('R30-0045 (second line)', '... = sum (n^2 sigma_1(n) - n sigma_3(n)) x^n + 7J',
            lambda s: (s.P3 - 2 * s.PQ + s.R, s.Phi(2, 3) - s.Phi(1, 4)), ('lane', 7))
        run('R30-0046 (3.1)', '(Q^3 - R^2)^2 = sum (n^2 sigma_1(n) - n sigma_3(n)) x^n + 7J',
            lambda s: (s.D * s.D, s.Phi(2, 3) - s.Phi(1, 4)), ('lane', 7))
        run('R30-0047 (3.2)', '(f(x))^48 = f(x^49)/f(x) + 7J', lambda s: (s.f24 * s.f24, s.f.dil(49) * s.p), ('lane', 7))
        run('R30-0048 (3.3)', 'x^2 f(x^49)/f(x) = 1728^2 x^2 (f(x))^48 + 7J = (Q^3-R^2)^2 + 7J',
            lambda s: ((s.f.dil(49) * s.p).shift(2), s.D * s.D), ('lane', 7))
        run('R30-0049 (3.4)', 'p(n-2) - p(n-51) - p(n-100) + p(n-247) + ... = n^2 sigma_1(n) - n sigma_3(n) (mod 7)',
            lambda s: (recur(s, 49, 2), s.Phi(2, 3) - s.Phi(1, 4)), ('lane', 7))
        run('R30-0051 (3.5); R30-0077; R25-0006 (2); R28-0002', 'p(7m - 2) = 0 (mod 7)', lambda s: (s.p, s.zero), ('class0', 7, 7, 5))
        # ---- lane 11
        run('R30-0052 (4.1)', 'QR = 1 + 11J', lambda s: (s.QR, s.one), ('lane', 11))
        run('R30-0054 (4.2) a', 'Q^3 - 3R^2 = 441Q^3 + 250R^2 + 11J', lambda s: (s.Q3 - 3 * s.R2, 441 * s.Q3 + 250 * s.R2), ('lane', 11))
        run('R30-0054 (4.2) b', '... = -2 + 48 (x/(1-x) + 2x^2/(1-x^2) + ...) + 11J = -2P + 11J',
            lambda s: (s.Q3 - 3 * s.R2, -2 * s.P), ('lane', 11))
        A = lambda s: s.keep('A', lambda: s.Q3 - 3 * s.R2)
        run('R30-0055 (4.3) a', '(Q^3-R^2)^5 = (Q^3-3R^2)^5 - Q(Q^3-3R^2)^3 - R(Q^3-3R^2)^2 + 6QR + 11J',
            lambda s: (s.keep('D5', lambda: s.D ** 5), A(s) ** 5 - s.Q * A(s) ** 3 - s.R * A(s) ** 2 + 6 * s.QR), ('lane', 11))
        run('R30-0055 (4.3) b', '... = P^5 - 3P^3 Q - 4P^2 R + 6QR + 11J',
            lambda s: (s.keep('D5', lambda: s.D ** 5), s.P3 * s.P2 - 3 * s.P3 * s.Q - 4 * s.P2 * s.R + 6 * s.QR), ('lane', 11))
        run('R30-0056', 'Q^15 - 16Q^12R^2 + 98Q^9R^4 - 285Q^6R^6 + 423Q^3R^8 - 243R^10 = (Q^3-R^2)^5 + 11J',
            lambda s: (poly15(s), s.keep('D5', lambda: s.D ** 5)), ('lane', 11))
        run('R30-0057', 'P^5 - 3P^3Q - 4P^2R + 6QR = -5Phi_{1,8} + 3Phi_{2,7} + 3Phi_{3,6} - Phi_{4,5} + 11J',
            lambda s: (s.P3 * s.P2 - 3 * s.P3 * s.Q - 4 * s.P2 * s.R + 6 * s.QR,
                       -5 * s.Phi(1, 8) + 3 * s.Phi(2, 7) + 3 * s.Phi(3, 6) - s.Phi(4, 5)), ('lane', 11))
        run('R30-0058 (4.4) as the web copy prints it', '(Q^3-R^2)^5 = -sum(5n s7 - 3n^2 s3 - 3n^3 s5 + n^4 s1)x^n + 11J',
            lambda s: (s.keep('D5', lambda: s.D ** 5), -(5 * s.Phi(1, 8) - 3 * s.Phi(2, 5) - 3 * s.Phi(3, 8) + s.Phi(4, 5))), ('lane', 11),
            note='copy under test: n^2 with sigma_3, n^3 with sigma_5')
        run('R30-0058 (4.4) with the pairing of R30-0060 and (4.6)', '(Q^3-R^2)^5 = -sum(5n s7 - 3n^2 s5 - 3n^3 s3 + n^4 s1)x^n + 11J',
            lambda s: (s.keep('D5', lambda: s.D ** 5), -(5 * s.Phi(1, 8) - 3 * s.Phi(2, 7) - 3 * s.Phi(3, 6) + s.Phi(4, 5))), ('lane', 11))
        run('R30-0059 (4.5)', '(f(x))^120 = f(x^121)/f(x) + 11J', lambda s: (s.keep('f120', lambda: s.f24 ** 5), s.f.dil(121) * s.p), ('lane', 11))
        run('R30-0060', 'x^5 f(x^121)/f(x) = (Q^3-R^2)^5 + 11J = -sum(5n s7 - 3n^2 s5 - 3n^3 s3 + n^4 s1)x^n + 11J',
            lambda s: ((s.f.dil(121) * s.p).shift(5), -(5 * s.Phi(1, 8) - 3 * s.Phi(2, 7) - 3 * s.Phi(3, 6) + s.Phi(4, 5))), ('lane', 11))
        run('R30-0061 (4.6)', 'p(n-5) - p(n-126) - p(n-247) + p(n-610) + ... = -n^4 s1 + 3n^3 s3 + 3n^2 s5 - 5n s7 (mod 11)',
            lambda s: (recur(s, 121, 5), -s.Phi(4, 5) + 3 * s.Phi(3, 6) + 3 * s.Phi(2, 7) - 5 * s.Phi(1, 8)), ('lane', 11))
        run('R30-0063 (4.7); R30-0078; R28-0003', 'p(11m - 5) = 0 (mod 11)', lambda s: (s.p, s.zero), ('class0', 11, 11, 6))
        # ---- section 5
        run('R30-0064 (5.11); R18-0064 (30)', '12 theta P = P^2 - Q', lambda s: (12 * s.P.theta(), s.P2 - s.Q))
        run('R30-0065 (5.12)', '3 theta Q = PQ - R', lambda s: (3 * s.Q.theta(), s.PQ - s.R))
        run('R30-0066 (5.13)', '2 theta R = PR - Q^2', lambda s: (2 * s.R.theta(), s.PR - s.Q2))
        run('R30-0067 a', '864 theta^4 P = P^5 - 10P^3Q - 15PQ^2 + 20P^2R + 4QR',
            lambda s: (864 * s.P.theta().theta().theta().theta(),
                       s.P3 * s.P2 - 10 * s.P3 * s.Q - 15 * s.P * s.Q2 + 20 * s.P2 * s.R + 4 * s.QR))
        run('R30-0067 b', '72 theta^3 Q = 5P^3Q + 15PQ^2 - 15P^2R - 5QR',
            lambda s: (72 * s.Q.theta().theta().theta(), 5 * s.P3 * s.Q + 15 * s.P * s.Q2 - 15 * s.P2 * s.R - 5 * s.QR))
        run('R30-0067 c', '24 theta^2 R = -14PQ^2 + 7P^2R + 7QR',
            lambda s: (24 * s.R.theta().theta(), -14 * s.P * s.Q2 + 7 * s.P2 * s.R + 7 * s.QR))
        run('R30-0069 (5.2)', 'P^5 - 3P^3Q + 2P^2R = x dJ/dx + 11J   (reads 0 on lane 11 at every multiple of 11)',
            lambda s: (s.P3 * s.P2 - 3 * s.P3 * s.Q + 2 * s.P2 * s.R, s.zero), ('class0', 11, 11, 0))
        run('R30-0070', '6P^2R - 6QR = 72 x R dP/dx', lambda s: (6 * s.P2 * s.R - 6 * s.QR, 72 * s.R * s.P.theta()))
        run('R30-0071', '72 x R dP/dx = -108 x Q dQ/dx + 216 x R^2 dR/dx + 11J',
            lambda s: (72 * s.R * s.P.theta(), -108 * s.Q * s.Q.theta() + 216 * s.R2 * s.R.theta()), ('lane', 11))
        run('R30-0072 (5.3)', '6P^2R - 6QR = x dJ/dx + 11J', lambda s: (6 * s.P2 * s.R - 6 * s.QR, s.zero), ('class0', 11, 11, 0))
        run('R30-0073', 'P^5 - 3P^3Q - 4P^2R + 6QR = x dJ/dx + 11J',
            lambda s: (s.P3 * s.P2 - 3 * s.P3 * s.Q - 4 * s.P2 * s.R + 6 * s.QR, s.zero), ('class0', 11, 11, 0))
        run('R30-0074 (5.4)', '(Q^3 - R^2)^5 = x dJ/dx + 11J', lambda s: (s.keep('D5', lambda: s.D ** 5), s.zero), ('class0', 11, 11, 0))
        run('R30-0075', 'x^5 f(x^121)/f(x) = x dJ/dx + 11J', lambda s: ((s.f.dil(121) * s.p).shift(5), s.zero), ('class0', 11, 11, 0))
        run('R30-0079', '7709321041217 + 32640 Phi_{0,31} = 764412173217 Q^8 + 5323905468000 Q^5R^2 + 1621003400000 Q^2R^4',
            lambda s: (7709321041217 + 32640 * s.Phi(0, 31),
                       764412173217 * s.Q2 ** 4 + 5323905468000 * s.Q3 * s.Q2 * s.R2 + 1621003400000 * s.Q2 * s.R2 * s.R2))

    def lam(s, k):
        """x/(1-x) + 2^k x^2/(1-x^2) + 3^k x^3/(1-x^3) + ... summed as written (Lambert series)"""
        tot = s.zero
        for m in range(1, s.N):
            tot = tot + s.one.div1m(m).shift(m) * (m ** k)
        return tot

    def dbl(s, r, t):
        """sum over m, n >= 1 of m^r n^t x^{mn}, summed as written"""
        d = [0] * s.N
        for m in range(1, s.N):
            for n in range(1, (s.N - 1) // m + 1):
                d[m * n] += m ** r * n ** t
        return s.E.fn(lambda k: d[k])

    def recur(s, sq, sh):
        """p(n-sh) - p(n-sh-..)...: the series x^sh f(x^sq) (1 + p(1)x + ...), i.e. the left side of (2.4), (3.4), (4.6)"""
        return (s.f.dil(sq) * s.p).shift(sh)

    def poly15(s):
        Q3, R2 = s.Q3, s.R2
        return (Q3 ** 5 - 16 * Q3 ** 4 * R2 + 98 * Q3 ** 3 * R2 ** 2 - 285 * Q3 ** 2 * R2 ** 3
                + 423 * Q3 * R2 ** 4 - 243 * R2 ** 5)

    # ============================== paper 25 (Proc. Camb. Phil. Soc. 1919) ==============================
    def eqs25():
        run('R25-0001 (3)', 'p(6), p(17), p(28), p(39), ... = 0 (mod 11)', lambda s: (s.p, s.zero), ('class0', 11, 11, 6))
        for l, st, a, lab in ((5, 35, 19, '(5)'), (7, 35, 19, '(5)'), (5, 55, 39, '(7)'), (11, 55, 39, '(7)'), (7, 77, 61, '(8)'), (11, 77, 61, '(8)')):
            run(f'R25-0001 {lab}; R25-0007' if st == 35 else f'R25-0001 {lab}', f'p({st}m + {a}) = 0 (mod {st}): lane {l}',
                lambda s: (s.p, s.zero), ('class0', l, st, a))
        run('R25-0010 (11) a', 'x f^4 = x (1 - 3x + 5x^3 - 7x^6 + ...)(1 - x - x^2 + x^5 + ...)', lambda s: ((s.f ** 4).shift(1), (s.j3 * s.f).shift(1)))
        run('R25-0010 (11) b', '... = sum (-1)^(mu+nu) (2mu+1) x^(1 + mu(mu+1)/2 + nu(3nu+1)/2)', lambda s: ((s.f ** 4).shift(1), dsum(s, 1, 3)))
        run('R25-0018', '1/(1-x)^5 = 1/(1-x^5) (mod 5)', lambda s: (s.one.div1m(1) ** 5, s.one.div1m(5)), ('lane', 5))
        run('R25-0019', '(1-x^5)/(1-x)^5 = 1 (mod 5)', lambda s: ((s.one.div1m(1) ** 5).mulbin(5, -1), s.one), ('lane', 5))
        run('R25-0020', 'f(x^5)/f(x)^5 = 1 (mod 5)  (the text after this expression)', lambda s: (s.f.dil(5) * s.p ** 5, s.one), ('lane', 5))
        run('R25-0021', 'x f(x^5)/f(x) = x f^4 . f(x^5)/f^5', lambda s: ((s.f.dil(5) * s.p).shift(1), ((s.f ** 4) * s.f.dil(5) * s.p ** 5).shift(1)))
        run('R25-0023 (13) a', 'x^2 f^6 = x^2 (1 - 3x + 5x^3 - ...)^2', lambda s: ((s.f ** 6).shift(2), (s.j3 * s.j3).shift(2)))
        run('R25-0023 (13) b', '... = sum (-1)^(mu+nu)(2mu+1)(2nu+1) x^(2 + mu(mu+1)/2 + nu(nu+1)/2)', lambda s: ((s.f ** 6).shift(2), dsum(s, 2, 1)))
        run('R25-0027', 'f(x^7)/f(x)^7 = 1 (mod 7)  (the text after this expression)', lambda s: (s.f.dil(7) * s.p ** 7, s.one), ('lane', 7))
        xi5 = lambda s: s.keep('xi5', lambda: (prod_over(s, (1, 4)) * rr_prod(s, (2, 3))).dil(5))
        xi5i = lambda s: s.keep('xi5i', lambda: (prod_over(s, (2, 3)) * rr_prod(s, (1, 4))).dil(5))
        run('R25-0030 (14) a', 'f(x^5)/f(x^(1/5)) = 1/(xi^-1 - x^(1/5) - xi x^(2/5))   [x -> x^5]',
            lambda s: (s.f.dil(25) * s.p * (xi5i(s) - s.one.shift(1) - xi5(s).shift(2)), s.one))
        run('R25-0030 (14) b', '... = (xi^-4 - 3x xi + x^(1/5)(xi^-3 + 2x xi^2) + x^(2/5)(2xi^-2 - x xi^3) + x^(3/5)(3xi^-1 + x xi^4) + 5x^(4/5))/(xi^-5 - 11x - x^2 xi^5)',
            lambda s: (s.f.dil(25) * s.p * den5(s, xi5, xi5i), num5(s, xi5, xi5i)))
        run('R25-0032 (15)', 'f(x^5){p(4) + p(9)x + p(14)x^2 + ...} = 5/(xi^-5 - 11x - x^2 xi^5)',
            lambda s: (s.f.dil(5) * s.p.pick(5, 4)[0] * d5(s), 5 * s.one), hi=N // 5)
        run('R25-0034 (16)', '{f(x^5)/f(x)}^6 = 1/(xi^-5 - 11x - x^2 xi^5)', lambda s: ((s.f.dil(5) * s.p) ** 6 * d5(s), s.one))
        run('R25-0035 (17)', 'p(4) + p(9)x + p(14)x^2 + ... = 5 f(x^5)^5 / f(x)^6',
            lambda s: (s.p.pick(5, 4)[0], 5 * s.f.dil(5) ** 5 * s.p ** 6), hi=N // 5)
        run('R25-0036 (18)', 'p(5) + p(12)x + p(19)x^2 + ... = 7 f(x^7)^3/f(x)^4 + 49x f(x^7)^7/f(x)^8',
            lambda s: (s.p.pick(7, 5)[0], 7 * s.f.dil(7) ** 3 * s.p ** 4 + (49 * s.f.dil(7) ** 7 * s.p ** 8).shift(1)), hi=N // 7)
        run('R25-0037', '(p(4)x + p(9)x^2 + ...)/(5 f(x^5)^4) = x/f(x) . f(x^5)/f(x)^5   [cleared: both sides times 5 f(x^5)^4]',
            lambda s: (s.p.pick(5, 4)[0].shift(1), (5 * s.f.dil(5) ** 5 * s.p ** 6).shift(1)), hi=N // 5)
        run('R25-0038', '(p(5)x + p(12)x^2 + ...)/(7 f(x^7)^2) = x j3 f(x^7)/f^7 + 7x^2 f(x^7)^5/f^8   [cleared: times 7 f(x^7)^2]',
            lambda s: (s.p.pick(7, 5)[0].shift(1), 7 * s.f.dil(7) ** 2 * ((s.j3 * s.f.dil(7) * s.p ** 7).shift(1) + (7 * s.f.dil(7) ** 5 * s.p ** 8).shift(2))), hi=N // 7)

    def dsum(s, kind, c3):
        """paper 25 (11): sum over mu >= 0, nu all integers, (-1)^(mu+nu)(2mu+1) x^(1 + mu(mu+1)/2 + nu(3nu+1)/2)
           paper 25 (13): sum over mu, nu >= 0, (-1)^(mu+nu)(2mu+1)(2nu+1) x^(2 + mu(mu+1)/2 + nu(nu+1)/2)"""
        d = {}
        NN = s.N
        mu = 0
        while kind + mu * (mu + 1) // 2 < NN:
            if kind == 1:
                nu = 0
                while True:
                    done = True
                    for v in ({nu, -nu} if nu else {0}):
                        e = 1 + mu * (mu + 1) // 2 + v * (3 * v + 1) // 2
                        if e < NN:
                            d[e] = d.get(e, 0) + (-1) ** (mu + v) * (2 * mu + 1); done = False
                    if done and nu * (3 * nu - 1) // 2 > NN:
                        break
                    nu += 1
            else:
                nu = 0
                while 2 + mu * (mu + 1) // 2 + nu * (nu + 1) // 2 < NN:
                    e = 2 + mu * (mu + 1) // 2 + nu * (nu + 1) // 2
                    d[e] = d.get(e, 0) + (-1) ** (mu + nu) * (2 * mu + 1) * (2 * nu + 1)
                    nu += 1
            mu += 1
        return s.E.fn(lambda k: d.get(k, 0))

    def d5(s):
        """xi^-5 - 11x - x^2 xi^5 with xi = prod(1-x^(5k+1))(1-x^(5k+4)) / prod(1-x^(5k+2))(1-x^(5k+3))"""
        def th():
            xi = prod_over(s, (1, 4)) * rr_prod(s, (2, 3))
            xii = prod_over(s, (2, 3)) * rr_prod(s, (1, 4))
            return xii ** 5 - 11 * s.one.shift(1) - (xi ** 5).shift(2)
        return s.keep('d5', th)

    def den5(s, xi5, xi5i):
        return s.keep('den5', lambda: xi5i(s) ** 5 - 11 * s.one.shift(5) - (xi5(s) ** 5).shift(10))

    def num5(s, xi5, xi5i):
        a, b = xi5(s), xi5i(s)
        x5 = lambda t: t.shift(5)
        return (b ** 4 - 3 * x5(a) + (b ** 3 + 2 * x5(a * a)).shift(1) + (2 * b * b - x5(a ** 3)).shift(2)
                + (3 * b + x5(a ** 4)).shift(3) + 5 * s.one.shift(4))

    # ============================== paper 28 (abstract, 1920) ==============================
    def eqs28():
        run('R28-0007', 'sum tau(n) x^n = x {(1-x)(1-x^2)...}^24   [tau by its recurrence (99) of paper 18 against the product]',
            lambda s: (taurec(s), s.f24.shift(1)))
        run('R28-0008', 'tau(5n) = 0 (mod 5)', lambda s: (s.f24.shift(1), s.zero), ('class0', 5, 5, 0))
        for c in (0, 3, 5, 6):
            run(f'R28-0009 [{c}]', f'tau(7n + {c}) = 0 (mod 7)', lambda s: (s.f24.shift(1), s.zero), ('class0', 7, 7, c))
        for c in (5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22):
            run(f'R28-0010; R28-0011 [nu = {c}]', f'tau(23n + {c}) = 0 (mod 23)   [lane 23 read on the sister tray 115 = 5 x 23]',
                lambda s: (s.f24.shift(1), s.zero), ('class0', 23, 23, c), note='sister 115')

    def taurec(s):
        """tau from (99) of paper 18: (1-n) tau(n) = 24 {sigma_1(1) tau(n-1) + ... + sigma_1(n-1) tau(1)}, exact integers"""
        NN = s.N
        if not hasattr(taurec, 'v') or len(taurec.v) != NN:
            t = [0] * NN
            if NN > 1:
                t[1] = 1
            S1 = s.SIG[1]
            for n in range(2, NN):
                acc = sum(S1[k] * t[n - k] for k in range(1, n))
                q, r = divmod(24 * acc, 1 - n)
                assert r == 0
                t[n] = q
            taurec.v = t
        return s.E.fn(lambda n: taurec.v[n])

    # ============================== paper 29 (abstract, 1920) ==============================
    def eqs29():
        Gs = lambda s: s.keep('Gsum', lambda: rr_sum(s, 0))
        Hs = lambda s: s.keep('Hsum', lambda: rr_sum(s, 1))
        Gp = lambda s: s.keep('Gprod', lambda: rr_prod(s, (1, 4)))
        Hp = lambda s: s.keep('Hprod', lambda: rr_prod(s, (2, 3)))
        run('R29-0001 as the web copy prints it', 'G(x) = 1 + 1/(1-x) + x^4/((1-x)(1-x^2)) + ... = 1/prod(1-x^(5k+1))(1-x^(5k+4))',
            lambda s: (Gs(s) - s.one.div1m(1).shift(1) + s.one.div1m(1), Gp(s)), note='copy under test: second term printed 1/(1-x)')
        run('R29-0001 with second term x/(1-x); R26-0016 (10)', 'G(x) = 1 + x/(1-x) + x^4/((1-x)(1-x^2)) + ... = 1/prod(1-x^(5k+1))(1-x^(5k+4))',
            lambda s: (Gs(s), Gp(s)))
        run('R29-0002; R26-0017 (11)', 'H(x) = 1 + x^2/(1-x) + x^6/((1-x)(1-x^2)) + ... = 1/prod(1-x^(5k+2))(1-x^(5k+3))', lambda s: (Hs(s), Hp(s)))
        run('R29-0003', 'H(x){G(x)}^11 - x^2 G(x){H(x)}^11 = 1 + 11x {G(x)H(x)}^6',
            lambda s: (Hs(s) * Gs(s) ** 11 - (Gs(s) * Hs(s) ** 11).shift(2), 1 + (11 * (Gs(s) * Hs(s)) ** 6).shift(1)))
        run('R29-0004', 'H(x)G(x^11) - x^2 G(x)H(x^11) = 1', lambda s: (Hs(s) * Gs(s).dil(11) - (Gs(s) * Hs(s).dil(11)).shift(2), s.one))

    # ============================== paper 26 (Proc. Camb. Phil. Soc. 1919) ==============================
    def eqs26():
        lines = ((1, 0), (1, 1), (2, 0))
        for c, j in lines:
            tag = f'[x = {c} q^{j}]' if j else f'[x = {c}]'
            run(f'R26-0001 (1) = R26-0003 (2) {tag}', 'the two series for G(x)', lambda s, c=c, j=j: (G26(s, c, j), G26b(s, c, j)), read=(c, j) == (1, 0))
            run(f'R26-0004 (3) = R26-0006 (4) {tag}', 'H(x) = G(x)/(1-xq) - G(xq) = xq(1-xq^2) G(xq^2)',
                lambda s, c=c, j=j: (G26(s, c, j) * geo(s, j + 1, c) - G26(s, c, j + 1), (G26(s, c, j + 2).mulbin(j + 2, -c)).shift(j + 1) * c), read=False)
            run(f'R26-0007, R26-0008 {tag}', 'K(x) = G(x)/((1-xq)G(xq));  K(x) = 1 + xq/K(xq)   [cleared: K(x)K(xq) = K(xq) + xq]',
                lambda s, c=c, j=j: (K26(s, c, j) * K26(s, c, j + 1), K26(s, c, j + 1) + s.one.shift(j + 1) * c), read=False)
            run(f'R26-0009 (5) {tag}', 'K(x) = 1 + xq/(1 + xq^2/(1 + xq^3/(1 + ...)))', lambda s, c=c, j=j: (K26(s, c, j), cfrac(s, c, j)), read=False)
            run(f'R26-0013, R26-0014 {tag}', 'F(x) = G(x)/((1-xq)(1-xq^2)...);  F(x) = F(xq) + xq F(xq^2)',
                lambda s, c=c, j=j: (F26(s, c, j), F26(s, c, j + 1) + F26(s, c, j + 2).shift(j + 1) * c), read=False)
            run(f'R26-0015 (9) {tag}', 'F(x) = 1 + xq/(1-q) + x^2 q^4/((1-q)(1-q^2)) + ...', lambda s, c=c, j=j: (F26(s, c, j), F26series(s, c, j)), read=False)
        run('R26-0002', '1 - x q^(2nu) = 1 - q^nu + q^nu (1 - x q^nu)   [x = 3 q^2, nu = 1..12]',
            lambda s: (sum((s.one.mulbin(2 + 2 * v, -3)).shift(20 * v) for v in range(1, 13)),
                       sum((s.one.mulbin(v, -1) + s.one.mulbin(2 + v, -3).shift(v)).shift(20 * v) for v in range(1, 13))), read=False)
        run('R26-0010 (6)', '1/(1 + q/(1 + q^2/(1 + ...))) = 1/K(1) = (1-q)G(q)/G(1)',
            lambda s: (cfrac(s, 1, 0).inv(), G26(s, 1, 1).mulbin(1, -1) * G26(s, 1, 0).inv()))
        run('R26-0011 (7)', '... = (1 - q - q^4 + q^7 + q^13 - ...)/(1 - q^2 - q^3 + q^9 + q^11 - ...)',
            lambda s: (cfrac(s, 1, 0).inv() * signed_pent5(s, 1), signed_pent5(s, 3)))
        run('R26-0011 numerator', '(1-q) G(q) = 1 - q - q^4 + q^7 + q^13 - ...', lambda s: (G26(s, 1, 1).mulbin(1, -1), signed_pent5(s, 3)))
        run('R26-0011 denominator', 'G(1) = 1 - q^2 - q^3 + q^9 + q^11 - ...', lambda s: (G26(s, 1, 0), signed_pent5(s, 1)))
        run('R26-0012 (8)', '... = prod (1-q^(5k+1))(1-q^(5k+4)) / prod (1-q^(5k+2))(1-q^(5k+3))',
            lambda s: (cfrac(s, 1, 0).inv(), prod_over(s, (1, 4)) * rr_prod(s, (2, 3))))
        run('R26-0016 (10) middle', '1 + q/(1-q) + q^4/((1-q)(1-q^2)) + ... = (1 - q^2 - q^3 + q^9 + ...)/((1-q)(1-q^2)...)',
            lambda s: (rr_sum(s, 0), signed_pent5(s, 1) * s.p))
        run('R26-0017 (11) middle', '1 + q^2/(1-q) + q^6/((1-q)(1-q^2)) + ... = (1 - q - q^4 + q^7 + ...)/((1-q)(1-q^2)...)',
            lambda s: (rr_sum(s, 1), signed_pent5(s, 3) * s.p))

    def K26(s, c, j):
        return s.keep(('K', c, j), lambda: G26(s, c, j) * geo(s, j + 1, c) * G26(s, c, j + 1).inv())

    return dict(p30=eqs30, p25=eqs25, p28=eqs28, p29=eqs29, p26=eqs26)
