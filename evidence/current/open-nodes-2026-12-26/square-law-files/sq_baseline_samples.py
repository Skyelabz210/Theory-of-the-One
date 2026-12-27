#!/usr/bin/env python3
"""sq_baseline_samples.py  (agent squareFiles) -- an outside judge for readings beyond the 3,000,000-entry tables.
usage: python3 sq_baseline_samples.py BIN_DIR TABLE_DIR OUT_DIR
The judge is baseline_ieee754_hrr: Hardy-Ramanujan-Rademacher p(n) in arbitrary-precision floating point (sympy / mpmath).
Every number it produces is labelled "baseline (arbitrary-precision float)". It never feeds the exact side: the law side
(multipliers, stepping, tables) is integers only, and the two are only compared at the end, as integers mod l.
Part 1  calibration of the judge against the exact tables at 60 values of n <= 3,000,000.
Part 2  sampled pairs of the uploaded pair table whose target n2 lies beyond the tables (sq_pairs prints a deterministic hash sample).
Part 3  base-527 ladder at larger n: squarefree m coprime to 6 x 455 with 3e7 <= n2 <= 1e9, one prime at a time, on lanes 5, 7, 13 and sister 455.
"""
import sys, os, csv, time, subprocess, math, warnings
sys.set_int_max_str_digits(0)
warnings.simplefilter('ignore')
import numpy as np

def baseline_ieee754_hrr(n):
    """baseline (arbitrary-precision float): exact-integer-valued p(n) by Hardy-Ramanujan-Rademacher; judge only"""
    from sympy.functions.combinatorial.numbers import partition
    return int(partition(n))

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

def factor_mod(q, e, mod):
    a = (jacobi(3, q) * pow(q * q % mod, -1, mod)) % mod
    return a * ((1 + q - e) % mod) % mod

def step_read(order, A_cur, r0):
    r = dict(r0)
    for q in order:
        e = jacobi((-A_cur) % q, q)
        for M in r: r[M] = r[M] * factor_mod(q, e, M) % M
        A_cur *= q * q
    return r, A_cur

def main():
    bindir, tabdir, outdir = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    LANES = (5, 7, 13, 455); NT = 3_000_000
    T = {M: np.fromfile(f'{tabdir}/p{M}.bin', dtype=np.uint16) for M in LANES}
    log = []
    def P(*a):
        s = ' '.join(str(x) for x in a); print(s, flush=True); log.append(s)
    # ---- Part 1: calibration
    t0 = time.time(); bad = 0; ns = [3_000_000 - 49_999 * i - (i * i) for i in range(60)]
    for n in ns:
        v = baseline_ieee754_hrr(n)
        if any(v % M != int(T[M][n]) for M in LANES): bad += 1
    P(f'PART 1  judge against own tables at {len(ns)} values of n in [{min(ns):,}, {max(ns):,}]: {bad} differ ({time.time() - t0:.1f} s)  [baseline (arbitrary-precision float)]')
    # ---- Part 2: sampled pairs beyond the tables
    rows_out = []; tot = [0, 0]
    for l, N, K in [(5, 30_000_000, 4700), (7, 30_000_000, 7000), (13, 30_000_000, 9100), (5, 300_000_000, 100000)]:
        o = subprocess.run([f'{bindir}/sq_pairs', str(l), str(N), f'{tabdir}/p{l}.bin', str(NT), '1', '5', '0', '-1', str(K)], capture_output=True, text=True).stdout
        samples = [tuple(int(x) for x in ln.split()[1:]) for ln in o.splitlines() if ln.startswith('SAMPLE')]
        t0 = time.time(); mism = 0; zero_reads = 0
        for (A, m, n, n2, mult) in samples:
            pn = int(T[l][n]) if n <= NT else baseline_ieee754_hrr(n) % l
            pn2 = baseline_ieee754_hrr(n2) % l
            pred = pn * mult % l
            ok = (pred == pn2)
            mism += (not ok); zero_reads += (mult == 0)
            rows_out.append([l, N, A, m, n, n2, mult, pn, pn2, pred, int(ok)])
        tot[0] += len(samples); tot[1] += mism
        P(f'PART 2  lane {l}, row n <= {N:,}: {len(samples)} sampled pairs with n2 > {NT:,} (largest n2 {max(s[3] for s in samples):,}); {zero_reads} have multiplier 0; mismatches against the judge: {mism} ({time.time() - t0:.1f} s)  [baseline (arbitrary-precision float)]')
    P(f'PART 2  total: {tot[0]} sampled pairs, {tot[1]} mismatches')
    with open(f'{outdir}/baseline_pair_samples.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['lane', 'n_up_to', 'A', 'm', 'n', 'n2', 'multiplier_mod_l', 'p_n_mod_l', 'judge_p_n2_mod_l (baseline)', 'law_prediction', 'equal'])
        w.writerows(rows_out)
    # ---- Part 3: base-527 ladder at larger n
    A0 = 527; base = {M: 1002 % M for M in LANES}
    cand = []
    for m in range(5, 7000):
        if math.gcd(m, 6 * 455) != 1: continue
        y = m; d = 2; qs = []
        while d * d <= y:
            while y % d == 0: qs.append(d); y //= d
            d += 1
        if y > 1: qs.append(y)
        if len(set(qs)) != len(qs): continue
        n2 = (A0 * m * m + 1) // 24
        if 30_000_000 <= n2 <= 1_000_000_000: cand.append((m, qs, n2))
    pick = [cand[i * (len(cand) - 1) // 22] for i in range(23)]
    if all(c[0] != 3553 for c in pick): pick.append(next(c for c in cand if c[0] == 3553))
    pick.sort()
    t0 = time.time(); rows3 = []; bad3 = 0
    for m, qs, n2 in pick:
        ra, Aend = step_read(sorted(qs), A0, base)
        assert (Aend + 1) // 24 == n2
        v = baseline_ieee754_hrr(n2)
        j = {M: v % M for M in LANES}
        ok = (j == ra); bad3 += (not ok)
        rows3.append([m, '*'.join(map(str, qs)), n2] + [ra[M] for M in LANES] + [j[M] for M in LANES] + [int(ok)])
        P(f'PART 3  base 527, m = {m:5d} = {"*".join(map(str, qs)):12s} n2 = {n2:>13,}  law (5,7,13,455) = {tuple(ra[M] for M in LANES)}  judge = {tuple(j[M] for M in LANES)}  {"equal" if ok else "DIFFERENT"}')
    P(f'PART 3  {len(pick)} values of m, largest n2 {max(r[2] for r in rows3):,}: {bad3} differ ({time.time() - t0:.1f} s)  [baseline (arbitrary-precision float)]')
    with open(f'{outdir}/baseline_mini_ladder.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['m', 'primes_of_m', 'n2', 'law_lane5', 'law_lane7', 'law_lane13', 'law_sister455', 'judge_lane5 (baseline)', 'judge_lane7 (baseline)', 'judge_lane13 (baseline)', 'judge_sister455 (baseline)', 'equal'])
        w.writerows(rows3)
    open(f'{outdir}/baseline_samples_log.txt', 'w').write('\n'.join(log) + '\n')

if __name__ == '__main__':
    main()
