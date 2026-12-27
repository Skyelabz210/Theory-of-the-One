# d8_nodes.py (latticeD8): helpers shared by the follow-up nodes.  Exact integers / Fractions on every result path.
import sys, json, csv, time, math
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L
import d8_run as R

def load_d8_decisions():
    d = {}
    for p in (2, 3, 5, 7, 11, 13):
        for r in json.load(open(f'/home/claude/results/latticeD8/D8_tests_p{p}.json')): d[(r['series'], p)] = r['decision']
    return d

def compact(tag, name, p, r, secs):
    ex = r.get('exact')
    tail = sci_tail(r)
    return f"{tag} {name:4s} p={p:2d} m={r['m']:2d} T={r['T']} s={r['s']} X2={R.sci(r['x'],5)} tail {tail} -> {r['decision']} [{secs:.1f}s]"

def sci_tail(r):
    if r.get('exact') is not None: return 'exact ' + R.sci(r['exact'], 4)
    return '[' + R.sci(r['lo'], 3) + ', ' + R.sci(r['up'], 3) + ']'

def run_node(tag, rows, ref_idx, star_idx, primes, alpha, ctarget=1500, scales=(1, 4, 16, 64), series=R.SERIES, rowindex=None, verbose=True):
    recs = []
    for p in primes:
        for i, name in enumerate(series):
            row = rows[i if rowindex is None else rowindex[i]]
            Ns, Os = R.counts_for(row, p, ref_idx, star_idx)
            T = sum(Ns); s = sum(Os)
            t0 = time.time(); r = run_test(T, s, Ns, Os, alpha, ctarget, scales); secs = time.time() - t0
            r.update(series=name, prime=p, seconds=round(secs, 2)); recs.append(r)
            if verbose: print(compact(tag, name, p, r, secs), flush=True)
    return recs

def run_test(T, s, Ns, Os, alpha, ctarget, scales):
    return R.run_test(T, s, Ns, Os, alpha, scales=scales, ctarget=ctarget)

def write_csv(recs, path, extra=None):
    cols = ['series', 'prime', 'm_cells', 'T', 's', 'N_by_residue', 'O_by_residue', 'X2_numerator', 'X2_denominator', 'X2_decimal', 'tail_kind', 'tail_lower', 'tail_upper', 'grid_D', 'grid_C', 'decision', 'baseline_IEEE754_chi2_tail']
    if extra: cols += list(extra.keys())
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in recs:
            x = r['x']; ex = r.get('exact')
            d = dict(series=r['series'], prime=r['prime'], m_cells=r['m'], T=r['T'], s=r['s'], N_by_residue=' '.join(map(str, r['Ns'])), O_by_residue=' '.join(map(str, r['Os'])),
                     X2_numerator=x.numerator, X2_denominator=x.denominator, X2_decimal=R.sci(x, 6), tail_kind='exact' if ex is not None else 'enclosure',
                     tail_lower=R.sci(r['lo'], 5), tail_upper=R.sci(r['up'], 5), grid_D=r.get('D', ''), grid_C=r.get('C', ''), decision=r['decision'],
                     baseline_IEEE754_chi2_tail=R.baseline_ieee754_chi2_tail_str(x, r['m']))
            if extra:
                for k, fn in extra.items(): d[k] = fn(r)
            w.writerow(d)

def kappa_tables(T, s, Ns):
    """integer key tables: g[a][o] = (T o - s N_a)^2 * (Lcm / N_a); kappa(o) = sum_a g[a][o_a];  X2 = kappa / (T s Lcm)"""
    cells = [a for a, N in enumerate(Ns) if N > 0]
    Lc = L.lcm_list([Ns[a] for a in cells])
    g = {a: [(T * o - s * Ns[a]) ** 2 * (Lc // Ns[a]) for o in range(s + 1)] for a in cells}
    return cells, Lc, g

def kappa_keys(cells, g, Ocounts):
    """Ocounts: integer matrix (K, p) of counts; returns Python-int keys (list) of length K"""
    K = Ocounts.shape[0]; keys = [0] * K
    for a in cells:
        col = Ocounts[:, a].tolist(); ga = g[a]
        keys = [k + ga[o] for k, o in zip(keys, col)]
    return keys

def counts_matrix(res_rows, p):
    """res_rows: (K, s) array of residues in 0..p-1 -> (K, p) integer counts"""
    K = res_rows.shape[0]
    off = (np.arange(K, dtype=np.int64) * p)[:, None]
    return np.bincount((res_rows.astype(np.int64) + off).ravel(), minlength=K * p).reshape(K, p)
