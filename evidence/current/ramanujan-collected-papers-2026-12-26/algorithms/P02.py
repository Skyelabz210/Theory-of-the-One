"""P02  On Question 330 of Prof. Sanjana (J. Indian Math. Soc. 4 (1912) 59-61; Collected Papers pp. 15-17)

Ramanujan's objects:
  f(p) = 1/(1+p) + (1/2) 1/(3+p) + (1.3/2.4) 1/(5+p) + ... = int_0^1 t^p (1-t^2)^(-1/2) dt = 1/2 int_0^1 x^((p-1)/2)(1-x)^(-1/2) dx
  f(p) = (pi/2) {phi(0) - p phi(1) + p^2 phi(2) - ...},  phi(n) = (2/pi) sum a_k/(2k+1)^(n+1),  a_k = (1.3...(2k-1))/(2.4...2k)
  log f(p) = log(pi/2) - p sigma_1 + p^2 sigma_2/2 - p^3 sigma_3/3 + ...,  sigma_n = 1 - 1/2^n + 1/3^n - ...
  n phi(n) = sigma_1 phi(n-1) + sigma_2 phi(n-2) + ... + sigma_n phi(0)
Exact cores: integer-weight partial sums (a_k 2^B as integers), certified enclosures of pi, log 2, zeta(3),
Catalan's G and Gamma(1/4)^2/(4 sqrt(2 pi)) = pi/(2 M(1, sqrt 2)) (AGM with integer square roots).
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403

BITS = 160
ONE = 1 << BITS


def a_scaled(k):
    """integer enclosure (lo, hi) of 2^BITS * a_k, a_k = C(2k,k)/4^k"""
    num = comb(2 * k, k) << BITS
    den = 4 ** k
    q = num // den
    return (q, q) if q * den == num else (q, q + 1)


def series_enclosure(lin, mexp, N):
    """S = sum_{k>=0} a_k/(lin(k))^mexp, lin(k) = alpha k + beta (positive integer), enclosed.
    Partial sum to N-1 from integer bounds; tail bound: a_k decreasing, so
    tail <= a_N * sum_{k>=N} 1/lin(k)^m <= a_N * (1/lin(N)^m + 1/(alpha (m-1) lin(N)^(m-1)))  (m >= 2)."""
    lo = 0
    hi = 0
    for k in range(N):
        al, ah = a_scaled(k)
        d = lin(k) ** mexp
        lo += al // d
        hi += -((-ah) // d)
    aN = F(comb(2 * N, N), 4 ** N)
    L = lin(N)
    alpha = lin(1) - lin(0)
    tail = aN * (F(1, L ** mexp) + F(1, alpha * (mexp - 1) * L ** (mexp - 1)))
    return (F(lo, ONE), F(hi, ONE) + tail)


def f_enclosure(p, N=600):
    """f(p) = sum a_k/(2k+1+p), p >= 0 integer.  Uses a_k - a_{k+1} = a_k/(2k+2) (exact telescoping):
    tail T_N = sum_{k>=N} a_k/(2k+1+p) lies between a_N*min(r) and a_N*max(r), r_k = (2k+2)/(2k+1+p) monotone -> limit 1."""
    lo = 0
    hi = 0
    for k in range(N):
        al, ah = a_scaled(k)
        d = 2 * k + 1 + p
        lo += al // d
        hi += -((-ah) // d)
    aN = F(comb(2 * N, N), 4 ** N)
    r = F(2 * N + 2, 2 * N + 1 + p)
    tlo, thi = (aN * min(r, F(1)), aN * max(r, F(1)))
    return (F(lo, ONE) + tlo, F(hi, ONE) + thi)


def dfact(n):
    r = 1
    while n > 1:
        r *= n
        n -= 2
    return r


def r01():
    PI = pi_interval(40)
    bad = []
    rows = []
    for p in range(0, 9):
        enc = f_enclosure(p)
        if p % 2:
            val = i_pt(F(dfact(p - 1), dfact(p)))
        else:
            val = i_scale(F(dfact(p - 1), 2 * dfact(p)), PI)
        ok = enc[0] <= val[1] and val[0] <= enc[1]
        if not ok:
            bad.append(p)
        rows.append({"p": p, "series": interval_str(enc, 7), "closed form": interval_str(val, 7)})
    tele = all(sum(F(comb(2 * k, k), 4 ** k) / (2 * k + 2) for k in range(N)) == 1 - F(comb(2 * N, N), 4 ** N) for N in (10, 50, 200))
    return result(not bad and tele, "p = 0..8, series to 600 terms + exact telescoping tail bounds",
                  {"f(p) = 1/2 B((p+1)/2, 1/2): (p-1)!!/p!! for odd p, (pi/2)(p-1)!!/p!! for even p": "holds" if not bad else bad,
                   "exact telescoping sum_{k<N} a_k/(2k+2) = 1 - a_N (f(1) = 1)": tele, "rows": rows})


def r02():
    # log-expansion coefficients: log f(p) = log(pi/2) - p sigma_1 + ...; exact rational core sigma_n = (1 - 2^{1-n}) S_n
    # and the closed form of f at p = 1 (log f(1) = 0) is r01.  Here: the coefficient structure, exactly, at even n:
    # sigma_n/pi^n = (1 - 2^{1-n}) * 2^{n-1} B_n / n!  (B_n Ramanujan's) for n = 2..40
    ok = True
    for n in range(2, 41, 2):
        z = F(2 ** (n - 1)) * BR(n) / factorial(n)       # zeta(n)/pi^n
        s = (1 - F(1, 2 ** (n - 1))) * z
        PI = pi_interval(40)
        eta = alt_bracket(F((-1) ** (k + 1), k ** n) for k in range(1, 50))
        enc = (s * PI[0] ** n, s * PI[1] ** n)
        if not (enc[0] <= eta[1] and eta[0] <= enc[1]):
            ok = False
    return result(ok, "sigma_n = (1-2^{1-n}) S_n checked n = 2..40 (certified); expansion itself verified through phi(1..3) (R04-R06)",
                  "the coefficients of the log-expansion are the alternating sums sigma_n (consistent with 1/2 B((p+1)/2,1/2) = "
                  "Gamma(1/2)Gamma((p+1)/2)/(2 Gamma(p/2+1)))")


def r03():
    """n phi(n) = sigma_1 phi(n-1) + ... + sigma_n phi(0) is the exact log-derivative identity between the coefficient
    sequences of g = sum phi(n)(-p)^n and log g = sum (-1)^n sigma_n p^n / n. Check as a formal identity with arbitrary
    rational sigma's: build phi from the recurrence, then take the exact power-series log and compare."""
    import random
    rnd = random.Random(330)
    ok = True
    for trial in range(5):
        sig = [F(0)] + [F(rnd.randint(-50, 50), rnd.randint(1, 30)) for _ in range(14)]
        phi = [F(1)]
        for n in range(1, 15):
            phi.append(sum(sig[k] * phi[n - k] for k in range(1, n + 1)) / n)
        g = [phi[n] * (-1) ** n for n in range(15)]
        lg = ps_log1(g, 15)
        target = [F(0)] + [F((-1) ** n) * sig[n] / n for n in range(1, 15)]
        if lg != target:
            ok = False
    return result(ok, "formal identity, 5 random rational sigma-sequences, 14 coefficients",
                  "n phi(n) = sigma_1 phi(n-1) + sigma_2 phi(n-2) + ... (to n terms) is exactly log g = sum (-1)^n sigma_n p^n/n")


