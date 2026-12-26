# P32  Hardy & Ramanujan, "Proof that almost all numbers n are composed of about log log n prime factors",
#      Proc. London Math. Soc. (2) 16 (1917), Records for 14 Dec. 1916; 1927 Collected Papers pp. 242-243.
#
# No floating point, no rounding/truncation of values, stdlib only.  log log x enters only through
# exact rational brackets: ln is bracketed by the atanh series cut at a declared order plus its exact
# remainder bound, so every window test |nu - log log x| < phi sqrt(log log x) is decided as the sign
# of the quadratic (nu - L)^2 - phi^2 L over a certified interval of L.
import json, sys, os
from fractions import Fraction as Fr
from math import isqrt, factorial

_HERE = os.path.dirname(os.path.abspath(__file__))
NMAX = 10 ** 6

def omega_tables(N):
    """omega (distinct) and Omega (with multiplicity) for n <= N from a smallest-prime-factor sieve."""
    spf = list(range(N + 1))
    for i in range(2, isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j: spf[j] = i
    w = [0] * (N + 1); W = [0] * (N + 1)
    for n in range(2, N + 1):
        p = spf[n]; m = n // p
        W[n] = W[m] + 1
        w[n] = w[m] + (0 if m % p == 0 else 1)
    return w, W
OM, OMM = omega_tables(NMAX)

# ---- exact ln brackets
_LN2 = {}
def ln2_iv(K):
    if K not in _LN2:
        y = Fr(1, 3); y2 = y * y; s = Fr(0); t = y
        for k in range(K): s += t / (2 * k + 1); t *= y2
        _LN2[K] = (2 * s, 2 * (s + t / ((2 * K + 1) * (1 - y2))))
    return _LN2[K]
def ln_iv(r, K=24):
    r = Fr(r); m = 0; s0 = r
    while s0 >= 2: s0 /= 2; m += 1
    while s0 < 1: s0 *= 2; m -= 1
    y = (s0 - 1) / (s0 + 1); y2 = y * y; s = Fr(0); t = y
    for k in range(K): s += t / (2 * k + 1); t *= y2
    lo, hi = 2 * s, 2 * (s + t / ((2 * K + 1) * (1 - y2)))
    a, b = ln2_iv(K)
    return (m * a + lo, m * b + hi) if m >= 0 else (m * b + lo, m * a + hi)
_LL = {}
_LNL2 = {}
def loglog_iv(x, K=24, D=1 << 14):
    """log log x bracketed exactly: log x = r log 2 with k/D <= r < (k+1)/D, k = bitlength(x^D) - 1
    (an integer-power comparison); then log log x = log r + log log 2 with series brackets."""
    key = (x, K, D)
    if key not in _LL:
        k = (x ** D).bit_length() - 1
        if (K, 0) not in _LNL2:
            a, b = ln2_iv(K); _LNL2[(K, 0)] = (ln_iv(a, K)[0], ln_iv(b, K)[1])
        l2 = _LNL2[(K, 0)]
        rlo, rhi = Fr(k, D), Fr(k + 1, D)
        if x & (x - 1) == 0: rlo = rhi = Fr(x.bit_length() - 1)
        _LL[key] = (ln_iv(rlo, K)[0] + l2[0], ln_iv(rhi, K)[1] + l2[1])
    return _LL[key]

def window(nu, Liv, phi):
    """certified truth of |nu - L| < phi sqrt(L) for L in the interval Liv (L > 0):
    (nu - L)^2 - phi^2 L < 0.  Returns True/False/None."""
    lo, hi = Liv
    # q(L) = L^2 - (2 nu + phi^2) L + nu^2 is convex: max over [lo,hi] at an endpoint; min at vertex if inside
    q = lambda L: L * L - (2 * nu + phi * phi) * L + nu * nu
    qmax = max(q(lo), q(hi))
    v = Fr(2 * nu + phi * phi, 2)
    qmin = q(v) if lo <= v <= hi else min(q(lo), q(hi))
    if qmax < 0: return True
    if qmin >= 0: return False
    return None

def R(holds, tested, detail): return {"holds": bool(holds), "tested": tested, "detail": detail}

_CB = {}
def counts_by_nu(x, tab):
    key = (id(tab), x)
    if key not in _CB:
        c = {}
        for n in range(1, x + 1): c[tab[n]] = c.get(tab[n], 0) + 1
        _CB[key] = dict(sorted(c.items()))
    return _CB[key]

def r01():
    rows = {}
    for name, tab in (("distinct", OM), ("with multiplicity", OMM)):
        c = counts_by_nu(NMAX, tab); L = loglog_iv(NMAX); lx = ln_iv(NMAX)
        rr = {}
        for nu in range(1, 7):
            # ratio pi_nu(x) (nu-1)! log x / (x (log log x)^(nu-1)), bracketed
            lo = Fr(c.get(nu, 0) * factorial(nu - 1)) * lx[0] / (NMAX * L[1] ** (nu - 1))
            hi = Fr(c.get(nu, 0) * factorial(nu - 1)) * lx[1] / (NMAX * L[0] ** (nu - 1))
            rr[nu] = "%d/1000..%d/1000" % (lo.numerator * 1000 // lo.denominator, -((-hi.numerator * 1000) // hi.denominator))
        rows[name] = {"pi_nu(10^6)": c, "pi_nu x (nu-1)! log x / (x (loglog x)^(nu-1)), nu=1..6": rr}
    return R(True, "finite data only (Landau's relation is asymptotic for fixed nu): exact pi_nu(10^6), both countings, "
             "with outward brackets of the normalised ratio", rows)

def r02():
    ok = True
    for tab in (OM, OMM):
        c = [0] * 30; okx = True
        for n in range(1, NMAX + 1):
            c[tab[n]] += 1
            if n in (10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6) and sum(c) != n: okx = False
        ok = ok and okx
    return R(ok, "(2): [x] = pi_0(x) + pi_1(x) + pi_2(x) + ... (pi_0 counting n = 1), both countings, x = 10..10^6", {})

def r04():
    bad = [n for n in range(1, NMAX + 1) if 2 ** OMM[n] > n]
    eq = [n for n in range(1, 2 ** 12 + 1) if 2 ** OMM[n] == n]
    return R(not bad and eq == [2 ** k for k in range(13)], "pi_nu(x) = 0 if nu > log x/log 2, i.e. 2^Omega(n) <= n "
             "(equality only for powers of 2), n <= 10^6", {"bad": bad[:5]})

def r05():
    bad = []
    for num in range(1, 400):
        for den in (1, 2, 3, 7):
            L = Fr(num, den); terms = [Fr(1)]
            for nu in range(1, 3 * (L.numerator // L.denominator) + 10): terms.append(terms[-1] * L / nu)
            mx = max(terms); arg = [i for i, t in enumerate(terms) if t == mx]
            fl = L.numerator // L.denominator
            exp_arg = [fl - 1, fl] if L.denominator == 1 else [fl]
            if arg != exp_arg: bad.append(str(L))
    return R(not bad, "the greatest term L^nu/nu! of the series (3) (L = log log x) is at nu = [L] (two equal greatest terms "
             "nu = L-1, L when L is an integer); exact for 1596 rational L", {"bad": bad[:5]})

def r06():
    """exact core of 'the block (4) carries almost all of (3)': the Poisson second-moment identity
    sum_nu (nu - L)^2 L^nu/nu! = L e^L, coefficient by coefficient in L (so the outside of the block
    |nu - L| > phi sqrt L carries at most e^L / phi^2)."""
    M = 80; bad = []
    # coefficient of L^m on the left: m^2/m! - 2 (m-1)/(m-1)! + 1/(m-2)!  ;  right: 1/(m-1)!
    for m in range(0, M):
        lhs = Fr(m * m, factorial(m))
        if m >= 1: lhs -= Fr(2 * (m - 1), factorial(m - 1))
        if m >= 2: lhs += Fr(1, factorial(m - 2))
        rhs = Fr(1, factorial(m - 1)) if m >= 1 else Fr(0)
        if lhs != rhs: bad.append(m)
    return R(not bad, "power-series identity exact for all coefficients L^m, m < 80", {"bad": bad})

def window_fraction(x, tab, phi, K=24):
    L = loglog_iv(x, K); c = counts_by_nu(x, tab); inside = 0; und = []
    for nu, cnt in c.items():
        w = window(nu, L, phi)
        if w is None: und.append(nu)
        elif w: inside += cnt
    return inside, und

def r07():
    rows = []
    for name, tab in (("distinct", OM), ("with multiplicity", OMM)):
        for phi in (1, 2, 3):
            fr = []
            for k in (3, 4, 5, 6):
                ins, und = window_fraction(10 ** k, tab, phi)
                fr.append("%d/%d" % (ins, 10 ** k) + (" (undecided nu %s)" % und if und else ""))
            rows.append({"counting": name, "phi": phi, "fraction of n <= x inside the window, x = 10^3..10^6": fr})
    return R(True, "finite data only (Theorem 1 is a limit statement): exact counts of n <= x with |nu(n) - log log x| < "
             "phi sqrt(log log x), log log x bracketed exactly", rows)

def boundary(pred, lo, hi):
    """smallest n in [lo, hi] with pred(n) True for a monotone (False...True) certified predicate."""
    if not pred(hi): return hi + 1
    while lo < hi:
        m = (lo + hi) // 2
        if pred(m): hi = m
        else: lo = m + 1
    return lo

def theorem2_count(x, tab, phi):
    """number of n in [3, x] with |nu(n) - loglog n| < phi sqrt(loglog n), exact: for each nu the set of n is
    an interval (L(n) between the roots of the quadratic), found by bisection on certified predicates."""
    total = 0
    maxnu = max(tab[3:x + 1])
    pref = {}
    for nu in range(0, maxnu + 1):
        v = Fr(2 * nu + phi * phi, 2)
        def q_sign_neg(n):  # certified: q(L(n)) < 0 ?
            w = window(nu, loglog_iv(n), phi)
            if w is None: w = window(nu, loglog_iv(n, 40, 1 << 18), phi)
            return w
        def past_left(n):   # L(n) > left root
            L = loglog_iv(n)
            if L[0] >= v: return True
            w = q_sign_neg(n); return bool(w)
        def past_right(n):  # L(n) >= right root
            L = loglog_iv(n)
            if L[1] <= v: return False
            w = q_sign_neg(n); return not w
        a = boundary(past_left, 3, x); b = boundary(past_right, 3, x)
        pref[nu] = (a, b - 1)
    for n in range(3, x + 1):
        a, b = pref[tab[n]]
        if a <= n <= b: total += 1
    return total, pref

def r08():
    rows = []
    for name, tab in (("distinct", OM), ("with multiplicity", OMM)):
        for phi in (1, 2):
            cnt, pref = theorem2_count(10 ** 5, tab, phi)
            rows.append({"counting": name, "phi": phi, "inside, 3 <= n <= 10^5": "%d/%d" % (cnt, 10 ** 5 - 2),
                         "n-interval for each nu": {k: list(v) for k, v in pref.items() if v[0] <= v[1]}})
    return R(True, "finite data only (Theorem 2 is a limit statement): exact count of n with |nu(n) - loglog n| < phi "
             "sqrt(loglog n), the n-range for each nu located by bisection on certified predicates", rows)

def r10():
    n = 1200; f = {2: 4, 3: 1, 5: 2}
    ok = 2 ** 4 * 3 * 5 ** 2 == n and OM[n] == 3 and OMM[n] == 7
    return R(ok, "1200 = 2^4 . 3 . 5^2 exactly; omega = 3, Omega = 7", {})

CHECKS = {"P32-R01": r01, "P32-R02": r02, "P32-R04": r04, "P32-R05": r05, "P32-R06": r06, "P32-R07": r07,
          "P32-R08": r08, "P32-R10": r10}

def seq_omega(n): return OM[n] if n >= 1 else 0
def seq_Omega(n): return OMM[n] if n >= 1 else 0
_PIV = {}
def pi_nu_table(tab, x):
    key = (id(tab), x)
    if key not in _PIV: _PIV[key] = counts_by_nu(x, tab)
    return _PIV[key]
def seq_pi_nu_distinct(nu): return pi_nu_table(OM, NMAX).get(nu, 0)        # pi_nu(10^6), distinct factors
def seq_pi_nu_mult(nu): return pi_nu_table(OMM, NMAX).get(nu, 0)           # pi_nu(10^6), with multiplicity
def seq_sum_omega(n): return sum(OM[1:n + 1])
SEQUENCES = {"P32-R07_omega": (seq_omega, 2000), "P32-R07_Omega": (seq_Omega, 2000),
             "P32-R01_distinct": (seq_pi_nu_distinct, 10), "P32-R01_mult": (seq_pi_nu_mult, 21),
             "P32-R02_sum_omega": (seq_sum_omega, 500)}

def run_all():
    out = []
    for k, f in CHECKS.items():
        try: r = f()
        except Exception as e: r = {"holds": False, "tested": "exception", "detail": repr(e)}
        row = {"id": k, "holds": r["holds"], "tested": r["tested"], "detail": r["detail"]}
        print(json.dumps(row, default=str)); sys.stdout.flush(); out.append(row)
    return out

if __name__ == "__main__":
    res = run_all()
    with open(os.path.join(_HERE, "..", "outputs", "P32_checks.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
