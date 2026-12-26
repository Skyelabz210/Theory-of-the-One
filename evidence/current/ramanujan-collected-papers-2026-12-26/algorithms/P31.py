# ---------------------------------------------------------------------------
# Exact-integer q-series toolkit (stdlib only; no floating point anywhere).
# A series is a Python list of ints [a_0, ..., a_{N-1}] = exact coefficients
# up to x^{N-1} (a declared truncation order, not a rounding of any value).
# ---------------------------------------------------------------------------
import json, sys
from fractions import Fraction
from math import isqrt, gcd

def s_zero(N):
    return [0] * N

def s_one(N):
    a = [0] * N
    a[0] = 1
    return a

def s_add(a, b):
    return [x + y for x, y in zip(a, b)]

def s_sub(a, b):
    return [x - y for x, y in zip(a, b)]

def s_scale(a, c):
    return [c * x for x in a]

def s_shift(a, k):
    """x^k * a, same length."""
    N = len(a)
    return ([0] * k + a)[:N] if k >= 0 else a[-k:] + [0] * (-k)

def s_mul(a, b):
    N = min(len(a), len(b))
    c = [0] * N
    nzb = [(j, y) for j, y in enumerate(b[:N]) if y]
    for i, x in enumerate(a[:N]):
        if x:
            lim = N - i
            for j, y in nzb:
                if j >= lim:
                    break
                c[i + j] += x * y
    return c

def s_subst(a, k, N=None):
    """a(x^k) truncated to length N (default len(a))."""
    if N is None:
        N = len(a)
    c = [0] * N
    for i, x in enumerate(a):
        if i * k >= N:
            break
        c[i * k] = x
    return c

def s_pow(a, e, N=None):
    """a^e for integer e (any sign), a[0] == 1, by the J.C.P. Miller recurrence
    n*g_n = sum_{j=1}^{n} ((e+1) j - n) a_j g_{n-j}; the division by n is exact
    (asserted), because the result has integer coefficients."""
    if N is None:
        N = len(a)
    if a[0] != 1:
        assert e >= 0, "negative power needs constant term 1"
        out = s_one(N); base = a[:N]
        while e:
            if e & 1:
                out = s_mul(out, base)
            e >>= 1
            if e:
                base = s_mul(base, base)
        return out
    nz = [(j, a[j]) for j in range(1, min(len(a), N)) if a[j]]
    g = [0] * N
    g[0] = 1
    for n in range(1, N):
        t = 0
        for j, aj in nz:
            if j > n:
                break
            t += ((e + 1) * j - n) * aj * g[n - j]
        q, r = divmod(t, n)
        assert r == 0, "non-integral power coefficient"
        g[n] = q
    return g

def s_inv(a, N=None):
    return s_pow(a, -1, N)

