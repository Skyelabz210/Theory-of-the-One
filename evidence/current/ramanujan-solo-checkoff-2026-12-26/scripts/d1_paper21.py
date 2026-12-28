"""Node D1, batch B.  Paper 21 (On certain trigonometrical sums ...), the finite identities not run before:
the table of c_s(n), (2.1)-(2.4), (3.1), (3.2), (4.1)-(4.3), (5.1), (5.4), (5.5), (5.8), (5.9), (9.2) with
D(n) = phi_s(n), and the four Lambert series (10.1)-(10.4).
A finite identity with fractions is judged exactly, then cleared of denominators and summed on every tray
from the residues of its pieces (lanewise sums of products).  Loaded after d1_paper18_part2.py."""
from math import gcd


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


MU = mobius_table(4000)


def cq(q, n):
    """c_q(n) = sum over d | gcd(q, n) of mu(q/d) d   (his (2.7), run before)"""
    g = gcd(q, n)
    return sum(MU[q // d] * d for d in divisors(g))


def eta_s(s, n):
    return s if n % s == 0 else 0


def finite_identity(B, ids, text, cases, note='', kind='finite identity'):
    """cases: (left terms, right terms); a term is (integer, Fraction) and stands for their product"""
    bad = tb = 0
    for lt, rt in cases:
        L = lcm(*[Fr(f).denominator for _, f in lt + rt])
        li = [(a, int(Fr(f) * L)) for a, f in lt]
        ri = [(a, int(Fr(f) * L)) for a, f in rt]
        bad += int(sum(a * b for a, b in li) != sum(a * b for a, b in ri))
        for m in TRAYS:
            tb += int((sum((a % m) * (b % m) for a, b in li) - sum((a % m) * (b % m) for a, b in ri)) % m != 0)
    return custom(B, ids, text + f'   [{len(cases)} cases]', len(cases), bad, tb, note=note, kind=kind)


def run_paper21(B):
    N = B.N
    # ---- the table of c_s(n) (R21-0028), the eta forms (R21-0021), the period (R21-0026)
    table = {1: [1], 2: [-1, 1], 3: [-1, -1, 2], 4: [0, -2, 0, 2], 5: [-1, -1, -1, -1, 4], 6: [1, -1, -2, -1, 1, 2], 7: [-1] * 6 + [6],
             8: [0, 0, 0, -4, 0, 0, 0, 4], 9: [0, 0, -3, 0, 0, -3, 0, 0, 6], 10: [1, -1, 1, -1, -4, -1, 1, -1, 1, 4]}
    bad = sum(1 for q, row in table.items() for n in range(1, 4 * q + 1) if cq(q, n) != row[(n - 1) % q])
    custom(B, 'R21-0028, R21-0026', 'c_1(n) ... c_10(n) are the printed periods, repeated with period s   [four periods of each]', sum(4 * q for q in table), bad, None,
           note='the web copy prints c_2(n) as -(1,1); run as -1, 1', kind='table')
    forms = {1: (1, None), 2: (2, 1), 3: (3, 1), 4: (4, 2), 5: (5, 1)}
    bad = sum(1 for q, (a, b) in forms.items() for n in range(1, 201) if cq(q, n) != eta_s(a, n) - (eta_s(b, n) if b else 0))
    custom(B, 'R21-0021', 'c_1 = eta_1; c_2 = eta_2 - eta_1; c_3 = eta_3 - eta_1; c_4 = eta_4 - eta_2; c_5 = eta_5 - eta_1   [n = 1..200]', 1000, bad, None, kind='arithmetic')
    # ---- D(n) for a general F, in its finite forms
    Fs = {'v^2': lambda u, v: Fr(v) ** 2, 'u v + 3 u^2': lambda u, v: Fr(u) * v + 3 * Fr(u) ** 2, '(u - 2v)^3': lambda u, v: (Fr(u) - 2 * Fr(v)) ** 3}
    D = lambda F, n: sum(F(d, n // d) for d in divisors(n))
    rng = range(1, 41)
    for name, F in Fs.items():
        cases = [([(1, D(F, n))], [(eta_s(nu, n), F(nu, Fr(n, nu)) / nu) for nu in range(1, t + 1)]) for n in rng for t in (n, n + 7)]
        cases += [([(1, D(F, n))], [(1, F(n // d, d)) for d in divisors(n)]) for n in rng]
        finite_identity(B, f'R21-0007 (2.1), R21-0010 (2.2), R21-0014 (2.4) [F = {name}]', f'D(n) = sum F(d, d\') = sum F(d\', d) = sum over nu <= t of (1/nu) eta_nu(n) F(nu, n/nu), t = n and n + 7, F(u,v) = {name}', cases)
        cases = [([(1, D(F, n))], [(cq(q, n), F(q * nu, Fr(n, q * nu)) / (q * nu)) for q in range(1, t + 1) for nu in range(1, t // q + 1)]) for n in rng for t in (n, n + 7)]
        finite_identity(B, f'R21-0033 (3.1) [F = {name}]', f'D(n) = c_1(n) sum (1/nu) F(nu, n/nu) + c_2(n) sum (1/2nu) F(2nu, n/2nu) + ..., sums to t, t/2, ..., F(u,v) = {name}', cases)
        cases = [([(1, D(F, n))], [(cq(q, n), F(Fr(n, q * nu), q * nu) / (q * nu)) for q in range(1, t + 1) for nu in range(1, t // q + 1)]) for n in rng for t in (n, n + 7)]
        finite_identity(B, f'R21-0034 (3.2) [F = {name}]', f'the same with F(n/nu, nu), F(n/2nu, 2nu), ..., F(u,v) = {name}', cases)
        # (4.1), (4.2): u v = n with u = k + 1/2
        c41, c42 = [], []
        for n in rng:
            for k in range(0, n + 1, 3):
                first = [d for d in divisors(n) if d <= k]
                second = [d for d in divisors(n) if d * (2 * k + 1) <= 2 * n]
                c41.append(([(1, D(F, n))], [(1, F(d, n // d)) for d in first] + [(1, F(n // d, d)) for d in second]))
                rt = [(cq(q, n), F(q * nu, Fr(n, q * nu)) / (q * nu)) for q in range(1, k + 1) for nu in range(1, k // q + 1)]
                vmax = 2 * n // (2 * k + 1)
                rt += [(cq(q, n), F(Fr(n, q * nu), q * nu) / (q * nu)) for q in range(1, vmax + 1) for nu in range(1, vmax // q + 1)]
                c42.append(([(1, D(F, n))], rt))
        finite_identity(B, f'R21-0041 (4.1) [F = {name}]', f'D(n) = sum over d <= u of F(d, d\') + sum over d <= v of F(d\', d), u v = n, u = k + 1/2, F(u,v) = {name}', c41,
                        note='the web copy prints the second upper limit as r; run as v')
        finite_identity(B, f'R21-0045 (4.2) [F = {name}]', f'D(n) in c_q(n) with the two sums cut at u and v, u v = n, u = k + 1/2, F(u,v) = {name}', c42)
        # (4.3): u = v = sqrt(n)
        sq = lambda n: isqrt(n) ** 2 == n
        mk = lambda n: ([(1, D(F, n))], [(cq(q, n), (F(q * nu, Fr(n, q * nu)) + F(Fr(n, q * nu), q * nu)) / (q * nu)) for q in range(1, isqrt(n) + 1) for nu in range(1, isqrt(n) // q + 1)])
        extra = sum(1 for n in rng if sq(n) and D(F, n) + F(isqrt(n), isqrt(n)) == sum(a * f for a, f in mk(n)[1]))
        finite_identity(B, f'R21-0050 (4.3) [F = {name}]', f'D(n) in c_q(n) with both sums cut at sqrt(n), n not a square, F(u,v) = {name}', [mk(n) for n in rng if not sq(n)],
                        note=f'at the {sum(1 for n in rng if sq(n))} squares the right side is D(n) + F(sqrt n, sqrt n) at {extra} of them: the middle divisor is counted twice')
    # ---- the divisor functions
    sig = lambda s, n: sum(d ** s for d in divisors(n))
    for s in (1, 2, 3):
        cases = [([(1, Fr(sig(s, n), n ** s))], [(cq(q, n), Fr(1, (q * nu) ** (s + 1))) for q in range(1, t + 1) for nu in range(1, t // q + 1)]) for n in rng for t in (n, n + 7)]
        finite_identity(B, f'R21-0052 (5.1) [s = {s}]', f'sigma_{s}(n)/n^{s} = c_1(n) sum 1/nu^{s + 1} + c_2(n) sum 1/(2nu)^{s + 1} + ..., sums to t, t/2, ...', cases)
    for s in (1, 2):
        cases = []
        for n in rng:
            for k in range(0, n + 1, 3):
                vmax = 2 * n // (2 * k + 1)
                rt = [(cq(q, n), Fr((q * nu) ** (s - 1))) for q in range(1, k + 1) for nu in range(1, k // q + 1)]
                rt += [(cq(q, n), Fr(n ** s, (q * nu) ** (s + 1))) for q in range(1, vmax + 1) for nu in range(1, vmax // q + 1)]
                cases.append(([(1, Fr(sig(s, n)))], rt))
        finite_identity(B, f'R21-0055 (5.4) [s = {s}]', f'sigma_{s}(n) = c_q(n) sums of (q nu)^{s - 1} to u, plus n^{s} times c_q(n) sums of 1/(q nu)^{s + 1} to v, u v = n, u = k + 1/2', cases)
    dn = lambda n: len(divisors(n))
    cases = [([(1, Fr(dn(n)))], [(cq(q, n), Fr(1, q * nu)) for q in range(1, t + 1) for nu in range(1, t // q + 1)]) for n in rng for t in (n, n + 7)]
    finite_identity(B, 'R21-0059 (5.5)', 'd(n) = c_1(n) sum 1/nu + c_2(n) sum 1/2nu + c_3(n) sum 1/3nu + ..., sums to t, t/2, t/3, ...', cases)
    cases = []
    for n in rng:
        for k in range(0, n + 1, 3):
            vmax = 2 * n // (2 * k + 1)
            cases.append(([(1, Fr(dn(n)))], [(cq(q, n), Fr(1, q * nu)) for lim in (k, vmax) for q in range(1, lim + 1) for nu in range(1, lim // q + 1)]))
    finite_identity(B, 'R21-0062 (5.8)', 'd(n) = c_q(n) (sum of 1/(q nu) to u/q + sum of 1/(q nu) to v/q), u v = n, u = k + 1/2', cases)
    mk = lambda n: ([(1, Fr(dn(n), 2))], [(cq(q, n), Fr(1, q * nu)) for q in range(1, isqrt(n) + 1) for nu in range(1, isqrt(n) // q + 1)])
    sqs = [n for n in rng if isqrt(n) ** 2 == n]
    extra = sum(1 for n in sqs if Fr(dn(n) + 1, 2) == sum(a * f for a, f in mk(n)[1]))
    finite_identity(B, 'R21-0066 (5.9)', 'd(n)/2 = c_1(n) sum 1/nu + c_2(n) sum 1/2nu + ..., sums to sqrt(n), sqrt(n)/2, ..., n not a square', [mk(n) for n in rng if n not in sqs],
                    note=f'at the {len(sqs)} squares the right side is (d(n) + 1)/2 at {extra} of them')
    # ---- (9.2) with D(n) = phi_s(n) for F(u,v) = mu(u) v^s
    def jordan(s, n):
        v = Fr(n ** s)
        for p in primes_upto(n):
            if n % p == 0:
                v *= 1 - Fr(1, p ** s)
        return v
    for s in (1, 2, 3):
        bad = sum(1 for n in range(1, 301) if sum(MU[d] * (n // d) ** s for d in divisors(n)) != jordan(s, n))
        custom(B, f'R21-0109, R21-0110 [s = {s}]', f'F(u,v) = mu(u) v^{s} gives D(n) = phi_{s}(n) = n^{s} prod (1 - p^-{s})   [n = 1..300]', 300, bad, None, kind='arithmetic')
    for s in (1, 2):
        cases = [([(1, jordan(s, n) / n ** s)], [(cq(q, n), Fr(MU[q * nu], (q * nu) ** (s + 1))) for q in range(1, t + 1) for nu in range(1, t // q + 1)]) for n in rng for t in (n, n + 7)]
        finite_identity(B, f'R21-0111 (9.2) [s = {s}]', f'phi_{s}(n)/n^{s} = c_1(n) sum mu(nu)/nu^{s + 1} + c_2(n) sum mu(2nu)/(2nu)^{s + 1} + ..., sums to t, t/2, ...', cases)
    # ---- (10.1)-(10.4): the four Lambert series as sums of D(n) x^n
    chi4 = lambda u: (0, 1, 0, -1)[u % 4]
    specs = [('R21-0119 (10.1), R21-0120', 'X_1 = 1^(s-1) x/(1+x) + 2^(s-1) x^2/(1-x^2) + 3^(s-1) x^3/(1+x^3) + ...', 'F = v^(s-1), -v^(s-1), (2^s - 1) v^(s-1) for u odd, 2 (mod 4), 0 (mod 4)',
              lambda s, e: lam(s, lambda n: n ** (e - 1), eps=lambda n: (-1) ** n), lambda e: (lambda u, v: (1 if u % 2 else (-1 if u % 4 == 2 else 2 ** e - 1)) * v ** (e - 1))),
             ('R21-0123 (10.2), R21-0124', 'X_2 = 1^(s-1) x/(1-x) + 2^(s-1) x^2/(1+x^2) + 3^(s-1) x^3/(1-x^3) + ...', 'F = v^(s-1), v^(s-1), (1 - 2^s) v^(s-1) for u odd, 2 (mod 4), 0 (mod 4)',
              lambda s, e: lam(s, lambda n: n ** (e - 1), eps=lambda n: -((-1) ** n)), lambda e: (lambda u, v: (1 if u % 4 else 1 - 2 ** e) * v ** (e - 1))),
             ('R21-0126 (10.3), R21-0127', 'X_3 = 1^(s-1) x/(1+x^2) + 2^(s-1) x^2/(1+x^4) + 3^(s-1) x^3/(1+x^6) + ...', 'F = 0, v^(s-1), -v^(s-1) for u even, 1 (mod 4), 3 (mod 4)',
              lambda s, e: lam(s, lambda n: n ** (e - 1), b=2, eps=-1), lambda e: (lambda u, v: chi4(u) * v ** (e - 1))),
             ('R21-0129 (10.4)', 'X_4 = 1^(s-1) x/(1-x) - 3^(s-1) x^3/(1-x^3) + 5^(s-1) x^5/(1-x^5) - ...', 'F = u^(s-1), -u^(s-1) for u = 1, 3 (mod 4), 0 for u even (the F of this line is mine)',
              lambda s, e: lam(s, lambda n: chi4(n) * n ** (e - 1), sel=lambda n: n % 2 == 1), lambda e: (lambda u, v: chi4(u) * u ** (e - 1)))]
    for ids, xt, ft, series, Fm in specs:
        for e in (1, 2, 3, 5):
            F = Fm(e)
            vals = [0] + [sum(F(d, n // d) for d in divisors(n)) for n in range(1, N)]
            B.run(f'{ids} [s = {e}]', f'sum D(n) x^n = {xt} with {ft}, s = {e}   [the series summed as written on each tray]',
                  lambda s, e=e, series=series, vals=vals: (series(s, e), s.E.fn(lambda n: vals[n])))