def _phi_series(m):
    """(2/pi)^{-1}-free: S_m = sum a_k/(2k+1)^m enclosed (m >= 2)"""
    return series_enclosure(lambda k: 2 * k + 1, m, 900)


def r04():
    PI = pi_interval(40)
    L2 = ln2_interval(60)
    S = _phi_series(2)
    rhs = i_scale(F(1, 2), i_mul(PI, L2))
    ok = S[0] <= rhs[1] and rhs[0] <= S[1]
    return result(ok, "certified, series 900 terms + tail bound",
                  {"phi(1) = 1 + 1/2 1/3^2 + 1.3/2.4 1/5^2 + ... (times 2/pi) = log 2": ok,
                   "series": interval_str(S, 8), "(pi/2) log 2": interval_str(rhs, 8)})


def r05():
    PI = pi_interval(40)
    L2 = ln2_interval(60)
    S = _phi_series(3)
    inner = i_add(i_scale(F(1, 24), i_mul(PI, PI)), i_scale(F(1, 2), i_mul(L2, L2)))
    rhs = i_scale(F(1, 2), i_mul(PI, inner))
    ok = S[0] <= rhs[1] and rhs[0] <= S[1]
    return result(ok, "certified", {"phi(2) = pi^2/24 + (log 2)^2/2": ok, "series": interval_str(S, 9), "closed": interval_str(rhs, 9)})


