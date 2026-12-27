#!/usr/bin/env python3
"""sq_ladder.py  (agent squareFiles) -- exact-integer recomputation of square_law_ladder_lanes_5_7_13.csv
usage: python3 sq_ladder.py LADDER_CSV TABLE_DIR OUT_DIR [EXT_K ...]
   LADDER_CSV  the uploaded ladder file
   TABLE_DIR   folder holding p5.bin p7.bin p13.bin p455.bin (uint16, p(n) mod M, n = 0..3,000,000, from sq_ptable)
   OUT_DIR     folder for the comparison CSVs
   EXT_K       optional extra rungs: numbers of good primes (e.g. 30000), or 'goodall2M' / 'all2M' (primes below 2,000,000);
               a suffix ':nostep' (e.g. all2M:nostep) skips the two one-prime-at-a-time passes of that rung
Everything is integer arithmetic (A1). Symbols by reciprocity (jacobi), inverses by extended Euclid (pow(x,-1,m)):
no Fermat inverse, no Garner. The sister 455 is its own modulus: every factor is taken mod 455 directly, and the
lane readings are only compared with it by reducing it (5, 7, 13), never joined.
Law (casebook B-09, B-24; ledger L-18): base address A0 = 527 (n = 22, p(22) = 1002); for primes q (11 <= q < 200000,
q != 13) one prime changes the address A to q^2 A and multiplies the reading on lane l by
        f_l(q) = a_q (1 + q - e_q),   a_q = (3/q) q^-2 on the lane,   e_q = (-A/q) at the current address.
A rung is a multiplier m = product of the first k 'good' primes (f_l(q) != 0 on lanes 5, 7 and 13) or of all primes.
"""
import sys, csv, time, os, math
import numpy as np
sys.set_int_max_str_digits(0)
LANES = (5, 7, 13); SIS = 455; A0 = 527; N0 = 22

def jacobi(a, n):
    a %= n; t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: t = -t
        a %= n
    return t if n == 1 else 0

def primes_below(limit):
    s = np.ones(limit, dtype=bool); s[:2] = False
    for i in range(2, math.isqrt(limit) + 1):
        if s[i]: s[i * i::i] = False
    return np.nonzero(s)[0].tolist()

def factor_mod(q, e, mod):
    """a_q (1 + q - e) on the modulus `mod` (a lane or the sister); (3/q) by reciprocity; q^-2 by extended Euclid."""
    a = (jacobi(3, q) * pow(q * q % mod, -1, mod)) % mod
    return a * ((1 + q - e) % mod) % mod

def prod_tree(xs):
    xs = list(xs)
    if not xs: return 1
    while len(xs) > 1:
        ys = [xs[i] * xs[i + 1] for i in range(0, len(xs) - 1, 2)]
        if len(xs) % 2: ys.append(xs[-1])
        xs = ys
    return xs[0]

def digits(x): return len(str(x))

