"""Exact-integer / exact-rational tools shared by algorithms/P01.py ... P09.py (this agent's papers only).

Rules kept: no floating point anywhere, no rounding of values, no Garner / mixed radix / CRT reconstruction,
no Fermat inverses.  Irrational constants (pi, logs, square roots, e) appear only as CERTIFIED ENCLOSURES:
a pair (lo, hi) of exact Fractions with lo <= value <= hi, built from exact partial sums plus explicit
remainder bounds (alternating-series brackets, geometric tails) or from integer square roots
(isqrt gives floor(sqrt(M)) exactly, so s/q <= sqrt(M)/q < (s+1)/q).  Nothing is rounded: an enclosure
is a pair of exact rationals that provably contains the constant.
Python 3 standard library only.
"""
from fractions import Fraction as F
from math import comb, isqrt, gcd, factorial

# ---------------------------------------------------------------- Bernoulli numbers (Ramanujan's notation)
_TAN = [0, 1]


def tangent_numbers(N):
    """T[k] = tangent number t_{2k-1} (tan x = sum T[k] x^(2k-1)/(2k-1)!), k = 1..N. Integer-only
    (Brent-Harvey style in-place recurrence)."""
    global _TAN
    if len(_TAN) - 1 >= N:
        return _TAN
    T = [0] * (N + 1)
    T[1] = 1
    for k in range(2, N + 1):
        T[k] = (k - 1) * T[k - 1]
    for k in range(2, N + 1):
        for j in range(k, N + 1):
            T[j] = (j - k) * T[j - 1] + (j - k + 2) * T[j]
    _TAN = T
    return T


_BR = {}


def BR(n):
    """Ramanujan's B_n (n even): B_0 = -1, B_2 = 1/6, B_4 = 1/30, B_6 = 1/42, ... all positive for n >= 2.
    (= |B_n| in today's notation.)  Exact: B_{2k} = 2k T_k / (4^k (4^k - 1))."""
    if n in _BR:
        return _BR[n]
    if n == 0:
        return F(-1)
    if n < 0 or n % 2:
        raise ValueError("Ramanujan's B_n is indexed by even n >= 0")
    k = n // 2
    T = tangent_numbers(max(k, 2))
    v = F(2 * k * T[k], 4 ** k * (4 ** k - 1))
    _BR[n] = v
    return v


def staudt_primes(n):
    """primes p with (p-1) | n  (n even >= 2)"""
    out = []
    for d in divisors(n):
        p = d + 1
        if is_prime(p):
            out.append(p)
    return sorted(out)


# ---------------------------------------------------------------- integers
def divisors(n):
    small, large = [], []
    d = 1
    while d * d <= n:
        if n % d == 0:
            small.append(d)
            if d * d != n:
                large.append(n // d)
        d += 1
    return small + large[::-1]


def factorize(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def small_factor(n, bound=100000):
    """smallest prime factor <= bound, or None"""
    if n % 2 == 0:
        return 2
    d = 3
    while d <= bound and d * d <= n:
        if n % d == 0:
            return d
        d += 2
    return None


_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)


def is_prime(n):
    """Miller-Rabin. Deterministic (proved bases) for n < 3317044064679887385961981; above that it is a
    strong-probable-prime test with 41 fixed bases (a composite answer is always a proof of compositeness)."""
    if n < 2:
        return False
    for p in _MR_BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = _MR_BASES if n < 3317044064679887385961981 else tuple(primes_upto(180))
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def primality_is_proved(n):
    return n < 3317044064679887385961981


def primes_upto(N):
    if N < 2:
        return []
    sieve = bytearray([1]) * (N + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, isqrt(N) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(N + 1) if sieve[i]]


def divisor_count_sieve(N):
    d = [0] * (N + 1)
    for i in range(1, N + 1):
        for j in range(i, N + 1, i):
            d[j] += 1
    return d


def lucas(n):
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ---------------------------------------------------------------- certified enclosures
def i_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def i_sub(x, y):
    return (x[0] - y[1], x[1] - y[0])


def i_neg(x):
    return (-x[1], -x[0])


def i_mul(x, y):
    c = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(c), max(c))


