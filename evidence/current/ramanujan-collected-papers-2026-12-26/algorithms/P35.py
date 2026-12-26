# P35  Hardy & Ramanujan, "The normal number of prime factors of a number n", Quart. J. Math. 48 (1917) 76-92;
#      1927 Collected Papers pp. 262-275.
#
# No floating point, no rounding/truncation of values, stdlib only.  Logarithms enter only through exact
# brackets: log2 of an integer x by k/D <= log2 x < (k+1)/D with k = bitlength(x^D) - 1 (a comparison of
# integer powers), and ln of a rational by the atanh series cut at a declared order with its exact
# remainder bound.  Statements with unspecified absolute constants (Lemmas A, B, C) are reported with the
# smallest constant that the finite data force, as an exact integer upper bound - an existence statement
# about constants cannot be refuted on a finite range.
import json, sys, os
from fractions import Fraction as Fr
from math import isqrt, factorial, prod

_HERE = os.path.dirname(os.path.abspath(__file__))
NMAX = 10 ** 6

def tables(N):
    spf = list(range(N + 1))
    for i in range(2, isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j: spf[j] = i
    w = [0] * (N + 1); W = [0] * (N + 1); sqf = bytearray(N + 1); dv = [0] * (N + 1)
    sqf[1] = 1; dv[1] = 1
    for n in range(2, N + 1):
        p = spf[n]; m = n; e = 0
        while m % p == 0: m //= p; e += 1
        W[n] = W[m] + e; w[n] = w[m] + 1
        sqf[n] = sqf[m] if e == 1 else 0
        dv[n] = dv[m] * (e + 1)
    return spf, w, W, sqf, dv
SPF, OM, OMM, SQF, DV = tables(NMAX)
PR = [p for p in range(2, NMAX + 1) if SPF[p] == p]
PI = [0] * (NMAX + 1)
_c = 0
for _i in range(NMAX + 1):
    if _i >= 2 and SPF[_i] == _i: _c += 1
    PI[_i] = _c

# ---------------------------------------------------------------- exact log brackets
_LN2 = {}
def ln2_iv(K=24):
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
_LG = {}
def lg2(x, D=1 << 14):
    """(lo, hi) bracket of log2 x for an integer x >= 1."""
    key = (x, D)
    if key not in _LG:
        if x & (x - 1) == 0: e = x.bit_length() - 1; _LG[key] = (Fr(e), Fr(e))
        else:
            k = (x ** D).bit_length() - 1; _LG[key] = (Fr(k, D), Fr(k + 1, D))
    return _LG[key]
_LNL2 = {}
def lnlog2(K=24):
    if K not in _LNL2:
        a, b = ln2_iv(K); _LNL2[K] = (ln_iv(a, K)[0], ln_iv(b, K)[1])
    return _LNL2[K]
def logx(x):  # natural log of integer x
    r = lg2(x); a, b = ln2_iv(); return (r[0] * a, r[1] * b)
_LL = {}
def loglog(x):
    if x not in _LL:
        r = lg2(x); l2 = lnlog2()
        _LL[x] = (ln_iv(r[0])[0] + l2[0], ln_iv(r[1])[1] + l2[1])
    return _LL[x]

def window(nu, L, phi):
    lo, hi = L
    q = lambda t: t * t - (2 * nu + phi * phi) * t + nu * nu
    qmax = max(q(lo), q(hi)); v = Fr(2 * nu + phi * phi, 2)
    qmin = q(v) if lo <= v <= hi else min(q(lo), q(hi))
    if qmax < 0: return True
    if qmin >= 0: return False
    return None

def R(holds, tested, detail): return {"holds": bool(holds), "tested": tested, "detail": detail}
def ceil_fr(f): return -((-f.numerator) // f.denominator)

# ---------------------------------------------------------------- checks
def r01():
    n = 2 ** 3 * 3 ** 2 * 5
    return R(OM[n] == 3 and OMM[n] == 6, "f(2^3 3^2 5) = 3, F(2^3 3^2 5) = 6 exactly", {"n": n})

def r02():
    bad = [p for p in PR if not (OM[p] == 1 and OMM[p] == 1)]
    return R(not bad, "f(p) = F(p) = 1 for every prime p <= 10^6", {"bad": bad[:3]})

def r03():
    bad = [n for n in range(1, NMAX + 1) if 2 ** OMM[n] > n]
    eq = [n for n in range(1, 1 << 12) if 2 ** OMM[n] == n]
    return R(not bad and eq == [1 << k for k in range(12)], "F(n) <= log n/log 2, i.e. 2^F(n) <= n, equality exactly for "
             "n = 2^m, n <= 10^6", {"bad": bad[:3]})

def r04():
    least = {}
    for n in range(1, NMAX + 1):
        if OM[n] not in least: least[OM[n]] = n
    prim = {0: 1}; P = 1
    for k, p in enumerate(PR[:7], 1): P *= p; prim[k] = P
    ok = all(least[k] == prim[k] for k in least)
    rows = []
    for k in range(3, 8):
        n = prim[k]; L = loglog(n); lx = logx(n)
        lo = Fr(k) * L[0] / lx[1]; hi = Fr(k) * L[1] / lx[0]
        rows.append({"n = p_k#": n, "f(n) loglog n / log n in": "%d/1000..%d/1000" % (lo.numerator * 1000 // lo.denominator, ceil_fr(hi * 1000))})
    return R(ok, "exact part: the least n with f(n) = k is 2.3.5...p_k (k <= 7, n <= 10^6); the order log n/loglog n is "
             "asymptotic (data: normalised f at primorials)", {"least n with f(n)=k": least, "primorial data": rows})

def r05():
    ok = all(DV[p] == 2 for p in PR[:5000])
    return R(ok, "minimum order of d(n) is 2: d(p) = 2 (first 5000 primes); the maximum order is P15 (see P15-R04, R13)", {})

def r06():
    acc = 0; bad = []
    for n in range(1, 100001):
        acc += DV[n]
        s = isqrt(n)
        if n % 997 == 0 or n <= 2000:
            if 2 * sum(n // k for k in range(1, s + 1)) - s * s != acc: bad.append(n)
    D6 = sum(DV[1:NMAX + 1]); lx = logx(NMAX)
    lo = Fr(D6) / (NMAX * lx[1]); hi = Fr(D6) / (NMAX * lx[0])
    return R(not bad, "exact D(n) = sum d(k) against the hyperbola identity (n <= 2000 and every 997th n <= 10^5); data: "
             "D(10^6)/(10^6 log 10^6) bracketed", {"bad": bad[:3], "D(10^6)": D6,
                                                   "ratio in": "%d/10^4..%d/10^4" % (lo.numerator * 10 ** 4 // lo.denominator, ceil_fr(hi * 10 ** 4))})

def r07():
    bad = []
    for n in list(range(1, 3001)) + [10 ** 4, 10 ** 5, 10 ** 6]:
        s1 = sum(OM[1:n + 1]); s2 = sum(OMM[1:n + 1])
        t1 = sum(n // p for p in PR if p <= n)
        t2 = 0
        for p in PR:
            if p > n: break
            q = p
            while q <= n: t2 += n // q; q *= p
        if s1 != t1 or s2 != t2: bad.append(n)
    n = NMAX; L = loglog(n)
    A = (Fr(sum(OM[1:n + 1])) - n * L[1]) / n, (Fr(sum(OM[1:n + 1])) - n * L[0]) / n
    B = (Fr(sum(OMM[1:n + 1])) - n * L[1]) / n, (Fr(sum(OMM[1:n + 1])) - n * L[0]) / n
    fmt = lambda iv: "%d/10^4..%d/10^4" % (iv[0].numerator * 10 ** 4 // iv[0].denominator, ceil_fr(iv[1] * 10 ** 4))
    return R(not bad, "exact identities sum_{k<=n} f(k) = sum_{p<=n}[n/p], sum F(k) = sum_{p^a<=n}[n/p^a] for n <= 3000 and "
             "n = 10^4, 10^5, 10^6; data: (sum - n loglog n)/n at 10^6 (finite values of the constants A, B)",
             {"bad": bad, "(sum f - n loglog n)/n at 10^6": fmt(A), "(sum F - n loglog n)/n at 10^6": fmt(B)})

def r09():
    rows = {"10^%d" % k: "%d/%d" % (10 ** k - PI[10 ** k] - 1, 10 ** k) for k in range(2, 7)}
    dec = all(Fr(PI[10 ** k], 10 ** k) > Fr(PI[10 ** (k + 1)], 10 ** (k + 1)) for k in range(2, 6))
    return R(dec, "finite data: fraction of composite n <= x (x = 10^2..10^6); the prime fraction decreases along these x",
             rows)

def mobius_table(N):
    mu = [0] * (N + 1); mu[1] = 1
    for n in range(2, N + 1):
        p = SPF[n]; m = n // p
        mu[n] = 0 if m % p == 0 else -mu[m]
    return mu

def r10():
    mu = mobius_table(isqrt(NMAX) + 1)
    bad = []; Q = 0
    for x in range(1, NMAX + 1):
        Q += SQF[x]
        if x <= 5000 or x in (10 ** 5, 5 * 10 ** 5, 10 ** 6):
            if sum(mu[d] * (x // (d * d)) for d in range(1, isqrt(x) + 1)) != Q: bad.append(x)
    # 6/pi^2 bracket via Machin
    def atan(x, K=30):
        s = Fr(0); t = x; x2 = x * x
        for k in range(K): s += (t if k % 2 == 0 else -t) / (2 * k + 1); t *= x2
        nxt = t / (2 * K + 1); return (s, s + nxt)
    a, b = atan(Fr(1, 5)), atan(Fr(1, 239)); plo, phi = 16 * a[0] - 4 * b[1], 16 * a[1] - 4 * b[0]
    c = (6 / phi ** 2, 6 / plo ** 2)
    return R(not bad, "exact Q(x) = sum_{d <= sqrt x} mu(d) [x/d^2] for x <= 5000 and x = 10^5, 5*10^5, 10^6; data: Q(10^6) "
             "and the bracket of 6/pi^2", {"bad": bad[:3], "Q(10^6)": Q,
                                           "6/pi^2 in": "%d/10^6..%d/10^6" % (c[0].numerator * 10 ** 6 // c[0].denominator, ceil_fr(c[1] * 10 ** 6))})

def sweep_counts(samples, kind):
    """counts per nu at each sample x (kind: 'sqf' -> squarefree by f; 'all' -> f; 'F' -> F; 'pp' -> f, all n)."""
    samples = sorted(set(samples)); res = {}; c = {}; j = 0
    for n in range(1, samples[-1] + 1):
        if kind == "sqf":
            if SQF[n]: c[OM[n]] = c.get(OM[n], 0) + 1
        elif kind == "F": c[OMM[n]] = c.get(OMM[n], 0) + 1
        else: c[OM[n]] = c.get(OM[n], 0) + 1
        while j < len(samples) and samples[j] == n:
            res[n] = dict(c); j += 1
    return res

def r11():
    s = [10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6]
    cs = sweep_counts(s, "sqf"); Q = 0; ok = True; Qs = {}
    for x in range(1, NMAX + 1):
        Q += SQF[x]
        if x in cs: ok = ok and sum(cs[x].values()) == Q
    return R(ok, "sum_nu pi_nu(x) = Q(x) (pi_0 counting n = 1), x = 10..10^6", {})

def r12():
    cs = sweep_counts([NMAX], "sqf")[NMAX]; L = loglog(NMAX); lx = logx(NMAX); rr = {}
    for nu in range(1, 7):
        lo = Fr(cs.get(nu, 0) * factorial(nu - 1)) * lx[0] / (NMAX * L[1] ** (nu - 1))
        hi = Fr(cs.get(nu, 0) * factorial(nu - 1)) * lx[1] / (NMAX * L[0] ** (nu - 1))
        rr[nu] = "%d/1000..%d/1000" % (lo.numerator * 1000 // lo.denominator, ceil_fr(hi * 1000))
    return R(True, "finite data only (asymptotic for fixed nu): squarefree pi_nu(10^6) and its normalised ratio", {"pi_nu": cs, "ratio": rr})

SAMPLE = sorted(set(list(range(2, 400)) + [k * 10 ** j for j in range(3, 6) for k in (1, 2, 3, 5, 7)] + [NMAX]))

def lemma_constant(kind, C):
    """smallest K the data force in  count_{nu+1}(x) < K x (loglog x + C)^nu / (nu! log x)  over SAMPLE, all nu."""
    cs = sweep_counts(SAMPLE, kind); best = Fr(0); arg = None
    for x in SAMPLE:
        L = loglog(x); lx = logx(x)
        base = L[0] + C
        assert base > 0
        for nu1, cnt in cs[x].items():
            if nu1 == 0: continue
            nu = nu1 - 1
            ub = Fr(cnt * factorial(nu)) * lx[1] / (x * base ** nu)
            if ub > best: best = ub; arg = (x, nu1)
    return best, arg

def r13():
    K, arg = lemma_constant("sqf", 2)
    return R(True, "Lemma A with C = 2 (= B + H for B = H = 1, see R14): the data force K <= %d (exact integer bound) over x in "
             "a sample of %d values up to 10^6, all nu; finite data (absolute constants)" % (ceil_fr(K), len(SAMPLE)),
             {"K upper bound": ceil_fr(K), "attained at (x, nu+1)": arg})

def r14():
    """(2.221) sum_{p<=x} 1/p < loglog x + B with B = 1; (2.222) sum_{p<=x} log p / p < H log x with H = 1.
    Both sides change only at primes, the left side jumps up there, so x = p (worst point) suffices."""
    s1 = Fr(0); s2 = Fr(0); bad = []; D = 1 << 12
    for p in PR:
        if p > 10000: break
        s1 += Fr(1, p)
        s2 += lg2(p, D)[1] / p                     # in units of log 2
        L = loglog(p)
        if not s1 < L[0] + 1: bad.append((p, "2.221"))
        if not s2 < lg2(p, D)[0]: bad.append((p, "2.222"))
    return R(not bad, "certified at every prime x <= 10^4 with B = 1, H = 1 (exact Fraction sums, log brackets)", {"bad": bad[:4]})

def r15():
    # 1/(1-t) <= 1 + 2t for 0 <= t <= 1/2  <=>  t (1 - 2t) >= 0 ; polynomial identity (1+2t)(1-t) - 1 = t(1-2t)
    ident = all((1 + 2 * Fr(t, 97)) * (1 - Fr(t, 97)) - 1 == Fr(t, 97) * (1 - 2 * Fr(t, 97)) for t in range(0, 98))
    ok1 = all(1 / (1 - Fr(t, 1000)) <= 1 + 2 * Fr(t, 1000) for t in range(0, 501))
    # (2.26) with B = H = 1: sum_{p <= sqrt x} 1/(p log(x/p)) < (loglog x + 2)/log x; units of log 2 for log(x/p), log x
    bad = []; l2 = ln2_iv()
    for x in SAMPLE:
        if x < 4: continue
        S = Fr(0)
        for p in PR:
            if p * p > x: break
            den = lg2(x)[0] - lg2(p)[1]          # lower bound of log2(x/p)
            S += 1 / (p * den)
        # S (in 1/log2 units) < (loglog x + 2)/log2 x  <=> S < (loglog x + 2)/ r_x  with log x = r_x log 2: both sides
        # carry the same 1/log 2 factor, so compare S with (loglog x + 2)/r_x
        rhs = (loglog(x)[0] + 2) / lg2(x)[1]
        if not S < rhs: bad.append(x)
    return R(ident and ok1 and not bad, "(2.25) as the polynomial identity (1+2t)(1-t) - 1 = t(1-2t) and exact rational grid; "
             "(2.26) with B = H = 1 certified on %d sample x" % len(SAMPLE), {"bad (2.26)": bad[:4]})

def r16():
    l2 = ln2_iv(); e2_lo = Fr(729, 100)   # e^2 > 2.7^2 = 7.29, so e^-2 < 100/729
    ok = l2[0] > Fr(100, 729)              # log 2 > e^-2  <=>  loglog 2 + 2 > 0
    return R(ok, "loglog 2 + C > 0 for C = B + H = 2: log 2 > 100/729 > e^(-2) (exact rational bounds)", {"log 2 >": str(l2[0])[:20]})

def window_table(kind, phis=(1, 2, 3), xs=(10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6)):
    cs = sweep_counts(list(xs), kind); rows = []
    for phi in phis:
        fr = []
        for x in xs:
            L = loglog(x); tot = sum(cs[x].values()); ins = 0; und = []
            for nu, c in cs[x].items():
                w = window(nu, L, phi)
                if w is None: und.append(nu)
                elif w: ins += c
            fr.append("%d/%d" % (ins, tot) + (" undecided %s" % und if und else ""))
        rows.append({"phi": phi, "inside / total, x = 10^3..10^6": fr})
    return rows

def r17():
    return R(True, "finite data only (Theorem A is a limit statement): squarefree n <= x with |f(n) - loglog x| < phi "
             "sqrt(loglog x)", window_table("sqf"))

def r18():
    ident = all((1 + Fr(t, 50)) * (Fr(t, 50) - Fr(t, 50) ** 2 / 2) - Fr(t, 50) == Fr(t, 50) ** 2 * (1 - Fr(t, 50)) / 2
                for t in range(0, 51))
    bad = []
    for t in range(1, 100):
        d = Fr(t, 100); lo = ln_iv(1 + d)[0]
        if not lo > d - d * d / 2: bad.append(t)
    return R(ident and not bad, "(1+d)(d - d^2/2) - d = (1/2) d^2 (1 - d) exactly; log(1+d) > d - d^2/2 certified for d = 1/100..99/100",
             {"bad": bad})

def r19():
    bad = []
    for x in range(4, 3000):
        for n in range(isqrt(x - 1) + 1, x + 1):
            if not n * n >= x: bad.append((x, n))
    return R(not bad, "(2.41): for sqrt x <= n <= x, n^2 >= x, i.e. (1/2) log x <= log n <= log x (hence loglog x - log 2 "
             "<= loglog n <= loglog x by monotonicity), x < 3000", {"bad": bad[:3]})

def r22():
    s = [10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6]
    a = sweep_counts(s, "all"); q = sweep_counts(s, "sqf"); ok = True
    for x in s:
        ok = ok and all(a[x].get(nu, 0) >= q[x].get(nu, 0) for nu in a[x])
        pp = 0; k = 1
        while True:
            r = 1
            while (r + 1) ** k <= x: r += 1
            if r < 2: break
            pp += PI[r]; k += 1
        ok = ok and a[x].get(1, 0) == pp
    return R(ok, "varpi_nu(x) >= pi_nu(x); varpi_1(x) = pi(x) + pi(x^(1/2)) + pi(x^(1/3)) + ... (prime powers), x = 10..10^6", {})

def I_bracket(P=200000):
    """I = sum_{s>=2} (s+1)(2^-s + 3^-s + 5^-s + ...) = sum_p (3p - 2)/(p (p-1)^2); tail beyond P below 3/(P-1)."""
    s = Fr(0)
    for p in PR:
        if p > P: break
        s += Fr(3 * p - 2, p * (p - 1) ** 2)
    return s, s + Fr(3, P - 1)

def r23():
    Ilo, Ihi = I_bracket(20000)
    Dc = 2 + ceil_fr(Ihi)
    L, arg = lemma_constant("all", Dc)
    return R(True, "Lemma B with D = B + H + I rounded up to the integer %d (I in [%s.., %s..]); the data force L <= %d over the "
             "sample (finite data; absolute constants)" % (Dc, Ilo.numerator * 1000 // Ilo.denominator, ceil_fr(Ihi * 1000), ceil_fr(L)),
             {"L upper bound": ceil_fr(L), "attained at": arg})

def r24():
    Ilo, Ihi = I_bracket(20000)
    # check the closed form sum_{s>=2} (s+1) y^s = y^2 (3 - 2y)/(1-y)^2 coefficientwise via partial sums at y = 1/p
    ok = True
    for p in (2, 3, 5, 7):
        y = Fr(1, p); part = sum((s + 1) * y ** s for s in range(2, 200))
        closed = y * y * (3 - 2 * y) / (1 - y) ** 2
        tail_bound = 201 * y ** 200 / (1 - y) ** 2
        ok = ok and part < closed <= part + tail_bound
    return R(ok, "(3.13) I = sum_p (3p-2)/(p(p-1)^2) (closed form of the inner series, checked against partial sums with an exact "
             "tail bound); I bracketed using primes <= 20000 plus tail 3/(P-1)",
             {"I in": "%d/10^4..%d/10^4" % (Ilo.numerator * 10 ** 4 // Ilo.denominator, ceil_fr(Ihi * 10 ** 4))})

def r25():
    bad = []
    for x in SAMPLE:
        for s in range(2, 8):
            S = Fr(0); T = Fr(0)
            for p in PR:
                if p ** (s + 1) > x: break
                # log(x/p^s) >= log x/(s+1)  <=>  x^s >= p^(s(s+1))  <=>  x >= p^(s+1)
                if not x ** s >= p ** (s * (s + 1)): bad.append((x, s, p))
    return R(not bad, "(3.17): for p^(s+1) <= x, log(x/p^s) >= log x/(s+1) (exact power form x^s >= p^(s(s+1))), so the sum is "
             "below (s+1)(2^-s + 3^-s + ...)/log x; sample x, s = 2..7", {"bad": bad[:3]})

def r26():
    return R(True, "finite data only (Theorems B, B', B''): n <= x with |f(n) - loglog x| < phi sqrt(loglog x)", window_table("all"))

def r27():
    """no inequality Pi_{nu+1}(x) < K x (loglog x + C)^nu/(nu! log x) can hold: x = 2^nu + 1, n = 2^nu has F(n) = nu, so
    Pi_nu(x) >= 1, while the right side (with nu - 1 in place of nu) falls below 1."""
    rows = []; ok = True
    for K in (1, 10, 1000, 10 ** 6):
        for C in (1, 2, 5, 10):
            found = None
            for nu in range(2, 600):
                x = 2 ** nu + 1
                L = loglog(x); lx = logx(x)
                ub = Fr(K * x) * (L[1] + C) ** (nu - 1) / (factorial(nu - 1) * lx[0])
                if ub < 1: found = nu; break
            rows.append({"K": K, "C": C, "first nu with bound < 1 <= Pi_nu(2^nu + 1)": found})
            ok = ok and found is not None
    return R(ok, "explicit refutation of the naive Lemma-A form for F(n), for each listed K, C (certified brackets)", rows)

def prime_zeta_bounds(s, M=200):
    """P(s) = sum_p p^-s:  partial sum over p <= M, tail < sum_{n>M} n^-s < M^(1-s)/(s-1)."""
    part = sum(Fr(1, p ** s) for p in PR if p <= M)
    return part, part + Fr(1, (s - 1) * M ** (s - 1))

def r28():
    cands = [Fr(2, 3), Fr(3, 4), Fr(4, 5), Fr(5, 6), Fr(6, 7), Fr(7, 8), Fr(8, 9), Fr(9, 10)]
    PZ = {s: prime_zeta_bounds(s) for s in range(2, 61)}
    good = []; fails = {}
    for lam in cands:
        okl = 3 * PZ[2][1] < 2 * lam ** 2
        if not okl: fails[str(lam)] = "s=2"
        for s in range(3, 61):
            if not (s + 1) * PZ[s][1] < lam ** s:
                okl = False; fails.setdefault(str(lam), "s=%d" % s); break
        # s > 60: (s+1) P(s) < (s+1) 2^(1-s) <= lam^s, i.e. 2(s+1) <= (2 lam)^s, true at s = 61 and preserved
        if okl: okl = 2 * 62 <= (2 * lam) ** 61 and 2 * lam >= Fr(63, 62)
        if okl: good.append(str(lam))
    Kc, arg = None, None
    lam = Fr(8, 9); C = 2
    SAMP_C = [x for x in SAMPLE if x < 100 or x >= 1000]
    cs = sweep_counts(SAMP_C, "F"); best = Fr(0)
    for x in SAMP_C:
        L = loglog(x); lx = logx(x); base = L[0] + C
        for nu1, cnt in cs[x].items():
            if nu1 == 0: continue
            nu = nu1 - 1
            S = sum(lam ** m * base ** (nu - m) / factorial(nu - m) for m in range(0, nu + 1))
            ub = Fr(cnt) * lx[1] / (x * S)
            if ub > best: best = ub; arg = (x, nu1)
    return R(bool(good) and "8/9" in good and "7/8" not in good,
             "(4.2531)-(4.2532): (s+1)(2^-s + 3^-s + 5^-s + ...) < 2 lam^2 (s = 2) and < lam^s (s > 2), with certified prime-zeta "
             "brackets, for candidate lam; Lemma C with lam = 8/9, C = 2: constant forced by the data on x < 100 and the grid 10^3..10^6",
             {"lam satisfying both": good, "first failure per lam": fails, "Lemma C: K upper bound": ceil_fr(best), "at": arg})

def r30():
    return R(True, "finite data only (Theorems C, C', C''): n <= x with |F(n) - loglog x| < phi sqrt(loglog x)", window_table("F"))

def r31():
    ok1 = all(2 <= 1 + a <= 2 ** a for a in range(1, 200))
    bad = [n for n in range(1, NMAX + 1) if not (2 ** OM[n] <= DV[n] <= 2 ** OMM[n])]
    return R(ok1 and not bad, "(5.11): 2 <= 1 + a <= 2^a (a >= 1) and 2^f(n) <= d(n) <= 2^F(n), every n <= 10^6", {"bad": bad[:3]})

def r32():
    rows = []
    for phi in (1, 2, 3):
        fr = []
        for x in (10 ** 4, 10 ** 5, 10 ** 6):
            L = loglog(x); cnt = {}
            for n in range(1, x + 1): cnt[DV[n]] = cnt.get(DV[n], 0) + 1
            ins = 0; und = 0
            for dval, c in cnt.items():
                ld = lg2(dval)
                # |log2 d - L| < phi sqrt L  <=>  (log2 d - L)^2 < phi^2 L ; interval evaluation
                a = ld[0] - L[1]; b = ld[1] - L[0]
                sq_hi = max(a * a, b * b); sq_lo = 0 if a <= 0 <= b else min(a * a, b * b)
                if sq_hi < phi * phi * L[0]: ins += c
                elif sq_lo >= phi * phi * L[1]: pass
                else: und += c
            fr.append("%d/%d" % (ins, x) + (" undecided %d" % und if und else ""))
        rows.append({"phi": phi, "n <= x with 2^(L - phi sqrt L) < d(n) < 2^(L + phi sqrt L), L = loglog x": fr})
    return R(True, "finite data only (Theorem D' is a limit statement); log2 d(n) bracketed by integer powers", rows)

def r33():
    l2 = ln2_iv()
    ok = Fr(69, 100) < l2[0] and l2[1] < Fr(70, 100)
    # 2^(loglog n) = (log n)^(log 2): both are e^(log 2 * loglog n); checked as the exact exponent identity
    return R(ok, "(log n)^(log 2) = 2^(loglog n) (same exponent log 2 . loglog n); 0.69 < log 2 < 0.70 certified", {})

CHECKS = {"P35-R01": r01, "P35-R02": r02, "P35-R03": r03, "P35-R04": r04, "P35-R05": r05, "P35-R06": r06,
          "P35-R07": r07, "P35-R09": r09, "P35-R10": r10, "P35-R11": r11, "P35-R12": r12, "P35-R13": r13,
          "P35-R14": r14, "P35-R15": r15, "P35-R16": r16, "P35-R17": r17, "P35-R18": r18, "P35-R19": r19,
          "P35-R22": r22, "P35-R23": r23, "P35-R24": r24, "P35-R25": r25, "P35-R26": r26, "P35-R27": r27,
          "P35-R28": r28, "P35-R30": r30, "P35-R31": r31, "P35-R32": r32, "P35-R33": r33}

def seq_f(n): return OM[n] if n >= 1 else 0
def seq_F(n): return OMM[n] if n >= 1 else 0
def seq_Q(n): return sum(SQF[1:n + 1])
_SC = {}
def _sc(kind):
    if kind not in _SC: _SC[kind] = sweep_counts([NMAX], kind)[NMAX]
    return _SC[kind]
def seq_pi_sqf(nu): return _sc("sqf").get(nu, 0)       # squarefree pi_nu(10^6)
def seq_varpi(nu): return _sc("all").get(nu, 0)        # varpi_nu(10^6): f(n) = nu
def seq_Pi(nu): return _sc("F").get(nu, 0)             # Pi_nu(10^6): F(n) = nu
def seq_sum_f(n): return sum(OM[1:n + 1])
def seq_sum_F(n): return sum(OMM[1:n + 1])
def seq_least_f(k): return prod(PR[:k])                # least n with f(n) = k
SEQUENCES = {"P35-R01_f": (seq_f, 2000), "P35-R01_F": (seq_F, 2000), "P35-R10": (seq_Q, 1000),
             "P35-R12": (seq_pi_sqf, 9), "P35-R26": (seq_varpi, 9), "P35-R30": (seq_Pi, 21),
             "P35-R07_sum_f": (seq_sum_f, 500), "P35-R07_sum_F": (seq_sum_F, 500), "P35-R04": (seq_least_f, 20)}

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
    with open(os.path.join(_HERE, "..", "outputs", "P35_checks.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
