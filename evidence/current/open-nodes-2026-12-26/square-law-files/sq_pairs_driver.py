#!/usr/bin/env python3
"""sq_pairs_driver.py (agent squareFiles): runs sq_pairs (compiled from sq_pairs.c) on the four rows of
square_law_pairs_checked.csv, writes the comparison CSVs, the negative controls, the prime-m zero prediction (test node T10)
and the zero-share extension by pure counting (test node T09; no p(n) table beyond 3,000,000 is built).
usage: python3 -I sq_pairs_driver.py PAIRS_CSV BIN_DIR TAB_DIR OUT_DIR [EXT_N ...]
Exact integers and Fractions only (A1); percentages are printed by integer arithmetic.
"""
import sys, csv, time, os, subprocess
from fractions import Fraction

def pct(a, b, dec=4):
    sc = 10 ** dec
    x = (a * 100 * sc + b // 2) // b
    return f'{x // sc}.{x % sc:0{dec}d}%'

def is_prime(n):
    if n < 2: return False
    d = 2
    while d * d <= n:
        if n % d == 0: return False
        d += 1
    return True

def main():
    pairs_csv, BIN, TAB, OUT = sys.argv[1:5]
    ext_N = [int(x) for x in sys.argv[5:]]
    # build from the delivered source
    r = subprocess.run(['gcc', '-O3', '-Wall', '-o', f'{BIN}/sq_pairs', f'{OUT}/sq_pairs.c'], capture_output=True, text=True)
    print('compile rc', r.returncode, 'warnings:', r.stderr.strip() or 'none', flush=True)
    if not os.path.exists(f'{TAB}/p11.bin'):
        subprocess.run(['nice', '-n', '10', f'{BIN}/sq_ptable', '11', '3000000', f'{TAB}/p11.bin'], check=True)
    def run(l, N, table, NT, incl=1, mmin=5, perturb=0, clsval=-1):
        r = subprocess.run(['nice', '-n', '10', f'{BIN}/sq_pairs', str(l), str(N), table, str(NT), str(incl), str(mmin), str(perturb), str(clsval)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        return r.stdout
    def parse(out):
        d = {'cat': {}, 'oct': [], 'mrow': [], 'first': []}
        for line in out.splitlines():
            t = line.split()
            if t[0] == 'CAT': d['cat'][int(t[1])] = {t[i]: int(t[i + 1]) for i in range(2, len(t), 2)}
            elif t[0] == 'FORCED': d['forced'] = {t[1]: int(t[2]), t[3]: int(t[4]), t[5]: int(t[6])}
            elif t[0] == 'OCT': d['oct'].append((int(t[1]), int(t[2]), int(t[3]), int(t[4])))
            elif t[0] == 'MROW': d['mrow'].append((int(t[1]), int(t[2]), int(t[3])))
            elif t[0] == 'FIRSTMISM': d['first'].append(line)
        return d
    def V3(d):          # the pair set: categories 0 and 1 (no prime of m has its square dividing A)
        c0, c1 = d['cat'][0], d['cat'][1]
        return {k: (max(c0[k], c1[k]) if k == 'largest' else c0[k] + c1[k]) for k in c0}
    rows = list(csv.DictReader(open(pairs_csv)))
    log = []; out_rows = []; octs = []; mrows = []; share_rows = []
    print('ROWS OF THE FILE, recomputed (pairs V3 = categories 0 + 1; p(n) tables only to n = 3,000,000)', flush=True)
    for r in rows:
        l = int(r['lane']); N = int(r['n_up_to'])
        t0 = time.time(); out = run(l, N, f'{TAB}/p{l}.bin', 3_000_000); dt = time.time() - t0
        log.append(f'### sq_pairs lane {l} N {N} table p{l}.bin NT 3000000   ({dt:.2f} s)\n' + out)
        d = parse(out); v = V3(d)
        row = dict(lane=l, n_up_to=N,
            csv_pairs=int(r['pairs_checked']), new_pairs=v['pairs'],
            csv_zero=int(r['pairs_whose_multiplier_reads_0']), new_zero=v['zero'],
            csv_m_not_prime=int(r['pairs_with_m_not_a_prime']), new_m_not_prime=v['comp'],
            csv_largest_m=int(r['largest_m']), new_largest_m=v['largest'],
            csv_mismatches=int(r['mismatches']), new_mismatches_where_checkable=v['mism'], pairs_checkable_n2_le_3000000=v['checked'],
            pairs_not_checkable_here=v['pairs'] - v['checked'],
            two_multiplier_routes_differ=v['stepdiff'],
            csv_bundle_sample=int(r['pairs_recomputed_by_the_bundle_function']), csv_bundle_differ=int(r['of_those_differ']),
            excluded_q2_divides_A_pairs=d['cat'][2]['pairs'], forced_zero_targets=d['forced']['V3'])
        for k in ['pairs', 'zero', 'm_not_prime', 'largest_m']: row['equal_' + k] = int(row['csv_' + k] == row['new_' + k])
        out_rows.append(row)
        for (c, b, p, z) in d['oct']:
            if c <= 1: octs.append((l, N, c, b, p, z))
        for (m, p, z) in d['mrow']: mrows.append((l, N, m, p, z))
        share_rows.append((l, N, 'file row, recomputed here', v['pairs'], v['zero'], d['cat'][2]['pairs'], v['comp'], v['largest'], round(dt, 1)))
        print(f"lane {l:2d} N={N:>11,}: pairs {row['csv_pairs']:>9,} vs {row['new_pairs']:>9,}  zero {row['csv_zero']:>8,} vs {row['new_zero']:>8,}  m not prime {row['csv_m_not_prime']:>7,} vs {row['new_m_not_prime']:>7,}  largest m {row['csv_largest_m']:>6,} vs {row['new_largest_m']:>6,}  | checkable {v['checked']:>7,} mism {v['mism']}  routes differ {v['stepdiff']}  excluded(q^2|A) {d['cat'][2]['pairs']:,}  forced-zero targets {d['forced']['V3']:,}", flush=True)
    with open(f'{OUT}/pairs_recomputed_vs_csv.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys())); w.writeheader(); w.writerows(out_rows)
    agg2 = {}
    for (l, N, m, p, z) in mrows:
        a = agg2.setdefault((l, N, m), [0, 0]); a[0] += p; a[1] += z
    with open(f'{OUT}/pairs_by_m_first64.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['lane', 'n_up_to', 'm', 'pairs', 'pairs_with_zero_multiplier'])
        for (l, N, m), (p, z) in sorted(agg2.items()): w.writerow([l, N, m, p, z])
    # ---- test node T10: zero count of a prime m against the symbol-equidistribution rule
    print('\nT10  prime m: zero-multiplier pairs against pairs x z_q (z_q = q/(2(q+1)) if q = -2 mod l; 1/(q+1) if q = -1 mod l; else 0), rows N = 30,000,000', flush=True)
    t10 = []; worst = {}
    for l in (5, 7, 13):
        for (m, p, z) in sorted((m, a[0], a[1]) for (ll, N, m), a in agg2.items() if ll == l and N == 30_000_000):
            if not is_prime(m): continue
            rr = m % l
            if rr == l - 2: zq = Fraction(m, 2 * (m + 1)); rule = 'q = -2 mod l'
            elif rr == l - 1: zq = Fraction(1, m + 1); rule = 'q = -1 mod l'
            else: zq = Fraction(0); rule = 'other'
            pred = (2 * p * zq.numerator + zq.denominator) // (2 * zq.denominator)
            t10.append((l, m, rule, f'{zq.numerator}/{zq.denominator}', p, z, pred, z - pred, m, int(abs(z - pred) <= m)))
            if l not in worst or abs(z - pred) > abs(worst[l][1]): worst[l] = (m, z - pred, p, z, pred, rule)
    with open(f'{OUT}/pairs_prime_m_zero_prediction.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['lane', 'm (prime)', 'rule', 'z_q', 'pairs', 'zero_observed', 'zero_predicted_nearest_integer', 'difference', 'tolerance_q', 'within_tolerance'])
        w.writerows(t10)
    for l in (5, 7, 13):
        sub = [t for t in t10 if t[0] == l]; nz = [t for t in sub if t[2] != 'other']
        print(f'  lane {l}: {len(sub)} prime m, {len(nz)} with z_q > 0, within tolerance q: {sum(t[9] for t in sub)}/{len(sub)};  largest |observed - predicted| = {abs(worst[l][1])} at m = {worst[l][0]} (pairs {worst[l][2]}, observed {worst[l][3]}, predicted {worst[l][4]}, {worst[l][5]})')
    for t in t10:
        if t[0] == 5 and t[2] != 'other' and t[1] <= 60: print('   lane 5 m =', t[1], t[2], 'z_q =', t[3], 'pairs', t[4], 'observed zero', t[5], 'predicted', t[6], 'diff', t[7])
    # ---- negative controls
    print('\nNEGATIVE CONTROLS (N = 3,000,000)', flush=True)
    log.append('### negative controls'); ctl_rows = []
    def ctl(name, l, perturb=0, clsval=-1):
        out = run(l, 3_000_000, f'{TAB}/p{l}.bin', 3_000_000, perturb=perturb, clsval=clsval)
        d = parse(out); v = V3(d)
        log.append(f'# {name}\n' + out)
        ctl_rows.append((name, l, v['pairs'], v['checked'], v['mism'], (100 * v['mism']) // max(1, v['checked'])))
        print(f"control {name:44s} pairs {v['pairs']:>8,}  checked {v['checked']:>8,}  mismatches {v['mism']:>8,}  ({(100 * v['mism']) // max(1, v['checked'])}% )", flush=True)
    ctl('lane 11, law class (-A/11) = -1', 11)
    ctl('lane 5, other class (-A/5) = +1', 5, clsval=1)
    ctl('lane 7, other class (-A/7) = +1', 7, clsval=1)
    ctl('lane 13, other class (-A/13) = +1', 13, clsval=1)
    ctl('lane 5, sign of e flipped', 5, perturb=1)
    ctl('lane 7, sign of e flipped', 7, perturb=1)
    ctl('lane 13, sign of e flipped', 13, perturb=1)
    with open(f'{OUT}/pairs_negative_controls.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['control', 'lane', 'pairs', 'checked', 'mismatches', 'percent_mismatching (integer)']); w.writerows(ctl_rows)
    # ---- extension by counting
    print('\nZERO-MULTIPLIER SHARE BEYOND THE FILES (counting only; the pair set is V3)', flush=True)
    for N in ext_N:
        for l in (5, 7, 13):
            t0 = time.time(); out = run(l, N, '-', 0); dt = time.time() - t0
            log.append(f'### sq_pairs lane {l} N {N} (counting only, no table)   ({dt:.1f} s)\n' + out)
            d = parse(out); v = V3(d)
            share_rows.append((l, N, 'extension (this report)', v['pairs'], v['zero'], d['cat'][2]['pairs'], v['comp'], v['largest'], round(dt, 1)))
            for (c, b, p, z) in d['oct']:
                if c <= 1: octs.append((l, N, c, b, p, z))
            print(f"  lane {l:2d} N={N:>14,}: pairs {v['pairs']:>12,}  zero {v['zero']:>11,}  share {pct(v['zero'], v['pairs'])}  m not prime {v['comp']:,}  largest m {v['largest']:,}  excluded(q^2|A) {d['cat'][2]['pairs']:,}  routes differ {v['stepdiff']}  ({dt:.1f} s)", flush=True)
    with open(f'{OUT}/pairs_zero_share_extension.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['lane', 'n_up_to', 'source', 'pairs_V3', 'pairs_with_zero_multiplier', 'zero_share_percent (integer arithmetic)', 'pairs_per_million_of_N (integer)', 'excluded_q2_divides_A_pairs', 'm_not_prime', 'largest_m', 'seconds'])
        for (l, N, src, p, z, c2, comp, lg, sec) in share_rows:
            w.writerow([l, N, src, p, z, pct(z, p), (p * 1_000_000) // N, c2, comp, lg, sec])
    print('\nSHARE TABLE (zero-multiplier pairs / pairs)')
    for (l, N, src, p, z, c2, comp, lg, sec) in sorted(share_rows):
        print(f'  lane {l:2d}  N = {N:>14,}  {z:>11,} / {p:>12,} = {pct(z, p)}   [{src}]')
    agg = {}
    for (l, N, c, b, p, z) in octs:
        k = (l, N, b); a = agg.setdefault(k, [0, 0]); a[0] += p; a[1] += z
    with open(f'{OUT}/pairs_zero_share_by_octave.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['lane', 'n_up_to', 'octave_b (target n2 in [2^b, 2^(b+1)))', 'pairs', 'pairs_with_zero_multiplier'])
        for (l, N, b), (p, z) in sorted(agg.items()): w.writerow([l, N, b, p, z])
    open(f'{OUT}/pairs_run_log.txt', 'w').write('\n'.join(log))
    print('written:', sorted(f for f in os.listdir(OUT) if f.startswith('pairs_')))

if __name__ == '__main__':
    main()
