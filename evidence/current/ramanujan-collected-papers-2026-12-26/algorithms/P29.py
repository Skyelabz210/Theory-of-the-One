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
# ===========================================================================
# P29  Algebraic relations between certain infinite products (Records 13 March 1919)
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))

def rr_prod(N, residues):
    a = s_one(N)
    for k in range(1, N):
        if k % 5 in residues:
            for n in range(k, N):
                a[n] += a[n - k]
    return a

def rr_sum(N, shift):
    out = [0] * N
    n = 0
    inv = s_one(N)
    while n * n + shift * n < N:
        if n > 0:
            for m in range(n, N):
                inv[m] += inv[m - n]
        out = s_add(out, s_shift(inv, n * n + shift * n))
        n += 1
    return out

def Gs(N): return rr_prod(N, (1, 4))
def Hs(N): return rr_prod(N, (2, 3))

def r01():
    """Rogers' G(x) = 1 + x/(1-x) + x^4/((1-x)(1-x^2)) + ... = 1/((1-x)(1-x^4)(1-x^6)(1-x^9)...)."""
    N = 4000
    return result(rr_sum(N, 0) == Gs(N), f"exact through x^{N-1}", {})

def r02():
    """Rogers' H(x) = 1 + x^2/(1-x) + x^6/((1-x)(1-x^2)) + ... = 1/((1-x^2)(1-x^3)(1-x^7)(1-x^8)...)."""
    N = 4000
    return result(rr_sum(N, 1) == Hs(N), f"exact through x^{N-1}", {})

def r03():
    """H(x){G(x)}^11 - x^2 G(x){H(x)}^11 = 1 + 11x{G(x)H(x)}^6."""
    N = 700
    G = Gs(N); H = Hs(N)
    G11 = s_pow(G, 11); H11 = s_pow(H, 11); GH6 = s_pow(s_mul(G, H), 6)
    lhs = s_sub(s_mul(H, G11), s_shift(s_mul(G, H11), 2))
    rhs = s_add(s_one(N), s_shift(s_scale(GH6, 11), 1))
    diff = [n for n in range(N) if lhs[n] != rhs[n]]
    return result(not diff, f"exact through x^{N-1}", {"first_difference": diff[:3]})

def r04():
    """H(x)G(x^11) - x^2 G(x)H(x^11) = 1."""
    N = 6000
    G = Gs(N); H = Hs(N)
    lhs = s_sub(s_mul(H, s_subst(G, 11)), s_shift(s_mul(G, s_subst(H, 11)), 2))
    diff = [n for n in range(N) if lhs[n] != (1 if n == 0 else 0)]
    return result(not diff, f"exact through x^{N-1}", {"first_difference": diff[:3]})

def r05():
    """'Each of these formulas is the simplest of a large class.' (no specific statement);
    exact probe of the same shape H(x)G(x^m) - x^k G(x)H(x^m) = 1 for small m, k."""
    N = 600
    G = Gs(N); H = Hs(N)
    hits = []
    for m in range(2, 40):
        for k in range(0, 12):
            lhs = s_sub(s_mul(H, s_subst(G, m)), s_shift(s_mul(G, s_subst(H, m)), k))
            if lhs == s_one(N):
                hits.append((m, k))
    return result(True, f"m < 40, k < 12, through x^{N-1} (probe, not his statement)",
                  {"pairs_(m,k)_with_identity": hits})

CHECKS = {"P29-R01": r01, "P29-R02": r02, "P29-R03": r03, "P29-R04": r04, "P29-R05": r05}
_c = {}
def _g(name, fn, n):
    if name not in _c or len(_c[name]) <= n:
        _c[name] = fn(max(2000, n + 1))
    return _c[name][n]
SEQUENCES = {
    "P29-R01-G coeffs": (lambda n: _g("G", Gs, n), 2000),
    "P29-R02-H coeffs": (lambda n: _g("H", Hs, n), 2000),
    "P29-R03-coeffs {G H}^6": (lambda n: _g("GH6", lambda N: s_pow(s_mul(Gs(N), Hs(N)), 6), n), 2000),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P29_checks.json"))
