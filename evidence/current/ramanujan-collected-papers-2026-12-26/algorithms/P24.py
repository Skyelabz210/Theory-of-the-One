# P24  Ramanujan, "A proof of Bertrand's postulate", J. Indian Math. Soc. XI (1919) 181-182;
#      1927 Collected Papers pp. 208-209.
#
# No floating point; no rounding/truncation of values; stdlib only.  Logarithmic inequalities are
# exponentiated into comparisons of integers: e.g. psi(x) < (3/2)x  <=>  lcm(1..[x])^2 < e^(3x), and
# e is replaced by an exact rational bound on the safe side (e > 2718/1000 where a lower bound of
# e^t is needed, e < 2719/1000 where an upper bound is needed; both follow from the exponential
# series 2.71828182...).  Real x in [n, n+1) is handled by taking the worst end of the interval.
import json, sys, os
from fractions import Fraction as Fr
from math import isqrt, gcd, factorial, prod

_HERE = os.path.dirname(os.path.abspath(__file__))

def sieve(n):
    s = bytearray([1]) * (n + 1); s[0] = s[1] = 0
    for i in range(2, isqrt(n) + 1):
        if s[i]: s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return s

NMAX = 2 * 10 ** 6
ISP = sieve(NMAX)
PI = [0] * (NMAX + 1)
_c = 0
for _i in range(NMAX + 1):
    if ISP[_i]: _c += 1
    PI[_i] = _c
PR = [i for i in range(2, 200001) if ISP[i]]

# exact rational bounds for e from the exponential series: sum_{k<=K} 1/k! < e < that + 2/(K+1)!
def e_bounds(K=20):
    s = sum(Fr(1, factorial(k)) for k in range(K + 1))
    return s, s + Fr(2, factorial(K + 1))
E_LO_SERIES, E_HI_SERIES = e_bounds()
E_LO = Fr(2718, 1000); E_HI = Fr(2719, 1000)
assert E_LO < E_LO_SERIES and E_HI_SERIES < E_HI