def r06():
    PI = pi_interval(40)
    L2 = ln2_interval(60)
    Z3 = zeta3_interval(40)
    S = _phi_series(4)
    inner = i_add(i_add(i_scale(F(1, 24), i_mul(i_mul(PI, PI), L2)), i_scale(F(1, 6), i_pow(L2, 3))), i_scale(F(1, 4), Z3))
    rhs = i_scale(F(1, 2), i_mul(PI, inner))
    ok = S[0] <= rhs[1] and rhs[0] <= S[1]
    return result(ok, "certified", {"phi(3) = (pi^2/24) log 2 + (log 2)^3/6 + S_3/4": ok, "series": interval_str(S, 9), "closed": interval_str(rhs, 9)})


def r07():
    """section 2 identity: 1/(b+p) - a/(b+1+p) + a(a-1)/2! /(b+2+p) - ... = Gamma(a+1)Gamma(b+p)/Gamma(a+b+p+1);
    exact for integer a >= 0 (finite sum = a!/((b+p)(b+p+1)...(b+p+a)))."""
    bad = []
    for a in range(0, 12):
        for bp in (F(1, 2), F(1, 3), F(5, 4), F(2), F(7, 3)):
            s = sum(F((-1) ** k * comb(a, k)) / (bp + k) for k in range(a + 1))
            r = F(factorial(a))
            for j in range(a + 1):
                r /= (bp + j)
            if s != r:
                bad.append((a, bp))
    return result(not bad, "a = 0..11, b+p in {1/2, 1/3, 5/4, 2, 7/3}", "exact finite-sum case; failures %s" % bad)


def r08():
    """general recurrence: with phi(m) = sum_k (-1)^k C(a,k)/(b+k)^(m+1) and s_m = sum_k [1/(b+k)^m - 1/(a+b+1+k)^m],
    m phi(m) = s_1 phi(m-1) + s_2 phi(m-2) + ... + s_m phi(0).  Exact when a is a non-negative integer."""
    bad = []
    for a in range(0, 7):
        for b in (F(1, 2), F(1, 3), F(2), F(5, 7)):
            phi = [sum(F((-1) ** k * comb(a, k)) / (b + k) ** (m + 1) for k in range(a + 1)) for m in range(9)]
            s = [None] + [sum(F(1) / (b + k) ** m for k in range(a + 1)) for m in range(1, 9)]
            for m in range(1, 9):
                if m * phi[m] != sum(s[j] * phi[m - j] for j in range(1, m + 1)):
                    bad.append((a, b, m))
    return result(not bad, "a = 0..6, b in {1/2,1/3,2,5/7}, m = 1..8 (exact rationals)",
                  "n phi(n-1)-type recurrence with s_n = 1/b^n - 1/(a+b+1)^n + 1/(b+1)^n - 1/(a+b+2)^n + ...; failures %s" % bad)


def _lemniscate_quarter():
    """Gamma(1/4)^2/(4 sqrt(2 pi)) = pi/(2 M(1, sqrt 2))"""
    PI = pi_interval(40)
    M = agm_interval((F(1), F(1)), sqrt_interval(F(2), 200), steps=7, bits=200)
    return i_div(PI, i_scale(2, M))


