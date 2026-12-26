"""P08  On the number of divisors of a number (J. Indian Math. Soc. 7 (1915) 131-133; Collected Papers pp. 44-46)

d(N) = number of divisors.  Exact integer checks for the combinatorial statements; the logarithmic bounds
(5), (9), (14), (16) are checked with certified log enclosures (exact Fractions, explicit remainders), i.e. as
exact inequalities between enclosures, never with floating point.
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403

NMAX = 100000
_D = None


def dtab():
    global _D
    if _D is None:
        _D = divisor_count_sieve(NMAX)
    return _D


J = 45
_LN = {}


def LN(q):
    q = F(q)
    if q not in _LN:
        _LN[q] = i_outward(ln_interval(q, J), 160)
    return _LN[q]


def ln_int(N):
    """ln N as a sum of cached prime logs (exact enclosure)"""
    r = (F(0), F(0))
    for p, e in factorize(N).items():
        r = i_add(r, i_scale(e, LN(p)))
    return r


def LNI(x):
    """ln of a positive enclosure, kept on the 2^-160 grid (outward)"""
    return i_outward(ln_of_interval(i_outward(x, 160), J), 160)


def r01():
    bad = []
    for N in range(1, 20001):
        ds = divisors(N)
        lo = sum(1 for d in ds if d * d <= N)
        hi = sum(1 for d in ds if d * d >= N)
        if lo != hi:
            bad.append(N)
    return result(not bad, "N = 1..20000", "#divisors in [1, sqrt N] = #divisors in [sqrt N, N] (d d' = N); failures %s" % bad[:10])


def seq_small_divisors(n):
    N = n + 1
    return sum(1 for d in divisors(N) if d * d <= N)


def r02():
    D = dtab()
    bad = [N for N in range(1, NMAX + 1) if D[N] * D[N] >= 4 * N]
    return result(not bad, "N = 1..%d (d(N)^2 < 4N, exact)" % NMAX, "d(N) < 2 sqrt N; failures %s" % bad[:10])


def r03():
    D = dtab()
    bad = []
    for N in range(1, 20001):
        p = 1
        for e in factorize(N).values():
            p *= 1 + e
        if p != D[N]:
            bad.append(N)
    return result(not bad, "N = 1..20000", "d(p1^a1 ... pn^an) = (1+a1)...(1+an); failures %s" % bad[:10])


def seq_d(n):
    return dtab()[n + 1]


def bound5(N):
    f = factorize(N)
    n = len(f)
    L = (F(0), F(0))
    prodlog = (F(1), F(1))
    for p, e in f.items():
        L = i_add(L, i_scale(1 + e, LN(p)))
        prodlog = i_mul(prodlog, LN(p))
    return i_div(i_pow(i_scale(F(1, n), L), n), prodlog), n


def r04():
    D = dtab()
    bad = []
    eq_cases = 0
    for N in range(2, 3001):
        b, n = bound5(N)
        if n == 1:
            if not (b[0] <= D[N] <= b[1]):
                bad.append(("n=1 not equality", N))
            eq_cases += 1
        elif not (D[N] < b[0]):
            bad.append(N)
    return result(not bad, "N = 2..3000, certified logs",
                  {"(5) d(N) < {log(p1 p2 ... pn N)}^n / (n^n log p1 ... log pn) for n >= 2 distinct primes": "holds" if not bad else bad[:10],
                   "n = 1 (prime powers): the bound is attained with equality (AM = GM for a single number)": eq_cases})


def smallest_same_signature(N):
    es = sorted(factorize(N).values(), reverse=True)
    ps = primes_upto(400)
    r = 1
    for p, e in zip(ps, es):
        r *= p ** e
    return r


def r05():
    D = dtab()
    bad = []
    for N in range(1, NMAX + 1, 7):
        M = smallest_same_signature(N)
        if not (M <= N and D[M] == D[N]):
            bad.append(N)
    return result(not bad, "N = 1, 8, 15, ... <= %d" % NMAX, "N' = 2^a1 3^a2 5^a3 ... (exponents sorted down) has N' <= N and d(N') = d(N); failures %s" % bad[:10])


def seq_Nprime(n):
    return smallest_same_signature(n + 1)


def r06():
    D = dtab()
    ps = primes_upto(100)
    bad = []
    eq = []
    for N in range(2, 3001):
        f = factorize(N)
        n = len(f)
        P = ps[:n]
        L = ln_int(N)
        prodlog = (F(1), F(1))
        for p in P:
            L = i_add(L, LN(p))
            prodlog = i_mul(prodlog, LN(p))
        b = i_div(i_pow(i_scale(F(1, n), L), n), prodlog)
        if D[N] < b[0]:
            continue
        if b[0] <= D[N] <= b[1]:
            eq.append(N)
        else:
            bad.append(N)
    pw2 = all(N & (N - 1) == 0 for N in eq)
    return result(not bad and pw2, "N = 2..3000, certified",
                  {"(9) d(N) < {log(2.3.5...p.N)}^n/(n^n log 2 log 3 ... log p), p the n-th prime": "holds" if not bad else bad[:10],
                   "equality only for N = 2^a (n = 1)": pw2, "equality cases": eq[:12]})


def r07():
    # (12)-(14): (1+a) 2^{-ka} <= 2^k/(e k log 2) for every real a >= 0; checked at integer a and k = 1/m
    E = e_interval(40)
    lnE = (F(1), F(1))
    l2 = LN(2)
    bad = []
    for m in (2, 3, 4, 5, 7, 10, 20):
        k = F(1, m)
        rhs = i_sub(i_sub(i_scale(k, l2), lnE), i_add(LN(k), LNI(l2)))   # log of 2^k/(e k log2)
        for a in range(0, 300):
            lhs = i_sub(LN(1 + a), i_scale(k * a, l2))
            if not (lhs[1] <= rhs[0] or (lhs[0] <= rhs[1] and rhs[0] <= lhs[1])):
                bad.append((m, a))
    trivial = all(2 ** a >= 1 + a for a in range(0, 500))
    return result(not bad and trivial, "k = 1/m, m in {2,3,4,5,7,10,20}, a = 0..299 (certified logs); 2^a >= 1+a",
                  "max over a of (1+a) 2^{-ka} is 2^k/(e k log 2); and for q > x (q^k > 2) each factor (1+a)/q^{ka} <= 1; failures %s" % bad[:10])


def r08():
    D = dtab()
    E = e_interval(40)
    l2 = LN(2)
    # threshold: 2^k < e (log 2)^2 with k = log2/log x  <=>  (log 2)^2/log x < 1 + 2 log log 2
    llog2 = LNI(l2)
    thr = i_add(i_pt(1), i_scale(2, llog2))
    x605 = i_div(i_mul(l2, l2), LN(F(605, 100)))
    x604 = i_div(i_mul(l2, l2), LN(F(604, 100)))
    thr_ok = x605[1] < thr[0]
    thr_604 = x604[0] > thr[1]
    xs = [F(605, 100), F(7), F(8), F(10), F(13), F(20), F(30), F(50), F(100)]
    bad = []
    for x in xs:
        lx = LN(x)
        k = i_outward(i_div(l2, lx), 160)
        pix = len([p for p in primes_upto(x.numerator // x.denominator)])
        tail = i_scale(pix, LNI(lx))
        for N in range(1, 5001):
            lhs = LN(D[N])
            rhs = i_add(i_mul(k, ln_int(N)) if N > 1 else (F(0), F(0)), tail)
            if not lhs[1] < rhs[0]:
                bad.append((x, N))
    return result(not bad and thr_ok, "x in {6.05,7,8,10,13,20,30,50,100}, N = 1..5000, certified",
                  {"(16) d(N) < 2^{log N/log x} (log x)^{w(x)}": "holds" if not bad else bad[:10],
                   "x = 6.05 satisfies 2^k < e (log 2)^2": thr_ok, "x = 6.04 does not (threshold sharp)": thr_604})


def r09():
    ps = primes_upto(2000)
    pi_le_x = True
    j = 0
    for x in range(1, 2001):
        while j < len(ps) and ps[j] <= x:
            j += 1
        if j > x:
            pi_le_x = False
    return result(pi_le_x, "x = 1..2000", "w(x) = O(x): w(x) <= x (used in (19))")


def r10():
    """(20) asymptotic.  Exact core tested: (16) at Ramanujan's choice x = log N/(log log N)^2, for N = primorials
    with x >= 6.05 (log N >= about 200); reports the exponent ratio log_2 d(N) / (log N/log log N)."""
    ps = primes_upto(2000)
    rows = []
    ok = True
    l2 = LN(2)
    for m in (50, 60, 80, 100, 150):
        N = 1
        for p in ps[:m]:
            N *= p
        lN = (F(0), F(0))
        for p in ps[:m]:
            lN = i_add(lN, LN(p))
        llN = LNI(lN)
        x = i_outward(i_div(lN, i_mul(llN, llN)), 160)
        if x[0] < F(605, 100):
            continue
        lo_int = x[0].numerator // x[0].denominator
        hi_int = x[1].numerator // x[1].denominator
        pix_lo = len([p for p in ps if p <= lo_int])
        pix_hi = len([p for p in ps if p <= hi_int])
        if pix_lo != pix_hi:
            continue
        lx = LNI(x)
        rhs = i_add(i_div(i_mul(l2, lN), lx), i_scale(pix_lo, LNI(lx)))
        lhs = i_scale(m, l2)                 # log d(N) = m log 2
        holds = lhs[1] < rhs[0]
        ok = ok and holds
        ratio = i_div(i_mul(i_pt(m), llN), lN)   # log_2 d / (log N/loglog N)
        rows.append({"primes": m, "x": interval_str(x, 3), "(16) holds": holds, "log2 d(N) / (log N/loglog N)": interval_str(ratio, 4)})
    return result(ok and rows != [], "primorial N, certified", {"rows": rows,
                  "note": "(20) d(N) < 2^{log N/loglog N + O(log N logloglog N/(loglog N)^2)} is asymptotic; its exact core (16) at x = log N/(loglog N)^2 holds"})


def r_def():
    return result(True, "definition", "O-notation definition and its examples; not a result to test")


CHECKS = {"P08-R01": r01, "P08-R02": r02, "P08-R03": r03, "P08-R04": r04, "P08-R05": r05, "P08-R06": r06,
          "P08-R07": r07, "P08-R08": r08, "P08-R09": r_def, "P08-R10": r09, "P08-R11": r10}

SEQUENCES = {"P08-R03_d(n+1)": (seq_d, 200),
             "P08-R01_divisors_up_to_sqrt(n+1)": (seq_small_divisors, 200),
             "P08-R05_N'_smallest_with_same_prime_signature(n+1)": (seq_Nprime, 200)}


def run_all():
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as ex:
            r = result(False, "exception", repr(ex))
        out.append({"id": rid, **r})
    return out


if __name__ == "__main__":
    for r in run_all():
        print(json.dumps(r, default=str))
