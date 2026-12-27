# d8_n2b.py (latticeD8): node D8-N2b, exact mean of X2 by enumeration versus the closed form, 34 tests with m <= 3
import sys, json, math, time
from fractions import Fraction
sys.path.insert(0, '/home/claude/results/latticeD8')
import d8_lib as L, d8_run as R
bad = 0; n = 0; t0 = time.time()
for p in (2, 3):
    for r in json.load(open(f'/home/claude/results/latticeD8/D8_tests_p{p}.json')):
        T, s = r['T'], r['s']; cells = sorted([(N, O) for N, O in zip(r['Ns'], r['Os']) if N > 0]); m = len(cells)
        Nl = [c[0] for c in cells]; Lc = L.lcm_list(Nl); den = T * s * Lc
        cb = [[math.comb(Nl[i], o) for o in range(0, min(Nl[i], s) + 1)] for i in range(m)]
        kt = [[(T * o - s * Nl[i]) ** 2 * (Lc // Nl[i]) for o in range(0, min(Nl[i], s) + 1)] for i in range(m)]
        sw = 0; swk = 0
        if m == 1: sw = 1; swk = 0
        elif m == 2:
            for o0 in range(max(0, s - Nl[1]), min(Nl[0], s) + 1):
                o1 = s - o0; w = cb[0][o0] * cb[1][o1]; sw += w; swk += w * (kt[0][o0] + kt[1][o1])
        else:
            for o0 in range(0, min(Nl[0], s) + 1):
                for o1 in range(0, min(Nl[1], s - o0) + 1):
                    o2 = s - o0 - o1
                    if o2 > Nl[2]: continue
                    w = cb[0][o0] * cb[1][o1] * cb[2][o2]; sw += w; swk += w * (kt[0][o0] + kt[1][o1] + kt[2][o2])
        assert sw == math.comb(T, s)
        Eenum = Fraction(swk, sw * den); Eclosed = Fraction((m - 1) * (T - s), T - 1)
        n += 1; ok = (Eenum == Eclosed); bad += (not ok)
        print(f"N2b {r['series']:4s} p={p} m={m} exact mean by enumeration = {R.sci(Eenum, 8)}  closed form = {R.sci(Eclosed, 8)}  {'EQUAL' if ok else 'DIFFERENT'}", flush=True)
print(f'N2b: {n} tests, {bad} differences; status', 'PASS' if bad == 0 else 'FAIL', f'[{time.time()-t0:.0f} s]')
