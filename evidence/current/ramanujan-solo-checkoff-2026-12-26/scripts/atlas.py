"""The opening for a new object, run on every integer sequence that Ramanujan's solo equations define:
for each sequence, each value lane and each class of the address n modulo a lane, which classes read 0 at
every address.  Readings are the tray readings (lane l from its own tray or from the sister that carries it).
Loaded after the other files; uses B, T, the helpers of tests_core.py and tests_wide.py."""

ATLAS_LANES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def atlas_sequences(s):
    af = lambda f: s.E.fn(lambda n: f(n) if n else 0)
    SIG = s.SIG
    sgn4 = lambda n: (0, 1, 0, -1)[n % 4]
    th = theta_sq(s)
    seqs = [
        ('p(n)', 'R30-0034', s.p),
        ('tau(n)', 'R18-0190 (92)', s.f24.shift(1)),
        ('G(x): parts 5k+1, 5k+4', 'R29-0001', rr_prod(s, (1, 4))),
        ('H(x): parts 5k+2, 5k+3', 'R29-0002', rr_prod(s, (2, 3))),
        ('1/(1+ q/(1+ q^2/(1+ ...)))', 'R26-0012 (8)', prod_over(s, (1, 4)) * rr_prod(s, (2, 3))),
        ('1 + q/(1+ q^2/(1+ ...))', 'R26-0009 (5)', prod_over(s, (2, 3)) * rr_prod(s, (1, 4))),
        ('G(x)H(x)', 'R29-0003', rr_prod(s, (1, 4)) * rr_prod(s, (2, 3))),
        ('p(5n+4)/5', 'R25-0035 (17)', None), ('p(7n+5)/7', 'R25-0036 (18)', None), ('p(11n+6)/11', 'R28-0003', None),
    ]
    for k in (1, 3, 5, 7, 9, 11):
        seqs.append((f'sigma_{k}(n)', 'R18-0002 (1)', s.Phi(0, k)))
    seqs.append(('d(n)', 'R17-0001', af(lambda n: SIG[0][n])))
    seqs.append(('r(n) of (1/2 + q + q^4 + ...)^2', 'R17-0044', dconv(af(lambda n: 1), af(sgn4))))
    for k in (4, 6, 8, 12, 24):
        seqs.append((f'coefficients of phi^{k}', 'R18-0272 (129)', th ** k))
    seqs.append(('x(1 + x + x^3 + x^6 + ...)^8', 'R18-0093 (47)', (psi_tri(s) ** 8).shift(1)))
    for al in (2, 4, 6, 8, 12):
        seqs.append((f'Psi_{al}(n): x f(x^{24 // al})^{al}', 'R18-0229', (s.f.dil(24 // al) ** al).shift(1)))
    named = [('chi(n): f^6(x^4)', s.f.dil(4) ** 6), ('P(n): f^4(x^2) f^4(x^4)', s.f.dil(2) ** 4 * s.f.dil(4) ** 4),
             ('chi_4(n): f^4(x) f^2(x^2) f^4(x^4)', s.f ** 4 * s.f.dil(2) ** 2 * s.f.dil(4) ** 4),
             ('Omega(n): f^12(x^2)', s.f.dil(2) ** 12), ('Theta(n): f^8(x) f^8(x^2)', s.f ** 8 * s.f.dil(2) ** 8)]
    for nm, v in named:
        seqs.append((nm, 'R18-0221', v.shift(1)))
    return seqs


def run_atlas(B, out_csv):
    import csv
    tns, zns = B.tns, B.zns
    N = B.N
    seqs = atlas_sequences(tns)
    # the peeled lock classes are divided on the exact integer and loaded as written states
    zp = zns.p.a
    peeled = {'p(5n+4)/5': [zp[5 * m + 4] // 5 for m in range((N - 4 + 4) // 5)],
              'p(7n+5)/7': [zp[7 * m + 5] // 7 for m in range((N - 5 + 6) // 7)],
              'p(11n+6)/11': [zp[11 * m + 6] // 11 for m in range((N - 6 + 10) // 11)]}
    rows = []
    for name, src, t in seqs:
        if t is None:
            v = peeled[name]
            length = len(v)
            t = T.fn(lambda n: v[n] if n < len(v) else 0)
        else:
            length = N
        for l in ATLAS_LANES:
            a = B.lane_view(t, l)[:length]
            nz = int(np.count_nonzero(a))
            if nz == 0:
                rows.append(dict(sequence=name, ledger=src, value_lane=l, class_modulus='', forced_classes='reads 0 at every address',
                                 addresses=length, nonzero_on_lane=0))
                continue
            dense = nz * 100 < 3 * length          # nonzero at under 3 per cent of addresses: a lock on almost the whole lane
            for c in ATLAS_LANES:
                forced = []
                for r in range(c):
                    cls = a[r::c]
                    if len(cls) >= 15 and not np.count_nonzero(cls):
                        forced.append(r)
                if forced and len(forced) < c:
                    rows.append(dict(sequence=name, ledger=src, value_lane=l, class_modulus=c,
                                     forced_classes=' '.join(map(str, forced)), addresses=length, nonzero_on_lane=nz,
                                     note=('nonzero at under 3 per cent of addresses' if dense else '')))
    with open(out_csv, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['sequence', 'ledger', 'value_lane', 'class_modulus', 'forced_classes', 'addresses', 'nonzero_on_lane', 'note'])
        w.writeheader()
        for r in rows:
            r.setdefault('note', '')
            w.writerow(r)
    return rows
