# P15  Ramanujan, "Highly composite numbers", Proc. London Math. Soc. (2) XIV (1915) 347-409;
#      1927 Collected Papers pp. 78-128.  Exact-integer algorithms for every catalogued result.
#
# Rules kept: no floating point anywhere; no rounding / truncation / normalization of values;
# no Garner / mixed radix / CRT; no Fermat inverses; stdlib only.
#
# How logarithms are handled without floats:
#   * log2(n) for an integer n is bracketed EXACTLY by k/D <= log2(n) < (k+1)/D with
#     k = bitlength(n^D) - 1, i.e. 2^k <= n^D < 2^(k+1)  (a comparison of integer powers).
#     Every inequality of the paper that is homogeneous in logarithms is decided with these
#     brackets in units of log 2 (the factor log 2 cancels), with exact Fraction interval
#     arithmetic; if a bracket is too wide to decide, D is enlarged.
#   * where a bare log is needed (non-homogeneous inequalities, printed decimals), ln is
#     bracketed by the atanh series 2*sum y^(2k+1)/(2k+1) cut at a declared order K plus the
#     exact geometric remainder bound - both endpoints are exact rationals.
import json, sys, os, random
from fractions import Fraction as Fr
from math import isqrt, gcd, prod, factorial

_HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------- primes
def sieve(n):
    s = bytearray([1]) * (n + 1); s[0] = s[1] = 0
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return s

SIEVE_N = 10 ** 6
ISP = sieve(SIEVE_N)
PR = [i for i in range(SIEVE_N + 1) if ISP[i]]
PIDX = {p: i for i, p in enumerate(PR[:2000])}

def pi_count_table(n):
    t = [0] * (n + 1); c = 0
    for i in range(n + 1):
        if ISP[i]: c += 1
        t[i] = c
    return t
PI = pi_count_table(SIEVE_N)

def primorial_upto(x):
    r = 1
    for p in PR:
        if p > x: break
        r *= p
    return r

def spf_table(n):
    spf = list(range(n + 1))
    for i in range(2, isqrt(n) + 1):
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j: spf[j] = i
    return spf

D_N = 10 ** 6
_SPF = None
def SPF():
    global _SPF
    if _SPF is None: _SPF = spf_table(D_N)
    return _SPF

_DT = None
def dtab():
    """d(n) for n <= D_N, multiplicatively from the smallest-prime-factor table."""
    global _DT
    if _DT is None:
        spf = SPF(); d = [0] * (D_N + 1); d[1] = 1
        for n in range(2, D_N + 1):
            p = spf[n]; m = n; e = 0
            while m % p == 0: m //= p; e += 1
            d[n] = d[m] * (e + 1)
        _DT = d
    return _DT

def factor(n):
    """prime factorisation (dict) by trial division (used only on smooth numbers / small n)."""
    f = {}
    for p in PR:
        if p * p > n: break
        while n % p == 0: f[p] = f.get(p, 0) + 1; n //= p
    if n > 1: f[n] = f.get(n, 0) + 1
    return f

def dcount(n):
    r = 1
    for e in factor(n).values(): r *= e + 1
    return r

def d_ex(ex):
    r = 1
    for e in ex: r *= e + 1
    return r

def flog(n, b):
    """[log n / log b] = largest k with b^k <= n (n >= 1, b >= 2), exact."""
    k = 0; t = b
    while t <= n: k += 1; t *= b
    return k

