# d8_lib.py (latticeD8): exact statistics, exact enumeration for few cells, integer enclosure through dp_tail, decisions.
# No floating point on any result path; the chi-square approximation lives in baseline_ieee754_* only.
import subprocess, math
from fractions import Fraction
D8DIR = '/home/claude/agents/latticeD8'
DP = f'{D8DIR}/dp_tail'
def pearson(T, s, Ns, Os):
    """exact Pearson statistic as a Fraction; cells with N_a = 0 dropped"""
    tot = Fraction(0)
    for N, O in zip(Ns, Os):
        if N > 0: tot += Fraction((T * O - s * N) ** 2, T * s * N)
    return tot
def expected_x2(T, s, m):
    return Fraction((m - 1) * (T - s), T - 1)
def lcm_list(v):
    L = 1
    for x in v: L = L * x // math.gcd(L, x)
    return L
def exact_tail_enum(T, s, Ns, Os):
    """exact tail by enumerating every composition (use only for m <= 3 non-empty cells)"""
    cells = sorted([(N, O) for N, O in zip(Ns, Os) if N > 0])
    m = len(cells)
    if m == 1: return Fraction(1)
    Nl = [c[0] for c in cells]; Ol = [c[1] for c in cells]; L = lcm_list(Nl)
    def kap(o): return sum((T * o[i] - s * Nl[i]) ** 2 * (L // Nl[i]) for i in range(m))
    kobs = kap(Ol)
    kt = [[(T * o - s * Nl[i]) ** 2 * (L // Nl[i]) for o in range(0, min(Nl[i], s) + 1)] for i in range(m)]
    cb = [[math.comb(Nl[i], o) for o in range(0, min(Nl[i], s) + 1)] for i in range(m)]
    acc = 0
    if m == 2:
        for o0 in range(max(0, s - Nl[1]), min(Nl[0], s) + 1):
            o1 = s - o0
            if kt[0][o0] + kt[1][o1] >= kobs: acc += cb[0][o0] * cb[1][o1]
    elif m == 3:
        for o0 in range(0, min(Nl[0], s) + 1):
            for o1 in range(0, min(Nl[1], s - o0) + 1):
                o2 = s - o0 - o1
                if o2 > Nl[2]: continue
                if kt[0][o0] + kt[1][o1] + kt[2][o2] >= kobs: acc += cb[0][o0] * cb[1][o1] * cb[2][o2]
    else: raise ValueError('exact_tail_enum is for m <= 3')
    return Fraction(acc, math.comb(T, s))
def grid_for(x, ctarget):
    """D = max(1, min(ctarget, floor(ctarget / x))), C = ceil(D x) >= 1  (x a Fraction > 0)"""
    D = max(1, min(ctarget, (ctarget * x.denominator) // x.numerator))
    C = -((-D * x.numerator) // x.denominator)
    return D, max(1, C)
def dp_enclosure(T, s, Ns, x, ctarget=1500, scale=1):
    """returns (L, U, D, C, mass_floor, mass_ceil) with L <= tail <= U (Fractions)"""
    cells = [N for N in Ns if N > 0]
    if len(cells) == 1 or x == 0: return Fraction(1), Fraction(1), 0, 0, 1, 1
    D, C = grid_for(x, ctarget * scale)
    out = subprocess.run(['nice', '-n', '10', DP, str(T), str(s), str(D), str(C), str(len(cells))] + [str(v) for v in cells], capture_output=True, text=True)
    if out.returncode != 0: raise RuntimeError('dp_tail failed: ' + out.stderr)
    r = {k: int(v) for k, v in (ln.split() for ln in out.stdout.strip().split('\n'))}
    U63 = 1 << 63
    return Fraction(r['FLOOR_GRID_GE'], U63), 1 - Fraction(r['CEIL_GRID_BELOW'], U63), D, C, r['MASS_FLOOR'], r['MASS_CEIL']
def decide(L, U, alpha):
    if U < alpha: return 'REACHES'
    if L >= alpha: return 'NOT_REACHED'
    return 'UNSETTLED'
def dec(fr, digits=9):
    """decimal string of a non-negative Fraction by integer arithmetic, truncated"""
    if fr == 0: return '0'
    sc = 10 ** digits; v = (fr.numerator * sc) // fr.denominator
    s_ = str(v).rjust(digits + 1, '0'); return s_[:-digits] + '.' + s_[-digits:]
def baseline_ieee754_chi2_sf(x, df):
    """baseline (IEEE 754): chi-square upper tail from scipy, a floating-point approximation, for reference only"""
    from scipy.stats import chi2
    return float(chi2.sf(float(x), df))