def _series_4k1(m, N=1500):
    if m == 1:
        # a_k/(4k+1) = 1/2 (a_k - a_{k+1}) (2k+2)/(2k+1/2): tail in [a_N/2, a_N/2 * (2N+2)/(2N+1/2)]
        lo = 0
        hi = 0
        for k in range(N):
            al, ah = a_scaled(k)
            lo += al // (4 * k + 1)
            hi += -((-ah) // (4 * k + 1))
        aN = F(comb(2 * N, N), 4 ** N)
        return (F(lo, ONE) + aN / 2, F(hi, ONE) + aN / 2 * F(4 * N + 4, 4 * N + 1))
    return series_enclosure(lambda k: 4 * k + 1, m, N)


def _ex(m, factor):
    Q = _lemniscate_quarter()
    S = _series_4k1(m)
    rhs = i_mul(Q, factor)
    ok = S[0] <= rhs[1] and rhs[0] <= S[1]
    return ok, S, rhs


def r09():
    ok, S, rhs = _ex(1, i_pt(1))
    return result(ok, "certified (AGM, Machin, 1500 terms + exact telescoping tail)",
                  {"1 + 1/2 1/5 + 1.3/2.4 1/9 + ... = Gamma(1/4)^2/(4 sqrt(2pi))": ok, "series": interval_str(S, 7), "closed": interval_str(rhs, 7)})


def r10():
    PI = pi_interval(40)
    ok, S, rhs = _ex(2, i_scale(F(1, 4), PI))
    return result(ok, "certified", {"1 + 1/2 1/5^2 + ... = (pi/4) Gamma(1/4)^2/(4 sqrt(2pi))": ok, "series": interval_str(S, 8), "closed": interval_str(rhs, 8)})


def r11():
    PI = pi_interval(40)
    G = catalan_interval()
    fac = i_add(i_scale(F(1, 32), i_mul(PI, PI)), i_scale(F(1, 2), G))
    ok, S, rhs = _ex(3, fac)
    return result(ok, "certified", {"1 + 1/2 1/5^3 + ... = Gamma(1/4)^2/(4 sqrt(2pi)) (pi^2/32 + G/2), G = 1 - 1/3^2 + 1/5^2 - ...": ok,
                                    "series": interval_str(S, 9), "closed": interval_str(rhs, 9)})


def r12():
    PI = pi_interval(40)
    G = catalan_interval()
    fac = i_add(i_scale(F(5, 384), i_pow(PI, 3)), i_scale(F(1, 8), i_mul(PI, G)))
    ok, S, rhs = _ex(4, fac)
    return result(ok, "certified; right side reconstructed (illegible in the OCR)",
                  {"1 + 1/2 1/5^4 + ... = Gamma(1/4)^2/(4 sqrt(2pi)) (5 pi^3/384 + pi G/8)": ok, "series": interval_str(S, 9), "closed": interval_str(rhs, 9)})


def seq_a_num(n):
    return comb(2 * n, n)           # a_n = C(2n,n)/4^n : numerator over 4^n (not reduced)


def seq_dfact_ratio_num(n):
    """f(2n+1) = (2n)!!/(2n+1)!!  numerator (reduced)"""
    return F(dfact(2 * n), dfact(2 * n + 1)).numerator


def seq_dfact_ratio_den(n):
    return F(dfact(2 * n), dfact(2 * n + 1)).denominator


CHECKS = {"P02-R01": r01, "P02-R02": r02, "P02-R03": r03, "P02-R04": r04, "P02-R05": r05, "P02-R06": r06,
          "P02-R07": r07, "P02-R08": r08, "P02-R09": r09, "P02-R10": r10, "P02-R11": r11, "P02-R12": r12}

SEQUENCES = {"P02-R01_central_binomial_numerator_of_a_n_over_4^n": (seq_a_num, 40),
             "P02-R01_f(2n+1)_numerator": (seq_dfact_ratio_num, 40),
             "P02-R01_f(2n+1)_denominator": (seq_dfact_ratio_den, 40)}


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