def i_scale(k, x):
    k = F(k)
    return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])


def i_inv(x):
    if x[0] <= 0 <= x[1]:
        raise ZeroDivisionError("interval contains 0")
    return (1 / x[1], 1 / x[0])


def i_div(x, y):
    return i_mul(x, i_inv(y))


def i_pow(x, k):
    r = (F(1), F(1))
    for _ in range(k):
        r = i_mul(r, x)
    return r


def i_contains(x, v):
    return x[0] <= v <= x[1]


def i_pt(v):
    v = F(v)
    return (v, v)


def i_width(x):
    return x[1] - x[0]


def atan_inv_interval(m, K):
    """arctan(1/m), m >= 2 integer, alternating series: consecutive partial sums bracket the value."""
    s = F(0)
    prev = None
    for k in range(K + 1):
        prev = s
        s += F((-1) ** k, (2 * k + 1) * m ** (2 * k + 1))
    return (min(prev, s), max(prev, s))


_PI = {}


def pi_interval(K=40):
    """Machin: pi = 16 arctan(1/5) - 4 arctan(1/239), each arctan bracketed exactly.
    Width about 5^(-2K)."""
    if K in _PI:
        return _PI[K]
    a = atan_inv_interval(5, K)
    b = atan_inv_interval(239, K)
    r = i_sub(i_scale(16, a), i_scale(4, b))
    _PI[K] = r
    return r


def e_interval(K=40):
    s = F(0)
    t = F(1)
    for k in range(K + 1):
        s += t
        t /= (k + 1)
    # tail sum_{j>K} 1/j! <= t*(K+2)/(K+1)  (t = 1/(K+1)!)
    return (s, s + t * F(K + 2, K + 1))


def atanh_interval(z, J):
    """atanh(z) for rational 0 <= z < 1: sum_{j<=J} z^(2j+1)/(2j+1) + tail in [0, z^(2J+3)/((2J+3)(1-z^2))]"""
    z = F(z)
    s = F(0)
    p = z
    z2 = z * z
    for j in range(J + 1):
        s += p / (2 * j + 1)
        p *= z2
    return (s, s + p / ((2 * J + 3) * (1 - z2)))


_LN2 = {}


def ln2_interval(J=60):
    if J in _LN2:
        return _LN2[J]
    a = atanh_interval(F(1, 3), J)
    r = (2 * a[0], 2 * a[1])
    _LN2[J] = r
    return r


def ln_interval(q, J=60):
    """ln(q) for rational q > 0.  q = 2^k r with r in [1,2), ln r = 2 atanh((r-1)/(r+1)), (r-1)/(r+1) < 1/3."""
    q = F(q)
    if q <= 0:
        raise ValueError
    k = q.numerator.bit_length() - q.denominator.bit_length()
    r = q / F(2) ** k if k >= 0 else q * F(2) ** (-k)
    while r >= 2:
        r /= 2
        k += 1
    while r < 1:
        r *= 2
        k -= 1
    z = (r - 1) / (r + 1)
    a = atanh_interval(z, J)
    base = (2 * a[0], 2 * a[1])
    return i_add(base, i_scale(k, ln2_interval(J)))


def ln_interval_bigint(N, bits=96, J=40):
    """ln N for a huge positive integer N, enclosed through N = m*2^s + rest, m having `bits` bits:
    ln(m) + s ln 2 <= ln N < ln(m+1) + s ln 2 (monotonicity; no value is rounded)."""
    if N.bit_length() <= bits:
        return ln_interval(F(N), J)
    s = N.bit_length() - bits
    m = N >> s
    lo = ln_interval(F(m), J)
    hi = ln_interval(F(m + 1), J)
    l2 = ln2_interval(J)
    exact = (m << s) == N
    return (lo[0] + s * l2[0], (lo[1] if exact else hi[1]) + s * l2[1])


