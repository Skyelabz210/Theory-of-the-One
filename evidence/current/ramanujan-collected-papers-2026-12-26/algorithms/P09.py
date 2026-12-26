"""P09  On the sum of the square roots of the first n natural numbers (J. Indian Math. Soc. 7 (1915) 173-175;
Collected Papers pp. 47-49)

Exact cores
 * (1), (4), (7), (8), (10), (14) are EXACT telescoping identities: with a = sqrt n, b = sqrt(n+1) and b^2 - a^2 = 1,
   every term is a polynomial in a, b (1/(a+b) = b - a, 1/a = a/n, 1/(ab) = ab/(n(n+1))).  They are checked exactly in the
   ring Q[a, b]/(a^2 - n, b^2 - n - 1) for each n.
 * (2), (3), (5), (6), (11)-(13): identities with zeta(3/2), zeta(5/2), zeta(1/2), pi: certified enclosures only
   (integer square roots give exact dyadic bounds; convexity gives explicit tail bounds).
 * (9) at even r and the coefficients of (15): exact rationals (Bernoulli numbers).
 No floating point; nothing rounded (bounds are proofs).
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403


# ------------------------------------------------------------------ ring Q[a,b]/(a^2-n, b^2-n-1)
def mul(x, y, n):
    c1, ca, cb, cab = x
    d1, da, db, dab = y
    N, M = F(n), F(n + 1)
    return (c1 * d1 + ca * da * N + cb * db * M + cab * dab * N * M,
            c1 * da + ca * d1 + cb * dab * M + cab * db * M,
            c1 * db + cb * d1 + ca * dab * N + cab * da * N,
            c1 * dab + cab * d1 + ca * db + cb * da)


def add(*xs):
    return tuple(sum(t) for t in zip(*xs))


def sc(k, x):
    return tuple(F(k) * t for t in x)


ONE = (F(1), F(0), F(0), F(0))
A_ = (F(0), F(1), F(0), F(0))
B_ = (F(0), F(0), F(1), F(0))
AB_ = (F(0), F(0), F(0), F(1))


def pw(x, k, n):
    r = ONE
    for _ in range(k):
        r = mul(r, x, n)
    return r


def halfpow(n, e2, which):
    """(n or n+1)^(e2/2) as a ring element (requires base > 0 when e2 < 0)"""
    base = n if which == "a" else n + 1
    el = A_ if which == "a" else B_
    if e2 % 2 == 0:
        return sc(F(base) ** (e2 // 2), ONE)
    return sc(F(base) ** ((e2 - 1) // 2), el)


def D(k, n):
    return pw(add(B_, sc(-1, A_)), k, n)                    # (b-a)^k = (a+b)^-k


def Dab(k, n):
    return mul(D(k, n), sc(F(1, n * (n + 1)), AB_), n)     # (a+b)^-k/(ab)


def telescopes(f2, P, corr, n):
    """sum_{j<=n} j^(f2/2) = C + sum c_i n^(e_i/2) + sum_v g(n+v), g = sum d (a+b)^-k [/(ab)].
    Exact condition: f(n+1) = P(n+1) - P(n) - g(n)."""
    lhs = halfpow(n, f2, "b")
    rhs = sc(0, ONE)
    for coef, e2 in P:
        rhs = add(rhs, sc(coef, add(halfpow(n, e2, "b"), sc(-1, halfpow(n, e2, "a")))))
    for coef, kind, k in corr:
        g = D(k, n) if kind == "D" else Dab(k, n)
        rhs = add(rhs, sc(-coef, g))
    return lhs == rhs


def tele_check(label, f2, P, corr, n0):
    bad = [n for n in range(n0, 401) if not telescopes(f2, P, corr, n)]
    return result(not bad, "exact in Q[sqrt n, sqrt(n+1)] for n = %d..400" % n0, "%s; failures %s" % (label, bad[:10]))


EQ1 = (1, [(F(2, 3), 3), (F(1, 2), 1)], [(F(1, 6), "D", 3)])
EQ4 = (3, [(F(2, 5), 5), (F(1, 2), 3), (F(1, 8), 1)], [(F(1, 40), "D", 5)])
EQ7 = (5, [(F(2, 7), 7), (F(1, 2), 5), (F(5, 24), 3)], [(F(-1, 96), "D", 3), (F(1, 224), "D", 7)])
EQ8 = (7, [(F(2, 9), 9), (F(1, 2), 7), (F(7, 24), 5), (F(-7, 384), 1)], [(F(-1, 192), "D", 5), (F(1, 1152), "D", 9)])
EQ10 = (-1, [(F(2), 1), (F(1, 2), -1)], [(F(-1, 2), "Dab", 3)])
EQ14 = (1, [(F(2, 3), 3), (F(1, 2), 1), (F(1, 24), -1)], [(F(-1, 24), "Dab", 5)])


def r01():
    return tele_check("sqrt1+...+sqrt n = C1 + 2/3 n sqrt n + 1/2 sqrt n + 1/6 sum_v (sqrt(n+v)+sqrt(n+v+1))^-3", *EQ1, 0)


def r04():
    return tele_check("1 sqrt1 + ... + n sqrt n = C2 + 2/5 n^2 sqrt n + 1/2 n sqrt n + 1/8 sqrt n + 1/40 sum_v (...)^-5", *EQ4, 0)


def r07():
    return tele_check("sum k^2 sqrt k = C3 + sqrt n (2/7 n^3 + 1/2 n^2 + 5/24 n) - 1/96 sum(...)^-3 + 1/224 sum(...)^-7", *EQ7, 0)


def r08():
    return tele_check("sum k^3 sqrt k = C4 + sqrt n (2/9 n^4 + 1/2 n^3 + 7/24 n^2 - 7/384) - 1/192 sum(...)^-5 + 1/1152 sum(...)^-9", *EQ8, 0)


def r10():
    return tele_check("sum 1/sqrt k = C0 + 2 sqrt n + 1/(2 sqrt n) - 1/2 sum_v (...)^-3/sqrt((n+v)(n+v+1))", *EQ10, 1)


def r14():
    return tele_check("sum sqrt k = C1 + 2/3 n sqrt n + 1/2 sqrt n + 1/(24 sqrt n) - 1/24 sum_v (...)^-5/sqrt((n+v)(n+v+1))", *EQ14, 1)


# ------------------------------------------------------------------ certified constants
BB = 200
SC = 1 << BB


def dy(k, e2):
    return dyadic_pow_half(k, e2, BB)


def sum_dy(N, e2):
    lo = hi = 0
    for k in range(1, N + 1):
        l, h = dy(k, e2)
        lo += l
        hi += h
    return (F(lo, SC), F(hi, SC))


def hp(N, e2):
    l, h = dy(N, e2)
    return (F(l, SC), F(h, SC))


def zeta_half_odd(e, M=3000):
    """zeta(e/2), e odd >= 3: partial sum to M + convexity tail [int_{M+1} + f(M+1)/2, int_{M+1/2}]"""
    S = sum_dy(M, -e)
    s = F(e, 2)
    # int_X^inf x^-s dx = X^(1-s)/(s-1) = X^(-(e-2)/2) * 2/(e-2)
    lo_int = i_scale(F(2, e - 2), hp(M + 1, -(e - 2)))
    half_f = i_scale(F(1, 2), hp(M + 1, -e))
    up = i_scale(F(2, e - 2), sqrt_of_interval(i_pow(i_inv(i_pt(F(2 * M + 1, 2))), e - 2), BB))
    tail = (lo_int[0] + half_f[0], up[1])
    return i_add(S, tail)


def C1_enclosure(N=400):
    X = i_sub(i_sub(i_sub(sum_dy(N, 1), i_scale(F(2, 3), hp(N, 3))), i_scale(F(1, 2), hp(N, 1))), i_scale(F(1, 24), hp(N, -1)))
    tail = F(1, 24 * 32) * (F(1, N ** 3) * hp(N, -1)[1] + F(2, 5) * hp(N, -5)[1])     # (1/24) sum_{v>=N} (2 sqrt v)^-5 / v
    return (X[0], X[1] + tail)


def C2_enclosure(N=400):
    X = i_sub(i_sub(i_sub(sum_dy(N, 3), i_scale(F(2, 5), hp(N, 5))), i_scale(F(1, 2), hp(N, 3))), i_scale(F(1, 8), hp(N, 1)))
    tail = F(1, 40 * 32) * (hp(N, -5)[1] + F(2, 3) * hp(N, -3)[1])
    return (X[0] - tail, X[1])


def C0_enclosure(N=2000):
    X = i_sub(i_sub(sum_dy(N, -1), i_scale(2, hp(N, 1))), i_scale(F(1, 2), hp(N, -1)))
    tail = F(1, 16) * (hp(N, -5)[1] + F(2, 3) * hp(N, -3)[1])
    return (X[0], X[1] + tail)


def r02():
    PI = pi_interval(40)
    z = zeta_half_odd(3)
    C1 = C1_enclosure()
    val = i_neg(i_div(z, i_scale(4, PI)))
    ok = C1[0] <= val[1] and val[0] <= C1[1]
    return result(ok, "certified: C1 from (14) at n = 400 vs -zeta(3/2)/(4 pi) (zeta tail by convexity)",
                  {"C1": interval_str(C1, 10), "-(1/(4pi))(1/1sqrt1 + 1/2sqrt2 + ...)": interval_str(val, 10), "agree": ok})


def T_enc(v, k):
    """(sqrt(v+1) - sqrt v)^k enclosure"""
    b = hp(v + 1, 1)
    a = hp(v, 1) if v > 0 else (F(0), F(0))
    d = (b[0] - a[1], b[1] - a[0])
    return (d[0] ** k, d[1] ** k)


def int_T3_from(X):
    """int_X^inf (sqrt(v+1) - sqrt v)^3 dv = 2(a^3 + b^3) - 8/5 (b^5 - a^5), a = sqrt X, b = sqrt(X+1)"""
    a = sqrt_interval(F(X), BB)
    b = sqrt_interval(F(X) + 1, BB)
    a3, a5 = i_pow(a, 3), i_pow(a, 5)
    b3, b5 = i_pow(b, 3), i_pow(b, 5)
    return i_sub(i_scale(2, i_add(a3, b3)), i_scale(F(8, 5), i_sub(b5, a5)))


def r03():
    PI = pi_interval(40)
    z = zeta_half_odd(3)
    V = 3000
    S = (F(0), F(0))
    for v in range(0, V + 1):
        S = i_add(S, T_enc(v, 3))
    t_lo = i_add(int_T3_from(V + 1), i_scale(F(1, 2), T_enc(V + 1, 3)))
    t_hi = int_T3_from(F(2 * V + 1, 2))
    tot = (S[0] + t_lo[0], S[1] + t_hi[1])
    lhs = i_mul(i_scale(2, PI), tot)
    rhs = i_scale(3, z)
    ok = lhs[0] <= rhs[1] and rhs[0] <= lhs[1]
    return result(ok, "certified: v = 0..3000 + convexity tail with the exact antiderivative",
                  {"2pi{1/(sqrt0+sqrt1)^3 + 1/(sqrt1+sqrt2)^3 + ...}": interval_str(lhs, 8), "3{1/(sqrt1)^3 + 1/(sqrt2)^3 + ...}": interval_str(rhs, 8), "agree": ok})


def r05():
    PI = pi_interval(40)
    z = zeta_half_odd(5)
    C2 = C2_enclosure()
    val = i_neg(i_div(i_scale(3, z), i_scale(16, i_mul(PI, PI))))
    ok = C2[0] <= val[1] and val[0] <= C2[1]
    return result(ok, "certified: C2 from (4) at n = 400 vs -3 zeta(5/2)/(16 pi^2)",
                  {"C2": interval_str(C2, 10), "-(3/(16pi^2))(1/1^2sqrt1 + 1/2^2sqrt2 + ...)": interval_str(val, 10), "agree": ok})


def r06():
    PI = pi_interval(40)
    z = zeta_half_odd(5)
    V = 3000
    S = (F(0), F(0))
    for v in range(0, V + 1):
        S = i_add(S, T_enc(v, 5))
    # T5(v) <= (2 sqrt v)^-5 ; tail_{v>V} <= (1/32) * (2/3) V^-3/2
    tail = F(1, 48) * hp(V, -3)[1]
    tot = (S[0], S[1] + tail)
    lhs = i_mul(i_scale(2, i_mul(PI, PI)), tot)
    rhs = i_scale(15, z)
    ok = lhs[0] <= rhs[1] and rhs[0] <= lhs[1]
    return result(ok, "certified", {"2pi^2{1/(sqrt0+sqrt1)^5 + 1/(sqrt1+sqrt2)^5 + ...}": interval_str(lhs, 7),
                                    "15{1/(sqrt1)^5 + 1/(sqrt2)^5 + ...}": interval_str(rhs, 7), "agree": ok})


def r09():
    """constant in the summation of 1^(r-1) + 2^(r-1) + ... : 2 Gamma(r) cos(pi r/2) zeta(r)/(2pi)^r.
    Exact at even r: it equals (-1)^(r/2) B_r/r (Ramanujan's B); compare with the constant left over by the exact
    Euler-Maclaurin polynomial of sum_{k<=n} k^(r-1) (a terminating identity)."""
    bad = []
    for r in range(2, 31, 2):
        m = r - 1
        formula = F((-1) ** (r // 2)) * BR(r) / r
        for n in (1, 2, 5, 9):
            S = sum(F(k) ** m for k in range(1, n + 1))
            em = F(n) ** (m + 1) / (m + 1) + F(n) ** m / 2
            j = 1
            while 2 * j - 1 <= m:
                fall = 1
                for t in range(2 * j - 1):
                    fall *= (m - t)
                Bmod = F((-1) ** (j + 1)) * BR(2 * j)
                em += Bmod / factorial(2 * j) * fall * F(n) ** (m - 2 * j + 1)
                j += 1
            if S - em != formula:
                bad.append((r, n))
    return result(not bad, "even r = 2..30 (exact rationals)",
                  "2 Gamma(r) cos(pi r/2) zeta(r)/(2pi)^r = (-1)^{r/2} B_r/r is exactly the constant of sum k^(r-1); failures %s" % bad)


def eta_half():
    J = 3000
    lo = hi = 0
    for j in range(1, J + 1):
        a = dy(2 * j - 1, -1)
        b = dy(2 * j, -1)
        lo += a[0] - b[1]
        hi += a[1] - b[0]
    S = (F(lo, SC), F(hi, SC))
    # g(j) = int_{2j-1}^{2j} t^-3/2 /2 dt is convex, decreasing; int_X^inf g = sqrt(2X) - sqrt(2X-1)
    def tailint(X):
        return i_sub(sqrt_interval(2 * F(X), BB), sqrt_interval(2 * F(X) - 1, BB))
    gJ1 = i_sub(hp(2 * J + 1, -1), hp(2 * J + 2, -1))
    t_lo = i_add(tailint(J + 1), i_scale(F(1, 2), gJ1))
    t_hi = tailint(F(2 * J + 1, 2))
    return (S[0] + t_lo[0], S[1] + t_hi[1])


def r11():
    C0 = C0_enclosure()
    rows = []
    ok = True
    for n in (10, 100, 1000):
        S = sum_dy(n, -1)
        diff = i_sub(i_sub(S, i_scale(2, hp(n, 1))), C0)
        bnd = i_scale(F(1, 2), hp(n, -1))
        good = diff[0] >= 0 and diff[1] <= bnd[1]
        ok = ok and good
        rows.append({"n": n, "sum - 2 sqrt n - C0": interval_str(diff, 8)})
    return result(ok, "certified, n = 10, 100, 1000", {"(11): 1/sqrt1 + ... + 1/sqrt n - 2 sqrt n -> C0 (difference in (0, 1/(2 sqrt n)])": ok, "rows": rows})


def r12():
    C0 = C0_enclosure()
    eta = eta_half()
    s2 = sqrt_interval(F(2), BB)
    val = i_neg(i_mul(i_add(i_pt(1), s2), eta))
    ok = C0[0] <= val[1] and val[0] <= C0[1]
    return result(ok, "certified: C0 from (10) at n = 2000 vs -(1+sqrt2)(1/sqrt1 - 1/sqrt2 + 1/sqrt3 - ...)",
                  {"C0": interval_str(C0, 7), "-(1+sqrt2) eta(1/2)": interval_str(val, 7), "agree": ok})


def em_coeff(j):
    """coefficient of n^(1/2 - 2j + 1) in the Euler-Maclaurin expansion of sum sqrt k: B_2j/(2j)! (1/2)(1/2-1)...(1/2-2j+2)"""
    fall = F(1)
    for t in range(2 * j - 1):
        fall *= (F(1, 2) - t)
    Bmod = F((-1) ** (j + 1)) * BR(2 * j)
    return Bmod / factorial(2 * j) * fall


def r15():
    cs = [em_coeff(j) for j in range(1, 6)]
    coef_ok = cs[0] == F(1, 24) and cs[1] == F(-1, 1920) and cs[2] == F(1, 9216)
    # enveloping on differences (C1 cancels): sum_{k=n+1}^{m} sqrt k vs E_p(m) - E_p(n)
    bad = []
    for n, m in ((5, 9), (10, 40), (20, 100)):
        S = i_sub(sum_dy(m, 1), sum_dy(n, 1))
        for p in range(1, 4):
            def E(x):
                v = i_add(i_scale(F(2, 3), hp(x, 3)), i_scale(F(1, 2), hp(x, 1)))
                for j in range(1, p + 1):
                    v = i_add(v, i_scale(em_coeff(j), hp(x, 3 - 4 * j)))
                return v
            nxt = lambda x: abs(em_coeff(p + 1)) * hp(x, 3 - 4 * (p + 1))[1]
            err = i_sub(S, i_sub(E(m), E(n)))
            if not (abs(err[0]) <= nxt(m) + nxt(n) and abs(err[1]) <= nxt(m) + nxt(n)):
                bad.append((n, m, p))
    return result(coef_ok and not bad, "exact coefficients; certified enveloping on differences",
                  {"coefficients 1/24, -1/1920, 1/9216 (then %s, %s)" % (frac_str(cs[3]), frac_str(cs[4])): coef_ok,
                   "C1 + 2/3 n sqrt n + 1/2 sqrt n + 1/(24 sqrt n) - 1/(1920 n^2 sqrt n) + 1/(9216 n^4 sqrt n) - ... enveloping": "holds" if not bad else bad})


def floor_sum_sqrt(n):
    if n == 0:
        return 0
    S = sum_dy(n, 1)
    a = S[0].numerator // S[0].denominator
    b = S[1].numerator // S[1].denominator
    if a != b:
        raise ArithmeticError("enclosure straddles an integer")
    return a


def r16():
    """integer core: Ramanujan's expansion (14)/(15) with the certified constant C1 reproduces the exact integer
    parts floor(sqrt1 + ... + sqrt n) for n = 1..1500."""
    C1 = C1_enclosure()
    bad = []
    amb = 0
    for n in range(1, 1501):
        base = i_add(i_add(i_scale(F(2, 3), hp(n, 3)), i_scale(F(1, 2), hp(n, 1))), C1)
        # (14): sum = base + 1/(24 sqrt n) - (1/24) sum_v T5/sqrt(..), the last sum in [0, (1/32)(n^-7/2 + (2/5) n^-5/2)]
        corr = F(1, 24 * 32) * (F(1, n ** 3) * hp(n, -1)[1] + F(2, 5) * hp(n, -5)[1])
        enc = (base[0] + F(1, 24) * hp(n, -1)[0] - corr, base[1] + F(1, 24) * hp(n, -1)[1])
        a = enc[0].numerator // enc[0].denominator
        b = enc[1].numerator // enc[1].denominator
        if a != b:
            amb += 1
            continue
        if a != floor_sum_sqrt(n):
            bad.append(n)
    return result(not bad, "n = 1..1500", "floor of C1 + 2/3 n^1.5 + 1/2 n^0.5 + 1/(24 n^0.5) - (tail of (14)) equals the exact floor of the sum; "
                  "mismatches %s; undecided (enclosure straddles an integer) %d" % (bad[:10], amb))


def seq_floor_sqrt_sum(n):
    return sum(isqrt(k) for k in range(1, n + 1))


def seq_floor_of_sum_sqrt(n):
    return floor_sum_sqrt(n)


CHECKS = {"P09-R01": r01, "P09-R02": r02, "P09-R03": r03, "P09-R04": r04, "P09-R05": r05, "P09-R06": r06,
          "P09-R07": r07, "P09-R08": r08, "P09-R09": r09, "P09-R10": r10, "P09-R11": r11, "P09-R12": r12,
          "P09-R13": r14, "P09-R14": r15, "P09-R15": r16}

SEQUENCES = {"P09-R15_floor(sqrt1+...+sqrt n)": (seq_floor_of_sum_sqrt, 200),
             "P09-R15_sum_isqrt(k)_k<=n": (seq_floor_sqrt_sum, 200),
             "P09-R14_EM_coefficient_numerators": (lambda n: em_coeff(n + 1).numerator, 12),
             "P09-R14_EM_coefficient_denominators": (lambda n: em_coeff(n + 1).denominator, 12)}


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
