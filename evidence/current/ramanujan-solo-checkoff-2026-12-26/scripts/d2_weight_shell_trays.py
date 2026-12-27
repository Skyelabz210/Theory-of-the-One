"""The weight as an address on a shell, read on the lanes.  Loaded after d1_paper18_part1.py (BR, half_zeta, mono, pqr).

On lane l the reading of Phi(0, r)(n) = sigma_r(n) depends on r through r mod (l - 1): the weight winds over l - 1 and the
lane, l = (l - 1) + 1, is its adjacent star anchor.  For lane 37 the pair is 36 / 37, the frame of the thesis.
  shell_on_lanes   for each lane carried by the trays: is the shell 36 complete (all r = 1..36)?
  weight36_line    Table I one line past weight 32 twice over: N + c Phi(0,35) in Q and R; on the lanes where 36 is complete it reads N alone
  line16_windings  Table I line 16 on lane 37 at weights 32 + 36K
Tray readings throughout; the judge compares."""
from fractions import Fraction as Fr
from math import gcd

LANES12 = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def extend_sigma(B, kmax):
    SIG = B.zns.SIG
    assert SIG is B.tns.SIG
    if len(SIG) <= kmax:
        full = sigma_tables(B.N, kmax)
        SIG.extend(full[len(SIG):])


def shell_on_lanes(B, period=36, rmax=36):
    SIG = B.zns.SIG
    out = {}
    for l in LANES12:
        tray_ok = judge_ok = disagree = 0
        for r in range(1, rmax + 1):
            a, b = B.lane_view(B.tns.Phi(0, r), l), B.lane_view(B.tns.Phi(0, r + period), l)
            t = not np.count_nonzero(a != b)
            j = all((SIG[r + period][n] - SIG[r][n]) % l == 0 for n in range(1, B.N))
            tray_ok += t; judge_ok += j; disagree += t != j
        out[l] = dict(tray=tray_ok, judge=judge_ok, disagree=disagree, expected=(period % (l - 1) == 0))
    return out


def solve(rows):
    """exact Gauss on a small square system given as rows [a_1 .. a_n | b]"""
    n = len(rows)
    M = [r[:] for r in rows]
    for i in range(n):
        p = next(k for k in range(i, n) if M[k][i] != 0)
        M[i], M[p] = M[p], M[i]
        M[i] = [x / M[i][i] for x in M[i]]
        for k in range(n):
            if k != i and M[k][i] != 0:
                M[k] = [x - M[k][i] * y for x, y in zip(M[k], M[i])]
    return [M[i][n] for i in range(n)]


def weight_line(B, w):
    """const + coef Phi(0, w-1) = sum a_j Q^b R^d over the monomials of weight w, with integer a_j (scaled if needed)"""
    c = half_zeta(w - 1)
    sign = 1 if c > 0 else -1
    const, coef = abs(c.numerator), sign * c.denominator
    monos = [(b, d) for d in range(0, w // 6 + 1) for b in [(w - 6 * d) // 4] if 4 * b + 6 * d == w]
    z = B.zns
    L = z.Phi(0, w - 1) * coef + const
    cols = [mono(z, 0, b, d) for b, d in monos]
    k = len(monos)
    a = solve([[Fr(cols[j].a[n]) for j in range(k)] + [Fr(L.a[n])] for n in range(k)])
    den = 1
    for x in a:
        den = den * x.denominator // gcd(den, x.denominator)
    terms = [(int(x * den), 0, b, d) for x, (b, d) in zip(a, monos)]
    return const * den, coef * den, terms, den


def run_weight_shell(B):
    extend_sigma(B, 31 + 36 * 3)
    # 1. the shell 36 on every lane carried
    sh = shell_on_lanes(B)
    complete = [l for l, v in sh.items() if v['tray'] == 36]
    expected = [l for l, v in sh.items() if v['expected']]
    custom(B, 'extension of R18-0055 [the weight on a shell of 36, by lane]',
           'Phi(0, r + 36) = Phi(0, r) at every address, for all r = 1..36, on lane l  exactly when  l - 1 divides 36   [12 lanes; lane 37 is 36 + 1]',
           12 * 36 * (B.N - 1), 0 if complete == expected else 1, sum(v['disagree'] for v in sh.values()), kind='weight shell',
           note=f'complete on lanes {complete}; r of 36 that agree on the others: ' + ', '.join(f'{l}: {v["tray"]}' for l, v in sh.items() if v['tray'] < 36))
    # 2. Table I at weight 36
    const, coef, terms, den = weight_line(B, 36)
    rhs = ' + '.join(f'{c} Q^{b} R^{d}' for c, _, b, d in terms).replace('+ -', '- ')
    B.run('extension of R18-0055 [weight 36, the line after his table]', f'{const} + {coef} Phi(0,35) = {rhs}',
          lambda s: (s.Phi(0, 35) * coef + const, pqr(s, terms)), read=False,
          note=f'coefficients from the judge by exact elimination, scaled by {den}; they are past the first lift and were not read from the trays')
    zP, tP = pqr(B.zns, terms), pqr(B.tns, terms)
    unit_t = [l for l in LANES12 if int(B.lane_view(tP, l)[0]) == const % l and not np.count_nonzero(B.lane_view(tP, l)[1:])]
    unit_z = [l for l in LANES12 if all(zP.a[n] % l == 0 for n in range(1, B.N))]
    dead = [l for l in unit_t if const % l == 0]
    custom(B, 'extension of R18-0055 [weight 36 reads as its constant]',
           f'{rhs}  reads {const} at address 0 and 0 at every other address on lane l  exactly when  l - 1 divides 36',
           12 * B.N, 0 if unit_z == expected else 1, 0 if unit_t == unit_z else 1, kind='weight shell',
           note=f'lanes {unit_t}; 138181680 = 72 x 1919190 and 1919190 = 2 x 3 x 5 x 7 x 13 x 19 x 37 = 2730 x 19 x 37; lanes among them that read 0 on the constant itself: {dead}')
    # 3. line 16 on lane 37 at each completed winding
    a16, b16 = 764412173217, -1621003400000
    for K in (1, 2, 3):
        w = 32 + 36 * K
        B.run(f'extension of R18-0055 line 16 [weight {w} = 32 + 36 x {K}, on lane 37]',
              f'32640 Phi(0,{w - 1}) = (Q^3 - R^2)(764412173217 Q^5 - 1621003400000 Q^2 R^2) + 37J   [lane 37 on sister 481; weight read r = {w % 36}, s = {w % 37}, K = (r - s) mod 37 = {(w % 36 - w % 37) % 37}]',
              lambda s, w=w: (s.Phi(0, w - 1) * 32640, s.D * (mono(s, 0, 5, 0) * a16 + mono(s, 0, 2, 2) * b16)), kind=('lane', 37))
    return dict(shell=sh, complete=complete, expected=expected, const=const, coef=coef, terms=terms, den=den, unit=unit_t, rhs=rhs, dead=dead)