def ln_of_interval(x, J=60):
    return (ln_interval(x[0], J)[0], ln_interval(x[1], J)[1])


def sqrt_interval(q, bits=120):
    """sqrt(q) for rational q >= 0 via isqrt: with M = num*den*4^bits, s = isqrt(M):
    s/(den 2^bits) <= sqrt(q) <= (s+1)/(den 2^bits)  (equality when M is a square)."""
    q = F(q)
    num, den = q.numerator, q.denominator
    M = num * den * 4 ** bits
    s = isqrt(M)
    D = den * 2 ** bits
    if s * s == M:
        return (F(s, D), F(s, D))
    return (F(s, D), F(s + 1, D))


def sqrt_of_interval(x, bits=120):
    return (sqrt_interval(x[0], bits)[0], sqrt_interval(x[1], bits)[1])


def zeta_interval(s, K):
    """zeta(s), integer s >= 2: partial sum to K plus tail in [1/((s-1)(K+1)^(s-1)), 1/((s-1)K^(s-1))]."""
    S = sum(F(1, k ** s) for k in range(1, K + 1))
    return (S + F(1, (s - 1) * (K + 1) ** (s - 1)), S + F(1, (s - 1) * K ** (s - 1)))


def alt_bracket(terms):
    """exact bracket for an alternating series whose |terms| decrease to 0: last two partial sums."""
    s = F(0)
    prev = F(0)
    for t in terms:
        prev = s
        s += t
    return (min(prev, s), max(prev, s))


def zeta3_interval(K=40):
    """Apery: zeta(3) = 5/2 sum_{k>=1} (-1)^(k+1) / (k^3 C(2k,k)), alternating with decreasing terms."""
    br = alt_bracket(F((-1) ** (k + 1), k ** 3 * comb(2 * k, k)) for k in range(1, K + 1))
    return i_scale(F(5, 2), br)


def catalan_interval(K=60, J=60, Kpi=40):
    """Catalan's constant G through Ramanujan's own fast formula
    G = (pi/8) ln(2+sqrt 3) + (3/8) sum_{k>=0} (k!)^2/((2k)! (2k+1)^2);
    terms shrink by at least 1/4 each step, so the tail after K is <= 2 * (first omitted term)."""
    S = F(0)
    t = None
    for k in range(K + 1):
        t = F(factorial(k) ** 2, factorial(2 * k) * (2 * k + 1) ** 2)
        S += t
    nxt = F(factorial(K + 1) ** 2, factorial(2 * K + 2) * (2 * K + 3) ** 2)
    ser = (S, S + 2 * nxt)
    s3 = sqrt_interval(F(3), 200)
    L = ln_of_interval((2 + s3[0], 2 + s3[1]), J)
    return i_add(i_mul(i_scale(F(1, 8), pi_interval(Kpi)), L), i_scale(F(3, 8), ser))


