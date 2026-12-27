# d8_run.py (latticeD8): the D8 tests.  Exact integers / Fractions on every result path; the chi-square tail in baseline_ieee754_* is a reference only.
import sys, math, time, json
import numpy as np
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L

SERIES = ['f','phi','psi','chi','f0','f1','F0','F1','phi0','phi1','psi0','psi1','chi0','chi1','G0','G1','G2']
ORDER = {'f':3,'phi':3,'psi':3,'chi':3,'f0':5,'f1':5,'F0':5,'F1':5,'phi0':5,'phi1':5,'psi0':5,'psi1':5,'chi0':5,'chi1':5,'G0':7,'G1':7,'G2':7}
BIN30030 = '/home/claude/agents/latticeD8/ser17_30030_1400000.bin'
NMAX = 1400000

def star_positions(kmin, kmax, shift=0):
    return np.array([6 * k * (k - 1) + 1 + shift for k in range(kmin, kmax + 1)], dtype=np.int64)

def load_rows(path=BIN30030, nrows=19, n=NMAX):
    return np.memmap(path, dtype=np.uint32, mode='r', shape=(nrows, n + 1))

def counts_for(row, p, ref_idx, star_idx):
    res = (np.asarray(row) % p).astype(np.int64)
    ref = res if ref_idx is None else res[ref_idx]
    Ns = np.bincount(ref, minlength=p); Os = np.bincount(res[star_idx], minlength=p)
    return [int(v) for v in Ns], [int(v) for v in Os]