def pct(a, b):
    """a/b as a percentage with two decimals, integer arithmetic only (A1)."""
    x = (a * 10000 + b // 2) // b
    return f'{x // 100}.{x % 100:02d}%'

def bad_table(P, ps, f, ranges, title):
    """primes of the ladder by size: how many have a zero factor (f_l(q) = 0) on lane 5, 7, 13 and on at least one lane."""
    P(title)
    P('   range of q            primes   zero on 5          zero on 7          zero on 13         zero on at least one lane')
    tot = [0, 0, 0, 0, 0]
    for lo, hi in ranges:
        sub = [q for q in ps if lo <= q < hi]
        if not sub: continue
        c5 = sum(1 for q in sub if f[q][5] == 0); c7 = sum(1 for q in sub if f[q][7] == 0); c13 = sum(1 for q in sub if f[q][13] == 0)
        ca = sum(1 for q in sub if any(f[q][l] == 0 for l in LANES))
        for i, v in enumerate((len(sub), c5, c7, c13, ca)): tot[i] += v
        n = len(sub)
        P(f'   [{lo:>7}, {hi:>7})  {n:>8}   {c5:>6} {pct(c5, n):>7}   {c7:>6} {pct(c7, n):>7}   {c13:>6} {pct(c13, n):>7}   {ca:>6} {pct(ca, n):>7}')
    n = tot[0]
    P(f'   all of them          {n:>8}   {tot[1]:>6} {pct(tot[1], n):>7}   {tot[2]:>6} {pct(tot[2], n):>7}   {tot[3]:>6} {pct(tot[3], n):>7}   {tot[4]:>6} {pct(tot[4], n):>7}')
    P('   Claude\'s model (undo: delete this line): a prime is zero on lane l when q = -2 (mod l) and (-527/q) = -1, i.e. 1/(2 phi(l)): 1/8 = 12.50%, 1/12 = 8.33%, 1/24 = 4.17%;')
    P('   on at least one lane: (1/2)(1 - (3/4)(5/6)(11/12)) = 41/192 = 21.35% (the three residue conditions and the symbol are independent by the Chinese remainder theorem)')

def exact_p(upto):
    p = [1] + [0] * upto
    for n in range(1, upto + 1):
        s = 0; k = 1
        while True:
            g1 = k * (3 * k - 1) // 2
            if g1 > n: break
            sg = 1 if k & 1 else -1
            s += sg * p[n - g1]
            g2 = g1 + k
            if g2 <= n: s += sg * p[n - g2]
            k += 1
        p[n] = s
    return p

def step_read(order, A_cur, r0):
    """one prime at a time: at each step the symbol is read at the CURRENT address, then A -> q^2 A."""
    r = dict(r0)
    for q in order:
        e = jacobi((-A_cur) % q, q)
        for M in r: r[M] = r[M] * factor_mod(q, e, M) % M
        A_cur *= q * q
    return r, A_cur

def main():
    ladder_csv, tabdir, outdir = sys.argv[1:4]; ext = sys.argv[4:]
    os.makedirs(outdir, exist_ok=True)
    log = []
    def P(*a):
        s = ' '.join(str(x) for x in a); print(s, flush=True); log.append(s)
    t_start = time.time()
    # --- base: exact p(22) and p(2657) on Python integers, and the law class of the base on each lane
    pe = exact_p(2657)
    P('base: A0 =', A0, ' n0 = (A0 + 1)/24 =', (A0 + 1) // 24, ' exact p(22) =', pe[22], ' p(22) mod 5, 7, 13, 455 =', [pe[22] % M for M in LANES + (SIS,)])
    P('base class (-A0/l) on lanes 5, 7, 13 =', [jacobi((-A0) % l, l) for l in LANES], ' A0 = 17 x 31 (17 and 31 divide the base, squares do not):', A0 == 17 * 31)
    base = {M: pe[22] % M for M in LANES + (SIS,)}
    # --- primes of the ladder: 11 <= q < 200000, q != 13 (lane 13 has no inverse of 13)
    ps = [q for q in primes_below(200000) if q >= 11 and q != 13]
    P('primes 11..199999 except 13:', len(ps), ' (casebook B-24: 17,979); largest', ps[-1])
    e0 = {q: jacobi((-A0) % q, q) for q in ps}
    f = {q: {M: factor_mod(q, e0[q], M) for M in LANES + (SIS,)} for q in ps}
    good = [q for q in ps if all(f[q][l] != 0 for l in LANES)]
    P('good primes (factor not 0 on lanes 5, 7, 13):', len(good), ' (casebook B-24: 14,090); largest', good[-1])
    first_bad = {l: next(q for q in ps if f[q][l] == 0) for l in LANES}
    P('first prime whose factor is 0 on each lane:', first_bad, ' (casebook B-24: 43 on lane 5, 89 on lanes 7 and 13)')
    P('bad primes per lane:', {l: sum(1 for q in ps if f[q][l] == 0) for l in LANES}, ' bad on at least one lane:', len(ps) - len(good))
    bad_table(P, ps, f, [(11, 100), (100, 1000), (1000, 10000), (10000, 100000), (100000, 200000)], 'BAD PRIMES BY SIZE, primes 11..199,999 except 13 (the ladder file\'s own prime range)')
    rows = list(csv.DictReader(open(ladder_csv)))
    T = {M: np.fromfile(f'{tabdir}/p{M}.bin', dtype=np.uint16) for M in LANES + (SIS,)}
    cols = ['primes_in_m', 'largest_prime', 'digits_of_m', 'digits_of_the_address', 'digits_of_n', 'multiplier_lane_5', 'multiplier_lane_7',
            'multiplier_lane_13', 'reading_lane_5', 'reading_lane_7', 'reading_lane_13', 'sister', 'reading_on_the_sister', 'order_reversed',
            'one_prime_at_a_time', 'direct_reading_from', 'direct_against_the_law']
    def rung(sel, label, do_step=True):
        t0 = time.time()
        m = prod_tree(sel); A = A0 * m * m
        assert (A + 1) % 24 == 0
        n = (A + 1) // 24
        mult = {M: 1 % M for M in LANES + (SIS,)}
        for q in sel:
            for M in mult: mult[M] = mult[M] * f[q][M] % M
        rd = {M: base[M] * mult[M] % M for M in mult}
        out = dict(primes_in_m=label, largest_prime=(sel[-1] if sel else ''), digits_of_m=digits(m), digits_of_the_address=digits(A), digits_of_n=digits(n))
        for l in LANES: out[f'multiplier_lane_{l}'] = mult[l]; out[f'reading_lane_{l}'] = rd[l]
        out['sister'] = SIS; out['reading_on_the_sister'] = rd[SIS]
        out['sister_reduced_mod_5_7_13_equals_lanes'] = int(all(rd[SIS] % l == rd[l] for l in LANES))
        if do_step:
            ra, Aend = step_read(sel, A0, base)
            rb, Aend2 = step_read(sel[::-1], A0, base)
            assert Aend == A and Aend2 == A
            out['one_prime_at_a_time'] = 'same' if ra == rd else 'DIFFERENT'
            out['order_reversed'] = 'same' if rb == rd else 'DIFFERENT'
        else:
            out['one_prime_at_a_time'] = ''; out['order_reversed'] = ''
        out['n'] = n if digits(n) <= 12 else ''
        # direct reading where n is inside the tables (own lane files) or small enough for exact p(n)
        if n <= 2657:
            dr = {M: pe[n] % M for M in mult}; src = 'exact p(n)'
        elif n <= 3_000_000:
            dr = {M: int(T[M][n]) for M in mult}; src = 'lane files'
        else:
            dr = None; src = 'beyond the files'
        out['direct_reading_from'] = src
        out['direct_against_the_law'] = ('' if dr is None else ('equal' if dr == rd else 'DIFFERENT'))
        out['seconds'] = round(time.time() - t0, 1)
        return out
    results = []
    for r in rows:
        lab = r['primes_in_m']
        if lab.startswith('all'): sel = ps; label = lab
        else:
            k = int(lab); sel = good[:k]; label = str(k)
        out = rung(sel, label)
        diffs = []
        for c in cols:
            a = str(r[c]); b = str(out.get(c, ''))
            if c in ('order_reversed', 'one_prime_at_a_time') and a == '' and b == 'same': diffs.append(c + ' (blank in file, recomputed: same)'); continue
            if c in ('direct_reading_from', 'direct_against_the_law'):
                if a != b: diffs.append(f'{c}: file "{a}" recomputed "{b}"')
                continue
            if a != b: diffs.append(f'{c}: file "{a}" recomputed "{b}"')
        out['differences_from_file'] = '; '.join(diffs) if diffs else 'none'
        results.append((r, out))
        P(f"rung {label:>9}: largest prime {str(out['largest_prime']):>7}  digits m/A/n {out['digits_of_m']}/{out['digits_of_the_address']}/{out['digits_of_n']}  mult {out['multiplier_lane_5']},{out['multiplier_lane_7']},{out['multiplier_lane_13']}  read {out['reading_lane_5']},{out['reading_lane_7']},{out['reading_lane_13']}  sister {out['reading_on_the_sister']}  1-at-a-time {out['one_prime_at_a_time']}  reversed {out['order_reversed']}  direct {out['direct_reading_from']} {out['direct_against_the_law']}  vs file: {out['differences_from_file']}  ({out['seconds']} s)")
    fields = ['file_row_primes_in_m'] + cols + ['sister_reduced_mod_5_7_13_equals_lanes', 'n_if_up_to_12_digits', 'differences_from_file', 'seconds']
    with open(f'{outdir}/ladder_recomputed_vs_csv.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['file_or_recomputed'] + fields)
        for r, out in results:
            w.writerow(['file', r['primes_in_m']] + [r[c] for c in cols] + ['', '', '', ''])
            w.writerow(['recomputed', out['primes_in_m']] + [out.get(c, '') for c in cols] + [out['sister_reduced_mod_5_7_13_equals_lanes'], out['n'], out['differences_from_file'], out['seconds']])
    # --- direct check of the base-527 sub-ladder on the tables: every m coprime to 6 and to 455 with n2 inside the tables
    mm_max = 1
    while (A0 * (mm_max + 1) ** 2 + 1) // 24 <= 3_000_000: mm_max += 1
    cnt = {M: [0, 0] for M in LANES + (SIS,)}
    for m in range(5, mm_max + 1):
        if math.gcd(m, 6 * 455) != 1: continue
        qs = []; y = m; d = 2
        while d * d <= y:
            while y % d == 0: qs.append(d); y //= d
            d += 1
        if y > 1: qs.append(y)
        if len(set(qs)) != len(qs): continue                    # squarefree m only here; prime powers are in the pair table
        A = A0 * m * m; n2 = (A + 1) // 24
        ra, _ = step_read(sorted(qs), A0, base)
        for M in cnt:
            cnt[M][0] += 1
            if int(T[M][n2]) != ra[M]: cnt[M][1] += 1
    P(f'base-527 sub-ladder against the lane files, squarefree m coprime to 6 x 455, m <= {mm_max}: (checks, mismatches) per modulus =', cnt)
    # --- extension rungs
    ext_rows = []
    for tok in ext:
        nostep = tok.endswith(':nostep')          # skip the one-prime-at-a-time passes (they cost size x number of primes)
        tok = tok.replace(':nostep', '')
        if tok in ('goodall2M', 'all2M'):
            ps2 = [q for q in primes_below(2_000_000) if q >= 11 and q != 13]
            for q in ps2:
                if q not in f:
                    e = jacobi((-A0) % q, q); e0[q] = e; f[q] = {M: factor_mod(q, e, M) for M in LANES + (SIS,)}
            good2 = [q for q in ps2 if all(f[q][l] != 0 for l in LANES)]
            P('primes 11..1,999,999 except 13:', len(ps2), ' good:', len(good2), ' largest good prime', good2[-1])
            bad_table(P, ps2, f, [(11, 100), (100, 1000), (1000, 10000), (10000, 100000), (100000, 200000), (200000, 2000000)], 'BAD PRIMES BY SIZE, primes 11..1,999,999 except 13')
            sel = good2 if tok == 'goodall2M' else ps2
            lab = 'all good primes below 2000000 (%d)' % len(good2) if tok == 'goodall2M' else 'all primes below 2000000 (%d)' % len(ps2)
        else:
            k = int(tok)
            need = k
            lim = 400000
            while True:
                ps2 = [q for q in primes_below(lim) if q >= 11 and q != 13]
                for q in ps2:
                    if q not in f:
                        e = jacobi((-A0) % q, q); e0[q] = e; f[q] = {M: factor_mod(q, e, M) for M in LANES + (SIS,)}
                good2 = [q for q in ps2 if all(f[q][l] != 0 for l in LANES)]
                if len(good2) >= k: break
                lim *= 2
            sel = good2[:k]; lab = str(k)
        out = rung(sel, lab, do_step=not nostep)
        ext_rows.append(out)
        P(f"EXTENSION rung {lab}: largest prime {out['largest_prime']}  digits m/A/n {out['digits_of_m']}/{out['digits_of_the_address']}/{out['digits_of_n']}  mult {out['multiplier_lane_5']},{out['multiplier_lane_7']},{out['multiplier_lane_13']}  read {out['reading_lane_5']},{out['reading_lane_7']},{out['reading_lane_13']}  sister {out['reading_on_the_sister']}  sister-vs-lanes {out['sister_reduced_mod_5_7_13_equals_lanes']}  1-at-a-time {out['one_prime_at_a_time']}  reversed {out['order_reversed']}  ({out['seconds']} s)")
    if ext_rows:
        with open(f'{outdir}/ladder_extension_rungs.csv', 'w', newline='') as fh:
            w = csv.writer(fh); w.writerow(cols + ['sister_reduced_mod_5_7_13_equals_lanes', 'seconds'])
            for out in ext_rows: w.writerow([out.get(c, '') for c in cols] + [out['sister_reduced_mod_5_7_13_equals_lanes'], out['seconds']])
    P('total seconds', round(time.time() - t_start, 1))
    open(f'{outdir}/ladder_run_log.txt', 'w').write('\n'.join(log) + '\n')

if __name__ == '__main__':
    main()