def iroot(n, k):
    """largest m with m^k <= n."""
    if n < 2: return n
    lo, hi = 1, 1 << (n.bit_length() // k + 1)
    while lo < hi:
        m = (lo + hi + 1) // 2
        if m ** k <= n: lo = m
        else: hi = m - 1
    return lo

def floor_pow_frac(num, den, u, v):
    """largest integer m with m <= (num/den)^(u/v), i.e. m^v * den^u <= num^u."""
    A, B = num ** u, den ** u
    m = iroot(A // B, v)
    while (m + 1) ** v * B <= A: m += 1
    while m > 0 and m ** v * B > A: m -= 1
    return m

# --------------------------------------------------- Hardy-Ramanujan numbers and the HCN list
HR_LIMIT = 10 ** 18
def hr_numbers(lim=HR_LIMIT):
    """all N <= lim of the form 2^a2 3^a3 ... p^ap with a2 >= a3 >= ... >= ap >= 1 (and N = 1)."""
    out = [(1, ())]
    def gen(i, maxe, cur, ex):
        p = PR[i]; c = cur
        for e in range(1, maxe + 1):
            c *= p
            if c > lim: break
            ex.append(e); out.append((c, tuple(ex))); gen(i + 1, e, c, ex); ex.pop()
    gen(0, 80, 1, [])
    out.sort()
    return out

HR = hr_numbers()
def hcn_from_hr(hr):
    best = 0; H = []
    for n, ex in hr:
        dd = d_ex(ex)
        if dd > best: best = dd; H.append((n, ex, dd))
    return H
HCN = hcn_from_hr(HR)                      # every HCN <= 10^18 (156 numbers, N = 1 included)
HCN_SET = {h[0] for h in HCN}

def a_of(ex, p):
    i = PIDX[p]
    return ex[i] if i < len(ex) else 0

def nth_after(p, k):
    return PR[PIDX[p] + k]

# ------------------------------------------------------------------ exact log brackets
_LG = {}
def lg(n, D):
    """(lo, hi) with lo <= log2(n) <= hi, lo = k/D, hi = (k+1)/D, k = bitlength(n^D) - 1."""
    key = (n, D)
    r = _LG.get(key)
    if r is None:
        if n == 1: r = (Fr(0), Fr(0))
        elif n & (n - 1) == 0:
            e = n.bit_length() - 1; r = (Fr(e), Fr(e))
        else:
            k = (n ** D).bit_length() - 1; r = (Fr(k, D), Fr(k + 1, D))
        _LG[key] = r
    return r

class Iv:
    """closed interval [lo, hi] of exact rationals."""
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi=None):
        self.lo = lo if isinstance(lo, Fr) else Fr(lo)
        self.hi = self.lo if hi is None else (hi if isinstance(hi, Fr) else Fr(hi))
    @staticmethod
    def c(x): return x if isinstance(x, Iv) else Iv(x)
    def __add__(a, b): b = Iv.c(b); return Iv(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __sub__(a, b): b = Iv.c(b); return Iv(a.lo - b.hi, a.hi - b.lo)
    def __rsub__(a, b): return Iv.c(b) - a
    def __neg__(a): return Iv(-a.hi, -a.lo)
    def __mul__(a, b):
        b = Iv.c(b)
        if a.lo >= 0 and b.lo >= 0: return Iv(a.lo * b.lo, a.hi * b.hi)
        ps = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
        return Iv(min(ps), max(ps))
    __rmul__ = __mul__
    def sq(a):
        if a.lo >= 0: return Iv(a.lo * a.lo, a.hi * a.hi)
        if a.hi <= 0: return Iv(a.hi * a.hi, a.lo * a.lo)
        return Iv(0, max(a.lo * a.lo, a.hi * a.hi))
    def inv(a):
        assert a.lo > 0 or a.hi < 0
        return Iv(1 / a.hi, 1 / a.lo)
    def __truediv__(a, b): return a * Iv.c(b).inv()
    def __repr__(a): return "[%s, %s]" % (a.lo, a.hi)

def LT(a, b):
    """certified a < b: True / False / None (undecided at this precision)."""
    a, b = Iv.c(a), Iv.c(b)
    if a.hi < b.lo: return True
    if a.lo >= b.hi: return False
    return None

def LE(a, b):
    a, b = Iv.c(a), Iv.c(b)
    if a.hi <= b.lo: return True
    if a.lo > b.hi: return False
    return None

def lt_2sqrt(Dv, P):
    """certified Dv < 2*sqrt(P) for an interval P >= 0."""
    Dv, P = Iv.c(Dv), Iv.c(P)
    if Dv.hi < 0: return True
    if Dv.lo >= 0: return LT(Dv.sq(), 4 * P)
    if Dv.hi * Dv.hi < 4 * P.lo: return True
    return None

def L(n, D):  # log n in units of log 2, as an interval
    lo, hi = lg(n, D); return Iv(lo, hi)

DLIST = (1 << 10, 1 << 14, 1 << 18, 1 << 21)
def decide(fn):
    """run fn(D) with growing D until it returns True/False."""
    for D in DLIST:
        r = fn(D)
        if r is not None: return r, D
    return None, DLIST[-1]

# atanh-series brackets of natural logarithms (used where log 2 does not cancel)
_LN2 = {}
def ln2_iv(K=40):
    r = _LN2.get(K)
    if r is None:
        y = Fr(1, 3); y2 = y * y; s = Fr(0); t = y
        for k in range(K): s += t / (2 * k + 1); t *= y2
        r = Iv(2 * s, 2 * (s + t / ((2 * K + 1) * (1 - y2)))); _LN2[K] = r
    return r

_LNC = {}
def ln_iv(r, K=40):
    r = Fr(r); key = (r, K)
    v = _LNC.get(key)
    if v is not None: return v
    assert r > 0
    m = 0; s0 = r
    while s0 >= 2: s0 /= 2; m += 1
    while s0 < 1: s0 *= 2; m -= 1
    y = (s0 - 1) / (s0 + 1); y2 = y * y; s = Fr(0); t = y
    for k in range(K): s += t / (2 * k + 1); t *= y2
    part = Iv(2 * s, 2 * (s + t / ((2 * K + 1) * (1 - y2))))
    v = m * ln2_iv(K) + part
    _LNC[key] = v
    return v

def pi_iv(K=40):
    """pi = 16 atan(1/5) - 4 atan(1/239); alternating-series brackets."""
    def atan_iv(x, K):
        s = Fr(0); t = x; x2 = x * x
        for k in range(K):
            s += (t if k % 2 == 0 else -t) / (2 * k + 1); t *= x2
        nxt = t / (2 * K + 1)
        return Iv(min(s, s + (nxt if K % 2 == 0 else -nxt)), max(s, s + (nxt if K % 2 == 0 else -nxt)))
    return 16 * atan_iv(Fr(1, 5), K) - 4 * atan_iv(Fr(1, 239), K)

def gamma_iv(n=200, K=40):
    """Euler's constant: H_n - ln n - 1/(2n) < gamma < H_n - ln n - 1/(2n) + 1/(12 n^2)."""
    H = sum(Fr(1, k) for k in range(1, n + 1))
    base = H - ln_iv(n, K) - Fr(1, 2 * n)
    return Iv(base.lo, base.hi + Fr(1, 12 * n * n))

def in_printed(iv, s, mode="trunc"):
    """does the certified interval iv lie in the set of reals that the printed decimal string s
    represents?  trunc: [s, s+ulp);  round: [s-ulp/2, s+ulp/2)."""
    ip, fp = s.split(".")
    ulp = Fr(1, 10 ** len(fp)); v = Fr(int(ip + fp), 10 ** len(fp))
    lo, hi = (v, v + ulp) if mode == "trunc" else (v - ulp / 2, v + ulp / 2)
    if iv.lo >= lo and iv.hi < hi: return True
    if iv.hi < lo or iv.lo >= hi: return False
    return None

def R(holds, tested, detail):
    return {"holds": bool(holds), "tested": tested, "detail": detail}

def hcn_main():
    return [h for h in HCN if h[0] > 1]

# ============================================================================ section 1-5
def r01():
    """Dirichlet: sum_{n<=N} d(n) = N log N + (2g-1)N + O(sqrt N). Exact core: D(N) = sum [N/k]
    and Dirichlet's hyperbola identity D(N) = 2 sum_{k<=s}[N/k] - s^2, s=[sqrt N]."""
    d = dtab(); acc = 0; bad = []
    for N in range(1, 200001):
        acc += d[N]
        s = isqrt(N)
        hyp = 2 * sum(N // k for k in range(1, s + 1)) - s * s
        if hyp != acc: bad.append(N)
        if N <= 3000 and sum(N // k for k in range(1, N + 1)) != acc: bad.append(-N)
    return R(not bad, "N <= 200000 (direct sum of d(n) from sieve; hyperbola formula; sum [N/k] for N<=3000)",
             {"mismatches": bad[:10]})

def r03():
    d = dtab()
    bad = [n for n in range(1, D_N + 1) if d[n] * d[n] >= 4 * n]
    badh = [h[0] for h in HCN if h[2] * h[2] >= 4 * h[0]]
    return R(not bad and not badh, "every n <= 10^6 (sieve) and every HCN <= 10^18; since every N lies between "
             "consecutive HCN H <= N < H' with d(N) <= d(H), the HCN check covers all N <= 10^18",
             {"violations": bad[:5] + badh[:5], "form": "d(N)^2 < 4N"})

def r04():
    out = {}; ok = True
    for k in (2, 3):
        bound = 0
        for j, (n, ex, dd) in enumerate(HCN):
            if dd ** k >= n:
                nxt = HCN[j + 1][0] - 1 if j + 1 < len(HCN) else HR_LIMIT
                bound = max(bound, min(nxt, dd ** k))
        last = HCN[-1]
        out["delta=1/%d" % k] = {"every N in (B, 10^18] has d(N)^%d < N; B" % k: bound}
        if bound >= HR_LIMIT: ok = False
    k = 4; viol = [h[0] for h in HCN if h[2] ** 4 >= h[0]]
    out["delta=1/4"] = "largest HCN <= 10^18 with d^4 >= N is %d (the finite set of exceptions extends past 10^18)" % viol[-1]
    return R(ok, "d(N) < N^delta for all large N: exact search over all N <= 10^18 via HCN dominance, delta = 1/2, 1/3",
             out)

def am_gm_check(ex_primes, D):
    """(3): d(N) <= ((1/n) log(p1...pn N))^n / (log p1 ... log pn) ; homogeneous of degree 0
    in log, so units of log 2 cancel.  Returns certified truth value."""
    n = len(ex_primes)
    S = Iv(0); P = Iv(1); dd = 1
    for p, a in ex_primes:
        lp = L(p, D); S = S + (1 + a) * lp; P = P * lp; dd *= 1 + a
    rhs = Iv(1)
    for _ in range(n): rhs = rhs * (S * Fr(1, n))
    rhs = rhs / P
    if n == 1:
        return True  # equality d = 1 + a exactly (bound collapses to (1+a) log p / log p)
    return LT(dd, rhs)

def r05():
    rnd = random.Random(15); cases = []
    for _ in range(300):
        k = rnd.randint(1, 5)
        ps = sorted(rnd.sample(PR[:40], k))
        cases.append([(p, rnd.randint(0, 40)) for p in ps])
    bad = []; maxD = 0
    for c in cases:
        r, D = decide(lambda D: am_gm_check(c, D)); maxD = max(maxD, D)
        if r is not True: bad.append(c)
    return R(not bad, "300 random N = p1^a1...pn^an (n<=5, p<=173, a<=40), certified exact brackets of log2",
             {"failures": bad[:3], "largest D used": maxD, "note": "equality iff n = 1"})

EXAMPLES = [  # reconstruction of (11),(12),(13): (primes, exponents, printed d(N), printed bound digits)
    ([2, 7], [72, 25], 1898, "1898.00000685"),
    ([2, 3], [568, 358], 204271, "204271.000000372"),
    ([2, 3, 5], [64, 40, 27], 74620, "74620.00412"),
]
def r06():
    det = []; ok = True
    for ps, es, dprint, bprint in EXAMPLES:
        n = len(ps); K = 60
        S = Iv(0); P = Iv(1)
        for p, a in zip(ps, es):
            S = S + (1 + a) * ln_iv(p, K); P = P * ln_iv(p, K)
        rhs = Iv(1)
        for _ in range(n): rhs = rhs * (S * Fr(1, n))
        rhs = rhs / P
        dd = d_ex(es)
        m = in_printed(rhs, bprint, "trunc")
        det.append({"N": "*".join("%d^%d" % (p, a) for p, a in zip(ps, es)), "d(N)": dd,
                    "printed d": dprint, "bound in printed digit range": m})
        ok = ok and dd == dprint and m is True
    return R(ok, "exact d(N); bound of (3) bracketed by atanh series (K=60) and compared with the printed digits "
             "(printed values are truncated decimals)", det)

def cf_of_log_ratio(a, b, steps):
    """continued fraction digits of log a / log b (a > b > 1 integers) by exact power comparisons:
    t = log A/log B with rational A, B; digit = max k with B^k <= A; then (A, B) -> (B, A/B^k)."""
    A, B = Fr(a), Fr(b); digs = []
    for _ in range(steps):
        k = 0; t = B
        while t <= A: k += 1; t *= B
        digs.append(k)
        R_ = A / B ** k
        if R_ == 1: break
        A, B = B, R_
    return digs

def r07():
    """(10): indices can be chosen with d(N) as close to the bound (3) as we please.  For two primes
    the gap is exactly bound - d(N) = (u log 2 - v log 3)^2 / (4 log 2 log 3), u = 1+a2, v = 1+a3;
    convergents u/v of log 3/log 2 drive it to 0."""
    digs = cf_of_log_ratio(3, 2, 9)
    h0, h1, k0, k1 = 1, digs[0], 0, 1
    conv = [(h1, k1)]
    for q in digs[1:]:
        h0, h1 = h1, q * h1 + h0; k0, k1 = k1, q * k1 + k0
        conv.append((h1, k1))
    rows = []; prev = None; ok = True
    for u, v in conv:
        if v < 2: continue
        # gap (in exact units): (u*log2 - v*log3)^2 / (4 log2 log3) = (u - v*r3)^2 / (4 r3) with r3 = log2 3
        def g(D):
            r3 = L(3, D); gap = (u - v * r3).sq() / (4 * r3)
            return gap
        gap = g(1 << 21)
        rows.append({"u/v": "%d/%d" % (u, v), "N": "2^%d*3^%d" % (u - 1, v - 1), "d(N)": u * v,
                     "gap bracket": [str(gap.lo), str(gap.hi)]})
        if prev is not None and not (gap.hi < prev.lo or gap.hi < 1): ok = False
        prev = gap
    return R(ok, "continued fraction of log3/log2 by exact power comparison; gaps (exact identity, brackets with D=2^21)",
             {"cf digits": digs, "rows": rows})

def r08():
    bad = []
    for n, ex, dd in hcn_main():
        c = [(PR[i], a) for i, a in enumerate(ex)]
        r, D = decide(lambda D: am_gm_check(c, D))
        if r is not True: bad.append(n)
    return R(not bad, "(14) for every HCN 2 <= N <= 10^18 (first n primes), certified", {"failures": bad})

def r09():
    """(16): int_2^x pi(t) phi'(t) dt = pi(x) phi(x) - sum_{p<=x} phi(p), checked as a FORMAL identity
    in the symbols phi(p), phi(x) (so it holds for every phi), and with phi(t)=t^2, t^3 numerically exact."""
    bad = []
    for x in range(2, 2001):
        ps = [p for p in PR if p <= x]; m = len(ps)
        lhs = {}
        def add(dct, key, c):
            dct[key] = dct.get(key, 0) + c
        for k in range(1, m):
            add(lhs, ps[k], k); add(lhs, ps[k - 1], -k)
        add(lhs, "x" if x != ps[-1] else ps[-1], m); add(lhs, ps[-1], -m)
        rhs = {}
        add(rhs, "x" if x != ps[-1] else ps[-1], m)
        for p in ps: add(rhs, p, -1)
        lhs = {k: v for k, v in lhs.items() if v}; rhs = {k: v for k, v in rhs.items() if v}
        if lhs != rhs: bad.append(x)
        if x <= 500:
            for e in (2, 3):
                I_ = sum(k * (ps[k] ** e - ps[k - 1] ** e) for k in range(1, m)) + m * (x ** e - ps[-1] ** e)
                if I_ != m * x ** e - sum(p ** e for p in ps): bad.append((x, e))
    return R(not bad, "formal identity for every integer x in [2,2000]; phi=t^2,t^3 exact for x<=500", {"bad": bad[:5]})

def r10():
    """(17) exponentiated: x^pi(x) / prod p = prod_k (p_{k+1}/p_k)^k * (x/p_m)^m  (exact rationals);
    (18) is the same Abel identity with phi = log log, covered by the formal check of (16)."""
    bad = []
    for x in range(2, 400):
        ps = [p for p in PR if p <= x]; m = len(ps)
        lhs = Fr(x ** m, prod(ps))
        rhs = Fr(1)
        for k in range(1, m): rhs *= Fr(ps[k], ps[k - 1]) ** k
        rhs *= Fr(x, ps[-1]) ** m
        if lhs != rhs: bad.append(x)
    return R(not bad, "integer x in [2,399], exact rational identity", {"bad": bad})

def r12():
    """(23): with N = p1^a1...pn^an (a's in any order) put N' = 2^b1 3^b2 ... with b the a's sorted
    descending: d(N) = d(N'), and theta(p_n) <= log N' <= log N, i.e. 2*3*...*p_n <= N' <= N."""
    spf = SPF(); bad = []
    for N in range(2, 300001):
        m = N; ex = []
        while m > 1:
            p = spf[m]; e = 0
            while m % p == 0: m //= p; e += 1
            ex.append(e)
        b = sorted(ex, reverse=True); n = len(b)
        Np = prod(PR[i] ** b[i] for i in range(n))
        if not (prod(PR[:n]) <= Np <= N and d_ex(b) == d_ex(ex)): bad.append(N)
    return R(not bad, "every N <= 300000", {"bad": bad[:5]})

def r13():
    rows = []
    L2 = ln2_iv(30)
    for n, ex, dd in HCN:
        if n < 10 ** 6 or len(rows) >= 12: continue
        # E(N) = (log2 d(N) - logN/loglogN) (loglogN)^2 / logN ; brackets with ln series
        lN = ln_iv(n, 30); llN = ln_iv(lN.lo, 30); llN = Iv(llN.lo, ln_iv(lN.hi, 30).hi)
        ld = ln_iv(dd, 30) / L2
        E = (ld - lN / llN) * llN.sq() / lN
        rows.append({"N": n, "E_lo_num/den": [E.lo.numerator * 1000 // E.lo.denominator, 1000],
                    "E_hi_num/den": [-((-E.hi.numerator * 1000) // E.hi.denominator), 1000]})
    return R(True, "finite data only (an O-term cannot be falsified on a finite range): normalised error term of (28) "
             "on HCN 10^6 <= N <= 10^18, given as integer brackets (thousandths, outward)", rows[:12])

def r15():
    bad = []
    for p in PR[:200]:
        N = primorial_upto(p)
        if dcount(N) != 2 ** PI[p]: bad.append(p)
    return R(not bad, "N = 2*3*5*...*p for the first 200 primes p", {"bad": bad})

# ============================================================================ section 6-7
def brute_hcn(limit):
    d = dtab(); best = 0; out = []
    for n in range(1, limit + 1):
        if d[n] > best: best = d[n]; out.append(n)
    return out

def r17():
    b = brute_hcn(D_N)
    g = [h[0] for h in HCN if h[0] <= D_N]
    return R(b == g, "brute-force divisor counts for n <= 10^6 versus the generated list", {"count <= 10^6": len(b)})

def r18():
    d = dtab(); hc = brute_hcn(D_N); hs = set(hc); bad = []
    for i, N in enumerate(hc[:-1]):
        Np = hc[i + 1]
        if max(d[N + 1:Np], default=0) > d[N]: bad.append(("between", N))
        # first N' > N with d(N') > d(N) must be an HCN (the next one)
        j = N + 1
        while d[j] <= d[N]: j += 1
        if j not in hs or j != Np: bad.append(("29", N))
    return R(not bad, "every HCN N < 10^6 with its successor; (29) read with strict d(N') > d(N) "
             "(with >= the statement fails at N=2, N'=3)", {"bad": bad[:5]})

def r19():
    d = dtab(); bad = [n for n in range(1, D_N // 2 + 1) if not d[n] < d[2 * n]]
    return R(not bad, "n <= 500000", {"bad": bad[:5]})

def r20():
    bad = [(HCN[i][0], HCN[i + 1][0]) for i in range(len(HCN) - 1) if HCN[i + 1][0] > 2 * HCN[i][0]]
    return R(not bad, "all consecutive HCN pairs <= 10^18 (x in [H_k, H_{k+1}) has an HCN in (x, 2x] iff H_{k+1} <= 2H_k)",
             {"bad": bad})

TABLE_ROWS = [  # surviving rows of the printed table (p. 88): dd(N), d(N) factorised, N factorised
    (56, (8640, {2: 6, 3: 3, 5: 1}), (3373164194400, {2: 5, 3: 4, 5: 2, 7: 2, 11: 1, 13: 1, 17: 1, 19: 1, 23: 1})),
    (33, (9216, {2: 10, 3: 2}), (4497552259200, {2: 7, 3: 3, 5: 2, 7: 2, 11: 1, 13: 1, 17: 1, 19: 1, 23: 1})),
    (72, (10080, {2: 5, 3: 2, 5: 1, 7: 1}), (6746328388800, {2: 6, 3: 4, 5: 2, 7: 2, 11: 1, 13: 1, 17: 1, 19: 1, 23: 1})),
]
def r21():
    det = []; ok = True
    idx = {h[0]: i for i, h in enumerate(HCN)}
    for dd_p, (d_p, dfac), (N_p, nfac) in TABLE_ROWS:
        okrow = (prod(p ** e for p, e in nfac.items()) == N_p and prod(p ** e for p, e in dfac.items()) == d_p
                 and N_p in HCN_SET and dcount(N_p) == d_p and dcount(d_p) == dd_p)
        det.append({"N": N_p, "HCN": N_p in HCN_SET, "d": dcount(N_p), "dd": dcount(d_p), "row ok": okrow})
        ok = ok and okrow
    last3 = [h[0] for h in HCN if h[0] <= 6746328388800][-3:]
    ok = ok and last3 == [r[2][0] for r in TABLE_ROWS]
    return R(ok, "the three rows that survive in the OCR (p. 88); they must be the last three HCN with d <= 10080",
             {"rows": det, "last three HCN <= 6746328388800": last3})

def r22():
    upto = [h for h in HCN if h[0] <= 6746328388800]
    n_with1 = len(upto); n_from2 = n_with1 - 1
    return R(n_from2 == 102, "count of HCN N with 2 <= N <= 6746328388800 (d(N) <= 10080) against the heading "
             "'A table of the first 102 highly composite numbers'",
             {"HCN in [1, 6746328388800]": n_with1, "HCN in [2, 6746328388800]": n_from2,
              "note": "the table body (p. 87) is missing from the OCR, so which entry is absent cannot be read here"})

# ============================================================================ section 8
def r23():
    hc = brute_hcn(D_N); bad = []
    for n in hc:
        f = factor(n); ps = sorted(f)
        if ps != PR[:len(ps)] or any(f[ps[i]] < f[ps[i + 1]] for i in range(len(ps) - 1)): bad.append(n)
    return R(not bad, "every HCN <= 10^6 found by brute force (independent of the generator); the generator for "
             "larger N relies on the swap lemma d(2^a 3^b..)=d(N), checked in R12", {"bad": bad})

def prime_ineq(pred, lo_p, hi_p=None):
    bad = []
    for i in range(2, len(PR) - 2):
        p1 = PR[i]
        if p1 < lo_p: continue
        if hi_p is not None and p1 > hi_p: break
        if PR[i + 2] > SIEVE_N: break
        if not pred(PR[i - 2], PR[i - 1], p1, PR[i + 1], PR[i + 2]): bad.append(p1)
    return bad

def r24():
    b1 = [p for i, p in enumerate(PR[:-1]) if not PR[i + 1] < p * p]
    b2 = [h[0] for h in hcn_main() if h[1][-1] > 2]
    ok3 = all(((1 + a) > 2 * (a - 1)) == (a < 3) for a in range(1, 100))
    return R(not b1 and not b2 and ok3, "P1 < p1^2 for all primes p1 < 10^6; a_{p1} <= 2 for every HCN <= 10^18; "
             "(1+a) > 2(a-1) <=> a < 3", {"bad primes": b1[:5], "bad HCN": b2})

def r25():
    b1 = prime_ineq(lambda pp, p_, p1, P1, P1_: pp ** 3 > P1, 5)
    b2 = [h[0] for h in hcn_main() if len(h[1]) >= 3 and h[1][-3] > 4]
    ok3 = all(((1 + a) > 2 * (a - 2)) == (a < 5) for a in range(1, 100))
    return R(not b1 and not b2 and ok3, "(p1'')^3 > P1 for 5 <= p1 < 10^6; a_{p1''} <= 4 for every HCN with p1 >= 5",
             {"bad primes": b1[:5], "bad HCN": b2})

def r26():
    held = [p1 for p1 in PR[2:30] if p1 <= 19 and PR[PIDX[p1] - 1] * p1 > PR[PIDX[p1] + 1] * PR[PIDX[p1] - 2]]
    fails_after = [p1 for p1 in PR[8:30] if not PR[PIDX[p1] - 1] * p1 > PR[PIDX[p1] + 1] * PR[PIDX[p1] - 2]]
    ok_frac = Fr(9, 4) < Fr(12, 5)
    hb = [h[0] for h in hcn_main() if 5 <= PR[len(h[1]) - 1] <= 19 and h[1][-1] != 1]
    ok = held == [5, 7, 11, 13, 17, 19] and ok_frac and not hb
    return R(ok, "p1 p1' > P1 p1'' for p1 in {5,...,19}; 9/4 < 12/5; a_{p1} = 1 for every HCN with 5 <= p1 <= 19",
             {"p1 where it holds (<=19)": held, "first p1 where it fails (not claimed)": fails_after[:3],
              "bad HCN": hb})

def r27():
    b1 = prime_ineq(lambda pp, p_, p1, P1, P1_: P1 * P1_ < p1 * p_ * pp, 11)
    ok_frac = Fr(27, 8) < 4
    hb = [h[0] for h in hcn_main() if PR[len(h[1]) - 1] >= 11 and h[1][-1] != 1]
    return R(not b1 and ok_frac and not hb, "P1 P1' < p1 p1' p1'' for primes 11 <= p1 < 10^6; 27/8 < 4; "
             "a_{p1} = 1 for every HCN with p1 >= 11", {"bad primes": b1[:5], "bad HCN": hb})

def r28():
    exc = [h[0] for h in hcn_main() if h[1][-1] != 1]
    ok2 = 15 < 18 and all((3 * (1 + a) > 4 * a) == (a < 3) for a in range(1, 50))
    return R(exc == [4, 36] and ok2 and 4 in HCN_SET and 36 in HCN_SET,
             "all HCN <= 10^18; N'=2^(a-1)*3*5 < 2^a*3^2 (15 < 18) and 3(1+a) > 4a <=> a < 3", {"exceptions": exc})

def r29():
    b = [p for i, p in enumerate(PR[:-1]) if PR[i + 1] > 2 * p]
    b3 = [x for x in range(1, SIEVE_N // 3) if PI[3 * x - 1] - PI[x] < 1]
    return R(not b and not b3, "P1 <= 2 p1 for all primes p1 < 10^6 (so P1 < p1^2 for p1 > 2 and log P1 - log p1 <= log 2); "
             "a prime in (x, 3x) for all integers 1 <= x < 333333", {"bad": b[:5], "bad 3x": b3[:5]})

# ============================================================================ section 9-15
def rows_of(ex):
    """second standard form: p_r = largest prime with exponent >= r, r = 1..a2."""
    return [PR[max(i for i, e in enumerate(ex) if e >= r)] for r in range(1, ex[0] + 1)]

def r30():
    bad = []
    for n, ex, dd in hcn_main():
        rs = rows_of(ex)
        if prod(primorial_upto(p) for p in rs) != n or any(rs[i] < rs[i + 1] for i in range(len(rs) - 1)) or len(rs) != ex[0]:
            bad.append(n)
    return R(not bad, "every HCN 2 <= N <= 10^18: N = prod_{r=1}^{a2} (2*3*...*p_r), p1 >= p2 >= ..., a2 rows", {"bad": bad})

def neighbourhood(ex, extra=2):
    k = len(ex) + extra
    return PR[:k]

def apply_change(n, ex, mul, div):
    """N' = N * mul / div with mul, div dicts prime->power; returns (N', exponent dict) or None."""
    f = {PR[i]: e for i, e in enumerate(ex)}
    for p, e in mul.items(): f[p] = f.get(p, 0) + e
    for p, e in div.items():
        f[p] = f.get(p, 0) - e
        if f[p] < 0: return None
    num = prod(p ** e for p, e in mul.items()); den = prod(p ** e for p, e in div.items())
    assert (n * num) % den == 0
    return n * num // den, d_ex([e for e in f.values()])

def r31():
    bad = []; cnt = 0
    for n, ex, dd in hcn_main():
        Q = neighbourhood(ex)
        for lam in Q:
            al = a_of(ex, lam)
            for nu in Q:
                if nu == lam: continue
                an = a_of(ex, nu); k = flog(nu, lam)
                printed = (1 + al) * (1 + an) > an * (1 + al + k)
                if an >= 1:
                    r = apply_change(n, ex, {lam: k} if k else {}, {nu: 1})
                    Np, dNp = r
                    direct = Np < n and dNp < dd
                    cnt += 1
                    if not (printed and direct): bad.append((n, lam, nu))
                elif not printed: bad.append((n, lam, nu))
    return R(not bad, "(50) on every HCN <= 10^18, all primes lam != nu up to two primes past p1; N' built and "
             "d(N') < d(N) confirmed directly", {"N' tested": cnt, "bad": bad[:5]})

def r32():
    bad = []; cnt = 0
    for n, ex, dd in hcn_main():
        Q = neighbourhood(ex)
        for lam in Q:
            al = a_of(ex, lam)
            for mu in Q:
                if mu == lam: continue
                am = a_of(ex, mu); k = flog(mu, lam)
                printed51 = (1 + al) * (1 + am) > (2 + am) * (al - k)
                printed52 = 1 + al < (2 + am) * flog(lam * mu, lam)
                if flog(lam * mu, lam) != 1 + k: bad.append(("flog", lam, mu))
                if al >= 1 + k:
                    Np, dNp = apply_change(n, ex, {mu: 1}, {lam: 1 + k}); cnt += 1
                    if not (Np < n and dNp < dd): bad.append((n, lam, mu, "direct"))
                if not (printed51 and printed52): bad.append((n, lam, mu))
    return R(not bad, "(51),(52) on every HCN <= 10^18 with N' = N mu / lam^(1+[log mu/log lam]) built directly",
             {"N' tested": cnt, "bad": bad[:5]})

def r33():
    bad = []
    for n, ex, dd in hcn_main():
        Q = neighbourhood(ex); p1 = PR[len(ex) - 1]; P1 = PR[len(ex)]
        for lam in Q[:len(ex)]:
            al = a_of(ex, lam)
            if not (flog(p1, lam) <= al <= 2 * flog(lam * P1, lam) - 2): bad.append((n, lam, "54"))
            for mu in Q:
                for nu in Q:
                    if mu == lam or nu == lam: continue
                    if not (a_of(ex, nu) * flog(nu, lam) < 1 + al < (2 + a_of(ex, mu)) * flog(lam * mu, lam)):
                        bad.append((n, lam, mu, nu))
    ex54 = {}
    for p1 in (3, 5, 7, 11):
        P1 = nth_after(p1, 1); ex54[p1] = (flog(p1, 2), 2 * flog(2 * P1, 2) - 2)
    ok_ex = ex54 == {3: (1, 4), 5: (2, 4), 7: (2, 6), 11: (3, 6)}
    return R(not bad and ok_ex, "(53) for all lam, mu, nu and (54) for all lam <= p1 on every HCN <= 10^18; his four "
             "examples for lam = 2", {"examples (lower, upper) for a2": ex54, "bad": bad[:5]})

def r34():
    bad = []
    for n, ex, dd in hcn_main():
        p1 = PR[len(ex) - 1]; P1 = PR[len(ex)]
        for i, a in enumerate(ex):
            lam = PR[i]
            if not (p1 < lam ** (1 + a) and lam ** a <= P1 * P1): bad.append((n, lam))
    return R(not bad, "exact power form of (55) from (54): p1 < lam^(1+a_lam) and lam^a_lam <= P1^2, every HCN",
             {"bad": bad[:5]})

def sqfloor(c, a, b):
    """largest e with a^(e^2) <= b^c, i.e. e = [sqrt(c log b / log a)] (exact)."""
    e = 0; bc = b ** c
    while a ** ((e + 1) * (e + 1)) <= bc: e += 1
    return e

def r35():
    bad = []; cnt = 0
    for n, ex, dd in hcn_main():
        Q = neighbourhood(ex)
        for lam in Q:
            al = a_of(ex, lam)
            for mu in Q:
                if mu == lam: continue
                am = a_of(ex, mu); c = 1 + al + am
                e1 = sqfloor(c, lam, mu); e2 = sqfloor(c, mu, lam)
                if am >= 1 + e2:
                    Np, dNp = apply_change(n, ex, {lam: e1} if e1 else {}, {mu: 1 + e2}); cnt += 1
                    pr = (1 + al) * (1 + am) > (1 + al + e1) * (am - e2)
                    if not (Np < n and dNp < dd and pr): bad.append((n, lam, mu))
    return R(not bad, "(56) floor form on every HCN <= 10^18: N' = N lam^e1 / mu^(1+e2) with e1, e2 the exact "
             "integer square-root floors (lam^(e^2) <= mu^c)", {"N' tested": cnt, "bad": bad[:5]})

def pairs_check(fn, hcns=None):
    bad = []; und = []; cnt = 0; maxD = 0
    for n, ex, dd in (hcns or hcn_main()):
        Q = neighbourhood(ex, 1)
        for lam in Q:
            for mu in Q:
                if mu == lam: continue
                r, D = decide(lambda D: fn(ex, lam, mu, D)); cnt += 1; maxD = max(maxD, D)
                if r is None: und.append((n, lam, mu))
                elif r is False: bad.append((n, lam, mu))
    return bad, und, cnt, maxD

def f59(ex, lam, mu, D):
    al, am = a_of(ex, lam), a_of(ex, mu); Ll, Lm = L(lam, D), L(mu, D)
    lhs = (al * Ll - am * Lm).sq(); rhs = 4 * (1 + al + am) * Ll * Lm
    return LT(lhs, rhs)

def r36():
    bad, und, cnt, D = pairs_check(f59)
    return R(not bad and not und, "(59) squared: (a_l log l - a_m log m)^2 < 4(1+a_l+a_m) log l log m, every HCN, "
             "all prime pairs up to P1, certified log2 brackets", {"pairs": cnt, "largest D": D, "bad": bad[:5], "undecided": und[:5]})

def r37():
    L2 = ln2_iv(30); rows = []
    for n, ex, dd in HCN[-6:]:
        a2 = ex[0]
        row = {"N": n}
        for lam in (3, 5, 7):
            r = Fr(a_of(ex, lam)) * L(lam, 1 << 18) / (a2 * L(2, 1 << 18))
            row["a_%d log %d / (a2 log 2)" % (lam, lam)] = [str(r.lo), str(r.hi)]
        rows.append(row)
    return R(True, "finite data only (asymptotic ~ relation): ratios a_lam log lam / (a_2 log 2) on the six largest "
             "HCN <= 10^18, as exact brackets", rows)

# polynomial arithmetic for (62)
def padd(a, b, s=1):
    r = dict(a)
    for k, v in b.items(): r[k] = r.get(k, 0) + s * v
    return {k: v for k, v in r.items() if v}
def pmul(a, b):
    r = {}
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            k = tuple(i + j for i, j in zip(k1, k2)); r[k] = r.get(k, 0) + v1 * v2
    return {k: v for k, v in r.items() if v}
def pv(name):
    idx = "xymn".index(name); e = [0, 0, 0, 0]; e[idx] = 1; return {tuple(e): 1}
def pc(c): return {(0, 0, 0, 0): c} if c else {}

def r38():
    x, y, m, n = pv("x"), pv("y"), pv("m"), pv("n")
    H = padd(pmul(pc(4), padd(padd(pmul(m, x), pmul(n, y)), pmul(m, n))), pmul(padd(x, y, -1), padd(x, y, -1)), -1)
    X, Y, S = padd(x, n), padd(y, m), padd(m, n)
    I1 = padd(pmul(pc(4), pmul(X, Y)), pmul(padd(padd(X, Y), S, -1), padd(padd(X, Y), S, -1)), -1)
    T = padd(padd(X, S), Y, -1)
    I2 = padd(pmul(pc(4), pmul(X, S)), pmul(T, T), -1)
    ok_id = (I1 == H) and (I2 == H)
    rnd = random.Random(62); bad = []; tested = 0
    def lt2(Dv, P):  # exact rational Dv < 2 sqrt(P)
        return Dv < 0 or Dv * Dv < 4 * P
    while tested < 3000:
        xv, yv, mv, nv = (Fr(rnd.randint(0, 60), rnd.randint(1, 9)) for _ in range(4))
        if not ((xv - yv) ** 2 < 4 * (mv * xv + nv * yv + mv * nv)): continue
        tested += 1
        Xv, Yv, Sv = xv + nv, yv + mv, mv + nv
        # |sqrt X - sqrt Y| < sqrt S  <=>  X + Y - S < 2 sqrt(XY)
        ok1 = lt2(Xv + Yv - Sv, Xv * Yv)
        # |sqrt X - sqrt S| < sqrt Y  <=>  X + S - Y < 2 sqrt(XS)  and  S < X + Y + 2 sqrt(XY)
        ok2 = lt2(Xv + Sv - Yv, Xv * Sv) and (Sv - Xv - Yv < 0 or (Sv - Xv - Yv) ** 2 < 4 * Xv * Yv)
        if not (ok1 and ok2): bad.append((xv, yv, mv, nv))
    return R(ok_id and not bad, "polynomial identities 4XY-(X+Y-S)^2 = 4XS-(X+S-Y)^2 = 4(mx+ny+mn)-(x-y)^2 "
             "(X=x+n, Y=y+m, S=m+n) checked symbolically, plus 3000 random rational instances",
             {"identities": ok_id, "bad": [tuple(map(str, b)) for b in bad[:3]]})

def f63(ex, lam, mu, D):
    al, am = a_of(ex, lam), a_of(ex, mu); Ll, Lm = L(lam, D), L(mu, D)
    X, Y, S = (1 + al) * Ll, (1 + am) * Lm, Ll + Lm
    return lt_2sqrt(X + Y - S, X * Y)

def f64(ex, lam, mu, D):
    al, am = a_of(ex, lam), a_of(ex, mu); Ll, Lm = L(lam, D), L(mu, D)
    X, Y, S = (1 + al) * Ll, (1 + am) * Lm, Ll + Lm
    r1 = lt_2sqrt(X + S - Y, X * S); r2 = lt_2sqrt(S - X - Y, X * Y)
    if r1 is False or r2 is False: return False
    if r1 is None or r2 is None: return None
    return True

def r39():
    b1, u1, c1, D1 = pairs_check(f63); b2, u2, c2, D2 = pairs_check(f64)
    return R(not (b1 or u1 or b2 or u2), "(63),(64) (hence (65), mu=2) on every HCN, all prime pairs up to P1, "
             "sqrt-free squared forms, certified", {"pairs": c1, "D": max(D1, D2), "bad63": b1[:3], "bad64": b2[:3],
                                                   "undecided": (u1 + u2)[:3]})

def triples_check():
    res = {"66": [0, []], "67": [0, []], "67'": [0, []], "67' with lam <= mu": [0, []]}
    hc = [h for h in hcn_main() if len(h[1]) <= 9]
    for n, ex, dd in hc:
        Q = neighbourhood(ex, 1)
        for lam in Q:
            al = a_of(ex, lam)
            for nu in Q:
                an = a_of(ex, nu)
                def g66(D):
                    Ll, Ln = L(lam, D), L(nu, D); X = (1 + al) * Ll; Y = (1 + an) * Ln; T = Ll + Ln
                    return lt_2sqrt(X - Y - T, Y * T)
                r, _ = decide(g66); res["66"][0] += 1
                if r is not True: res["66"][1].append((n, lam, nu, r))
                for mu in Q:
                    def g67(D):
                        Ll, Lm, Ln = L(lam, D), L(mu, D), L(nu, D)
                        Z = al * Ll + Lm; Y = (1 + an) * Ln; T = Lm + Ln
                        return lt_2sqrt(Z - Y - T, Y * T)
                    def g67p(D):
                        Ll, Lm, Ln = L(lam, D), L(mu, D), L(nu, D)
                        Z = al * Ll + Lm; Y = (1 + an) * Ln; T = Lm + Ln
                        return lt_2sqrt(Y + T - Z, Y * T)
                    if lam <= mu:
                        r, _ = decide(g67); res["67"][0] += 1
                        if r is not True: res["67"][1].append((n, lam, mu, nu, r))
                        r, _ = decide(g67p); res["67' with lam <= mu"][0] += 1
                        if r is not True: res["67' with lam <= mu"][1].append((n, lam, mu, nu, r))
                    if lam >= mu:
                        r, _ = decide(g67p); res["67'"][0] += 1
                        if r is not True: res["67'"][1].append((n, lam, mu, nu, r))
    return res

_TRI = None
def r40():
    global _TRI
    if _TRI is None: _TRI = triples_check()
    res = _TRI
    hidx = {h[0]: h[1] for h in HCN}
    f67p = res["67'"][1]
    inside = [f for f in f67p if a_of(hidx[f[0]], f[1]) >= 1]
    det = {k: {"tested": v[0], "failures": len(v[1])} for k, v in res.items()}
    det["(67') failures with lam <= p1 (a_lam >= 1)"] = len(inside)
    det["(67') failures: all have a_lam = 0 (lam = P1); first ones (N, lam, mu, nu)"] = [f[:4] for f in f67p[:6]]
    ok = not res["66"][1] and not res["67"][1] and not f67p
    return R(ok, "(66), (67) [lam <= mu] and (67') [lam >= mu, as printed] on every HCN with p1 <= 23, all prime "
             "triples up to P1, certified log2 brackets; (67') read for ALL lam as printed", det)

def r41():
    bad = []; cnt = 0
    for n, ex, dd in hcn_main():
        p1 = PR[len(ex) - 1]
        for mu in PR[:6]:
            pm = PI[mu]
            for lam in PR:
                if lam > p1: break
                if not (mu ** pm < lam): continue
                ks = {q: flog(lam, q ** pm) for q in PR[:pm]}
                mul = {q: k for q, k in ks.items() if k}
                if lam in mul:  # lam itself among q <= mu cannot happen since lam > mu^pi(mu) >= mu
                    bad.append(("overlap", n)); continue
                Np, dNp = apply_change(n, ex, mul, {lam: 1}); cnt += 1
                al = a_of(ex, lam)
                pr = (1 + al) * prod(1 + a_of(ex, q) for q in ks) > al * prod(1 + a_of(ex, q) + k for q, k in ks.items())
                if not (Np < n and dNp < dd and pr): bad.append((n, mu, lam))
    return R(not bad, "(68) on every HCN: N' = N * prod_{q<=mu} q^[log lam/(pi(mu) log q)] / lam for "
             "mu^pi(mu) < lam <= p1, built directly", {"N' tested": cnt, "bad": bad[:5]})

def r43():
    bad = []; cnt = 0
    for n, ex, dd in hcn_main():
        p1 = PR[len(ex) - 1]
        for mu in [q for q in PR[:8] if q <= p1]:
            pm = PI[mu]
            for lam in PR[:400]:
                if lam <= mu: continue
                ks = {q: flog(lam, q ** pm) for q in PR[:pm]}
                if any(a_of(ex, q) < 1 + k for q, k in ks.items()): continue
                Np, dNp = apply_change(n, ex, {lam: 1}, {q: 1 + k for q, k in ks.items()}); cnt += 1
                al = a_of(ex, lam)
                pr = (1 + al) * prod(1 + a_of(ex, q) for q in ks) > (2 + al) * prod(a_of(ex, q) - k for q, k in ks.items())
                if not (Np < n and dNp < dd and pr): bad.append((n, mu, lam))
    return R(not bad, "(70) floor form on every HCN: N' = N lam / prod_{q<=mu} q^(1+[log lam/(pi(mu) log q)]), "
             "mu <= p1, lam > mu (primes < 2750), built directly", {"N' tested": cnt, "bad": bad[:5]})

def r45():
    bad = [h[0] for h in hcn_main()
           if not (flog(PR[len(h[1]) - 1], 2) <= h[1][0] <= 2 * flog(2 * PR[len(h[1])], 2) - 2)]
    return R(not bad, "(77) [log p1/log 2] <= a2 <= 2[log 2P1/log 2] - 2 on every HCN <= 10^18", {"bad": bad})

def r46():
    sub = hcn_main()
    def fn(ex, lam, mu, D): return f63(ex, lam, 2, D) if mu == 3 else True
    bad, und, cnt, D = pairs_check(lambda ex, lam, mu, D: f63(ex, lam, 2, D) if lam != 2 else True)
    return R(not bad and not und, "(65)/(78): mu = 2 in (63), every HCN, every prime lam up to P1", {"bad": bad[:3]})

def r47():
    L2 = ln2_iv(30); rows = []
    for n, ex, dd in HCN[-5:]:
        p1 = PR[len(ex) - 1]
        row = {"N": n, "p1": p1}
        for lam in (2, 3, 5):
            # a_lam log lam  /  (log p1 / log 2)  =  a_lam * r_lam * L2^2 / (r_p1 * L2) ... in units: a r_lam L2 / r_p1
            v = Fr(a_of(ex, lam)) * L(lam, 1 << 18) * L2 / L(p1, 1 << 18)
            row["a_%d log %d / (log p1/log 2)" % (lam, lam)] = "%d/10000..%d/10000" % (
                v.lo.numerator * 10000 // v.lo.denominator, -((-v.hi.numerator * 10000) // v.hi.denominator))
        rows.append(row)
    return R(True, "finite data only (asymptotic): (84)-(86) ratios on the five largest HCN <= 10^18 (outward brackets)", rows)

def A_of(lam, p1, D):
    """A = [(2^(log lam/log p1) - 1)^-1]: largest a >= 0 with log lam/log p1 <= log2((a+1)/a)."""
    a = 0
    while True:
        a1 = a + 1
        r = LE(L(lam, D), L(p1, D) * (L(a1 + 1, D) - L(a1, D)))
        if r is None: return None
        if r is False: return a
        a = a1
        if a > 10 ** 4: return None

def r49():
    dev = {}; out_small = []
    for n, ex, dd in hcn_main():
        p1 = PR[len(ex) - 1]
        for i, a in enumerate(ex):
            lam = PR[i]
            if lam == p1: continue
            A, D = decide(lambda D: A_of(lam, p1, D) if A_of(lam, p1, D) is not None else None)
            dlt = a - A; dev[dlt] = dev.get(dlt, 0) + 1
            if lam * lam <= p1 and abs(dlt) > 1: out_small.append((n, lam, a, A))
    return R(not out_small, "finite proxy of an asymptotic statement: a_lam versus A = [(2^(log lam/log p1)-1)^-1] (A certified by exact log2 brackets) for "
             "every HCN and lam < p1; 'error never exceeding 1' tested on lam^2 <= p1 (range I lies inside small lam)",
             {"distribution of a_lam - A": dict(sorted(dev.items())), "|a-A|>1 with lam^2<=p1": out_small[:5]})

def r50():
    lo_ok = 2 * 11048 ** 8 <= 12048 ** 8          # (2^(1/8)-1)^-1 >= 11.048
    hi_ok = 2 * 11049 ** 8 > 12049 ** 8           # (2^(1/8)-1)^-1 <  11.049
    A = max(a for a in range(1, 30) if 2 * a ** 8 <= (a + 1) ** 8)
    return R(lo_ok and hi_ok and A == 11, "exact: 11.048 <= (2^(1/8)-1)^-1 < 11.049 via 2*11048^8 <= 12048^8 and "
             "2*11049^8 > 12049^8; integer part 11", {"A": A})

def r53():
    L2 = ln2_iv(40); rows = []
    first_lam_ok = None
    for n, ex, dd in hcn_main():
        p1 = PR[len(ex) - 1]
        lnp1 = ln_iv(p1, 40)
        cond = []
        for lam in PR[1:len(ex)]:
            l = ln_iv(lam, 40)
            c = LT(lam * lam * l * l * l, lnp1 / 2)
            if c is not False: cond.append(lam)
        strict = 1
        while strict < len(ex) and ex[strict - 1] > ex[strict]: strict += 1
        rows.append((n, cond, PR[strict - 1]))
    vac = all(not c for _, c, _ in rows)
    bad = [r for r in rows if r[1] and any(ex_ for ex_ in r[1])]
    det = {"HCN where some lam >= 3 meets lam^2 (log lam)^3 < (1/2) log p1": [r[0] for r in rows if r[1]],
           "threshold for lam = 3": "log p1 > 18 (log 3)^3, i.e. p1 > e^23.86",
           "largest prime up to which exponents strictly decrease (last 5 HCN)": [(r[0], r[2]) for r in rows[-5:]]}
    return R(True if vac else not bad, "(122)-(123) condition lam^2 (log lam)^3 < (1/2) log p1 certified with ln brackets on "
             "every HCN <= 10^18: never met for lam >= 3 in range, so the strict-decrease claim is vacuous here", det)

def r54():
    rows = []
    for n, ex, dd in HCN[-8:]:
        rs = rows_of(ex); m = 1
        while m < len(rs) and rs[m - 1] > rs[m]: m += 1
        present = sorted(set(ex))
        rows.append({"N": n, "p1 > p2 > ... > p_m strictly, m": m, "exponents present": present})
    return R(True, "finite data only (asymptotic in r = o(sqrt log p1)): (140)-(141) on the 8 largest HCN", rows)

def r55():
    rows = []; L2 = ln2_iv(30)
    for n, ex, dd in HCN[-4:]:
        rs = rows_of(ex); p1 = rs[0]
        row = {"N": n}
        for r in (2, 3, 4):
            if r <= len(rs):
                v = L(rs[r - 1], 1 << 18) / (L(r + 1, 1 << 18) - L(r, 1 << 18)) / L(p1, 1 << 18)
                row["log p_%d / log(1+1/%d) / (log p1/log 2)" % (r, r)] = "%d/1000..%d/1000" % (
                    v.lo.numerator * 1000 // v.lo.denominator, -((-v.hi.numerator * 1000) // v.hi.denominator))
        rows.append(row)
    return R(True, "finite data only (asymptotic (146)-(147)); outward thousandths brackets", rows)

def r56():
    rows = []
    for n, ex, dd in HCN[-6:]:
        p1 = PR[len(ex) - 1]
        lnN = ln_iv(n, 30); llN = Iv(ln_iv(lnN.lo, 30).lo, ln_iv(lnN.hi, 30).hi)
        diff = ln_iv(p1, 30) - llN
        rows.append({"N": n, "p1": p1, "theta(p1) <= log N": primorial_upto(p1) <= n,
                     "log p1 - loglog N in": "%d/1000..%d/1000" % (diff.lo.numerator * 1000 // diff.lo.denominator,
                                                                   -((-diff.hi.numerator * 1000) // diff.hi.denominator))})
    ok = all(r["theta(p1) <= log N"] for r in rows)
    return R(ok, "(153): exact part theta(p1) <= log N (primorial <= N); the O(1) itself is finite data", rows)

def r57():
    ratios = [Fr(HCN[i + 1][0], HCN[i][0]) for i in range(len(HCN) - 1)]
    big = [r for r in ratios[-40:] if r > Fr(3, 2)]
    return R(all(r <= 2 for r in ratios), "exact ratios H_{k+1}/H_k for all HCN <= 10^18 (<= 2 everywhere; the limit 1 "
             "is asymptotic)", {"last 6 ratios": [str(r) for r in ratios[-6:]],
                                 "ratios > 3/2 among the last 40": [str(r) for r in big]})

def pi_of(p): return PI[p]

def r58():
    bad = []
    for n, ex, dd in hcn_main():
        rs = rows_of(ex) + [1]
        v = prod((1 + r) ** (pi_of(rs[r - 1]) - (pi_of(rs[r]) if rs[r] > 1 else 0)) for r in range(1, len(rs)))
        if v != dd: bad.append(n)
    return R(not bad, "(164) d(N) = 2^(pi(p1)-pi(p2)) 3^(pi(p2)-pi(p3)) ... (1+a2)^pi(p_a2), every HCN", {"bad": bad})

def r59():
    bad = []
    for n, ex, dd in hcn_main():
        if any(q > 1 + ex[0] for q in factor(dd)): bad.append(n)
    return R(not bad, "(165): every prime factor of d(N) is <= 1 + a2, every HCN", {"bad": bad})

def r60():
    rows = []
    for n, ex, dd in HCN[-6:]:
        rs = rows_of(ex)
        rows.append({"N": n, "alpha_2 (power of 2 in d)": factor(dd).get(2, 0), "pi(p1)": PI[rs[0]],
                     "pi(p2)": PI[rs[1]] if len(rs) > 1 else 0})
    return R(True, "finite data only for (166)-(167)", rows)

def r62():
    rows = [{"N": n, "d": dd, "dd": dcount(dd)} for n, ex, dd in HCN[-5:]]
    return R(True, "finite data only for (181): dd(N) of the largest HCN", rows)

def kdecomp(v):
    m = 0
    while v % 2 == 0: v //= 2; m += 1
    return v, m

def r63():
    ds = [dd for n, ex, dd in HCN if n <= 6746328388800]
    forms = {}
    for v in ds:
        k, m = kdecomp(v); forms.setdefault(k, []).append(m)
    nine = forms.get(9, []); seven = forms.get(7, []); five = forms.get(5, [])
    ok = all(m in nine for m in (0, 1, 2)) and len(seven) >= 2
    gaps5 = [m for m in range(0, 14) if 5 * 2 ** m <= 10080 and m not in five]
    return R(ok, "d(N) of the computed HCN with d <= 10080 (the table range): exponents m with k*2^m a value of d(N)",
             {"7*2^m": seven, "9*2^m": nine, "5*2^m": five, "m with 5*2^m <= 10080 but not a d(HCN) ('begun to disappear')": gaps5,
              "2^m": forms.get(1, [])})

FD_CACHE = []
def fd_primes(count):
    """Fermi-Dirac primes p^(2^k) in increasing order (first `count`)."""
    vals = []
    for p in PR[:count + 10]:
        q = p
        while q <= PR[count + 10] ** 2:
            vals.append(q); q *= q
    vals.sort()
    return vals[:count]

def least_with_d(dv, seed=None):
    """least N with exactly dv divisors (exact branch-and-bound over nonincreasing exponents;
    an optional seed with exactly dv divisors only tightens the bound)."""
    if seed is not None: assert dcount(seed) == dv
    best = [seed + 1 if seed is not None else None]
    divs = sorted(x for x in range(2, dv + 1) if dv % x == 0)
    def rec(i, rem, maxf, cur):
        if best[0] is not None and cur >= best[0]: return
        if rem == 1:
            best[0] = cur; return
        p = PR[i]
        for f in divs:
            if f > maxf or f > rem: break
            if rem % f: continue
            nxt = cur * p ** (f - 1)
            if best[0] is not None and nxt >= best[0]: continue
            rec(i + 1, rem // f, f, nxt)
    rec(0, dv, dv, 1)
    return best[0] if seed is None or best[0] <= seed else seed

def improve(n):
    """exhibit M < n with d(M) > d(n): divide n by Q = q^k (lowering the index of one prime q, or by one
    unit for two of the largest primes) and multiply by c < Q built from primes up to the prime after the
    largest prime of n (depth-first search with the exact bound c < Q).  Returns (M, d(M)) or None."""
    f = factor(n); dn = d_ex(list(f.values())); ps = sorted(f)
    nxt = PR[PIDX[ps[-1]] + 1]
    drops = []
    for q in ps:
        for k in range(1, f[q] + 1):
            if q ** k <= 10 ** 7: drops.append({q: k})
    top = ps[-4:]
    for i, q in enumerate(top):
        for r in top[i + 1:]: drops.append({q: 1, r: 1})
    drops.sort(key=lambda dr: prod(q ** k for q, k in dr.items()))
    for drop in drops:
        Q = prod(q ** k for q, k in drop.items())
        g0 = dict(f)
        for q, k in drop.items(): g0[q] -= k
        small = [p for p in PR[:PIDX[nxt] + 1] if p < Q and p not in drop]
        best = [None]
        def dfs(i, c, g):
            if best[0] is not None: return
            if c > 1 and d_ex([e for e in g.values() if e]) > dn:
                best[0] = (n // Q * c, d_ex([e for e in g.values() if e])); return
            for j in range(i, len(small)):
                p = small[j]
                if c * p >= Q: break
                g[p] = g.get(p, 0) + 1
                dfs(j, c * p, g)
                g[p] -= 1
        dfs(0, 1, g0)
        if best[0] is not None:
            M, dM = best[0]
            assert M < n and dcount(M) == dM > dn
            return best[0]
    return None

BIG_LIMIT = 10 ** 34
_HCN_BIG = None
def hcn_big():
    """every HCN <= 10^34 (343 numbers), from the 1729221 Hardy-Ramanujan numbers <= 10^34."""
    global _HCN_BIG
    if _HCN_BIG is None: _HCN_BIG = hcn_from_hr(hr_numbers(BIG_LIMIT))
    return _HCN_BIG

def r64():
    fd = fd_primes(18)
    L18 = prod(fd)
    pred = 2 ** 7 * 3 ** 3 * 5 ** 3 * prod(p for p in PR if 7 <= p <= 43)
    small = 2 ** 8 * 3 ** 4 * 5 ** 3 * 7 ** 2 * prod(p for p in PR if 11 <= p <= 41)
    ok = (least_with_d(2 ** 18) == L18 == pred and small < L18 and dcount(small) == 135 * 2 ** 11
          and dcount(L18) == 2 ** 18)
    noimp = []
    for m in range(18, 70):
        Lm = prod(fd_primes(m))
        if improve(Lm) is None and not (Lm <= BIG_LIMIT and Lm not in {h[0] for h in hcn_big()}): noimp.append(m)
    hcn_pow2 = sorted({kdecomp(dd)[1] for n, ex, dd in hcn_big() if kdecomp(dd)[0] == 1})
    return R(ok and not noimp and max(hcn_pow2) < 18, "least number with 2^18 divisors (exact search) = "
             "2^7 3^3 5^3 7 11 ... 43; the smaller 2^8 3^4 5^3 7^2 11 ... 41 has 135*2^11 divisors; for 18 <= m < 70 the "
             "least number with 2^m divisors is beaten by a smaller number (explicit search, or by the complete HCN list <= 10^34), so is not HCN",
             {"m with no improvement found": noimp, "m with d(HCN)=2^m (all HCN <= 10^34)": hcn_pow2})

def r65():
    dv = 7 * 2 ** 13
    Lst = least_with_d(dv)
    pred = 2 ** 6 * 3 ** 3 * 5 ** 3 * prod(p for p in PR if 7 <= p <= 37)
    small = 2 ** 9 * 3 ** 4 * 5 ** 2 * 7 ** 2 * prod(p for p in PR if 11 <= p <= 31)
    ok = Lst == pred and small < Lst and dcount(small) == 225 * 2 ** 8
    noimp = []
    for m in range(13, 22):
        odd = [q for q in fd_primes(3 * m + 10) if q % 2][:m]
        seed = 2 ** 6 * prod(odd)
        Lm = least_with_d(7 * 2 ** m, seed)
        if improve(Lm) is None and not (Lm <= BIG_LIMIT and Lm not in {h[0] for h in hcn_big()}): noimp.append(m)
    hc7 = sorted({kdecomp(dd)[1] for n, ex, dd in hcn_big() if kdecomp(dd)[0] == 7})
    return R(ok and not noimp and max(hc7) < 13, "least number with 7*2^13 divisors (exact search) equals "
             "2^6 3^3 5^3 7 11 ... 37 (OCR exponents reconstructed); 2^9 3^4 5^2 7^2 11 ... 31 is smaller with 225*2^8 "
             "divisors; for 13 <= m < 22 the least number with 7*2^m divisors is beaten (explicit search, or by the complete HCN list <= 10^34)",
             {"least": Lst, "m with no improvement": noimp, "m with d(HCN)=7*2^m (all HCN <= 10^34)": hc7})

# ============================================================================ section 32-38 (SHCN)
def shcn_exps(u, v):
    """exponents of the SHCN for x = u/v (exact): a_p = #{r >= 1 : p^v r^u <= (r+1)^u}."""
    ex = []
    for p in PR:
        if p ** v > 2 ** u: break
        a = 0
        while p ** v * (a + 1) ** u <= (a + 2) ** u: a += 1
        ex.append(a)
    return ex

def num_of(ex): return prod(PR[i] ** e for i, e in enumerate(ex))

def r66():
    det = []; ok = True
    for k in range(2, 7):
        ex = shcn_exps(k, 1); S = num_of(ex); dS = d_ex(ex)
        bad = [M for M, mex in HR if d_ex(mex) ** k * S > dS ** k * M]
        eq = [M for M, mex in HR if d_ex(mex) ** k * S == dS ** k * M]
        inH = S in HCN_SET if S <= HR_LIMIT else "beyond list"
        det.append({"x": k, "S": S, "violations": bad[:3], "equality only at": eq, "S is HCN": inH})
        ok = ok and not bad and eq == ([S] if S <= HR_LIMIT else []) and inH in (True, "beyond list")
    return R(ok, "SHCN for x = 2..6 (eps = 1/x): d(M)^x S <= d(S)^x M for every Hardy-Ramanujan M <= 10^18 (which covers "
             "every M <= 10^18), equality only at M = S; S in the HCN list", det)

def gridx():
    xs = set()
    for v in range(1, 7):
        for u in range(v, 7 * v + 1): xs.add(Fr(u, v))
    return sorted(xs)

def r67():
    bad = []; n = 0
    for x in gridx():
        u, v = x.numerator, x.denominator
        ex = shcn_exps(u, v)
        p1 = PR[len(ex) - 1]; P1 = PR[len(ex)]
        if not (p1 ** v <= 2 ** u < P1 ** v): bad.append((str(x), "188"))
        for i, a in enumerate(ex + [0]):
            lam = PR[i]
            # (189): (1+a)/a >= lam^(1/x) ;  (190): (2+a)/(1+a) <= lam^(1/x)   (exact powers)
            c189 = a == 0 or lam ** v * a ** u <= (a + 1) ** u
            c190 = lam ** v * (a + 1) ** u >= (a + 2) ** u
            if not (c189 and c190): bad.append((str(x), lam))
        n += 1
    return R(not bad, "rational x = u/v (v <= 6, 1 <= x <= 7, %d values): p1 <= 2^x < P1 and the two-sided bounds "
             "(189),(190) giving a_lam = [(lam^(1/x)-1)^-1], all exact power comparisons" % n, {"bad": bad[:5]})

def r68():
    bad = []
    for x in gridx():
        u, v = x.numerator, x.denominator
        ex = shcn_exps(u, v); N = num_of(ex); dN = d_ex(ex)
        rs = rows_of(ex) if ex else []
        for r, pr_ in enumerate(rs, 1):
            m = floor_pow_frac(r + 1, r, u, v)  # [(1+1/r)^x]
            if max(p for p in PR[:len(ex) + 2] if p <= m) != pr_: bad.append((str(x), r))
        N196 = prod(primorial_upto(floor_pow_frac(r + 1, r, u, v)) for r in range(1, len(rs) + 1))
        D197 = prod(Fr(r + 1, r) ** PI[floor_pow_frac(r + 1, r, u, v)] for r in range(1, len(rs) + 1))
        if floor_pow_frac(len(rs) + 2, len(rs) + 1, u, v) >= 2: bad.append((str(x), "rows"))
        if N196 != N or D197 != dN: bad.append((str(x), "196/197"))
    return R(not bad, "rational grid x: p_r is the largest prime <= (1+1/r)^x; N = prod_r primorial((1+1/r)^x); "
             "d(N) = prod_r ((r+1)/r)^pi((1+1/r)^x) - all exact", {"bad": bad[:5]})

def r69():
    det = []; ok = True
    for k in range(1, 7):
        ex = shcn_exps(k, 1); S = num_of(ex); dS = d_ex(ex)
        bad = [M for M, mex in HR if d_ex(mex) ** k * S > dS ** k * M]
        ok = ok and not bad
        det.append({"x": k, "S": S, "d(S)": dS, "violations": len(bad)})
    # (200): d(N) <= sqrt(3N), <= 8 (3N/35)^(1/3), <= 96 (3N/50050)^(1/4)
    b2 = [M for M, mex in HR if d_ex(mex) ** 2 > 3 * M]
    b3 = [M for M, mex in HR if 35 * d_ex(mex) ** 3 > 8 ** 3 * 3 * M]
    b4 = [M for M, mex in HR if 50050 * d_ex(mex) ** 4 > 96 ** 4 * 3 * M]
    eq = (dcount(12) ** 2 == 36, 35 * dcount(2520) ** 3 == 512 * 3 * 2520,
          50050 * dcount(21621600) ** 4 == 96 ** 4 * 3 * 21621600)
    ok = ok and not (b2 or b3 or b4) and all(eq)
    return R(ok, "(198) for x = 1..6 and (200) over every Hardy-Ramanujan M <= 10^18 (covers all N <= 10^18); equality "
             "at N = 2^2 3, 2^3 3^2 5 7, 2^5 3^3 5^2 7 11 13 (OCR exponents reconstructed)",
             {"(198)": det, "(200) violations": [b2[:2], b3[:2], b4[:2]], "equality cases": eq})

def critical_list(xmax_num=15, xmax_den=2, K=40):
    """critical x = log p / log(1+1/r) <= xmax, as ln-series brackets, sorted (certified)."""
    xmax = Fr(xmax_num, xmax_den); items = []
    for r in range(1, 40):
        # primes p with p <= (1+1/r)^xmax
        top = floor_pow_frac(r + 1, r, xmax_num, xmax_den)
        if top < 2: break
        den = ln_iv(Fr(r + 1, r), K)
        for p in PR:
            if p > top: break
            items.append(((ln_iv(p, K) / den), p, r))
    def key_cmp(a, b):
        if a[0].hi < b[0].lo: return -1
        if b[0].hi < a[0].lo: return 1
        raise ValueError("unseparated critical values")
    import functools
    items.sort(key=functools.cmp_to_key(key_cmp))
    return items

TABLE37 = {  # n: (printed pi_n or None, printed x_n or None) as legible in the OCR (pp. 115-117)
    4: (None, "2.3219"), 5: (2, "2.4094"), 6: (3, "2.7095"), 7: (7, "2.8073"), 8: (2, "3.1062"), 9: (11, None),
    10: (13, None), 11: (2, "3.8017"), 12: (3, None), 13: (5, None), 14: (17, None), 15: (19, None),
    16: (2, "4.4965"), 17: (23, None), 18: (7, "4.7992"), 19: (29, "4.8579"), 20: (3, "4.9233"), 21: (31, None),
    22: (2, None), 23: (37, "5.2094"), 24: (41, "5.3575"), 25: (43, "5.4262"), 26: (47, "5.5545"), 27: (5, None),
    28: (53, "5.7279"), 29: (59, "5.8826"), 30: (2, "5.8849"), 31: (11, "5.9139"), 32: (61, "5.9307"),
    33: (3, "6.0256"), 34: (67, "6.0660"), 35: (71, "6.1497"), 36: (73, None), 37: (79, None), 38: (13, "6.3259"),
    39: (83, "6.3750"), 40: (None, "6.4757"), 43: (101, None), 44: (103, None), 45: (107, None), 46: (None, "6.7641"),
    47: (109, "6.7681"), 48: (113, "6.8201"), 49: (None, "6.9875"), 50: (127, None),
}
OCR_QUERIES = {22: "5.1808", 13: "3.0693", 10: "3.004", 37: "6.037", 50: "5.9886"}

_CRIT = None
def crit():
    global _CRIT
    if _CRIT is None: _CRIT = critical_list()
    return _CRIT

def r73():
    items = crit(); bad = []; rounded_only = []
    for n, (pp, xs) in TABLE37.items():
        iv, p, r = items[n - 1]
        if pp is not None and pp != p: bad.append((n, "pi", pp, p))
        if xs is not None:
            t = in_printed(iv, xs, "trunc"); rd = in_printed(iv, xs, "round")
            if t is not True:
                if rd is True: rounded_only.append((n, xs, "log %d/log(%d/%d)" % (p, r + 1, r)))
                else: bad.append((n, "x", xs))
    x50 = items[49][0]; x51 = items[50][0]
    near7 = LT(x50, 7) is True and LT(7, x51) is True
    return R(not bad and not rounded_only and near7,
             "all 50 critical values x = log pi / log(1+1/r) <= 7 sorted with certified ln brackets (K=40); every legible "
             "pi_n and x_n of his table compared; his decimals followed by '...' are truncations",
             {"pi or x mismatches": bad, "printed x that is a rounding, not a truncation": rounded_only,
              "x_50 < 7 < x_51": near7, "sequence pi_1..pi_50": [it[1] for it in items[:50]],
              "OCR-garbled decimals, true value matches the OCR string?": {n: in_printed(items[n - 1][0], s, "trunc")
                                                                         for n, s in OCR_QUERIES.items()}})

def rational_between(a, b):
    """simplest fraction strictly between a < b (Stern-Brocot, exact)."""
    lo_n, lo_d, hi_n, hi_d = 0, 1, 1, 0
    while True:
        mn, md = lo_n + hi_n, lo_d + hi_d
        m = Fr(mn, md)
        if m <= a: lo_n, lo_d = mn, md
        elif m >= b: hi_n, hi_d = mn, md
        else: return m

def shcn_sequence(nmax=50):
    items = crit()
    seq = []; N = 1
    for i in range(nmax):
        N *= items[i][1]; seq.append(N)
    return seq

def r70():
    items = crit(); seq = shcn_sequence(40); bad = []
    for n in range(1, 40):
        x = rational_between(items[n - 1][0].hi, items[n][0].lo)
        ex = shcn_exps(x.numerator, x.denominator)
        if num_of(ex) != seq[n - 1]: bad.append(n)
        if n >= 2 and not ISP[seq[n - 1] // seq[n - 2]]: bad.append((n, "prime"))
    hc = [s for s in seq if s <= HR_LIMIT]
    notH = [s for s in hc if s not in HCN_SET]
    return R(not bad and not notH, "N_n = pi_1...pi_n equals the SHCN of a rational x strictly between x_n and x_{n+1} "
             "(n < 40); consecutive ratios prime; every N_n <= 10^18 is in the HCN list",
             {"bad": bad[:5], "SHCN <= 10^18": len(hc), "not HCN": notH})

def r71():
    bad = []; items = crit()
    for x in gridx():
        u, v = x.numerator, x.denominator
        cnt = sum(PI[floor_pow_frac(r + 1, r, u, v)] for r in range(1, 60) if floor_pow_frac(r + 1, r, u, v) >= 2)
        # count of critical values <= x : certified
        c2 = 0
        for iv, p, r in items:
            if iv.hi <= x: c2 += 1
            elif iv.lo > x: break
            else: c2 = None; break
        if c2 is not None and c2 != cnt: bad.append(str(x))
        ex = shcn_exps(u, v)
        mult = {}
        for iv, p, r in items[:cnt]: mult[p] = mult.get(p, 0) + 1
        if any(mult.get(PR[i], 0) != a for i, a in enumerate(ex)): bad.append((str(x), "205"))
    return R(not bad, "(204): number of SHCN up to x equals sum_r pi((1+1/r)^x); (205): multiplicity of a prime w "
             "among pi_1..pi_n is [(w^(1/x)-1)^-1]; rational grid x in [1,7]", {"bad": bad[:5]})

def r72():
    items = crit(); rows = []
    for n in (10, 20, 30, 40, 50):
        g = max(it[1] for it in items[:n]); rows.append({"n": n, "greatest pi": g, "n-th prime": PR[n - 1]})
    return R(True, "finite data only (asymptotic equivalence)", rows)

def r77():
    g = gamma_iv(300, 40); P = pi_iv(60)
    l4p = Iv(ln_iv(4 * P.lo, 40).lo, ln_iv(4 * P.hi, 40).hi)
    a = l4p - g; b = 4 + g - l4p
    ok = in_printed(a, "1.954", "round") is True and in_printed(b, "2.046", "round") is True
    return R(ok, "certified brackets: gamma via H_n - ln n - 1/(2n) (n=300) with the 1/(12n^2) bound, pi via Machin, "
             "ln via atanh series; printed 'approx.' values compared as rounded decimals (1.954 is not a truncation: the value is 1.95380...)", {"log 4pi - gamma in": [str(a.lo.numerator * 10 ** 6 // a.lo.denominator) + "e-6",
                                                            str(-((-a.hi.numerator * 10 ** 6) // a.hi.denominator)) + "e-6"],
                                    "printed": ["1.954", "2.046"]})

def r79():
    seq = shcn_sequence(50)
    rows = [{"N up to": "10^%d" % k, "number of SHCN": sum(1 for s in seq if s <= 10 ** k)} for k in (3, 6, 9, 12, 15, 18)]
    return R(True, "finite data only (asymptotic (238)): exact counts of SHCN", rows)

def r81():
    seq = [s for s in shcn_sequence(50) if s <= HR_LIMIT]
    bad = []
    for i in range(len(seq) - 1):
        S1, S2 = seq[i], seq[i + 1]; d1, d2 = dcount(S1), dcount(S2)
        if not d2 <= 2 * d1: bad.append((S1, "d(S)<=2d(S')"))
        for n, ex, dd in HCN:
            if S1 < n < S2 and not (Fr(d2, 2) < dd < d2 and d1 < dd < 2 * d1): bad.append((n,))
    return R(not bad, "consecutive SHCN S' < S <= 10^18: d(S) <= 2 d(S'); every HCN N strictly between has "
             "d(S)/2 < d(N) < d(S) and d(S') < d(N) < 2 d(S')", {"bad": bad[:5]})

def r82():
    rows = []
    for x in [Fr(k, 4) for k in range(8, 24)]:
        u, v = x.numerator, x.denominator
        p1 = floor_pow_frac(2, 1, u, v); p2 = floor_pow_frac(3, 2, u, v)
        N = primorial_upto(p1) * primorial_upto(p2)
        if N > HR_LIMIT: continue
        rows.append({"x": str(x), "N": N, "HCN": N in HCN_SET})
    ok = all(not r["HCN"] for r in rows if Fr(r["x"]) >= 4)
    return R(ok, "N = (2.3.5...p1)(2.3.5...p2), p1 <= 2^x, p2 <= (3/2)^x, x = 2, 2.25, ..., for N <= 10^18: not HCN "
             "once x >= 4 (for small x the third factor is empty and N coincides with an SHCN)", rows)

def r83():
    rnd = random.Random(46); bad = []
    for _ in range(400):
        k = rnd.randint(1, 4)
        xs = sorted((rnd.randint(2, 60) for _ in range(k)), reverse=True)
        cs = [rnd.randint(1, 4) for _ in range(k)]
        N = prod(primorial_upto(x) ** c for x, c in zip(xs, cs))
        pis = [PI[x] for x in xs] + [0]
        dd = prod((1 + sum(cs[:i + 1])) ** (pis[i] - pis[i + 1]) for i in range(k))
        if dd != dcount(N): bad.append((xs, cs))
    return R(not bad, "(242'): d(N) for N = prod (2.3...x_i)^c_i, 400 random instances, exact", {"bad": bad[:3]})

def r84():
    d = dtab(); spf = SPF(); bad = []
    for n in range(1, 200001):
        v = d[n]; pow2 = (v & (v - 1)) == 0
        m = n; allm = True
        while m > 1:
            p = spf[m]; e = 0
            while m % p == 0: m //= p; e += 1
            if (e + 1) & e: allm = False
        if pow2 != allm: bad.append(n)
    bad2 = []
    for x in range(2, 5000):
        N = 1; s = 0; k = 0
        while True:
            r_ = iroot(x, 2 ** k)
            if r_ < 2: break
            N *= primorial_upto(r_) ** (2 ** k); s += PI[r_]; k += 1
        if N < 10 ** 400 and x < 400 and dcount(N) != 2 ** s: bad2.append(x)
    return R(not bad and not bad2, "d(N) a power of 2 iff every index is 2^k-1 (n <= 200000); (246)-(247) "
             "N = prod_k (2.3...x^(1/2^k)) has d(N) = 2^(sum pi(x^(1/2^k))) (integer x < 400)", {"bad": bad[:3] + bad2[:3]})

def r85():
    bad = []
    for n in range(1, 17):
        if least_with_d(2 ** n) != prod(fd_primes(n)): bad.append(n)
    return R(not bad, "least number with 2^n divisors by exhaustive search equals the product of the first n of "
             "2,3,4,5,7,9,11,13,16,17,... (primes, squares, fourth powers, ...), n <= 16", {"bad": bad})

def r86():
    holds = [n for n in range(1, 3001) if (n + 2) ** (2 * n) < (n + 1) ** (2 * n + 1)]
    ok = holds == list(range(3, 3001))
    return R(ok, "reconstructed easy verification behind 'if n >= 3' in (252)->(253): n log((n+2)/(n+1)) / log(n+1) < 1/2, "
             "i.e. (n+2)^(2n) < (n+1)^(2n+1), exact for n <= 3000", {"fails for n": [n for n in range(1, 10) if n not in holds]})

def r87():
    rnd = random.Random(49); bad = []
    for _ in range(300):
        M = rnd.randint(2, 10 ** 5); k = rnd.randint(1, 5)
        if dcount(M ** k) != prod(1 + k * e for e in factor(M).values()): bad.append((M, k))
    return R(not bad, "exact core d(M^n) = prod (1 + n a_p) behind (254)-(255), 300 random cases", {"bad": bad})

def lcm_upto(N):
    r = 1
    for k in range(1, N + 1): r = r * k // gcd(r, k)
    return r

def r88():
    bad = []; l = 1
    for N in range(1, 1501):
        l = l * N // gcd(l, N)
        f257 = prod(p ** flog(N, p) for p in PR if p <= N)
        f258 = 1; k = 1
        while iroot(N, k) >= 2: f258 *= primorial_upto(iroot(N, k)); k += 1
        d259 = prod(Fr(j + 1, j) ** PI[iroot(N, j)] for j in range(1, k)) if N >= 2 else Fr(1)
        if not (l == f257 == f258 and d259 == dcount(l)): bad.append(N)
    return R(not bad, "N <= 1500: lcm(1..N) = prod p^[log N/log p] = prod_k (2.3...N^(1/k)), d(lcm) = prod ((k+1)/k)^pi(N^(1/k))",
             {"bad": bad[:5]})

def r90():
    bad = []
    for N in range(4, 1501):
        s = isqrt(N); K = s - 1
        a = {p: sum(N // p ** j for j in range(1, 40) if p ** j <= N) for p in PR if p <= N}
        for k in range(1, K + 1):
            for p in PR:
                if p > N // k: break
                if p > N // (k + 1) and a[p] != k: bad.append((N, p))
        dN = prod(e + 1 for e in a.values())
        dd = prod((1 + k) ** (PI[N // k] - PI[N // (k + 1)]) for k in range(1, K + 1)) * \
             prod(a[p] + 1 for p in a if p <= N // (K + 1))
        if dd != dN: bad.append((N, "265"))
        if N <= 300 and dcount(factorial(N)) != dN: bad.append((N, "263"))
    return R(not bad, "4 <= N <= 1500: Legendre indices; primes in (N/(k+1), N/k] appear exactly k times for "
             "k <= [sqrt N]-1; d(N!) split as in (264)-(265)", {"bad": bad[:5]})

def r92():
    bad = []
    for p in PR[:12]:
        N = prod(q ** (q - 1) for q in PR if q <= p)
        dN = dcount(N)
        if dN != primorial_upto(p) or dcount(dN) != 2 ** PI[p]: bad.append(p)
    return R(not bad, "N = 2^1 3^2 5^4 ... p^(p-1): d(N) = 2.3.5...p and dd(N) = 2^pi(p), first 12 primes", {"bad": bad})

CHECKS = {
    "P15-R01": r01, "P15-R03": r03, "P15-R04": r04, "P15-R05": r05, "P15-R06": r06, "P15-R07": r07,
    "P15-R08": r08, "P15-R09": r09, "P15-R10": r10, "P15-R12": r12, "P15-R13": r13, "P15-R15": r15,
    "P15-R17": r17, "P15-R18": r18, "P15-R19": r19, "P15-R20": r20, "P15-R21": r21, "P15-R22": r22,
    "P15-R23": r23, "P15-R24": r24, "P15-R25": r25, "P15-R26": r26, "P15-R27": r27, "P15-R28": r28,
    "P15-R29": r29, "P15-R30": r30, "P15-R31": r31, "P15-R32": r32, "P15-R33": r33, "P15-R34": r34,
    "P15-R35": r35, "P15-R36": r36, "P15-R37": r37, "P15-R38": r38, "P15-R39": r39, "P15-R40": r40,
    "P15-R41": r41, "P15-R43": r43, "P15-R45": r45, "P15-R46": r46, "P15-R47": r47, "P15-R49": r49,
    "P15-R50": r50, "P15-R53": r53, "P15-R54": r54, "P15-R55": r55, "P15-R56": r56, "P15-R57": r57,
    "P15-R58": r58, "P15-R59": r59, "P15-R60": r60, "P15-R62": r62, "P15-R63": r63, "P15-R64": r64,
    "P15-R65": r65, "P15-R66": r66, "P15-R67": r67, "P15-R68": r68, "P15-R69": r69, "P15-R70": r70,
    "P15-R71": r71, "P15-R72": r72, "P15-R73": r73, "P15-R77": r77, "P15-R79": r79, "P15-R81": r81,
    "P15-R82": r82, "P15-R83": r83, "P15-R84": r84, "P15-R85": r85, "P15-R86": r86, "P15-R87": r87,
    "P15-R88": r88, "P15-R90": r90, "P15-R92": r92,
}

# ----------------------------------------------------------------------------- sequences
def _h(n): return HCN[n][0]
def seq_hcn(n): return HCN[n][0]                         # HCN, n = 0 -> 1
def seq_d_hcn(n): return HCN[n][2]
def seq_dd_hcn(n): return dcount(HCN[n][2])
def seq_p1_hcn(n): return PR[len(HCN[n][1]) - 1] if HCN[n][1] else 1
def seq_a2_hcn(n): return HCN[n][1][0] if HCN[n][1] else 0
def seq_omega_hcn(n): return len(HCN[n][1])
_FLAT = [e for h in HCN for e in (list(h[1]) + [0])]
def seq_exps_flat(n): return _FLAT[n]                    # exponent vectors of HCN, each terminated by 0
def seq_shcn(n): return shcn_sequence(n + 1)[n]          # superior HCN, n = 0 -> 2
def seq_shcn_pi(n): return crit()[n][1]                  # pi_n of section 36
def seq_shcn_r(n): return crit()[n][2]                   # r with x_n = log pi_n / log(1+1/r)
def seq_least_2pow(n): return prod(fd_primes(n))         # least number with 2^n divisors
def seq_fd(n): return fd_primes(n + 1)[n]                # 2,3,4,5,7,9,11,13,16,...
def seq_d(n): return dtab()[n] if n >= 1 else 0
def seq_D(n): return sum(n // k for k in range(1, n + 1))
def seq_lcm(n): return lcm_upto(n) if n >= 1 else 1
def seq_d_lcm(n): return dcount(lcm_upto(n)) if n >= 1 else 1
def seq_d_fact(n):
    a = [sum(n // p ** j for j in range(1, 40) if p ** j <= n) for p in PR if p <= n]
    return prod(e + 1 for e in a)
def seq_hcn_ratio_num(n): f = Fr(HCN[n + 1][0], HCN[n][0]); return f.numerator
def seq_hcn_ratio_den(n): f = Fr(HCN[n + 1][0], HCN[n][0]); return f.denominator
def seq_hcn_rows(n):  # p_1, p_2, ..., p_a2 of each HCN (second standard form), each list terminated by 0
    flat = [x for h in HCN[1:] for x in (rows_of(h[1]) + [0])]
    return flat[n]

def seq_hcn_big(n): return hcn_big()[n][0]              # every HCN <= 10^34 (343 terms, n = 0 -> 1)
def seq_d_hcn_big(n): return hcn_big()[n][2]
def seq_shcn_d(n): return dcount(shcn_sequence(n + 1)[n]) if shcn_sequence(n + 1)[n] <= HR_LIMIT else \
    d_ex([e for e in factor(shcn_sequence(n + 1)[n]).values()])

SEQUENCES = {
    "P15-R64_hcn_big": (seq_hcn_big, 343), "P15-R64_d_hcn_big": (seq_d_hcn_big, 343), "P15-R70_d": (seq_shcn_d, 30),
    "P15-R21": (seq_hcn, len(HCN)), "P15-R21_d": (seq_d_hcn, len(HCN)), "P15-R21_dd": (seq_dd_hcn, len(HCN)),
    "P15-R24_p1": (seq_p1_hcn, len(HCN)), "P15-R45_a2": (seq_a2_hcn, len(HCN)), "P15-R23_omega": (seq_omega_hcn, len(HCN)),
    "P15-R23_exps": (seq_exps_flat, len(_FLAT)), "P15-R30_rows": (seq_hcn_rows, 400),
    "P15-R57_ratio_num": (seq_hcn_ratio_num, len(HCN) - 1), "P15-R57_ratio_den": (seq_hcn_ratio_den, len(HCN) - 1),
    "P15-R70": (seq_shcn, 40), "P15-R73_pi": (seq_shcn_pi, 50), "P15-R73_r": (seq_shcn_r, 50),
    "P15-R85": (seq_least_2pow, 16), "P15-R85_fd": (seq_fd, 60), "P15-R03": (seq_d, 1000), "P15-R01": (seq_D, 300),
    "P15-R88": (seq_lcm, 60), "P15-R88_d": (seq_d_lcm, 200), "P15-R90": (seq_d_fact, 120),
}

def run_all():
    out = []
    for k, f in CHECKS.items():
        try:
            r = f()
        except Exception as e:  # report, never hide
            r = {"holds": False, "tested": "exception", "detail": repr(e)}
        row = {"id": k, "holds": r["holds"], "tested": r["tested"], "detail": r["detail"]}
        print(json.dumps(row, default=str)); sys.stdout.flush()
        out.append(row)
    return out

if __name__ == "__main__":
    res = run_all()
    with open(os.path.join(_HERE, "..", "outputs", "P15_checks.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
