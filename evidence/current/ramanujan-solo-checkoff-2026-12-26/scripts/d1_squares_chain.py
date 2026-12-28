"""The table of f_2s (sums of 2s squares) derived on the trays, each coefficient from the ones before it.

His (147):  f_2s(q) = sum over n = 1 .. (s-1)/4 of K_n f^(4s-24n)(-q) f^(24n-2s)(q^2); the n-th product starts at address n
with coefficient 1.  So the reading of the source at address n is  K_n + (public multipliers) x (K_1 .. K_(n-1)):
     K_1 = reading at 1;   K_2 = reading at 2 - m_21 K_1;   K_3 = reading at 3 - m_31 K_1 - m_32 K_2;  ...
with m_ni the value of the i-th product at address n.  That is one multiply-add per step with a public multiplier and
a reading derived on demand: the form of the repo's fifth operator, output = t + m q  (the mapping to it is the
researcher's reading of 25 Dec; the code only runs the chain).
Each K_n is read at the boundary by the contract (K derived on the star pair), never taken from the judge; the
finished line is then checked at every address on every tray, and against the judge.
Loaded after d1_paper18_part2.py."""
from math import comb, gcd
from functools import reduce


def secant_numbers(kmax):
    S = [1]
    for n in range(1, kmax + 1):
        S.append(-sum((-1) ** j * comb(2 * n, 2 * j) * S[j] for j in range(n)) * (-1) ** n)
    return S


for _k, _v in enumerate(secant_numbers(9)):
    EULER[2 * _k + 1] = _v                       # his E_1, E_3, ...: 1, 1, 5, 61, 1385, 50521, 2702765, ...

PRINTED = {5: (5, [16]), 6: (1, [8]), 7: (61, [728]), 8: (17, [256]), 9: (1385, [24416, -256]), 10: (31, [616, -128]),
           11: (50521, [1103272, -821888]), 12: (691, [16576, -32768])}


def chain_line(B, sx):
    c = c_delta(sx)
    num, den = c.numerator, c.denominator
    nt = (sx - 1) // 4
    V = lambda s: (s.keep(f'phi^{2 * sx}', lambda: theta_sq(s) ** (2 * sx)) - 1) * num - G_delta(s, sx) * (2 * den)     # 2 num f_2s
    terms = lambda s: [eta_term(s, 24 * n - 2 * sx, 4 * sx - 24 * n) for n in range(1, nt + 1)]
    tV, tT, zV, zT = V(B.tns), terms(B.tns), V(B.zns), terms(B.zns)
    res, coefs, rungs = tV, [], []
    for n in range(1, nt + 1):
        rung, X = B.admit_read(res, n, f'f_{2 * sx}')                # the integer at address n, K derived at the read
        if rung is None:
            return dict(s=sx, unread_at=n)
        coefs.append(X); rungs.append(rung)
        res = res - tT[n - 1] * X
    tray_bad = int(sum(int(np.count_nonzero(res.c[m])) for m in TRAYS))
    zres = zV
    for X, zt in zip(coefs, zT):
        zres = zres - zt * X
    judge_bad = sum(1 for v in zres.a if v)
    mult = [[zT[i].a[n] for i in range(n - 1)] for n in range(1, nt + 1)]
    g = reduce(gcd, coefs, 2 * num)
    return dict(s=sx, left=2 * num // g, coefs=[x // g for x in coefs], exps=[(4 * sx - 24 * n, 24 * n - 2 * sx) for n in range(1, nt + 1)],
                multipliers=mult, rungs=rungs, tray_bad=tray_bad, judge_bad=judge_bad, raw=coefs, raw_left=2 * num)


def run_chain(B, s_values=range(5, 18)):
    out = []
    for sx in s_values:
        r = chain_line(B, sx)
        out.append(r)
        if 'unread_at' in r:
            custom(B, f'R18-0298 (147) [s = {sx}] by the chain', f'the reading at address {r["unread_at"]} is past the first lift', B.N, 1, 1, kind='chain of reads')
            continue
        line = f'{r["left"]} f_{2 * sx}(q) = ' + ' + '.join(f'{k} f^{b}(-q) f^{a}(q^2)' for k, (b, a) in zip(r['coefs'], r['exps']))
        pr = PRINTED.get(sx)
        same = pr is not None and (r['left'], r['coefs']) == (pr[0], pr[1])
        note = ('equals the printed line' if same else f'the printed line has {pr[1]}' if pr else 'not in his table: (147) continued') + \
               f'; multipliers used {r["multipliers"][1:]}; read at lift {r["rungs"]}'
        ids = (f'R18-0299 [f_{2 * sx}] derived on the trays, R18-0298 (147)' if pr else f'R18-0298 (147) [s = {sx}], R18-0297 (146)')
        custom(B, ids, line + '   [each coefficient read at its own address after the earlier ones are taken off; then every address on every tray]',
               B.N, r['judge_bad'], r['tray_bad'], note=note, kind='chain of reads')
        r['line'] = line; r['same_as_printed'] = same if pr else None
    return out


def printed_f22_by_tray(B):
    """the printed pair for f_22 on each tray: where it holds, and the multiply-add at address 2"""
    c = c_delta(11)
    s = B.tns
    V = (s.keep('phi^22', lambda: theta_sq(s) ** 22) - 1) * c.numerator - G_delta(s, 11) * (2 * c.denominator)
    T1, T2 = eta_term(s, 2, 20), eta_term(s, 26, -4)
    d = V - T1 * (2 * 1103272) - T2 * (2 * -821888)
    per = {m: int(np.count_nonzero(d.c[m])) for m in TRAYS}
    at2 = sum(1 for m in TRAYS if (2 * -821888 + int(T1.c[m][2]) * (2 * 1103272)) % m == int(V.c[m][2]))
    return per, at2, int(B.zns and eta_term(B.zns, 2, 20).a[2])
