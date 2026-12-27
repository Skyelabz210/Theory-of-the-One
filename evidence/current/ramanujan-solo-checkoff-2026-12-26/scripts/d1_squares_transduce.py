"""The squares table by the multiply-add alone, on the trays, with nothing read until the boundary.

On every tray the reading of the source 2 num f_2s at address n is
        V(n) = k_n + m_n1 k_1 + ... + m_n,n-1 k_(n-1)            (the n-th product starts at address n with reading 1)
so      k_n  = V(n) - m_n1 k_1 - ... - m_n,n-1 k_(n-1)            the form  t + m q  of the repo's fifth operator,
                                                                  with the inverse equal to 1 by inspection.
Here every k_n and every multiplier m_ni is a reading on the tray itself; no integer is formed between steps.  The
finished line is checked at every address on every tray.  The integer coefficients are read once, at the boundary,
by the contract (K derived at that read).  The judge is consulted only afterwards.

lane_criterion(): the repo's transduction_lane_iff with the multiplier in the place of M mod b:
    the n-th coefficient comes out right on tray b  exactly when  the earlier coefficient is right mod b / gcd(m, b).
Run on the printed pair for 22 squares (a real wrong first coefficient) and on 4,000 shifted first coefficients per tray.
Loaded after d1_squares_chain.py."""
from math import gcd


def native_line(B, sx):
    c = c_delta(sx)
    num, den = c.numerator, c.denominator
    nt = (sx - 1) // 4
    s = B.tns
    V = (s.keep(f'phi^{2 * sx}', lambda: theta_sq(s) ** (2 * sx)) - 1) * num - G_delta(s, sx) * (2 * den)
    TT = [eta_term(s, 24 * n - 2 * sx, 4 * sx - 24 * n) for n in range(1, nt + 1)]
    unit = all(int(TT[n - 1].c[m][n]) == 1 % m and not np.any(TT[n - 1].c[m][:n]) for n in range(1, nt + 1) for m in TRAYS)
    k = {m: [] for m in TRAYS}
    for m in TRAYS:                                           # the same map on every tray
        for n in range(1, nt + 1):
            v = int(V.c[m][n])
            for i in range(1, n):
                v -= int(TT[i - 1].c[m][n]) * k[m][i - 1]
            k[m].append(v % m)
    res_bad = 0
    for m in TRAYS:
        r = V.c[m].copy()
        for n in range(1, nt + 1):
            r = (r - (TT[n - 1].c[m] * k[m][n - 1]) % m) % m
        res_bad += int(np.count_nonzero(r))
    KT = T.const(0)
    for m in TRAYS:
        for n in range(1, nt + 1):
            KT.c[m][n] = k[m][n - 1]
    reads = [B.admit_read(KT, n, f'coefficient {n} of f_{2 * sx}') for n in range(1, nt + 1)]
    mult = [[B.admit_read(TT[i - 1], n, f'multiplier {n},{i} of f_{2 * sx}')[1] for i in range(1, n)] for n in range(1, nt + 1)]
    return dict(s=sx, nt=nt, unit=unit, k=k, V=V, TT=TT, tray_bad=res_bad, rungs=[r[0] for r in reads], raw=[r[1] for r in reads],
                raw_left=2 * num, multipliers=mult)


def judge_line(B, sx, raw):
    c = c_delta(sx)
    z = B.zns
    V = (z.keep(f'phi^{2 * sx}', lambda: theta_sq(z) ** (2 * sx)) - 1) * c.numerator - G_delta(z, sx) * (2 * c.denominator)
    for n, X in enumerate(raw, 1):
        V = V - eta_term(z, 24 * n - 2 * sx, 4 * sx - 24 * n) * X
    return sum(1 for v in V.a if v)


def lane_criterion(r, shifts=4000):
    """for each step n >= 2 and each tray b: shift the earlier coefficient by d = 1..shifts; the n-th coefficient stays
    right exactly when d = 0 mod b / gcd(m, b).  Returns (cases, agreements, cases where the coefficient stayed right)."""
    cases = agree = stayed = 0
    for m in TRAYS:
        for n in range(2, r['nt'] + 1):
            for i in range(1, n):
                mult = int(r['TT'][i - 1].c[m][n])
                h = m // gcd(mult, m)
                d = np.arange(1, shifts + 1, dtype=np.int64)
                right = ((d % m) * mult) % m == 0                 # the derived coefficient is unchanged on this tray
                pred = d % h == 0
                cases += shifts; agree += int(np.count_nonzero(right == pred)); stayed += int(np.count_nonzero(right))
    return cases, agree, stayed


