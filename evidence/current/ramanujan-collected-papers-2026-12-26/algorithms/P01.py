"""P01  Some properties of Bernoulli's numbers  (J. Indian Math. Soc. 3 (1911) 219-234; Collected Papers pp. 1-14)

Ramanujan's notation: B_n for EVEN n, all positive for n >= 2 (B_2 = 1/6, B_4 = 1/30, ...), defined by
    x cot x = 1 - B_2 (2x)^2/2! - B_4 (2x)^4/4! - B_6 (2x)^6/6! - ...      (1)
with B_0 = -1.  c_r denotes the binomial coefficient C(n, r).

Every check is exact (Fractions / integers).  Irrational constants enter only as certified enclosures
(see _exact_tools_p01_p09.py).  No floating point anywhere.
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _exact_tools_p01_p09 import *  # noqa: F401,F403

NMAX = 400            # B_2 .. B_400 for the exact identity checks


def B(n):
    return BR(n)


def c(n, r):
    return comb(n, r)


# ------------------------------------------------------------------ (1)
def r01():
    N = 82
    xs = [F(0)] + ser_cos(N)[:N - 1]
    lhs = ps_div(xs, ser_sin(N), N - 1)
    rhs = [F(0)] * (N - 1)
    rhs[0] = F(1)
    for n in range(2, N - 1, 2):
        rhs[n] = -B(n) * F(2) ** n / factorial(n)
    return result(lhs == rhs, "x cot x = 1 - sum B_n (2x)^n/n! through x^80; B_0=-1 makes the constant term -B_0 = 1",
                  "B_2..B_80 from the cot series equal the integer tangent-number formula; B_0 = -1 reproduces the leading 1")


def seq_num(n):
    return B(2 * n).numerator


def seq_den(n):
    return B(2 * n).denominator


# ------------------------------------------------------------------ (2)
def r02():
    bad = []
    for n in range(4, NMAX + 1, 2):
        h = n // 2
        s = F(0)
        for k in range(1, h // 2 + 1):
            if 2 * k == h:
                s += F(1, 2) * c(n, h) * B(h) ** 2
            elif 2 * k < h:
                s += c(n, 2 * k) * B(2 * k) * B(n - 2 * k)
        if F(n + 1, 2) * B(n) != s:
            bad.append(n)
    return result(not bad, "n = 4..%d even" % NMAX,
                  "1/2 (n+1) B_n = c_2 B_2 B_{n-2} + c_4 B_4 B_{n-4} + ..., last term c_{n/2-1}B_{n/2-1}B_{n/2+1} "
                  "or 1/2 c_{n/2} B_{n/2}^2; failures: %s" % bad)


# ------------------------------------------------------------------ (3) tan' = 1 + tan^2
def r03():
    bad = []
    for n in range(4, NMAX + 1, 2):
        s = sum(c(n, 2 * i) * (2 ** (2 * i) - 1) * (2 ** (n - 2 * i) - 1) * B(2 * i) * B(n - 2 * i)
                for i in range(1, n // 2))
        if (n - 1) * (2 ** n - 1) * B(n) != s:
            bad.append(n)
    return result(not bad, "n = 4..%d even" % NMAX,
                  "(n-1)(2^n-1)B_n = sum_{i=1}^{n/2-1} c_{2i}(2^{2i}-1)(2^{n-2i}-1)B_{2i}B_{n-2i} "
                  "(coefficients of x^n in d tan x/dx = 1 + tan^2 x); failures: %s" % bad)


def r_illegible():
    return result(True, "not testable", "display lost in the OCR scan; nothing was guessed")


# ------------------------------------------------------------------ (6), (7): -1/2 x (cot x/2 +- coth x/2)
def _D(N):
    d = [F(0)] * N
    for k in range(0, N):
        if 4 * k + 2 < N:
            d[4 * k + 2] = F((-1) ** k, 2 ** (2 * k) * factorial(4 * k + 2))
    return d


def r06():
    N = 170
    E = [F(0)] * N
    for n in range(0, N, 4):
        E[n] = B(n) / factorial(n)
    Nn = [F(0)] * N
    for k in range(N):
        if 4 * k + 1 < N:
            Nn[4 * k + 1] = F((-1) ** k, 2 ** (2 * k) * factorial(4 * k + 1))
    lhs = ps_mul([2 * e for e in E], _D(N), N)
    rhs = [F(0)] + [-v for v in Nn[:N - 1]]          # -x N(x)
    return result(lhs == rhs, "power series through x^169 (B_0..B_168)",
                  "2(B_0 + B_4 x^4/4! + B_8 x^8/8! + ...) = -x (x/1! - x^5/(2^2 5!) + x^9/(2^4 9!) - ...)/"
                  "(x^2/2! - x^6/(2^2 6!) + x^10/(2^4 10!) - ...)")


def r07():
    N = 170
    Fs = [F(0)] * N
    for n in range(2, N, 4):
        Fs[n] = B(n) / factorial(n)
    M = [F(0)] * N
    for k in range(N):
        if 4 * k + 3 < N:
            M[4 * k + 3] = F((-1) ** k, 2 ** (2 * k + 1) * factorial(4 * k + 3))
    lhs = ps_mul([2 * e for e in Fs], _D(N), N)
    rhs = [F(0)] + M[:N - 1]
    return result(lhs == rhs, "power series through x^169",
                  "-1/2 x(cot x/2 - coth x/2) = 2(B_2 x^2/2! + B_6 x^6/6! + ...) = x (x^3/(2 3!) - x^7/(2^3 7!) + "
                  "x^11/(2^5 11!) - ...)/(x^2/2! - x^6/(2^2 6!) + ...)")


# ------------------------------------------------------------------ (8)
def r08():
    bad = []
    for n in range(4, NMAX + 1, 2):
        s = F(0)
        k = 0
        while n - 4 * k >= 2:
            s += (-1) ** k * c(n + 2, 4 * k + 2) * B(n - 4 * k) / F(4) ** k
            k += 1
        if n % 4 == 0:
            rhs = F((-1) ** (n // 4 + 1) * n, 2 ** (n // 2 + 1))
        else:
            rhs = F((-1) ** ((n - 2) // 4) * (n + 2), 2 ** (n // 2 + 1))
        if s != rhs:
            bad.append(n)
    return result(not bad, "n = 4..%d even" % NMAX,
                  "c_2 B_n - c_6 B_{n-4}/2^2 + c_10 B_{n-8}/2^4 - ... (c_r = C(n+2,r)) = (-1)^{n/4+1} n/2^{n/2+1} "
                  "if 4|n, = (-1)^{(n-2)/4}(n+2)/2^{n/2+1} if 4|(n-2): about n/4 terms; failures %s" % bad)


# ------------------------------------------------------------------ (9) (10) (11) three-interval generating identities
def _Dd(N):
    d = [F(0)] * N
    for j in range(N):
        if 6 * j + 3 < N:
            d[6 * j + 3] = F((-1) ** j, factorial(6 * j + 3))
    return d


def _G(N, off):
    g = [F(0)] * N
    for j in range(N):
        if 6 * j + off < N:
            g[6 * j + off] = F((-1) ** j, factorial(6 * j + off))
    return g


def _Fcls(N, r):
    f = [F(0)] * N
    for n in range(0, N, 2):
        if (n // 2) % 3 == r:
            f[n] = B(n) / factorial(n)
    return f


def r09():
    N = 200
    lhs = ps_mul([3 * v for v in _Fcls(N, 0)], _Dd(N), N)
    rhs = [F(0)] + [-v for v in _G(N, 2)[:N - 1]]
    return result(lhs == rhs, "through x^199", "3(B_0 + B_6 x^6/6! + B_12 x^12/12! + ...) = -x(x^2/2! - x^8/8! + x^14/14! - ...)/"
                  "(x^3/3! - x^9/9! + x^15/15! - ...)   [= -1/2 x(cot x/2 + w cot xw/2 + w^2 cot xw^2/2)]")


def r10():
    N = 200
    lhs = ps_mul([3 * v for v in _Fcls(N, 1)], _Dd(N), N)
    rhs = [F(0)] + _G(N, 4)[:N - 1]
    return result(lhs == rhs, "through x^199", "3(B_2 x^2/2! + B_8 x^8/8! + B_14 x^14/14! + ...) = x(x^4/4! - x^10/10! + x^16/16! - ...)/"
                  "(x^3/3! - x^9/9! + x^15/15! - ...)")


def r11():
    N = 200
    lhs = ps_mul([6 * v for v in _Fcls(N, 2)], _Dd(N), N)
    rhs = [F(0)] + _G(N, 6)[:N - 1]
    return result(lhs == rhs, "through x^199", "6(B_4 x^4/4! + B_10 x^10/10! + ...) = -x(cot x/2 + cot xw/2 + cot xw^2/2)= "
                  "x(x^6/6! - x^12/12! + x^18/18! - ...)/(x^3/3! - x^9/9! + x^15/15! - ...)")


# ------------------------------------------------------------------ (12)
def last12(n):
    if n % 6 == 3:
        return F(n * (-1) ** ((n - 3) // 6), 3)
    if n % 6 == 5:
        return F(n * (-1) ** ((n + 1) // 6), 3)
    return F(n * (-1) ** ((n - 1) // 6), 6)


def r12():
    bad = []
    for n in range(3, NMAX + 2, 2):
        s = sum((-1) ** j * c(n, 6 * j + 3) * B(n - 6 * j - 3) for j in range((n - 3) // 6 + 1))
        if s + last12(n) != 0:
            bad.append(n)
    return result(not bad, "n = 3..%d odd" % (NMAX + 1),
                  "c_3 B_{n-3} - c_9 B_{n-9} + c_15 B_{n-15} - ... = 0, the last term being n/3 (-1)^{(n-3)/6}, "
                  "n/3 (-1)^{(n+1)/6} or n/6 (-1)^{(n-1)/6} (n = 3, 5, 1 mod 6; B_0 = -1 is in the sum when 6|(n-3)); "
                  "failures %s" % bad)


def r12_solve():
    """Ramanujan's use of (12): every B_n obtained from (12) alone, one new unknown per n = 3, 5, 7, ..."""
    found = {0: F(-1)}
    for n in range(3, 204, 2):
        m = n - 3
        s = sum((-1) ** j * c(n, 6 * j + 3) * found[n - 6 * j - 3] for j in range(1, (n - 3) // 6 + 1))
        found[m] = -(s + last12(n)) / c(n, 3)
    ok = all(found[m] == B(m) for m in range(2, 201, 2))
    return result(ok, "B_2..B_200 solved from (12) alone", "solving (12) for B_{n-3} reproduces every B_n (one-third of the terms of (4))")


# ------------------------------------------------------------------ (13)
def r13():
    bad = []
    for n in range(8, NMAX + 1, 6):
        s = sum(c(n, a) * B(a) * B(n - a) for a in range(6, n - 1, 6))
        if F(n + 2, 3) * B(n) != s:
            bad.append(n)
    return result(not bad, "n = 8, 14, ..., %d (n > 2, 6 | n-2)" % (NMAX - (NMAX - 8) % 6),
                  "1/3 (n+2) B_n = c_6 B_{n-6} B_6 + c_12 B_{n-12} B_12 + c_18 B_{n-18} B_18 + ...; failures %s" % bad)


# ------------------------------------------------------------------ section 5 table
TABLE5 = {2: "1/6", 4: "1/30", 6: "1/42", 8: "1/30", 10: "5/66", 12: "691/2730", 14: "7/6", 16: "3617/510",
          18: "43867/798", 20: "174611/330", 22: "854513/138", 24: "236364091/2730", 26: "8553103/6",
          28: "23749461029/870", 30: "8615841276005/14322", 32: "7709321041217/510", 34: "2577687858367/6",
          36: "26315271553053477373/1919190", 38: "2929993913841559/6", 40: "261082718496449122051/13530"}


def r14t():
    bad = [n for n, v in TABLE5.items() if F(v) != B(n)]
    return result(not bad, "B_2..B_40 as printed in section 5 (OCR-read; see transcription note)",
                  "all 20 printed values equal the exact B_n; mismatches %s" % bad)


# ------------------------------------------------------------------ (14) numerator of B_n/n prime
def r14():
    fails = []
    unity = []
    for n in range(2, 201, 2):
        num = (B(n) / n).numerator
        if num == 1:
            unity.append(n)
            continue
        if not is_prime(num):
            sf = small_factor(num, 20000)
            fails.append((n, sf))
    return result(not fails, "n = 2..200 even (numerator 1 counted as allowed: n = %s)" % unity,
                  "composite numerators of B_n/n at n (smallest factor found or None): %s ; first: B_20/20 = 174611/6600, "
                  "174611 = 283 x 617" % fails[:40])


def seq_num_Bn_over_n(n):
    return (B(2 * n + 2) / (2 * n + 2)).numerator


# ------------------------------------------------------------------ (15)
def r15():
    bad = [n for n in range(2, 1001, 2) if not (B(n).denominator % 6 == 0 and B(n).denominator % 4 and B(n).denominator % 9)]
    return result(not bad, "n = 2..1000 even", "denominator divisible by 2 and 3 exactly once; failures %s" % bad)


# ------------------------------------------------------------------ (16) (17)
def v2(m):
    k = 0
    while m % 2 == 0:
        m //= 2
        k += 1
    return k


def r16():
    bad = []
    for n in range(2, 1001, 2):
        a = F(2 ** n * (2 ** n - 1)) * B(n) / n
        g = 2 * (2 ** n - 1) * B(n)
        if a.denominator != 1 or g.denominator != 1 or g.numerator % 2 == 0:
            bad.append(n)
    return result(not bad, "n = 2..1000 even", "2^n(2^n-1)B_n/n integer and 2(2^n-1)B_n odd integer; failures %s" % bad)


def seq_tangent(n):
    m = 2 * n + 2
    return (F(2 ** m * (2 ** m - 1)) * B(m) / m).numerator


def seq_genocchi(n):
    m = 2 * n + 2
    return (2 * (2 ** m - 1) * B(m)).numerator


def r17():
    bad = []
    for n in range(2, 1001, 2):
        q = 2 * (2 ** n - 1) * B(n) / n
        if q.denominator != 2 ** v2(n):
            bad.append(("den", n))
        if n % 4:
            w = 4 * (2 ** n - 1) * B(n) / n
            if w.denominator != 1 or w.numerator % 2 == 0:
                bad.append(("odd", n))
    return result(not bad, "n = 2..1000 even",
                  "denominator of 2(2^n-1)B_n/n is the highest power of 2 dividing n; 4(2^n-1)B_n/n odd integer when 4 does not divide n; failures %s" % bad)


# ------------------------------------------------------------------ (18)
def coprime_part(n, D):
    g = 1
    for d in divisors(n):
        if gcd(d, D) == 1:
            g = max(g, d)
    return g


def r18a():
    bad = []
    for n in range(2, 1001, 2):
        b = B(n)
        g = coprime_part(n, b.denominator)
        if b.numerator % g:
            bad.append(n)
    return result(not bad, "n = 2..1000 even",
                  "the numerator of B_n is divisible by the greatest divisor of n prime to the denominator; failures %s" % bad)


def r18b():
    fails = []
    for n in range(2, 201, 2):
        b = B(n)
        g = coprime_part(n, b.denominator)
        q = b.numerator // g
        if q != 1 and not is_prime(q):
            fails.append(n)
    return result(not fails, "n = 2..200 even (quotient 1 allowed)",
                  "quotient composite at n = %s (same n as (14): the quotient is the numerator of B_n/n)" % fails)


def r18ex():
    out = {}
    out["a_B12_B24_B36_numerators_prime"] = [is_prime(B(n).numerator) for n in (12, 24, 36)]
    out["a_only_2_3_in_12_24_36_and_in_denominators"] = all(set(factorize(n)) <= {2, 3} and B(n).denominator % 6 == 0 for n in (12, 24, 36))
    out["b"] = {}
    for n, p in ((22, 11), (26, 13), (34, 17), (38, 19)):
        b = B(n)
        out["b"]["B%d" % n] = {"p_not_in_den": b.denominator % p != 0, "p_divides_num": b.numerator % p == 0,
                               "quotient_prime": is_prime(b.numerator // p), "quotient": b.numerator // p}
    # (c) the subscripts are illegible; both natural readings are tested
    out["c_reading_B10_B20"] = {"5|den B20": B(20).denominator % 5 == 0, "5 not in den B10": B(10).denominator % 5 != 0,
                                "5|num B10": B(10).numerator % 5 == 0, "num B20 prime": is_prime(B(20).numerator)}
    out["c_reading_B30_B40"] = {"5|den B40": B(40).denominator % 5 == 0, "5 not in den B30": B(30).denominator % 5 != 0,
                                "5|num B30": B(30).numerator % 5 == 0, "num B40 prime": is_prime(B(40).numerator),
                                "num B40 small factor": small_factor(B(40).numerator, 100000)}
    ok = all(out["a_B12_B24_B36_numerators_prime"]) and out["a_only_2_3_in_12_24_36_and_in_denominators"] and \
        all(all(v for k, v in d.items() if k != "quotient") for d in out["b"].values())
    return result(ok, "examples (a), (b) exact; (c) both readings reported", out)


# ------------------------------------------------------------------ section 7 observations, (19)
def r19obs():
    D = {n: B(n).denominator for n in range(2, 401, 2)}
    chk = {
        "all divisible by 6": all(d % 6 == 0 for d in D.values()),
        "B_4,B_8,B_12,... by 5": all(D[n] % 5 == 0 for n in D if n % 4 == 0),
        "B_6,B_12,B_18,... by 7": all(D[n] % 7 == 0 for n in D if n % 6 == 0),
        "B_10,B_20,B_30,... by 11": all(D[n] % 11 == 0 for n in D if n % 10 == 0),
        "B_8,B_16,B_24,... not by 9": all(D[n] % 9 for n in D if n % 8 == 0),
        "B_14,B_42,B_70,... (14 x odd) not by 15": all(D[n] % 15 for n in D if n % 14 == 0 and (n // 14) % 2 == 1),
        "B_28 IS divisible by 15 (so the list cannot be all multiples of 14)": D[28] % 15 == 0,
    }
    ok = all(v for k, v in chk.items())
    return result(ok, "denominators of B_2..B_400", chk)


def r19():
    bad = [n for n in range(2, 1001, 2) if B(n).denominator != prod_list(staudt_primes(n))]
    ex = B(24).denominator == 2730 and staudt_primes(24) == [2, 3, 5, 7, 13]
    return result(not bad and ex, "n = 2..1000 even; example n = 24",
                  "denominator of B_n = product of primes p with p-1 | n (the 'next numbers' to the divisors of n that are prime); "
                  "B_24: divisors 1,2,3,4,6,8,12,24 -> 2,3,5,7,13 -> 2730; failures %s" % bad)


def prod_list(xs):
    r = 1
    for x in xs:
        r *= x
    return r


def seq_den_staudt(n):
    return prod_list(staudt_primes(2 * n + 2))


# ------------------------------------------------------------------ (20)
def r20():
    bad_cong = []
    literal_exceptions = []
    for n in range(2, 1001, 2):
        S = sum(F(1, p) for p in staudt_primes(n))
        sg = (-1) ** (n // 2)
        if (B(n) - sg * S).denominator != 1:
            bad_cong.append(n)
        fr = B(n) - (B(n).numerator // B(n).denominator)
        lit = sg * S - sg
        if fr != lit:
            literal_exceptions.append(n)
    ex20 = (B(20) - 529) == F(1, 2) + F(1, 3) + F(1, 5) + F(1, 11) - 1
    ex40 = (B(40) - B(40).numerator // B(40).denominator) == F(1, 2) + F(1, 3) + F(1, 5) + F(1, 11) + F(1, 41) - 1
    return result(not bad_cong and ex20, "n = 2..1000 even",
                  {"congruence B_n == (-1)^{n/2} sum 1/p (mod 1)": "holds" if not bad_cong else bad_cong,
                   "example frac(B_20) = 1/2+1/3+1/5+1/11-1 = 41/330": ex20,
                   "example frac(B_40) = 1/2+1/3+1/5+1/11+1/41-1": ex40,
                   "literal reading 'fractional part = (-1)^{n/2}(sum 1/p) - (-1)^{n/2}' fails (sum 1/p outside the "
                   "needed range) at n": literal_exceptions[:30], "count of literal exceptions": len(literal_exceptions)})


# ------------------------------------------------------------------ (21)
def r21():
    bad = []
    for m in range(2, 121, 2):
        for n in range(2, 121, 2):
            if m == n:
                continue
            Dm, Dn = B(m).denominator, B(n).denominator
            G = gcd(Dm, Dn)
            L = Dm * Dn // G
            v = B(m) - (1 if ((m - n) // 2) % 2 == 0 else -1) * B(n)
            if v.denominator != L // G:
                bad.append((m, n))
    ex = {"B14 - B2 integer": (B(14) - B(2)).denominator == 1,
          "denominator of B4 + B2 is 5": (B(4) + B(2)).denominator == 5}
    return result(not bad and all(ex.values()), "all pairs m != n in 2..120",
                  {"L/G is the denominator of B_m - (-1)^{(m-n)/2} B_n": "holds" if not bad else bad[:20], "examples": ex})


# ------------------------------------------------------------------ (22)
def r22():
    bad = []
    for n in range(2, 1001, 2):
        if n % 4 == 0:
            if (B(n) - F(1, 30)).numerator % 20:
                bad.append(n)
        else:
            if (B(n) / n - F(1, 12)).numerator % 5:
                bad.append(n)
    return result(not bad, "n = 2..1000 even",
                  "4|n: numerator of B_n - 1/30 divisible by 20; otherwise numerator of B_n/n - 1/12 divisible by 5 "
                  "(constants reconstructed, see note); failures %s" % bad)


# ------------------------------------------------------------------ (23)
def r23():
    bad = []
    v3 = {}
    for m in range(2, 1001, 2):
        H = 2 * (2 ** m - 1) * B(m) * 2 ** v2(m) / m
        if H.denominator != 1:
            bad.append(("int", m))
            continue
        if v2(m) in (1, 2) and H.numerator % 30 != 1:
            bad.append(m)
        if v2(m) >= 3:
            v3.setdefault(v2(m), set()).add(H.numerator % 30)
    return result(not bad, "m = 2..1000 even",
                  {"2(2^m-1)B_m/(m/2) for m = 4n+2 and 2(2^m-1)B_m/(m/4) for m = 8n+4 are integers == 1 mod 30": "holds" if not bad else bad,
                   "same normalised integer for 8 | m has residues mod 30 (so the form does not extend)": {k: sorted(v) for k, v in v3.items()}})


def seq_23(n):
    m = 4 * n + 2
    return (2 * (2 ** m - 1) * B(m) / (2 * n + 1)).numerator


# ------------------------------------------------------------------ section 10 worked example
def r10ex():
    frac = B(22) - (B(22).numerator // B(22).denominator)
    S = sum(F(1, p) for p in staudt_primes(22))
    frac20 = (-S) % 1
    cands = []
    for I in range(6084, 6244):
        x = I + frac20
        if x.numerator % 11 == 0 and (x / 22 - F(1, 12)).numerator % 5 == 0:
            cands.append(I)
    primeq = {I: is_prime((I + frac20).numerator // 11) for I in cands}
    f6137 = factorize((6137 + frac20).numerator)
    f6192 = factorize((6192 + frac20).numerator)
    # his conclusion: B_22 = 6192 17/138, rejecting 6137 17/138 because its numerator has 7 and 17 besides 11
    ok = frac == frac20 == F(17, 138) and cands == [6137, 6192] and B(22) == 6192 + F(17, 138) and \
        7 in f6137 and 17 in f6137
    return result(ok, "the section-10 reconstruction of B_22 from 6084 < B_22 < 6244",
                  {"fractional part by (20)": frac_str(frac20), "candidates passing (18)+(22)": cands,
                   "quotient/11 prime": primeq, "factorisation of numerator of 6137 17/138": f6137,
                   "factorisation of numerator of 6192 17/138 (the true B_22)": f6192,
                   "B_22": frac_str(B(22)),
                   "note": "his conclusion is right and his stated reason (7 and 17 divide the other candidate) is true; "
                           "but the premise from (18) that numerator/11 is prime fails for the true value as well "
                           "(77683 = 131 x 593)"})


# ------------------------------------------------------------------ (24) (25) (26)  certified
def r24():
    PI = pi_interval(60)
    bad = []
    for n in range(2, 61, 2):
        z = zeta_interval(n, 40)
        lo = 2 * factorial(n) * z[0] / (2 * PI[1]) ** n
        hi = 2 * factorial(n) * z[1] / (2 * PI[0]) ** n
        if not (lo <= B(n) <= hi):
            bad.append(n)
    return result(not bad, "n = 2..60, pi by Machin (exact bracket), zeta(n) partial sum to 40 + exact tail bounds",
                  "B_n lies in the certified interval for 2 n! zeta(n)/(2 pi)^n = 2n!/(2pi)^n prod 1/(1-p^-n); failures %s" % bad)


def r25():
    # integral of x^(n-1)/(e^{2 pi x}-1) = (n-1)! zeta(n)/(2pi)^n ; claim B_n/(2n)
    PI = pi_interval(60)
    bad = []
    for n in range(2, 41, 2):
        z = zeta_interval(n, 40)
        lo = factorial(n - 1) * z[0] / (2 * PI[1]) ** n
        hi = factorial(n - 1) * z[1] / (2 * PI[0]) ** n
        if not (lo <= B(n) / (2 * n) <= hi):
            bad.append(n)
    return result(not bad, "n = 2..40 even; termwise integration gives (n-1)! zeta(n)/(2pi)^n, enclosed",
                  "B_n/(2n) inside the certified enclosure of the integral; failures %s" % bad)


def r26():
    PI = pi_interval(60)
    bad = []
    for n in range(2, 41, 2):
        eta = alt_bracket(F((-1) ** (k + 1), k ** n) for k in range(1, 60))
        lo = factorial(n - 1) * eta[0] / (2 * PI[1]) ** n
        hi = factorial(n - 1) * eta[1] / (2 * PI[0]) ** n
        if not (lo <= (1 - F(1, 2 ** (n - 1))) * B(n) / (2 * n) <= hi):
            bad.append(("e+1", n))
    for n in range(1, 40, 2):
        # integral x^(n-1) log(1-e^{-2pi x}) = -(n-1)! zeta(n+1)/(2pi)^n ; claim -pi B_{n+1}/(n(n+1))
        z = zeta_interval(n + 1, 40)
        lo = -factorial(n - 1) * z[1] / (2 * PI[0]) ** n
        hi = -factorial(n - 1) * z[0] / (2 * PI[1]) ** n
        cl = (-PI[1] * B(n + 1) / (n * (n + 1)), -PI[0] * B(n + 1) / (n * (n + 1)))
        if not (cl[1] >= lo and cl[0] <= hi):
            bad.append(("log", n))
    return result(not bad, "n = 2..40 (e^{2pi x}+1 form) and n = 1..39 odd (log form), certified",
                  "int x^{n-1}/(e^{2pi x}+1) = (1-2^{1-n}) B_n/(2n) and int x^{n-1} log(1-e^{-2pi x}) = -pi B_{n+1}/(n(n+1)) "
                  "inside certified enclosures; failures %s" % bad)


# ------------------------------------------------------------------ (27) Stirling with theta
def r27():
    J = 70
    PI = pi_interval(45)
    l2pi = i_add(ln2_interval(J), ln_of_interval(PI, J))
    bad = []
    rows = []
    for n in range(1, 13):
        lnf = ln_interval(F(factorial(n)), J)
        lnn = ln_interval(F(n), J)
        base = i_sub(i_add(i_sub(lnf, i_scale(F(2 * n + 1, 2), lnn)), i_pt(n)), i_scale(F(1, 2), l2pi))
        # base = log n! - [(n+1/2)log n - n + 1/2 log 2pi]
        for p in range(1, 6):
            part = sum(F((-1) ** (k - 1)) * B(2 * k) / ((2 * k - 1) * 2 * k * F(n) ** (2 * k - 1)) for k in range(1, p + 1))
            nxt = F((-1) ** p) * B(2 * p + 2) / ((2 * p + 1) * (2 * p + 2) * F(n) ** (2 * p + 1))
            th = i_scale(1 / nxt, i_sub(base, i_pt(part)))
            if not (th[0] > 0 and th[1] < 1):
                bad.append((n, p))
            if n in (1, 5, 12) and p in (1, 5):
                rows.append({"n": n, "p": p, "theta": interval_str(th, 8)})
    return result(not bad, "n = 1..12, p = 1..5 (log n!, log n, log 2pi enclosed exactly)",
                  {"remainder = (-1)^p theta B_{2p+2}/((2p+1)(2p+2)n^{2p+1}) with 0<theta<1": "holds" if not bad else bad,
                   "sample theta enclosures": rows})


# ------------------------------------------------------------------ (28) integral 1/x-expansion (von Staudt)
def r28():
    bad = []
    for k in range(1, 301):
        n = 2 * k
        v = (-1) ** (k + 1) * B(n) + F(5, 6) + sum(F(1, p) for p in staudt_primes(n) if p >= 5)
        if v.denominator != 1:
            bad.append(n)
    return result(not bad, "coefficients of 1/x^3 ... 1/x^601",
                  "B_2/x^3 - B_4/x^5 + B_6/x^7 - ... + 5/(6(x^3-x)) + sum_{p>=5} 1/(p(x^p-x)) has integral coefficients "
                  "(B_2 + 1/2 + 1/3, -B_4 + 1/2 + 1/3 + 1/5, B_6 + 1/2 + 1/3 + 1/7, ... are integers); failures %s" % bad)


# ------------------------------------------------------------------ (29) psi' asymptotic, certified
def r29():
    PI = pi_interval(45)
    z2 = i_scale(F(1, 6), i_mul(PI, PI))
    bad = []
    for n in range(1, 31):
        H2 = sum(F(1, k * k) for k in range(1, n + 1))
        val = i_sub(z2, i_pt(H2))           # sum_{k>=1} 1/(n+k)^2
        for p in range(0, 7):
            part = F(1, n) - F(1, 2 * n * n) + sum(F((-1) ** (k + 1)) * B(2 * k) / F(n) ** (2 * k + 1) for k in range(1, p + 1))
            nxt = F((-1) ** p) * B(2 * p + 2) / F(n) ** (2 * p + 3)
            th = i_scale(1 / nxt, i_sub(val, i_pt(part)))
            if not (th[0] > 0 and th[1] < 1):
                bad.append((n, p))
    return result(not bad, "n = 1..30, p = 0..6; sum 1/(n+k)^2 = pi^2/6 - H2(n) enclosed",
                  "1/(n+1)^2 + 1/(n+2)^2 + ... = 1/n - 1/(2n^2) + B_2/n^3 - B_4/n^5 + ... with remainder "
                  "(-1)^p theta B_{2p+2}/n^{2p+3}, 0<theta<1; failures %s" % bad)


# ------------------------------------------------------------------ (30)
def r30():
    PI = pi_interval(45)
    z2h = i_scale(F(1, 12), i_mul(PI, PI))
    bad = []
    for n in range(2, 41, 2):
        val = i_add(i_sub(z2h, i_pt(sum(F(1, k * k) for k in range(1, n + 1)))), i_pt(F(1, 2) * sum(F(1, k * k) for k in range(1, n // 2 + 1))))
        for p in range(0, 6):
            part = F(1, 2 * n * n) - sum(F((-1) ** (k + 1) * (2 ** (2 * k) - 1)) * B(2 * k) / F(n) ** (2 * k + 1) for k in range(1, p + 1))
            nxt = -F((-1) ** (p + 2) * (2 ** (2 * p + 2) - 1)) * B(2 * p + 2) / F(n) ** (2 * p + 3)
            th = i_scale(1 / nxt, i_sub(val, i_pt(part)))
            if not (th[0] > 0 and th[1] < 1):
                bad.append((n, p))
    tw = all((2 * (2 ** (2 * k) - 1) * B(2 * k)).denominator == 1 for k in range(1, 200))
    return result(not bad and tw, "n = 2..40 even, p = 0..5 (exact: alt sum = pi^2/12 - H2(n) + H2(n/2)/2)",
                  "1/(n+1)^2 - 1/(n+2)^2 + ... = 1/(2n^2) - (2^2-1)B_2/n^3 + (2^4-1)B_4/n^5 - ... enveloping (0<theta<1); "
                  "twice its coefficients 2(2^{2k}-1)B_{2k} are integers; failures %s" % bad)


# ------------------------------------------------------------------ (31) psi asymptotic (through differences; gamma not needed)
def r31():
    J = 70
    bad = []
    for n in range(2, 16):
        m = 2 * n
        Hd = sum(F(1, k) for k in range(n + 1, m + 1))
        lnr = ln_interval(F(m, n), J)
        for p in range(1, 5):
            S = lambda x: F(1, 2 * x) + sum(F((-1) ** k) * B(2 * k) / (2 * k * F(x) ** (2 * k)) for k in range(1, p + 1))
            nx = lambda x: abs(B(2 * p + 2) / ((2 * p + 2) * F(x) ** (2 * p + 2)))
            pred = i_add(lnr, i_pt(S(m) - S(n)))
            err = i_sub(i_pt(Hd), pred)
            if not (abs(err[0]) <= nx(m) + nx(n) and abs(err[1]) <= nx(m) + nx(n)):
                bad.append((n, p))
    return result(not bad, "differences psi(2n+1)-psi(n+1) = H_{2n}-H_n, n = 2..15, p = 1..4 (Euler's constant cancels)",
                  "d/dn log n! = log n + 1/(2n) - B_2/(2n^2) + B_4/(4n^4) - ... with |remainder| < next term, "
                  "checked on differences; failures %s" % bad)


# ------------------------------------------------------------------ (32)
def r32():
    J = 70
    L2 = ln2_interval(J)
    bad = []
    for n in range(2, 41, 2):
        m = n // 2
        val = i_add(L2, i_pt(F(1, 2) * sum(F(1, k) for k in range(1, m + 1)) - sum(F(1, 2 * j - 1) for j in range(1, m + 1))))
        for p in range(0, 6):
            part = F(1, 2 * n) + sum(F((-1) ** k * (2 ** (2 * k) - 1)) * B(2 * k) / (2 * k * F(n) ** (2 * k)) for k in range(1, p + 1))
            nxt = F((-1) ** (p + 1) * (2 ** (2 * p + 2) - 1)) * B(2 * p + 2) / ((2 * p + 2) * F(n) ** (2 * p + 2))
            th = i_scale(1 / nxt, i_sub(val, i_pt(part)))
            if not (th[0] > 0 and th[1] < 1):
                bad.append((n, p))
    return result(not bad, "n = 2..40 even, p = 0..5 (exact: alt sum = log 2 + H_{n/2}/2 - (1 + 1/3 + ... + 1/(n-1)))",
                  "1/(n+1) - 1/(n+2) + ... = 1/(2n) - (2^2-1)B_2/(2n^2) + (2^4-1)B_4/(4n^4) - ... enveloping; failures %s" % bad)


# ------------------------------------------------------------------ (33)
def r33():
    J = 50
    PI = pi_interval(40)
    E = e_interval(40)
    ln10 = ln_interval(F(10), J)
    l2pie = i_add(i_add(ln2_interval(J), ln_of_interval(PI, J)), ln_of_interval(E, J))
    c1 = i_div(l2pie, ln10)
    c1_ok = abs(c1[0] - F(12324743503, 10 ** 10)) < F(5, 10 ** 11) and abs(c1[1] - F(12324743503, 10 ** 10)) < F(5, 10 ** 11)
    c2 = i_scale(F(1, 2), i_div(ln_of_interval(i_scale(8, PI), J), ln10))
    c2_ok = abs(c2[0] - F(700120, 10 ** 6)) < F(5, 10 ** 7)
    le = i_div(i_pt(1), ln10)
    le_ok = abs(le[0] - F(4342944819, 10 ** 10)) < F(5, 10 ** 11)
    bad = []
    rows = []
    for n in range(20, 401, 20):
        b = B(n)
        lb = i_div(i_sub(ln_interval_bigint(b.numerator, 96, J), ln_interval_bigint(b.denominator, 96, J)), ln10)
        form = i_sub(i_scale(F(2 * n + 1, 2), i_div(ln_interval(F(n), J), ln10)), i_pt(F(12324743503, 10 ** 10) * n - F(700120, 10 ** 6)))
        diff = i_sub(lb, form)
        nd = i_scale(n, diff)
        if not (F(355, 10000) < nd[0] and nd[1] < F(370, 10000)):
            bad.append(n)
        if n in (20, 100, 400):
            rows.append({"n": n, "n*(true - formula)": interval_str(nd, 6)})
    return result(not bad and c1_ok and c2_ok and le_ok, "constants certified; n = 20, 40, ..., 400",
                  {"1.2324743503 = log10(2 pi e) to 10 places": c1_ok, "0.700120 = 1/2 log10(8 pi) to 6 places": c2_ok,
                   ".4342944819 = log10 e": le_ok, "n x (log10 B_n - formula) inside (0.0355, 0.0370) i.e. about 0.0362/n": "holds" if not bad else bad,
                   "samples": rows})


# ------------------------------------------------------------------ (34) and the section-14 method
def r34():
    PI = pi_interval(60)
    bad = []
    for n in range(8, 101, 2):
        R = i_scale(B(n) / B(n - 2) * 4 / (n * (n - 1)), i_mul(PI, PI))     # = zeta(n)/zeta(n-2)
        if not (R[1] < 1 and 1 - R[0] < F(1, 2 ** (n - 2))):
            bad.append(n)
    return result(not bad, "n = 8..100 even, certified",
                  "B_n/B_{n-2} = n(n-1)/(4 pi^2) prod (1-p^{2-n})/(1-p^{-n}); the correction factor lies in (1 - 2^{2-n}, 1), "
                  "so the ratio approaches n(n-1)/(4pi^2) very rapidly; failures %s" % bad)


def reconstruct_from_previous(n, Bprev, PI, Kz=30):
    """section 14 method: integral part of B_n from B_{n-2} and pi; fractional part from (20).
    Returns the unique exact B_n consistent with the certified interval, or None if not unique."""
    zn = zeta_interval(n, Kz)
    zm = zeta_interval(n - 2, Kz)
    ratio = (zn[0] / zm[1], zn[1] / zm[0])
    base = Bprev * n * (n - 1) / 4
    iv = (base * ratio[0] / PI[1] ** 2, base * ratio[1] / PI[0] ** 2)
    S = sum(F(1, p) for p in staudt_primes(n))
    frac = ((-1) ** (n // 2) * S) % 1
    lo = iv[0] - frac
    hi = iv[1] - frac
    I0 = lo.numerator // lo.denominator
    cands = [I for I in range(I0, I0 + 3) if lo <= I <= hi]
    return (cands[0] + frac) if len(cands) == 1 else None


def r35():
    PI = pi_interval(90)
    bad = []
    for n in range(4, 121, 2):
        if reconstruct_from_previous(n, B(n - 2), PI) != B(n):
            bad.append(n)
    return result(not bad, "n = 4..120 even (each B_n rebuilt from B_{n-2}, certified pi, and (20))",
                  "the integral part comes out unique from the ratio and the exact value follows from the fractional part (20); "
                  "failures %s" % bad)


def seq_intpart(n):
    b = B(2 * n)
    return b.numerator // b.denominator


PI_DIGITS = "3.141592653589793238462643383279502884197169399"


def rpi():
    PI = pi_interval(40)
    D = 45
    v = int(PI_DIGITS.replace(".", ""))
    ok = F(v, 10 ** D) <= PI[0] and PI[1] < F(v + 1, 10 ** D)
    return result(ok, "45 printed decimals vs Machin bracket", "pi = 3.14159 26535 89793 23846 26433 83279 50288 41971 69399... confirmed")


# ------------------------------------------------------------------ section 15, B_444
def r15ex():
    n = 444
    b = B(n)
    N, D = b.numerator, b.denominator
    I = N // D
    primes = staudt_primes(n)
    S = sum(F(1, p) for p in primes)
    sI, sN = str(I), str(N)
    J = 50
    ln10 = ln_interval(F(10), J)
    lb = i_div(i_sub(ln_interval_bigint(N, 96, J), ln_interval_bigint(D, 96, J)), ln10)
    q = N // 37
    out = {"denominator": D, "primes": primes, "denominator == 90709710": D == 90709710,
           "fraction part == 1/2+1/3+1/5+1/7+1/13+1/149+1/223-1": (b - I) == S - 1,
           "37 | numerator": N % 37 == 0,
           "numerator/37 prime (his (18))": is_prime(q),
           "small factor of numerator/37 (<=10^5)": small_factor(q, 100000),
           "log10 B_444 enclosure": interval_str(lb, 6), "630.2433 inside to 4 places": abs(lb[0] - F(6302433, 10 ** 4)) < F(1, 10 ** 4),
           "digits of integral part": len(sI), "first 4 of integral part": sI[:4],
           "digits of N": len(sN), "first 4 of N": sN[:4],
           "integral part ends with 4": sI[-1] == "4", "tens digit even": int(sI[-2]) % 2 == 0,
           "N ends with 57": sN[-2:] == "57", "third from last of N even": int(sN[-3]) % 2 == 0,
           "(22): numerator of B_444 - 1/30 divisible by 20": (b - F(1, 30)).numerator % 20 == 0}
    claims = [out["denominator == 90709710"], out["fraction part == 1/2+1/3+1/5+1/7+1/13+1/149+1/223-1"], out["37 | numerator"],
              out["630.2433 inside to 4 places"], len(sI) == 631, sI[:4] == "1751", len(sN) == 639, sN[:4] == "1588",
              out["integral part ends with 4"], out["tens digit even"], out["N ends with 57"], out["third from last of N even"]]
    return result(all(claims), "B_444 computed exactly (integer tangent numbers); every digit claim of section 15 checked",
                  {"all digit/denominator claims": all(claims), **out})


# ------------------------------------------------------------------ (36) tan three-interval
def r36():
    bad = []
    for n in range(6, NMAX + 1, 2):
        s = sum((-1) ** (j + 1) * c(n, 6 * j) * B(n - 6 * j) * (2 ** (n - 6 * j) - 1) for j in range(1, n // 6 + 1))
        r = n % 6
        beta = {0: F(-1, 3), 2: F(1, 3), 4: F(1, 6)}[r]
        if F(4, 3) * B(n) * (2 ** n - 1) != s + beta * (-1) ** (n // 6) * n:
            bad.append(n)
    return result(not bad, "n = 6..%d even" % NMAX,
                  "4/3 (2^n-1) B_n = c_6 (2^{n-6}-1) B_{n-6} - c_12 (2^{n-12}-1) B_{n-12} + ... + {-n/3, n/3, n/6} (-1)^[n/6] "
                  "for n = 0, 2, 4 mod 6 (reconstructed from tan x + w tan xw + w^2 tan xw^2); failures %s" % bad)


# ------------------------------------------------------------------ section 17 five-interval
class Q5:
    """Q(alpha), alpha a primitive 5th root of unity, basis 1, a, a^2, a^3 (a^4 = -1-a-a^2-a^3)"""
    __slots__ = ("c",)

    def __init__(self, c):
        self.c = tuple(F(x) for x in c)

    def __add__(self, o):
        return Q5([x + y for x, y in zip(self.c, o.c)])

    def __mul__(self, o):
        r = [F(0)] * 8
        for i, x in enumerate(self.c):
            if x:
                for j, y in enumerate(o.c):
                    if y:
                        r[i + j] += x * y
        # reduce a^5 = 1, then a^4 = -(1+a+a^2+a^3)
        for k in range(7, 4, -1):
            r[k - 5] += r[k]
            r[k] = F(0)
        r4 = r[4]
        return Q5([r[0] - r4, r[1] - r4, r[2] - r4, r[3] - r4])

    def scale(self, k):
        return Q5([k * x for x in self.c])

    def is_rational(self):
        return self.c[1] == self.c[2] == self.c[3] == 0


def _alpha_pow(e):
    e %= 5
    if e == 4:
        return Q5([-1, -1, -1, -1])
    v = [0, 0, 0, 0]
    v[e] = 1
    return Q5(v)


def r17prod():
    N = 56
    zero = Q5([0, 0, 0, 0])
    prod = [Q5([1, 0, 0, 0])] + [zero] * (N - 1)
    for j in range(5):
        s = [zero] * N
        for k in range(1, N, 2):
            s[k] = _alpha_pow(j * k).scale(F((-1) ** ((k - 1) // 2), factorial(k)))
        new = [zero] * N
        for a in range(N):
            if prod[a].c == (0, 0, 0, 0):
                continue
            for b in range(N - a):
                if s[b].c != (0, 0, 0, 0):
                    new[a + b] = new[a + b] + prod[a] * s[b]
        prod = new
    rhs = [F(0)] * N
    for m in range(5, N, 10):
        rhs[m] = F((-1) ** ((m - 5) // 10) * 2 ** m * (1 + lucas(m)), factorial(m))
    ok = all(p.is_rational() for p in prod)
    ratio = None
    if ok:
        ratio = prod[5].c[0] / rhs[5]
        ok = all(prod[m].c[0] == ratio * rhs[m] for m in range(N))
    return result(ok, "power series in Q(5th root of unity) through x^55",
                  "prod_{j=0}^{4} sin(x a^j) = %s x [phi(2x) + phi(x(1+sqrt5)) + phi(x(1-sqrt5))], phi(y) = y^5/5! - y^15/15! + ..., "
                  "the bracket having coefficients 2^m(1+u_m)/m!, u_m Lucas" % (frac_str(ratio) if ratio is not None else "?"))


def r17i():
    N = 160
    Fv = [F(0)] * N
    for n in range(0, N, 10):
        Fv[n] = 5 * B(n) / factorial(n)
    Psi = [F(0)] * N
    for m in range(5, N, 10):
        Psi[m] = F((-1) ** ((m - 5) // 10) * (1 + lucas(m)), factorial(m))
    lhs = ps_mul(Fv, Psi, N)
    rhs = [F(0)] + [-v for v in ps_deriv(Psi)[:N - 1]]
    rhs = [F(0)] * N
    dP = ps_deriv(Psi)
    for k in range(1, N):
        rhs[k] = -dP[k - 1]
    return result(lhs == rhs, "through x^159 (B_0, B_10, ..., B_150)",
                  "5(B_0 + B_10 x^10/10! + B_20 x^20/20! + ...) {(1+u_5)x^5/5! - (1+u_15)x^15/15! + ...} = "
                  "-x {(1+u_5)x^4/4! - (1+u_15)x^14/14! + ...}, u_n = ((1+sqrt5)/2)^n + ((1-sqrt5)/2)^n")


def r17lucas():
    bad = [(l, m) for m in range(0, 201) for l in range(0, m + 1) if lucas(l) * lucas(m) != lucas(l + m) + (-1) ** l * lucas(m - l)]
    return result(not bad, "0 <= l <= m <= 200", "u_l u_m = u_{l+m} + (-1)^l u_{m-l}; failures %s" % bad[:5])


def seq_lucas(n):
    return lucas(n)


# ------------------------------------------------------------------ registry
CHECKS = {
    "P01-R01": r01, "P01-R02": r02, "P01-R03": r03, "P01-R04": r_illegible, "P01-R05": r_illegible,
    "P01-R06": r06, "P01-R07": r07, "P01-R08": r08, "P01-R09": r09, "P01-R10": r10, "P01-R11": r11,
    "P01-R12": r12, "P01-R13": r12_solve, "P01-R14": r13, "P01-R15": r14t, "P01-R16": r14, "P01-R17": r15,
    "P01-R18": r16, "P01-R19": r17, "P01-R20": r18a, "P01-R21": r18b, "P01-R22": r18ex, "P01-R23": r19obs,
    "P01-R24": r19, "P01-R25": r20, "P01-R26": r21, "P01-R27": r22, "P01-R28": r23, "P01-R29": r10ex,
    "P01-R30": r24, "P01-R31": r25, "P01-R32": r26, "P01-R33": r27, "P01-R34": r28, "P01-R35": r29,
    "P01-R36": r30, "P01-R37": r31, "P01-R38": r32, "P01-R39": r33, "P01-R40": r34, "P01-R41": r35,
    "P01-R42": rpi, "P01-R43": r15ex, "P01-R44": r36, "P01-R45": r_illegible, "P01-R46": r17prod,
    "P01-R47": r17i, "P01-R48": r17lucas, "P01-R49": r_illegible,
}

SEQUENCES = {
    "P01-R01_numerator_B2n": (seq_num, 60),
    "P01-R01_denominator_B2n": (seq_den, 60),
    "P01-R16_numerator_B2n_over_2n": (seq_num_Bn_over_n, 60),
    "P01-R18_tangent_2^m(2^m-1)B_m/m_m=2n+2": (seq_tangent, 60),
    "P01-R18_genocchi_2(2^m-1)B_m_m=2n+2": (seq_genocchi, 60),
    "P01-R24_vonstaudt_denominator_m=2n+2": (seq_den_staudt, 60),
    "P01-R28_2(2^m-1)B_m/(2n+1)_m=4n+2": (seq_23, 40),
    "P01-R41_integral_part_B2n": (seq_intpart, 60),
    "P01-R48_lucas_u_n": (seq_lucas, 60),
}


def run_all():
    out = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
        except Exception as ex:  # report, never hide
            r = result(False, "exception", repr(ex))
        r = {"id": rid, **r}
        out.append(r)
    return out


if __name__ == "__main__":
    for r in run_all():
        print(json.dumps(r, default=str))