def dyadic_pow_half(k, e2, B):
    """integer enclosure of 2^B * k^(e2/2) for integer k >= 1 and integer e2 (any sign):
    returns (lo, hi) integers with lo <= 2^B k^(e2/2) <= hi, from integer floors used ONLY as bounds."""
    if e2 >= 0:
        if e2 % 2 == 0:
            v = k ** (e2 // 2) << B
            return (v, v)
        M = k ** e2 << (2 * B)          # (2^B k^(e2/2))^2 = 4^B k^e2
        s = isqrt(M)
        return (s, s) if s * s == M else (s, s + 1)
    e = -e2
    if e % 2 == 0:
        num = 1 << B
        den = k ** (e // 2)
        q = num // den
        return (q, q) if q * den == num else (q, q + 1)
    num = 1 << (2 * B)
    den = k ** e
    Q = num // den                      # Q <= 4^B/k^e < Q+1
    s = isqrt(Q)                        # s^2 <= Q, so s <= 2^B k^(-e/2) < sqrt(Q+1) <= s+1
    exact = (Q * den == num) and s * s == Q
    return (s, s) if exact else (s, s + 1)


def agm_interval(a, b, steps=7, bits=200):
    """arithmetic-geometric mean M(a,b) of two positive enclosures; AGM is increasing in both arguments,
    so iterating lower ends with lower square roots and upper ends with upper square roots encloses M."""
    al, ah = a
    bl, bh = b
    for _ in range(steps):
        al, bl = (al + bl) / 2, sqrt_interval(al * bl, bits)[0]
        ah, bh = (ah + bh) / 2, sqrt_interval(ah * bh, bits)[1]
    # for every k: b_k <= M <= a_k
    return (min(al, bl), max(ah, bh))


# ---------------------------------------------------------------- exact power series over Q
def ps_mul(a, b, N):
    out = [F(0)] * N
    for i, x in enumerate(a[:N]):
        if x == 0:
            continue
        for j, y in enumerate(b[:N - i]):
            if y:
                out[i + j] += x * y
    return out


def ps_inv(a, N):
    if a[0] == 0:
        raise ZeroDivisionError
    out = [F(0)] * N
    inv0 = 1 / F(a[0])
    out[0] = inv0
    for n in range(1, N):
        s = F(0)
        for k in range(1, min(n, len(a) - 1) + 1):
            if a[k]:
                s += a[k] * out[n - k]
        out[n] = -s * inv0
    return out


def ps_div(a, b, N):
    """a/b; b may have leading zeros if a has at least as many (common power of x is cancelled)"""
    sh = 0
    while sh < len(b) and b[sh] == 0:
        sh += 1
    if any(a[i] != 0 for i in range(min(sh, len(a)))):
        raise ValueError("not divisible")
    return ps_mul(a[sh:] + [F(0)] * sh, ps_inv(b[sh:] + [F(0)] * sh, N), N)


def ps_deriv(a):
    return [k * a[k] for k in range(1, len(a))] + [F(0)]


def ps_log1(a, N):
    """log(a) with a[0] == 1: integrate a'/a"""
    if a[0] != 1:
        raise ValueError
    q = ps_mul(ps_deriv(a), ps_inv(a, N), N)
    out = [F(0)] * N
    for k in range(1, N):
        out[k] = q[k - 1] / k
    return out


def ser_sin(N, scale=F(1)):
    return [((-1) ** ((k - 1) // 2) * scale ** k / factorial(k)) if k % 2 else F(0) for k in range(N)]


def ser_cos(N, scale=F(1)):
    return [((-1) ** (k // 2) * scale ** k / factorial(k)) if k % 2 == 0 else F(0) for k in range(N)]


def result(holds, tested, detail):
    return {"holds": bool(holds), "tested": tested, "detail": detail}


def frac_str(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def dec_str(x, digits=12):
    """exact decimal digits of a rational, truncated display only (the value itself is never altered):
    returns the string of floor(|x|*10^digits) with a decimal point inserted, plus '...'."""
    x = F(x)
    sgn = "-" if x < 0 else ""
    x = abs(x)
    v = (x.numerator * 10 ** digits) // x.denominator
    s = str(v).rjust(digits + 1, "0")
    return sgn + s[:-digits] + "." + s[-digits:] + "..."


def interval_str(x, digits=12):
    return "[" + dec_str(x[0], digits) + ", " + dec_str(x[1], digits) + "]"


def i_outward(x, P=256):
    """Replace an enclosure (lo, hi) by a wider one on the grid 2^-P: lo' = floor(lo 2^P)/2^P <= lo,
    hi' = ceil(hi 2^P)/2^P >= hi.  Both ends move OUTWARD, so the enclosure stays a proof; this only keeps
    the sizes of the exact Fractions small.  It is not rounding of any reported value."""
    lo, hi = x
    a = (lo.numerator << P) // lo.denominator
    b = -((-(hi.numerator << P)) // hi.denominator)
    return (F(a, 1 << P), F(b, 1 << P))