def printed_pair_by_tray(r, left_printed, printed):
    """the printed coefficients of one line against the tray readings: on which trays each is right, and what the
    criterion says for the second"""
    g = r['raw_left'] // left_printed
    out = dict(first_right=[], second_right=[], criterion=[], multiply_add_holds=[])
    for m in TRAYS:
        k1, k2 = r['k'][m][0], r['k'][m][1]
        mult = int(r['TT'][0].c[m][2])
        a, b = (g * printed[0]) % m, (g * printed[1]) % m
        if a == k1: out['first_right'].append(m)
        if b == k2: out['second_right'].append(m)
        if (a - k1) % (m // gcd(mult, m)) == 0: out['criterion'].append(m)
        if (int(r['V'].c[m][2]) - mult * a - b) % m == 0: out['multiply_add_holds'].append(m)
    return out


def run_native(B, s_values=range(5, 18), chain=None):
    out = {}
    tot_cases = tot_agree = 0
    for sx in s_values:
        r = native_line(B, sx)
        out[sx] = r
        if any(x is None for x in r['raw']):
            r['judge_bad'] = None
            custom(B, f'R18-0298 (147) [s = {sx}] multiply-add on the trays', f'the line holds on the trays; a coefficient is past the first lift and was left unread',
                   B.N, 0, r['tray_bad'], kind='multiply-add on the trays', note=f'lift {r["rungs"]}')
            continue
        r['judge_bad'] = judge_line(B, sx, r['raw'])
        g = reduce(gcd, r['raw'], r['raw_left'])
        r['left'], r['coefs'] = r['raw_left'] // g, [x // g for x in r['raw']]
        r['exps'] = [(4 * sx - 24 * n, 24 * n - 2 * sx) for n in range(1, r['nt'] + 1)]
        r['line'] = f'{r["left"]} f_{2 * sx}(q) = ' + ' + '.join(f'{kk} f^{b}(-q) f^{a}(q^2)' for kk, (b, a) in zip(r['coefs'], r['exps']))
        pr = PRINTED.get(sx)
        r['same_as_printed'] = None if pr is None else (r['left'], r['coefs']) == (pr[0], pr[1])
        r['same_as_chain'] = None if chain is None else next((c.get('raw') == r['raw'] for c in chain if c['s'] == sx), None)
        note = ('equals the printed line' if r['same_as_printed'] else f'the printed line has {pr[1]}' if pr else 'not in his table: (147) continued') + \
               f'; every product starts with reading 1 at its own address on every tray: {r["unit"]}; multipliers {r["multipliers"][1:]}; coefficients read at lift {r["rungs"]}'
        ids = (f'R18-0299 [f_{2 * sx}] by the multiply-add on the trays, R18-0298 (147)' if pr else f'R18-0298 (147) [s = {sx}] by the multiply-add on the trays, R18-0297 (146)')
        custom(B, ids, r['line'] + '   [k_n = V(n) - sum m_ni k_i on each tray; no integer formed between steps; coefficients read once at the boundary]',
               B.N, r['judge_bad'], r['tray_bad'], note=note, kind='multiply-add on the trays')
        if r['nt'] >= 2:
            cs, ag, st = lane_criterion(r)
            r['criterion'] = (cs, ag, st)
            tot_cases += cs; tot_agree += ag
            custom(B, f'R18-0298 (147) [s = {sx}] lane criterion of the multiply-add',
                   f'on tray b, coefficient n of f_{2 * sx} stays right under a shift d of an earlier coefficient exactly when d = 0 mod b / gcd(m, b)   [m the multiplier; the form of transduction_lane_iff]',
                   cs, cs - ag, 0, kind='lane criterion', note=f'{cs} shifted cases on {len(TRAYS)} trays; the coefficient stayed right in {st}')
    return out, tot_cases, tot_agree