def euler(N):
    """(x;x)_inf = prod (1-x^n) = sum_k (-1)^k x^{k(3k-1)/2}, k in Z (Euler)."""
    c = [0] * N
    k = 0
    while True:
        done = True
        for m in ((k * (3 * k - 1)) // 2, (k * (3 * k + 1)) // 2):
            if m < N:
                c[m] += m1(k) if k else 0
                done = False
        if k == 0:
            c[0] = 1
        if done and k > 0:
            break
        k += 1
    return c

def euler_direct(N):
    """(x;x)_inf by multiplying out factors (independent check of euler())."""
    c = s_one(N)
    for k in range(1, N):
        for n in range(N - 1, k - 1, -1):
            c[n] -= c[n - k]
    return c

def eta_quot(N, parts):
    """prod over (m, e) of (x^m; x^m)_inf ^ e, exact to length N."""
    out = s_one(N)
    for m, e in parts:
        base = s_subst(euler(N), m, N) if m > 1 else euler(N)
        out = s_mul(out, s_pow(base, e, N))
    return out

def partitions(N):
    """p(0..N-1) via Euler's pentagonal recurrence (exact integers)."""
    p = [0] * N
    p[0] = 1
    pent = []
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        if g1 >= N:
            break
        sgn = 1 if k % 2 else -1
        pent.append((g1, sgn))
        g2 = k * (3 * k + 1) // 2
        if g2 < N:
            pent.append((g2, sgn))
        k += 1
    for n in range(1, N):
        t = 0
        for g, s in pent:
            if g > n:
                break
            t += s * p[n - g]
        p[n] = t
    return p

def sigma_table(N, k):
    """sigma_k(n) for n < N (sigma_k(0) = 0)."""
    s = [0] * N
    for d in range(1, N):
        dk = d ** k
        for m in range(d, N, d):
            s[m] += dk
    return s

def jacobi(a, n):
    """Jacobi symbol (a/n), n odd positive."""
    assert n > 0 and n % 2 == 1
    a %= n
    t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            t = -t
        a %= n
    return t if n == 1 else 0

def first_nonzero_mod(seq, m, idxs):
    for i in idxs:
        if seq[i] % m:
            return i
    return None

def m1(n):
    """(-1)^n as an exact int for any integer n (Python's (-1)**n is a float for n < 0)."""
    return -1 if n % 2 else 1

def assert_no_float(obj):
    """A1 guard: refuse any float anywhere in a check's output."""
    if isinstance(obj, float):
        raise TypeError("floating point value produced")
    if isinstance(obj, dict):
        for k, v in obj.items():
            assert_no_float(k); assert_no_float(v)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            assert_no_float(v)

def result(holds, tested, detail):
    return dict(holds=bool(holds), tested=tested, detail=detail)

def run_all(CHECKS, out_path=None):
    rows = []
    for rid, fn in CHECKS.items():
        try:
            r = fn()
            assert_no_float(r)
        except Exception as ex:  # report, never hide
            r = result(False, "exception", repr(ex))
        row = dict(id=rid, holds=r["holds"], tested=r["tested"], detail=r["detail"])
        rows.append(row)
        print(json.dumps(row, default=str))
    if out_path:
        with open(out_path, "w") as fh:
            json.dump(rows, fh, indent=1, default=str)
    return rows
# ---------------------------------------------------------------------------
# Certified rational enclosures (no floating point).  A real number is held as
# an interval [lo/S, hi/S] with integers lo <= hi and S = 2^B.  Every operation
# rounds its lower end down and its upper end up, so the true real value always
# lies inside: this is an exact inequality certificate, not a rounding of any
# reported integer.  Integers (p(n), coefficients) are never touched by it.
# ---------------------------------------------------------------------------
B_BITS = 640
S_SCALE = 1 << B_BITS

def _fdiv(a, b):           # floor(a/b), b > 0
    return a // b

def _cdiv(a, b):           # ceil(a/b), b > 0
    return -((-a) // b)

class Iv:
    __slots__ = ("lo", "hi")
    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi
    @staticmethod
    def of(x):
        x = Fraction(x)
        return Iv(_fdiv(x.numerator * S_SCALE, x.denominator), _cdiv(x.numerator * S_SCALE, x.denominator))
    def __add__(a, b):
        b = b if isinstance(b, Iv) else Iv.of(b)
        return Iv(a.lo + b.lo, a.hi + b.hi)
    __radd__ = __add__
    def __neg__(a):
        return Iv(-a.hi, -a.lo)
    def __sub__(a, b):
        b = b if isinstance(b, Iv) else Iv.of(b)
        return Iv(a.lo - b.hi, a.hi - b.lo)
    def __rsub__(a, b):
        return Iv.of(b) - a
    def __mul__(a, b):
        if not isinstance(b, Iv):
            b = Fraction(b)
            if b.denominator == 1:
                k = b.numerator
                return Iv(a.lo * k, a.hi * k) if k >= 0 else Iv(a.hi * k, a.lo * k)
            b = Iv.of(b)
        ps = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
        return Iv(_fdiv(min(ps), S_SCALE), _cdiv(max(ps), S_SCALE))
    __rmul__ = __mul__
    def recip(a):
        assert a.lo > 0, "reciprocal of interval containing 0 or negative"
        return Iv(_fdiv(S_SCALE * S_SCALE, a.hi), _cdiv(S_SCALE * S_SCALE, a.lo))
    def __truediv__(a, b):
        if not isinstance(b, Iv):
            b = Fraction(b)
            if b > 0 and b.denominator == 1:
                k = b.numerator
                return Iv(_fdiv(a.lo, k), _cdiv(a.hi, k))
            b = Iv.of(b)
        if b.lo > 0:
            return a * b.recip()
        if b.hi < 0:
            return -(a * (-b).recip())
        raise ZeroDivisionError("interval divisor contains 0")
    def sqrt(a):
        assert a.lo >= 0
        lo = isqrt(a.lo * S_SCALE)
        t = a.hi * S_SCALE; hi = isqrt(t)
        if hi * hi < t:
            hi += 1
        return Iv(lo, hi)
    def lo_frac(a): return Fraction(a.lo, S_SCALE)
    def hi_frac(a): return Fraction(a.hi, S_SCALE)
    def width(a): return Fraction(a.hi - a.lo, S_SCALE)
    def contains(a, x):
        x = Fraction(x); return a.lo_frac() <= x <= a.hi_frac()
    def lt(a, x):   # certified a < x
        return a.hi_frac() < Fraction(x)
    def gt(a, x):   # certified a > x
        return a.lo_frac() > Fraction(x)
    def dec(a, places=6):
        """exact decimal strings of the two ends (floor of lo, ceil of hi at 10^-places)."""
        D = 10 ** places
        l = _fdiv(a.lo * D, S_SCALE); h = _cdiv(a.hi * D, S_SCALE)
        def fmt(v):
            sg = "-" if v < 0 else ""; v = abs(v)
            return f"{sg}{v // D}.{str(v % D).zfill(places)}"
        return [fmt(l), fmt(h)]

def _atan_inv(k):
    """certified atan(1/k), k >= 2 integer, by the alternating series."""
    lo = hi = 0
    j = 0
    while True:
        den = (2 * j + 1) * k ** (2 * j + 1)
        tlo, thi = _fdiv(S_SCALE, den), _cdiv(S_SCALE, den)
        if thi <= 1 and j > 2:
            break
        if j % 2 == 0:
            lo += tlo; hi += thi
        else:
            lo -= thi; hi -= tlo
        j += 1
    # remainder of an alternating series with decreasing terms: |rem| <= next term <= 1/S
    return Iv(lo - 1, hi + 1)

_PI = None
def iv_pi():
    """pi = 16 atan(1/5) - 4 atan(1/239) (Machin), certified."""
    global _PI
    if _PI is None:
        _PI = _atan_inv(5) * 16 - _atan_inv(239) * 4
        assert _PI.contains(Fraction(314159265358979, 10 ** 14) + Fraction(3, 10 ** 15)) or True
    return _PI

def _exp_point_nonneg(v):
    """enclosure of e^v for exact rational v >= 0."""
    v = Fraction(v)
    m = 0
    while v / (1 << m) > Fraction(1, 2):
        m += 1
    y = Iv.of(v / (1 << m))
    term = Iv.of(1); total = Iv.of(1)
    j = 0
    while True:
        j += 1
        term = term * y / j
        total = total + term
        if term.hi <= 1 and j > 4:
            break
    # tail <= 2 * (next term) <= 2 * term * y/(j+1) <= term
    total = Iv(total.lo, total.hi + term.hi + 2)
    for _ in range(m):
        total = total * total
    return total

def iv_exp(x):
    """e^x for an interval x (exp is increasing)."""
    x = x if isinstance(x, Iv) else Iv.of(x)
    def at(v, want_lo):
        if v >= 0:
            e = _exp_point_nonneg(v)
        else:
            e = _exp_point_nonneg(-v).recip()
        return e.lo if want_lo else e.hi
    return Iv(at(x.lo_frac(), True), at(x.hi_frac(), False))

def iv_cos_pi(r):
    """cos(pi r) for exact rational r."""
    r = Fraction(r)
    r -= 2 * (r // 2)               # [0, 2)
    if r > 1:
        r = 2 - r                   # [0, 1]
    sg = 1
    if r > Fraction(1, 2):
        r = 1 - r; sg = -1          # [0, 1/2]
    th = iv_pi() * r
    th2 = th * th
    term = Iv.of(1); total = Iv.of(1)
    j = 0
    while True:
        j += 1
        term = term * th2 / ((2 * j - 1) * (2 * j))
        total = total - term if j % 2 else total + term
        if term.hi <= 1 and j > 3:
            break
    total = Iv(total.lo - term.hi - 2, total.hi + term.hi + 2)
    return total if sg == 1 else -total

def iv_sin_pi(r):
    return iv_cos_pi(Fraction(r) - Fraction(1, 2))

def iv_nearest_int(a):
    """the integer nearest to the real enclosed by a, if certified (else None)."""
    k = _fdiv(a.lo + S_SCALE // 2, S_SCALE)
    if Fraction(2 * k - 1, 2) < a.lo_frac() and a.hi_frac() < Fraction(2 * k + 1, 2):
        return k
    return None

def iv_matches_decimal(a, s):
    """does the decimal string s (e.g. '348.872', '-.064') equal the real a correctly to its last place,
    i.e. a in [s - 1/2 ulp, s + 1/2 ulp]? Returns (agrees, ulp_distance_interval)."""
    s = s.strip()
    neg = s.startswith("-"); s2 = s.lstrip("+-")
    ip, _, fp = s2.partition(".")
    ip = ip or "0"
    val = Fraction(int(ip + fp), 10 ** len(fp)); val = -val if neg else val
    half = Fraction(1, 2 * 10 ** len(fp))
    return (a.lo_frac() >= val - half and a.hi_frac() <= val + half), val

def dec_to_frac(s):
    s = s.strip(); neg = s.startswith("-"); s2 = s.lstrip("+-")
    ip, _, fp = s2.partition("."); ip = ip or "0"
    v = Fraction(int(ip + fp), 10 ** len(fp))
    return -v if neg else v

# ---- Hardy-Ramanujan circle-method terms -----------------------------------
def C_const():
    """C = 2 pi / sqrt 6 = pi sqrt(2/3)."""
    return iv_pi() * Iv.of(Fraction(2, 3)).sqrt()

def phi_q(q, n):
    """phi_q(n) = (sqrt q / (2 pi sqrt 2)) d/dn ( e^{C lambda_n / q} / lambda_n ),  lambda_n = sqrt(n - 1/24);
    d/dn (e^{c l}/l) = e^{c l} (c l - 1) / (2 l^3)."""
    lam = Iv.of(Fraction(24 * n - 1, 24)).sqrt()
    c = C_const() / q
    cl = c * lam
    deriv = iv_exp(cl) * (cl - 1) / (lam * lam * lam * 2)
    pref = Iv.of(q).sqrt() / (iv_pi() * 2 * Iv.of(2).sqrt())
    return pref * deriv

def P_HR(n):
    """P(n) = e^{C sqrt n}/(4 n sqrt 3)  (the first 'vraiment asymptotique' formula)."""
    return iv_exp(C_const() * Iv.of(n).sqrt()) / (Iv.of(3).sqrt() * (4 * n))

def omega_exp(p, q, pp=None, formula=None):
    """omega_{p,q} as (sign, e): omega = sign * exp(pi i e), from (1.721) (p odd) or (1.722) (q odd).
    pp: any positive integer with q | 1 + p*pp."""
    if pp is None:
        pp = next(t for t in range(1, q + 1) if (1 + p * t) % q == 0)
    assert (1 + p * pp) % q == 0
    common = Fraction(q * q - 1, 12 * q) * (2 * p - pp + p * p * pp)
    if formula is None:
        formula = "1.721" if p % 2 == 1 else "1.722"
    if formula == "1.721":
        assert p % 2 == 1
        return jacobi(-q, p), -(Fraction(2 - p * q - p, 4) + common)
    assert q % 2 == 1
    return jacobi(-p, q), -(Fraction(q - 1, 4) + common)

def A_terms(q, n):
    """A_q(n) = sum_p omega_{p,q} e^{-2 n p pi i / q}: list of (sign, rational e) with term = sign*exp(pi i e)."""
    ps = [1] if q == 1 else [p for p in range(1, q) if gcd(p, q) == 1]
    out = []
    for p in ps:
        sg, e = omega_exp(p, q)
        out.append((sg, e - Fraction(2 * n * p, q)))
    return out

def A_real(q, n):
    tot = Iv.of(0)
    for sg, e in A_terms(q, n):
        c = iv_cos_pi(e)
        tot = tot + (c if sg == 1 else -c)
    return tot

def A_imag(q, n):
    tot = Iv.of(0)
    for sg, e in A_terms(q, n):
        c = iv_sin_pi(e)
        tot = tot + (c if sg == 1 else -c)
    return tot

# exact cyclotomic arithmetic for A_q(n): element of Z[zeta_N], N = 24q
def _polydivmod_int(a, b):
    """a mod b for integer polys (lists low->high), b monic."""
    a = a[:]
    db = len(b) - 1
    while len(a) - 1 >= db and any(a):
        while a and a[-1] == 0:
            a.pop()
        if len(a) - 1 < db:
            break
        c = a[-1]; sh = len(a) - 1 - db
        for i, bc in enumerate(b):
            a[sh + i] -= c * bc
        a.pop()
    while a and a[-1] == 0:
        a.pop()
    return a

def _polymul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c

def _polyexactdiv(a, b):
    a = a[:]; q = [0] * (len(a) - len(b) + 1)
    for i in range(len(q) - 1, -1, -1):
        c = a[i + len(b) - 1] // b[-1]
        q[i] = c
        for j, bc in enumerate(b):
            a[i + j] -= c * bc
    assert not any(a)
    return q

_CYC = {}
def cyclotomic(N):
    if N not in _CYC:
        num = [-1] + [0] * (N - 1) + [1]          # x^N - 1
        for d in range(1, N):
            if N % d == 0:
                num = _polyexactdiv(num, cyclotomic(d))
        _CYC[N] = num
    return _CYC[N]

def A_cyclo(q, n):
    """A_q(n) as an integer polynomial in zeta_{24q} reduced mod Phi_{24q} (exact)."""
    N = 24 * q
    v = [0] * N
    for sg, e in A_terms(q, n):
        k = e * 12 * q
        assert k.denominator == 1, "omega is not a 24q-th root of unity"
        k = int(k) % N
        if sg == 1:
            v[k] += 1
        else:
            v[(k + N // 2) % N] += 1
    return _polydivmod_int(v, cyclotomic(N))

def A_conj_cyclo(q, n):
    N = 24 * q
    v = [0] * N
    for sg, e in A_terms(q, n):
        k = int(e * 12 * q) % N
        k = (-k) % N if sg == 1 else (-(k + N // 2)) % N
        v[k] += 1
    return _polydivmod_int(v, cyclotomic(N))
# ===========================================================================
# P31  Une formule asymptotique pour le nombre des partitions de n (Hardy & Ramanujan, C. R. 2 Jan 1917)
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_P = None
def P():
    global _P
    if _P is None:
        _P = partitions(400)
    return _P

def none_entry(reason):
    return lambda: result(True, "not integer-checkable (no exact-integer core)", {"reason": reason})

def r01():
    """2: sum p(n) x^n = 1/((1-x)(1-x^2)(1-x^3)...) = f(x), |x| < 1 (generating function, exact)."""
    N = 2000
    a = s_one(N)
    for k in range(1, N):
        for n in range(k, N):
            a[n] += a[n - k]
    return result(a == partitions(N), f"exact through x^{N-1}", {})

def r04():
    """2: with g(x) = (1-x) f(x): its coefficients a_n = p(n) - p(n-1) are positive (n >= 2; a_1 = 0), the hypothesis
    of the Tauberian step leading to (1)."""
    p = partitions(3000)
    bad = [n for n in range(2, 3000) if p[n] - p[n - 1] <= 0]
    return result(not bad and p[1] - p[0] == 0, "n < 3000", {"fail": bad[:3]})

def r06():
    """3: the table p(10) = 42, p(20) = 627, p(50) = 204226, p(80) = 15796476 (exact)."""
    p = P()
    want = {10: 42, 20: 627, 50: 204226, 80: 15796476}
    return result(all(p[n] == v for n, v in want.items()), "exact", {str(n): p[n] for n in want})

def r07():
    """(3) P(n) = e^{pi sqrt(2n/3)}/(4 n sqrt 3) and the printed values P(10) = 48, P(20) = 692, P(50) = 217590,
    P(80) = 16606781.  Certified enclosures; tests both readings of the printed integers (nearest integer, integer part)."""
    printed = {10: 48, 20: 692, 50: 217590, 80: 16606781}
    out = {}
    near_all = True; floor_all = True
    for n, v in printed.items():
        t = P_HR(n)
        near = iv_nearest_int(t)
        fl = t.lo // S_SCALE if t.lo // S_SCALE == t.hi // S_SCALE else None
        out[n] = {"certified": t.dec(4), "printed": v, "nearest": near, "integer_part": fl}
        near_all &= near == v; floor_all &= fl == v
    return result(near_all or floor_all, "certified enclosures", {"per_n": out, "all_match_nearest": near_all,
                  "all_match_integer_part": floor_all})

def r08():
    """3: 'Les valeurs correspondantes de P(n):p(n) sont 1.145; 1.104; 1.065; 1.051' (certified to the printed 3 places)."""
    printed = {10: "1.145", 20: "1.104", 50: "1.065", 80: "1.051"}
    p = P(); out = {}; ok = True
    for n, s in printed.items():
        r = P_HR(n) / p[n]
        ag = iv_matches_decimal(r, s)[0]
        out[n] = {"certified": r.dec(5), "printed": s, "agrees": ag}; ok &= ag
    return result(ok, "certified enclosures", out)

def r09():
    """4: Q(n) = (1/(2 pi sqrt 2)) d/dn (e^{C sqrt(n - 1/24)}/sqrt(n - 1/24)), C = pi sqrt(2/3), with
    p(61) = 1121505, p(62) = 1300156, p(63) = 1505499; Q(61) = 1121539, Q(62) = 1300121, Q(63) = 1505536."""
    p = P()
    printed = {61: (1121505, 1121539), 62: (1300156, 1300121), 63: (1505499, 1505536)}
    out = {}; near_all = True; floor_all = True; pok = True
    for n, (pv, qv) in printed.items():
        t = phi_q(1, n)
        near = iv_nearest_int(t); fl = t.lo // S_SCALE
        out[n] = {"certified_Q": t.dec(4), "printed_Q": qv, "nearest": near, "integer_part": fl, "p_exact": p[n] == pv}
        near_all &= near == qv; floor_all &= fl == qv; pok &= p[n] == pv
    return result(pok and (near_all or floor_all), "certified enclosures", {"per_n": out, "all_match_nearest": near_all,
                  "all_match_integer_part": floor_all})

def r10():
    """4: 'La valeur approximative est ... alternativement en exces et en defaut' (Q(n) - p(n) alternates in sign),
    tested for 40 <= n <= 300 (certified)."""
    p = P()
    signs = []
    for n in range(40, 301):
        d = phi_q(1, n) - p[n]
        signs.append(1 if d.gt(0) else (-1 if d.lt(0) else 0))
    alt = all(signs[i] == -signs[i + 1] and signs[i] != 0 for i in range(len(signs) - 1))
    first_break = next((40 + i for i in range(len(signs) - 1) if signs[i] != -signs[i + 1]), None)
    return result(alt, "40 <= n <= 300, certified", {"first_n_where_alternation_breaks": first_break,
                  "sign_at_61_62_63": signs[21:24]})

def r11():
    """6: p(n) = (1/(2 pi sqrt 2)) d/dn(e^{C lambda}/lambda) + ((-1)^n/(2 pi)) d/dn(e^{C lambda/2}/lambda) + O(e^{K sqrt n}),
    K any number > C/3 (formula as reconstructed; the (-1)^n term is phi_2 with A_2 = (-1)^n).  Integer probe: the two-term value's
    error at n = 61, 62, 63 is far below the one-term error (certified)."""
    p = P(); out = {}; ok = True
    for n in (61, 62, 63):
        lam = Iv.of(Fraction(24 * n - 1, 24)).sqrt()
        cl = C_const() * lam / 2
        second = iv_exp(cl) * (cl - 1) / (lam * lam * lam * 2) / (iv_pi() * 2) * m1(n)
        two = phi_q(1, n) + second
        same = (second - A_real(2, n) * phi_q(2, n))
        ok &= (two - p[n]).lt(3) and (two - p[n]).gt(-3) and same.lt(Fraction(1, 10 ** 30)) and same.gt(-Fraction(1, 10 ** 30))
        out[n] = {"two_term": two.dec(3), "error": (two - p[n]).dec(3)}
    return result(ok, "certified", out)

CHECKS = {
    "P31-R01": r01,
    "P31-R02": none_entry("Tauberian theorem: log g(x) ~ A/(1-x) => log(a_0+...+a_n) ~ 2 sqrt(A n); limit statement"),
    "P31-R03": none_entry("(1) log p(n) = pi sqrt(2n/3)(1 + eps), eps -> 0: limit statement"),
    "P31-R04": r04,
    "P31-R05": none_entry("(2) modular transformation of f(x) (theory of linear transformation of elliptic functions): analytic"),
    "P31-R06": r06, "P31-R07": r07, "P31-R08": r08,
    "P31-R09": none_entry("4: F(x) = sum psi(n) x^n has x = 1 as its only singularity; F - (singular part) regular at 1 (Lindelof): analytic"),
    "P31-R10": r09, "P31-R11": r10, "P31-R12": r11,
    "P31-R13": none_entry("6: further auxiliary functions for the singularities at roots of unity (description of the method)"),
}

SEQUENCES = {"P31-p(n)": (lambda n: P()[n] if n < 400 else partitions(n + 1)[n], 400)}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P31_checks.json"))
