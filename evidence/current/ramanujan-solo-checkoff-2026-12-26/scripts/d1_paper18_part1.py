"""Node D1, batch A, part 1.  Paper 18 (On certain arithmetical functions), rows not run before:
Tables I, II, III of Phi(r,s) in P, Q, R; (31); (34); the recurrences (22) and (28); the divisor-sum count of
section 3; (15), (16); the squares (19), (20); tau from the cube of Jacobi's series.
Every statement is put as two integer sources at an address and run through B.run (judge + 20 trays + K-read).
Loaded after run_core.py and tests_wide.py; uses B, Z, T, lambert, bernoulli_ramanujan."""
from fractions import Fraction as Fr
from math import comb, lcm

BR = bernoulli_ramanujan(40)            # B_2, B_4, ... in his convention (all positive)


def half_zeta(k):
    """(1/2) zeta(-k) for odd k: his sigma_k(0).  -1/24, 1/240, -1/504, 1/480, ..."""
    return Fr((-1) ** ((k + 1) // 2)) * BR[k + 1] / (2 * (k + 1))


def mono(s, a, b, d):
    """P^a Q^b R^d, kept once per engine"""
    def build():
        v = None
        for base, k in ((s.P, a), (s.Q, b), (s.R, d)):
            if k:
                w = base if k == 1 else s.keep(f'pw{id(base)}^{k}', lambda base=base, k=k: base ** k)
                v = w if v is None else v * w
        return s.one if v is None else v
    return s.keep(f'mono{a},{b},{d}', build)


def pqr(s, terms):
    tot = None
    for c, a, b, d in terms:
        v = mono(s, a, b, d) * c
        tot = v if tot is None else tot + v
    return tot


def S_scaled(s, k):
    """his S_k = (1/2) zeta(-k) + Phi(0,k), times the denominator of its constant: (den, den * S_k)"""
    c = half_zeta(k)
    return c.denominator, s.keep(f'S{k}', lambda: s.Phi(0, k) * c.denominator + c.numerator)


def SS(s, a, b):
    a, b = min(a, b), max(a, b)
    return s.keep(f'SS{a},{b}', lambda: S_scaled(s, a)[1] * S_scaled(s, b)[1])


def combine(parts):
    """parts: [(Fraction, series)] -> (L, sum of L * fraction * series) with L the common denominator"""
    L = lcm(*[c.denominator for c, _ in parts])
    tot = None
    for c, v in parts:
        w = v * int(c * L)
        tot = w if tot is None else tot + w
    return L, tot


TABLE_I = {   # line: (constant, coefficient, s, [(c, power of Q, power of R)])
    4: (1, 480, 7, [(1, 2, 0)]), 5: (1, -264, 9, [(1, 1, 1)]), 6: (691, 65520, 11, [(441, 3, 0), (250, 0, 2)]),
    7: (1, -24, 13, [(1, 2, 1)]), 8: (3617, 16320, 15, [(1617, 4, 0), (2000, 1, 2)]),
    9: (43867, -28728, 17, [(38367, 3, 1), (5500, 0, 3)]), 10: (174611, 13200, 19, [(53361, 5, 0), (121250, 2, 2)]),
    11: (77683, -552, 21, [(57183, 4, 1), (20500, 1, 3)]),
    12: (236364091, 131040, 23, [(49679091, 6, 0), (176400000, 3, 2), (10285000, 0, 4)]),
    13: (657931, -24, 25, [(392931, 5, 1), (265000, 2, 3)]),
    14: (3392780147, 6960, 27, [(489693897, 7, 0), (2507636250, 4, 2), (395450000, 1, 4)]),
    15: (1723168255201, -171864, 29, [(815806500201, 6, 1), (881340705000, 3, 3), (26021050000, 0, 5)]),
    16: (7709321041217, 32640, 31, [(764412173217, 8, 0), (5323905468000, 5, 2), (1621003400000, 2, 4)]),
}
TABLE_II = {  # line: (coefficient, s, [(c, P, Q, R)])   for  coefficient * Phi(1,s)
    1: (288, 2, [(1, 0, 1, 0), (-1, 2, 0, 0)]), 2: (720, 4, [(1, 1, 1, 0), (-1, 0, 0, 1)]),
    3: (1008, 6, [(1, 0, 2, 0), (-1, 1, 0, 1)]), 4: (720, 8, [(1, 1, 2, 0), (-1, 0, 1, 1)]),
    5: (1584, 10, [(3, 0, 3, 0), (2, 0, 0, 2), (-5, 1, 1, 1)]),
    6: (65520, 12, [(441, 1, 3, 0), (250, 1, 0, 2), (-691, 0, 2, 1)]),
    7: (144, 14, [(3, 0, 4, 0), (4, 0, 1, 2), (-7, 1, 2, 1)]),
}
TABLE_III = {  # line: (coefficient, r, s, [(c, P, Q, R)])   for  coefficient * Phi(r,s)
    1: (1728, 2, 3, [(3, 1, 1, 0), (-2, 0, 0, 1), (-1, 3, 0, 0)]),
    2: (1728, 2, 5, [(1, 2, 1, 0), (-2, 1, 0, 1), (1, 0, 2, 0)]),
    3: (1728, 2, 7, [(2, 1, 2, 0), (-1, 2, 0, 1), (-1, 0, 1, 1)]),
    4: (8640, 2, 9, [(9, 2, 2, 0), (-18, 1, 1, 1), (5, 0, 3, 0), (4, 0, 0, 2)]),
    5: (1728, 2, 11, [(6, 1, 3, 0), (-5, 2, 1, 1), (4, 1, 0, 2), (-5, 0, 2, 1)]),
    6: (6912, 3, 4, [(6, 2, 1, 0), (-8, 1, 0, 1), (3, 0, 2, 0), (-1, 4, 0, 0)]),
    7: (3456, 3, 6, [(1, 3, 1, 0), (-3, 2, 0, 1), (3, 1, 2, 0), (-1, 0, 1, 1)]),
    8: (5184, 3, 8, [(6, 2, 2, 0), (-2, 3, 0, 1), (-6, 1, 1, 1), (1, 0, 3, 0), (1, 0, 0, 2)]),
    9: (20736, 4, 5, [(15, 1, 2, 0), (-20, 2, 0, 1), (10, 3, 1, 0), (-4, 0, 1, 1), (-1, 5, 0, 0)]),
    10: (41472, 4, 7, [(7, 4, 1, 0), (-28, 3, 0, 1), (42, 2, 2, 0), (-28, 1, 1, 1), (3, 0, 3, 0), (4, 0, 0, 2)]),
}


def run_part1(B):
    N = B.N
    # ---- Table I
    for ln, (const, coef, sx, terms) in TABLE_I.items():
        rhs = ' + '.join(f'{c} Q^{b} R^{d}' for c, b, d in terms)
        B.run(f'R18-0055 line {ln}', f'{const} {"+" if coef > 0 else "-"} {abs(coef)} Phi(0,{sx}) = {rhs}',
              lambda s, const=const, coef=coef, sx=sx, terms=terms: (s.Phi(0, sx) * coef + const, pqr(s, [(c, 0, b, d) for c, b, d in terms])))
    # the constant of line 16 is read 0 by lane 37 (37 x 683 x 305065927), so on that lane the line is a product with Q^3 - R^2
    a16, b16 = 764412173217, -1621003400000
    B.run('R18-0055 line 16 on lane 37', '32640 Phi(0,31) = (Q^3 - R^2)(764412173217 Q^5 - 1621003400000 Q^2 R^2) + 37J   [lane 37 on sister 481]',
          lambda s: (s.Phi(0, 31) * 32640, s.D * (mono(s, 0, 5, 0) * a16 + mono(s, 0, 2, 2) * b16)), kind=('lane', 37),
          note='the constant 7709321041217 reads 0 on lane 37')
    # ---- Table II and Table III
    for ln, (coef, sx, terms) in TABLE_II.items():
        B.run(f'R18-0060 line {ln}', f'{coef} Phi(1,{sx}) = ' + ' + '.join(f'{c} P^{a} Q^{b} R^{d}' for c, a, b, d in terms),
              lambda s, coef=coef, sx=sx, terms=terms: (s.Phi(1, sx) * coef, pqr(s, terms)))
    B.run('R18-0078 (36), R18-0099', 'Phi(1,2) = (Q - P^2)/288, and P^2 - Q = -288 (1^2 x/(1-x)^2 + 2^2 x^2/(1-x^2)^2 + ...)   [the series summed as written]',
          lambda s: (pqr(s, [(1, 2, 0, 0), (-1, 0, 1, 0)]), _phi12_as_written(s) * (-288)))
    for ln, (coef, r, sx, terms) in TABLE_III.items():
        B.run(f'R18-0068 line {ln}', f'{coef} Phi({r},{sx}) = ' + ' + '.join(f'{c} P^{a} Q^{b} R^{d}' for c, a, b, d in terms),
              lambda s, coef=coef, r=r, sx=sx, terms=terms: (s.Phi(r, sx) * coef, pqr(s, terms)))
    # ---- (31): Phi(r,s) = (x d/dx)^r Phi(0, s - r)
    for r, sx in ((1, 2), (1, 12), (2, 3), (2, 11), (3, 4), (3, 8), (4, 5), (4, 7)):
        def fn(s, r=r, sx=sx):
            v = s.Phi(0, sx - r)
            for _ in range(r):
                v = v.theta()
            return s.Phi(r, sx), v
        B.run(f'R18-0066 (31) [r = {r}, s = {sx}]', f'Phi({r},{sx}) = (x d/dx)^{r} Phi(0,{sx - r})', fn)
    # ---- (34): x d/dx (Q^m R^n), cleared of denominators (times 6)
    for m, n in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (3, 2)):
        for printed in (False, True):
            if printed and n == 0:
                continue
            def fn(s, m=m, n=n, printed=printed):
                L = mono(s, 0, m, n).theta() * 6
                Rr = (s.P * mono(s, 0, m, n)) * (2 * m + 3 * n)
                if m:
                    Rr = Rr - mono(s, 0, m - 1, n + 1) * (2 * m)
                if n:
                    Rr = Rr - mono(s, 0, m + 2, n - 1) * ((2 if printed else 3) * n)
                return L, Rr
            tag = ' as the web copy prints it' if printed else ''
            B.run(f'R18-0074 (34) [m = {m}, n = {n}]{tag}',
                  f'6 x d/dx (Q^{m} R^{n}) = {2 * m + 3 * n} P Q^{m} R^{n} - {2 * m} Q^{m - 1} R^{n + 1} - {(2 if printed else 3) * n} Q^{m + 2} R^{n - 1}', fn,
                  note=('copy under test: prints n/3 for the last coefficient' if printed else ''))
    # ---- (28) and (22): recurrences among his S_r
    for n in (2, 4, 6, 8, 10, 12):
        def fn(s, n=n):
            d1, S1 = S_scaled(s, n + 1)
            lhs = [(Fr(n + 3, 2 * (n + 1) * d1), S1), (Fr(-1), s.Phi(1, n))]
            rhs = [(Fr(comb(n, k), S_scaled(s, k)[0] * S_scaled(s, n - k)[0]), SS(s, k, n - k)) for k in range(1, n, 2)]
            L = lcm(*[c.denominator for c, _ in lhs + rhs])
            tot = lambda parts: sum((v * int(c * L) for c, v in parts[1:]), parts[0][1] * int(parts[0][0] * L))
            return tot(lhs), tot(rhs)
        B.run(f'R18-0059 (28) [n = {n}]', f'(n+3)/(2(n+1)) S_(n+1) - Phi(1,n) = C(n,1) S_1 S_(n-1) + C(n,3) S_3 S_(n-3) + ... + C(n,n-1) S_(n-1) S_1, n = {n}   [cleared of denominators]', fn)
    for n in (4, 6, 8, 10, 12):
        def fn(s, n=n):
            d1, S1 = S_scaled(s, n + 3)
            lhs = [(Fr((n - 2) * (n + 5), 12 * (n + 1) * (n + 2) * d1), S1)]
            rhs = [(Fr(comb(n, k), S_scaled(s, k + 1)[0] * S_scaled(s, n - k + 1)[0]), SS(s, k + 1, n - k + 1)) for k in range(2, n - 1, 2)]
            L = lcm(*[c.denominator for c, _ in lhs + rhs])
            tot = lambda parts: sum((v * int(c * L) for c, v in parts[1:]), parts[0][1] * int(parts[0][0] * L))
            return tot(lhs), tot(rhs)
        B.run(f'R18-0048 (22) [n = {n}]', f'(n-2)(n+5)/(12(n+1)(n+2)) S_(n+3) = C(n,2) S_3 S_(n-1) + C(n,4) S_5 S_(n-3) + ... + C(n,n-2) S_(n-1) S_3, n = {n}   [cleared of denominators]', fn,
              note='the web copy prints S_(n-8) in the second term; the pattern of the sum gives S_(n-3)')
    # ---- section 3: sigma_r(1) + ... + sigma_r(n) = u_1 + ... + u_n, u_t = 1^r + 2^r + ... + [n/t]^r
    for r in (1, 2, 3, 5, 11):
        PS = [0] * (N + 1)
        for j in range(1, N + 1):
            PS[j] = PS[j - 1] + j ** r
        vals = [0] + [sum(PS[n // t] for t in range(1, n + 1)) for n in range(1, N)]
        B.run(f'R18-0018, R18-0019 [r = {r}]', f'sigma_{r}(1) + ... + sigma_{r}(n) = u_1 + ... + u_n with u_t = 1^{r} + 2^{r} + ... + [n/t]^{r}   [left side by running sums on each tray]',
              lambda s, r=r, vals=vals: (s.Phi(0, r).div1m(1), s.E.fn(lambda n: vals[n])))
    # ---- (15): the three forms of 2 C_0
    def c0(s):
        def build():
            A = s.zero; Bq = s.zero; Cq = s.zero
            for k in range(1, s.N):
                g = s.one.div1m(k)
                g2 = g.div1m(k)
                A = A + g.shift(k)
                if 2 * k < s.N:
                    A = A + g2.shift(2 * k)
                Bq = Bq + g2.shift(k)
                Cq = Cq + g.shift(k) * k
            return A, Bq, Cq
        return s.keep('c0', build)
    B.run('R18-0036 (15) first equality', 'sum x^k/(1-x^k) + sum (x^k/(1-x^k))^2 = sum x^k/(1-x^k)^2   [twice his C_0, each sum as written]', lambda s: c0(s)[:2])
    B.run('R18-0036 (15) second equality', 'sum x^k/(1-x^k)^2 = sum k x^k/(1-x^k)', lambda s: c0(s)[1:])
    # ---- (16) with C_n as he defines it (R18-0037), twice both sides
    for n in (1, 2, 3, 5):
        def fn(s, n=n):
            tot = s.one.div1m(n).shift(n)
            k = 1
            while n + k < s.N:
                gk = s.one.div1m(n + k)
                tot = tot + gk.shift(n + k) * 2
                if n + 2 * k < s.N:
                    tot = tot + gk.div1m(k).shift(n + 2 * k) * 2
                k += 1
            for k in range(1, n):
                tot = tot - s.one.div1m(k).div1m(n - k).shift(n)
            g = s.one.div1m(n)
            return tot, g.div1m(n).shift(n) * 2 - g.shift(n) * n
        B.run(f'R18-0037, R18-0038, R18-0039 (16) [n = {n}]', f'2 C_n = 2 x^n/(1-x^n)^2 - n x^n/(1-x^n), with C_n the three sums of his definition, n = {n}', fn)
    # ---- (19), (20): squares of two Lambert series, cleared of denominators
    B.run('R18-0045 (19)', '(1 + 6(x/(1-x) - x^2/(1-x^2) + x^4/(1-x^4) - x^5/(1-x^5) + ...))^2 = 1 + 12(x/(1-x) + 2x^2/(1-x^2) + 4x^4/(1-x^4) + 5x^5/(1-x^5) + ...)   [36 times (19)]',
          lambda s: ((lambda v: v * v)(lambert(s, lambda n: (0, 1, -1)[n % 3], sel=lambda n: n % 3 != 0) * 6 + 1),
                     lambert(s, lambda n: n, sel=lambda n: n % 3 != 0) * 12 + 1))
    B.run('R18-0046 (20)', '(1 + 4(x/(1-x) - x^3/(1-x^3) + x^5/(1-x^5) - ...))^2 = 1 + 8(x/(1-x) + 2x^2/(1-x^2) + 3x^3/(1-x^3) + 5x^5/(1-x^5) + ...)   [16 times (20)]',
          lambda s: ((lambda v: v * v)(lambert(s, lambda n: (0, 1, 0, -1)[n % 4], sel=lambda n: n % 2 == 1) * 4 + 1),
                     lambert(s, lambda n: n, sel=lambda n: n % 4 != 0) * 8 + 1))
    # ---- tau from the eighth power of Jacobi's series
    B.run('R18-0202', 'sum tau(n) x^n = x (1 - 3x + 5x^3 - 7x^6 + ...)^8', lambda s: (s.f24.shift(1), (s.j3 ** 8).shift(1)))


def _phi12_as_written(s):
    """1^2 x/(1-x)^2 + 2^2 x^2/(1-x^2)^2 + ... summed as written"""
    def build():
        tot = s.zero
        for k in range(1, s.N):
            tot = tot + s.one.div1m(k).div1m(k).shift(k) * (k * k)
        return tot
    return s.keep('phi12w', build)