def iroot(n, k):
    if n < 2: return n
    lo, hi = 1, 1 << (n.bit_length() // k + 1)
    while lo < hi:
        m = (lo + hi + 1) // 2
        if m ** k <= n: lo = m
        else: hi = m - 1
    return lo

class Tables:
    """lcm(1..n) = e^psi(n) and P(n) = prod_{p<=n} p = e^theta(n), n <= N."""
    def __init__(self, N):
        self.N = N; self.L = [1] * (N + 1); self.P = [1] * (N + 1)
        for n in range(2, N + 1):
            self.L[n] = self.L[n - 1] * n // gcd(self.L[n - 1], n)
            self.P[n] = self.P[n - 1] * (n if ISP[n] else 1)
_T = None
def T(N=6000):
    global _T
    if _T is None or _T.N < N: _T = Tables(N)
    return _T

def exp_lt(A, B, num, den, e):
    """A^den < (B * e^num)^... helper: decide  A < B * e^(num/den)  for integers A, B >= 1, den >= 1,
    using the exact rational e (a bound).  Equivalent to A^den * q^num < B^den * p^num for e = p/q, num >= 0;
    for num < 0 the roles of p and q swap."""
    p, q = e.numerator, e.denominator
    if num >= 0: return A ** den * q ** num < B ** den * p ** num
    return A ** den * p ** (-num) < B ** den * q ** (-num)

def R(holds, tested, detail): return {"holds": bool(holds), "tested": tested, "detail": detail}

def r01():
    bad = [n for n in range(1, NMAX // 2 + 1) if PI[2 * n] - PI[n] < 1]
    return R(not bad, "every integer n <= 10^6 has a prime in (n, 2n] (equivalent to the statement for real x in [n, n+1))",
             {"bad": bad[:5], "x < 162 verified directly": all(PI[2 * n] - PI[n] >= 1 for n in range(1, 162))})

def r02():
    t = T(); bad = []
    for n in range(1, 3001):
        v = 1; k = 1
        while iroot(n, k) >= 2: v *= t.P[iroot(n, k)]; k += 1
        if v != t.L[n]: bad.append(n)
    return R(not bad, "(1) exponentiated: lcm(1..n) = prod_k (product of primes <= n^(1/k)), n <= 3000", {"bad": bad})

def r03():
    t = T(); bad = []
    for n in range(1, 801):
        if prod(t.L[n // k] for k in range(1, n + 1)) != factorial(n): bad.append(n)
    return R(not bad, "(2) exponentiated: [x]! = prod_k lcm(1..[x/k]), n <= 800", {"bad": bad})

def r04():
    t = T(); bad = []
    for n in range(1, 3001):
        lhs = Fr(t.L[n], t.L[isqrt(n)] ** 2)
        rhs = Fr(1); k = 1
        while iroot(n, k) >= 2:
            rhs *= Fr(t.P[iroot(n, k)]) ** (1 if k % 2 else -1); k += 1
        if lhs != rhs: bad.append(n)
    return R(not bad, "(3) exponentiated: lcm(1..n)/lcm(1..[sqrt n])^2 = prod_k P(n^(1/k))^((-1)^(k+1)), n <= 3000", {"bad": bad})

def r05():
    t = T(); bad = []
    for n in range(1, 1201):
        lhs = Fr(factorial(n), factorial(n // 2) ** 2)
        rhs = Fr(1)
        for k in range(1, n + 1):
            rhs *= Fr(t.L[n // k]) ** (1 if k % 2 else -1)
        if lhs != rhs: bad.append(n)
    return R(not bad, "(4) exponentiated: [x]!/[x/2]!^2 = prod_k lcm(1..[x/k])^((-1)^(k+1)), n <= 1200", {"bad": bad})

def r06():
    t = T(); bad = []
    for n in range(1, 6001):
        if not (t.L[n] <= t.P[n] * t.L[isqrt(n)] ** 2 and t.L[n] % t.P[n] == 0): bad.append(n)
    return R(not bad, "(5): psi(x) - 2 psi(sqrt x) <= theta(x) <= psi(x) as lcm(n) <= P(n) lcm([sqrt n])^2 and P(n) | lcm(n), n <= 6000",
             {"bad": bad})

def r07():
    t = T(); bad = []
    for n in range(1, 4001):
        f, h = factorial(n), factorial(n // 2) ** 2
        lo = t.L[n] * h <= f * t.L[n // 2]
        hi = f * t.L[n // 2] <= t.L[n] * t.L[n // 3] * h
        if not (lo and hi): bad.append(n)
    return R(not bad, "(6) exponentiated: lcm(n)/lcm(n/2) <= [x]!/[x/2]!^2 <= lcm(n) lcm(n/3)/lcm(n/2), n <= 4000", {"bad": bad})

def pi_iv(K=40):
    def atan(x):
        s = Fr(0); t = x; x2 = x * x
        for k in range(K):
            s += (t if k % 2 == 0 else -t) / (2 * k + 1); t *= x2
        nxt = t / (2 * K + 1)
        return (s, s + nxt) if K % 2 == 0 else (s - nxt, s)
    a, b = atan(Fr(1, 5)), atan(Fr(1, 239))
    return 16 * a[0] - 4 * b[1], 16 * a[1] - 4 * b[0]

def gamma_sq(h2):
    """Gamma(h)^2 for h = h2/2 (h2 a positive integer) as (rational c, k) meaning c * pi^k, exact:
    Gamma(m)^2 = ((m-1)!)^2;  Gamma(m + 1/2)^2 = pi * ((2m)! / (4^m m!))^2."""
    if h2 % 2 == 0:
        m = h2 // 2; return Fr(factorial(m - 1) ** 2), 0
    m = (h2 - 1) // 2
    return Fr(factorial(2 * m), 4 ** m * factorial(m)) ** 2, 1

def r08():
    """(7) as printed: log G(x) - 2 log G(x/2 + 1/2) <= log[x]! - 2 log[x/2]! <= log G(x+1) - 2 log G(x/2 + 1/2).
    Checked at every integer x, half-integer Gamma values through pi brackets.  (The alternative reading
    G(x/2 + 1) in the left member fails at x = 1, the printed one holds throughout.)"""
    plo, phi = pi_iv(); bad = []
    def val(c, k, lowside):  # bound of c * pi^k from below (lowside) or above
        return c * (plo if lowside else phi) ** k
    for x in range(1, 801):
        mid = Fr(factorial(x), factorial(x // 2) ** 2)
        c1, k1 = gamma_sq(x + 1)          # Gamma(x/2 + 1/2)^2 (left member)
        c2, k2 = gamma_sq(x + 1)          # Gamma(x/2 + 1/2)^2
        # lower: Gamma(x)/Gamma(x/2+1/2)^2 <= mid ; smallest possible Gamma^2 -> largest lower value
        lower_hi = Fr(factorial(x - 1)) / val(c1, k1, True)
        # upper: mid <= Gamma(x+1)/Gamma(x/2+1/2)^2 ; use the largest Gamma^2 -> smallest upper value
        upper_lo = Fr(factorial(x)) / val(c2, k2, False)
        if not (lower_hi <= mid <= upper_lo): bad.append(x)
    return R(not bad, "(7) at every integer x <= 800 with exact factorials and Machin brackets of pi for half-integer "
             "Gamma values; non-integral x rests on the monotonicity of Gamma (not re-checked)", {"bad": bad})

def binom_mid(n): return factorial(n) // factorial(n // 2) ** 2

def r09():
    bad = []
    for n in range(1, 3001):
        if not exp_lt(binom_mid(n) ** 4, 1, 3 * n, 1, E_LO): bad.append(n)
    return R(not bad, "(8): log[x]! - 2 log[x/2]! < (3/4)x for x > 0: ([n]!/[n/2]!^2)^4 < e^(3n) with e > 2718/1000, "
             "every n <= 3000 (worst point of [n, n+1) is x = n)", {"bad": bad})

def r10():
    bad = []
    for n in range(300, 3001):
        # need B > e^(2x/3) for every x in [n, n+1), x > 300: B^3 >= e^(2(n+1))
        if not exp_lt(1, binom_mid(n) ** 3, -2 * (n + 1), 1, E_HI): bad.append(n)
    first_ok = min(n for n in range(1, 401) if all(exp_lt(1, binom_mid(m) ** 3, -2 * (m + 1), 1, E_HI) for m in range(n, 400)))
    return R(not bad, "(9): log[x]! - 2 log[x/2]! > (2/3)x for x > 300: B^3 > e^(2(n+1)) with e < 2719/1000, n = 300..3000",
             {"bad": bad, "from which integer n the inequality holds through 400": first_ok})

def r11():
    t = T(); bad = []
    for n in range(1, 4001):
        if not exp_lt(Fr(t.L[n], t.L[n // 2]).numerator ** 4, Fr(t.L[n], t.L[n // 2]).denominator ** 4, 3 * n, 1, E_LO): bad.append(n)
    return R(not bad, "(10): psi(x) - psi(x/2) < (3/4)x for x > 0: (lcm(n)/lcm(n/2))^4 < e^(3n), n <= 4000", {"bad": bad})

def r12():
    t = T(); bad = []
    for n in range(300, 4001):
        q = Fr(t.L[n] * t.L[n // 3], t.L[n // 2])
        if not exp_lt(q.denominator ** 3, q.numerator ** 3, -2 * (n + 1), 1, E_HI): bad.append(n)
    first = None
    for n in range(1, 300):
        q = Fr(t.L[n] * t.L[n // 3], t.L[n // 2])
        if not exp_lt(q.denominator ** 3, q.numerator ** 3, -2 * (n + 1), 1, E_HI): first = n
    return R(not bad, "(11): psi(x) - psi(x/2) + psi(x/3) > (2/3)x for x > 300, n = 300..4000 (worst point x -> n+1)",
             {"bad": bad, "largest n < 300 where it fails": first})

def r13():
    t = T(); bad = []
    for n in range(1, 4001):
        if not exp_lt(t.L[n] ** 2, 1, 3 * n, 1, E_LO): bad.append(n)
    return R(not bad, "(12): psi(x) < (3/2)x for x > 0: lcm(1..n)^2 < e^(3n), n <= 4000", {"bad": bad})

def r14():
    t = T(); bad = []
    for n in range(1, 4001):
        s = isqrt(n)
        # middle step: psi(x)-psi(x/2)+psi(x/3) <= theta(x) + 2psi(sqrt x) - theta(x/2) + psi(x/3)
        mid_ok = t.L[n] * t.L[n // 3] * t.P[n // 2] <= t.P[n] * t.L[s] ** 2 * t.L[n // 3] * t.L[n // 2]
        # final: ... < theta(x) - theta(x/2) + x/2 + 3 sqrt x   (worst point x = n, sqrt x >= s)
        lhs = t.L[n] * t.L[n // 3] * t.P[n // 2]; rhs = t.P[n] * t.L[n // 2]
        fin_ok = exp_lt(lhs ** 2, rhs ** 2, n + 6 * s, 1, E_LO)
        if not (mid_ok and fin_ok): bad.append(n)
    return R(not bad, "(13): both steps exponentiated, n <= 4000", {"bad": bad})

def r15():
    t = T(); bad = []
    for n in range(300, 6001):
        s = isqrt(n + 1)
        ex = (n + 1) - 18 * s          # 6 * ((n+1)/6 - 3 s) >= 6 * sup_{x<n+1} (x/6 - 3 sqrt x)
        q = Fr(t.P[n], t.P[n // 2])
        if ex > 0 and not exp_lt(q.denominator ** 6, q.numerator ** 6, -ex, 1, E_HI): bad.append(n)
    return R(not bad, "(14): theta(x) - theta(x/2) > x/6 - 3 sqrt x for x > 300: (P(n)/P(n/2))^6 > e^((n+1) - 18[sqrt(n+1)]), "
             "n = 300..6000", {"bad": bad})

def r16():
    ok = all((x * x > 324 * x) == (x > 324) for x in range(1, 2000)) and 324 // 6 == 3 * isqrt(324)
    return R(ok, "x/6 - 3 sqrt x > 0  <=>  x^2 > 324 x  <=>  x > 324 (zero at x = 324 exactly)", {"value at 324": 0})

def r17():
    bad = [n for n in range(1, NMAX // 2 + 1) if PI[2 * n] - PI[n] < 1]
    return R(not bad, "(15): theta(2x) - theta(x) > 0 for x >= 162 (and all smaller x by direct verification), n <= 10^6",
             {"bad": bad[:3]})

def r18():
    t = T(); bad = []
    for n in range(2, 6001):
        c = PI[n] - PI[n // 2]
        if not t.P[n] <= t.P[n // 2] * n ** c: bad.append(n)
    return R(not bad, "(16): theta(x) - theta(x/2) <= (pi(x) - pi(x/2)) log x: P(n)/P(n/2) <= n^(pi(n)-pi(n/2)), n <= 6000",
             {"bad": bad})

def r19():
    bad = []
    for n in range(300, 5001):
        c = PI[n] - PI[n // 2]; s = isqrt(n + 1); ex = (n + 1) - 18 * s
        # c log x > x/6 - 3 sqrt x for x in [n, n+1): enough  n^(6c) > e^((n+1) - 18 s)
        if ex > 0 and not exp_lt(1, n ** (6 * c), -ex, 1, E_HI): bad.append(n)
    return R(not bad, "(17): pi(x) - pi(x/2) > (x/6 - 3 sqrt x)/log x for x > 300, as n^(6c) > e^((n+1) - 18[sqrt(n+1)]), "
             "n = 300..5000", {"bad": bad})

def ramanujan_primes(kmax, limit=NMAX // 2):
    """R_k = least integer with pi(x) - pi(x/2) >= k for all x >= R_k, from exact counts up to `limit`
    (the tail x > limit is (17), whose right side exceeds kmax there)."""
    last = [0] * (kmax + 1)
    for n in range(1, limit + 1):
        c = PI[n] - PI[n // 2]
        if c < kmax:
            for k in range(c + 1, kmax + 1):
                if last[k] < n: last[k] = n
                else: break
    return [last[k] + 1 for k in range(1, kmax + 1)]

_RP = None
def RP():
    global _RP
    if _RP is None:
        # faster exact computation: R_k = 1 + max{n <= limit : pi(n) - pi(n/2) <= k-1}
        limit = 200000; kmax = 1000; best = [0] * (kmax + 1)
        for n in range(1, limit + 1):
            c = PI[n] - PI[n // 2]
            if c < kmax and n > best[c]: best[c] = n
        out = []; run = 0
        for k in range(1, kmax + 1):
            run = max(run, best[k - 1]); out.append(run + 1)
        _RP = out
    return _RP

def r20():
    rp = RP()
    # tail certificate: the right side of (17) at x = 200000 exceeds 1000:  (x/6 - 3 sqrt x) > 1000 log x
    x = 200000
    tail = exp_lt(x ** 6000, 1, x - 18 * (isqrt(x) + 1), 1, E_LO)   # x^6000 < e^(x - 18(sqrt x + 1)) => (17) RHS > 1000
    return R(rp[:5] == [2, 11, 17, 29, 41] and tail, "(18) the thresholds 2, 11, 17, 29, 41 for pi(x) - pi(x/2) >= 1..5: exact "
             "counts for x <= 200000, the tail x > 200000 from (17) whose right side there exceeds 1000",
             {"first 12 thresholds": rp[:12], "tail certificate (RHS of (17) > 1000 at 200000)": tail})

CHECKS = {"P24-R01": r01, "P24-R02": r02, "P24-R03": r03, "P24-R04": r04, "P24-R05": r05, "P24-R06": r06,
          "P24-R07": r07, "P24-R08": r08, "P24-R09": r09, "P24-R10": r10, "P24-R11": r11, "P24-R12": r12,
          "P24-R13": r13, "P24-R14": r14, "P24-R15": r15, "P24-R16": r16, "P24-R17": r17, "P24-R18": r18,
          "P24-R19": r19, "P24-R20": r20}

def seq_bertrand_count(n): return PI[2 * n] - PI[n]          # primes in (n, 2n]
def seq_half_count(n): return PI[n] - PI[n // 2]             # pi(x) - pi(x/2) at integer x
def seq_ramanujan_primes(n): return RP()[n]                  # thresholds of (18): 2, 11, 17, 29, 41, ...
def seq_lcm(n): return T().L[n] if n >= 1 else 1             # e^psi(n)
def seq_primorial(n): return T().P[n] if n >= 1 else 1       # e^theta(n)
def seq_central(n): return binom_mid(n)                      # [n]!/[n/2]!^2 = e^(log[x]! - 2 log[x/2]!)
SEQUENCES = {"P24-R01": (seq_bertrand_count, 2000), "P24-R19": (seq_half_count, 2000),
             "P24-R20": (seq_ramanujan_primes, 1000), "P24-R02": (seq_lcm, 100), "P24-R06": (seq_primorial, 100),
             "P24-R05": (seq_central, 200)}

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
    with open(os.path.join(_HERE, "..", "outputs", "P24_checks.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