def sci(fr, digits=4):
    """scientific notation of a non-negative Fraction by integer arithmetic (truncated)"""
    if fr == 0: return '0'
    e = len(str(fr.numerator)) - len(str(fr.denominator))
    while fr / Fraction(10) ** e >= 10: e += 1
    while fr / Fraction(10) ** e < 1: e -= 1
    mant = fr / Fraction(10) ** e
    v = str((mant.numerator * 10 ** (digits - 1)) // mant.denominator)
    return f'{v[0]}.{v[1:]}e{e:+d}'

def baseline_ieee754_chi2_tail_str(x, m):
    """baseline (IEEE 754): chi-square approximation with m-1 degrees of freedom (reference only, never decides)"""
    if m < 2: return 'n/a'
    return '%.4e' % L.baseline_ieee754_chi2_sf(x, m - 1)

def run_test(T, s, Ns, Os, alpha, scales=(1, 4, 16, 64), ctarget=1500, cmax=110000, crosscheck=True):
    nz = [(N, O) for N, O in zip(Ns, Os) if N > 0]; m = len(nz)
    x = L.pearson(T, s, Ns, Os)
    out = dict(T=T, s=s, Ns=Ns, Os=Os, m=m, x=x, Ex=L.expected_x2(T, s, m) if m >= 1 else Fraction(0),
               compositions=math.comb(s + m - 1, m - 1) if m >= 1 else 0, hist=[])
    if m == 1 or x == 0:
        out.update(method='trivial: m = 1 or X2 = 0, every outcome gives X2 = 0, tail = 1', lo=Fraction(1), up=Fraction(1), exact=Fraction(1), decision='NOT_REACHED')
        return out
    if m <= 3:
        ex = L.exact_tail_enum(T, s, Ns, Os)
        out.update(method='exact enumeration of all compositions', lo=ex, up=ex, exact=ex, decision='REACHES' if ex < alpha else 'NOT_REACHED')
        if crosscheck:
            Lo, Up, D, C, mf, mc = L.dp_enclosure(T, s, Ns, x, ctarget)
            out.update(dp_check=bool(Lo <= ex <= Up), dp_lo=Lo, dp_up=Up, dp_D=D, dp_C=C)
        return out
    out['method'] = 'integer dynamic-programme enclosure L <= tail <= U (exact enumeration infeasible)'
    out['exact'] = None
    for sc in scales:
        D, C = L.grid_for(x, ctarget * sc)
        if C > cmax:
            out['hist'].append(dict(scale=sc, D=D, C=C, note='skipped: grid too large for memory/time')); break
        t0 = time.time()
        Lo, Up, D, C, mf, mc = L.dp_enclosure(T, s, Ns, x, ctarget, sc)
        dec = L.decide(Lo, Up, alpha)
        out['hist'].append(dict(scale=sc, D=D, C=C, lo=Lo, up=Up, decision=dec, mass_floor_lost=(1 << 63) - mf, mass_ceil_lost=(1 << 63) - mc, seconds=round(time.time() - t0, 1)))
        out.update(lo=Lo, up=Up, D=D, C=C, scale=sc, decision=dec)
        if dec != 'UNSETTLED': break
    if 'decision' not in out: out.update(lo=Fraction(0), up=Fraction(1), decision='UNSETTLED')
    return out

def fr2(fr):
    return None if fr is None else [str(fr.numerator), str(fr.denominator)]

def ser_rec(r):
    d = {k: v for k, v in r.items() if k not in ('x', 'Ex', 'lo', 'up', 'exact', 'dp_lo', 'dp_up', 'hist')}
    d['X2'] = fr2(r['x']); d['EX2'] = fr2(r['Ex']); d['lo'] = fr2(r['lo']); d['up'] = fr2(r['up']); d['exact'] = fr2(r.get('exact'))
    if 'dp_lo' in r: d['dp_lo'] = fr2(r['dp_lo']); d['dp_up'] = fr2(r['dp_up'])
    d['hist'] = [{k: (fr2(v) if isinstance(v, Fraction) else v) for k, v in h.items()} for h in r['hist']]
    d['baseline_ieee754_chi2_tail'] = baseline_ieee754_chi2_tail_str(r['x'], r['m'])
    return d

def show(name, p, r, secs):
    ex = r.get('exact')
    tail = ('tail=' + sci(ex)) if ex is not None else ('L=' + sci(r['lo']) + ' U=' + sci(r['up']) + f" (D={r.get('D')}, C={r.get('C')}, grid x{r.get('scale')})")
    chk = '' if 'dp_check' not in r else f"; DP enclosure contains exact: {r['dp_check']}"
    print(f"p={p:2d} {name:4s} m={r['m']:2d} N={r['Ns']} O={r['Os']} X2={sci(r['x'],6)} E[X2]={sci(r['Ex'],6)} | {r['method'][:28]} | {tail}{chk} -> {r['decision']} [{secs:.1f} s] baseline (IEEE 754) chi-square tail {baseline_ieee754_chi2_tail_str(r['x'], r['m'])}", flush=True)

def main_node(p, tag='D8'):
    mm = load_rows(); T = NMAX + 1; stars = star_positions(1, 483); s = len(stars)
    assert s == 483 and int(stars[-1]) == 1396837 and 6 * 484 * 483 + 1 == 1402633 and int(stars[17]) == 1837 and 6 * 19 * 18 + 1 == 2053
    alpha = Fraction(1, 2040); recs = []; t_all = time.time()
    for i, name in enumerate(SERIES):
        Ns, Os = counts_for(mm[i], p, None, stars)
        assert sum(Ns) == T and sum(Os) == s
        t0 = time.time(); r = run_test(T, s, Ns, Os, alpha); secs = time.time() - t0
        show(name, p, r, secs)
        d = ser_rec(r); d.update(series=name, order=ORDER[name], prime=p, seconds=round(secs, 1)); recs.append(d)
    json.dump(recs, open(f'/home/claude/results/latticeD8/{tag}_tests_p{p}.json', 'w'))
    decs = [d['decision'] for d in recs]
    print(f'p={p}: REACHES {decs.count("REACHES")}, NOT_REACHED {decs.count("NOT_REACHED")}, UNSETTLED {decs.count("UNSETTLED")}; total {time.time()-t_all:.1f} s')

if __name__ == '__main__':
    if sys.argv[1] == 'main': main_node(int(sys.argv[2]))
