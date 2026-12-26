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
# P26  Proof of certain identities in combinatory analysis (1919)
# Bivariate series in (x, q): B[j][i] = coefficient of x^i q^j, q-degree <= NQ.
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
NQ = 36          # bivariate checks exact through q^NQ (all x-degrees)
NU = 3000        # univariate checks (x = 1 or x = q) exact through q^(NU-1)

def b_zero(N=NQ):
    return [[0] * (N + 1) for _ in range(N + 1)]

def b_const(c, N=NQ):
    B = b_zero(N); B[0][0] = c; return B

def b_mono(c, i, j, N=NQ):
    B = b_zero(N)
    if j <= N and i <= N:
        B[j][i] = c
    return B

def b_add(A, B):
    return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]

def b_sub(A, B):
    return [[a - b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]

def b_mul(A, B):
    N = len(A) - 1
    C = b_zero(N)
    nzB = [(j, i, B[j][i]) for j in range(N + 1) for i in range(N + 1) if B[j][i]]
    for j1 in range(N + 1):
        row = A[j1]
        for i1 in range(N + 1):
            a = row[i1]
            if a:
                for j2, i2, b in nzB:
                    if j1 + j2 > N:
                        continue
                    if i1 + i2 <= N:
                        C[j1 + j2][i1 + i2] += a * b
    return C

def b_from_q(series, N=NQ):
    """univariate q-series (no x) as bivariate."""
    B = b_zero(N)
    for j in range(min(N + 1, len(series))):
        B[j][0] = series[j]
    return B

def b_subx(A, k):
    """x -> x q^k."""
    N = len(A) - 1
    C = b_zero(N)
    for j in range(N + 1):
        for i in range(N + 1):
            if A[j][i] and j + k * i <= N:
                C[j + k * i][i] += A[j][i]
    return C

def b_1mxq(k, N=NQ):
    """(1 - x q^k)."""
    return b_sub(b_const(1, N), b_mono(1, 1, k, N))

def b_xq_poch(start, count, N=NQ):
    """(1-x q^start)(1-x q^{start+1})...(count factors)."""
    B = b_const(1, N)
    for t in range(count):
        B = b_mul(B, b_1mxq(start + t, N))
    return B

def b_inv_1mxq(k, N=NQ):
    """1/(1 - x q^k) = sum_m x^m q^{km}."""
    B = b_zero(N)
    m = 0
    while k * m <= N and m <= N:
        B[k * m][m] = 1; m += 1
    return B

def q_poch_inv(nu, N):
    """1/((1-q)(1-q^2)...(1-q^nu)) as univariate list length N+1."""
    a = s_one(N + 1)
    for k in range(1, nu + 1):
        for n in range(k, N + 1):
            a[n] += a[n - k]
    return a

def G_biv(N=NQ):
    """(1)  G(x) = 1 + sum_{nu>=1} (-1)^nu x^{2nu} q^{nu(5nu-1)/2} (1-xq)...(1-xq^{nu-1}) (1-xq^{2nu}) / ((1-q)...(1-q^nu))."""
    G = b_const(1, N)
    nu = 1
    while nu * (5 * nu - 1) // 2 <= N:
        t = b_mono(m1(nu), 2 * nu, nu * (5 * nu - 1) // 2, N)
        t = b_mul(t, b_xq_poch(1, nu - 1, N))
        t = b_mul(t, b_1mxq(2 * nu, N))
        t = b_mul(t, b_from_q(q_poch_inv(nu, N), N))
        G = b_add(G, t); nu += 1
    return G

def r01():
    """(2): associating the parts of (1) after 1-xq^{2nu} = 1-q^nu + q^nu(1-xq^nu):
    G(x) = (1-x^2q^2) - x^2q^3(1-x^2q^6)(1-xq)/(1-q) + ... ,
    general term (-1)^nu x^{2nu} q^{nu(5nu+1)/2} (1-x^2 q^{4nu+2}) (xq;q)_nu/(q;q)_nu."""
    N = NQ
    G = G_biv(N)
    S = b_sub(b_const(1, N), b_mono(1, 2, 2, N))
    nu = 1
    while nu * (5 * nu + 1) // 2 <= N:
        t = b_mono(m1(nu), 2 * nu, nu * (5 * nu + 1) // 2, N)
        t = b_mul(t, b_sub(b_const(1, N), b_mono(1, 2, 4 * nu + 2, N)))
        t = b_mul(t, b_xq_poch(1, nu, N))
        t = b_mul(t, b_from_q(q_poch_inv(nu, N), N))
        S = b_add(S, t); nu += 1
    return result(S == G, f"exact in x and q through q^{N}", {"identity": S == G})

def H_biv(N=NQ):
    """(3)  H(x) = G(x)/(1-xq) - G(xq)."""
    G = G_biv(N)
    return b_sub(b_mul(G, b_inv_1mxq(1, N)), b_subx(G, 1))

def r02():
    """(3)->(4): H(x) = G(x)/(1-xq) - G(xq) = xq(1-xq^2) G(xq^2)."""
    N = NQ
    H = H_biv(N); G = G_biv(N)
    R = b_mul(b_mul(b_mono(1, 1, 1, N), b_1mxq(2, N)), b_subx(G, 2))
    return result(H == R, f"exact in x and q through q^{N}", {"identity": H == R})

def r02b():
    """First regrouping printed under (3): H(x) = xq - sum (-1)^{nu-1}... general term
    (-1)^nu x^{2nu} q^{nu(5nu+1)/2}{(1-q^nu) + x q^{3nu+1}(1-x q^{nu+1})}(xq^2;q)_{nu-1}/(q;q)_nu."""
    N = NQ
    S = b_mono(1, 1, 1, N)
    nu = 1
    while nu * (5 * nu + 1) // 2 <= N:
        t = b_mono(m1(nu), 2 * nu, nu * (5 * nu + 1) // 2, N)
        br = b_add(b_from_q(s_sub(s_one(N + 1), s_shift(s_one(N + 1), nu)), N),
                   b_mul(b_mono(1, 1, 3 * nu + 1, N), b_1mxq(nu + 1, N)))
        t = b_mul(t, br)
        t = b_mul(t, b_xq_poch(2, nu - 1, N))
        t = b_mul(t, b_from_q(q_poch_inv(nu, N), N))
        S = b_add(S, t); nu += 1
    return result(S == H_biv(N), f"exact in x and q through q^{N}", {"identity": S == H_biv(N)})

def r03():
    """(5): K(x) = G(x)/((1-xq)G(xq)) satisfies K(x) = 1 + xq/K(xq);
    checked in the cleared form G(x)G(xq) = (1-xq)G(xq)^2 + xq(1-xq)(1-xq^2)G(x)... i.e.
    G(x) G(xq) (1-xq^2)... we check the equivalent  G(x) = (1-xq)G(xq) + xq(1-xq)(1-xq^2)G(xq^2)."""
    N = NQ
    G = G_biv(N)
    rhs = b_add(b_mul(b_1mxq(1, N), b_subx(G, 1)),
                b_mul(b_mul(b_mono(1, 1, 1, N), b_mul(b_1mxq(1, N), b_1mxq(2, N))), b_subx(G, 2)))
    # K form: K(x) K(xq) = K(xq) + xq  <=>  G(x)G(xq) / ((1-xq)(1-xq^2) G(xq) G(xq^2)) * ... cleared:
    lhs_K = b_mul(G, b_subx(G, 1))                                   # G(x) G(xq)
    rhs_K = b_add(b_mul(b_mul(b_1mxq(1, N), b_subx(G, 1)), b_subx(G, 1)),
                  b_mul(b_mul(b_mono(1, 1, 1, N), b_mul(b_1mxq(1, N), b_1mxq(2, N))), b_mul(b_subx(G, 2), b_subx(G, 1))))
    return result(G == rhs and lhs_K == rhs_K, f"exact in x and q through q^{N}",
                  {"functional_eq": G == rhs, "K_form_cleared": lhs_K == rhs_K})

def theta_G1(N):
    """G(1) = sum_{n in Z} (-1)^n q^{n(5n-1)/2} = 1 - q^2 - q^3 + q^9 + q^11 - ..."""
    a = [0] * N
    for n in range(-60, 61):
        e = n * (5 * n - 1) // 2
        if 0 <= e < N:
            a[e] += m1(n)
    return a

def theta_qGq(N):
    """(1-q)G(q) = sum_{n in Z} (-1)^n q^{n(5n+3)/2} = 1 - q - q^4 + q^7 + q^13 - ..."""
    a = [0] * N
    for n in range(-60, 61):
        e = n * (5 * n + 3) // 2
        if 0 <= e < N:
            a[e] += m1(n)
    return a

def G_at(xpow, N):
    """G(x) at x = q^xpow (xpow in {0, 1}) directly from definition (1), univariate."""
    out = s_one(N)
    nu = 1
    while True:
        e = 2 * nu * xpow + nu * (5 * nu - 1) // 2
        if e >= N:
            break
        t = s_shift(s_one(N), e)
        for k in range(1, nu):                     # (1 - x q^k)
            t = s_sub(t, s_shift(t, k + xpow))
        t = s_sub(t, s_shift(t, 2 * nu + xpow))    # (1 - x q^{2nu})
        inv = q_poch_inv(nu, N - 1)
        t = s_mul(t, inv)
        out = s_add(out, s_scale(t, m1(nu)))
        nu += 1
    return out

def rr_prod(N, residues):
    a = s_one(N)
    for k in range(1, N):
        if k % 5 in residues:
            for n in range(k, N):
                a[n] += a[n - k]
    return a

def rr_sum(N, shift):
    """sum_n q^{n^2 + shift*n}/((1-q)...(1-q^n))."""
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

def r04():
    """G(1) and (1-q)G(q) from definition (1) equal the theta series printed in (7):
    1 - q^2 - q^3 + q^9 + q^11 - ...  and  1 - q - q^4 + q^7 + q^13 - ..."""
    N = 1200
    a = G_at(0, N); b = s_mul(s_sub(s_one(N), s_shift(s_one(N), 1)), G_at(1, N))
    return result(a == theta_G1(N) and b == theta_qGq(N), f"exact through q^{N-1}",
                  {"G(1)": a == theta_G1(N), "(1-q)G(q)": b == theta_qGq(N)})

def cf_series(N):
    """1/(1+ q/(1+ q^2/(1+ q^3/(1+ ...)))) as a q-series, via convergents
    A_k = A_{k-1} + q^k A_{k-2} (exact; the depth-N convergent is exact through q^{N-1})."""
    Am2, Am1 = s_one(N), s_one(N)          # numerators: 1, 1
    Bm2, Bm1 = s_one(N), s_add(s_one(N), s_shift(s_one(N), 1))   # denominators: 1, 1+q
    for k in range(2, N + 2):
        A = s_add(Am1, s_shift(Am2, k)); B = s_add(Bm1, s_shift(Bm2, k))
        Am2, Am1, Bm2, Bm1 = Am1, A, Bm1, B
    return s_mul(Am1, s_inv(Bm1))

def r05():
    """(6)/(7): 1/(1+) q/(1+) q^2/(1+) ... = (1-q)G(q)/G(1) = (1-q-q^4+q^7+q^13-...)/(1-q^2-q^3+q^9+q^11-...)."""
    N = 400
    cf = cf_series(N)
    ratio = s_mul(theta_qGq(N), s_inv(theta_G1(N)))
    return result(cf == ratio, f"exact through q^{N-1}", {"identity": cf == ratio, "first": cf[:12]})

def r06():
    """(8): the same = (1-q)(1-q^4)(1-q^6)(1-q^9)(1-q^11).../((1-q^2)(1-q^3)(1-q^7)(1-q^8)(1-q^12)...)."""
    N = 3000
    ratio = s_mul(theta_qGq(N), s_inv(theta_G1(N)))
    prod = s_mul(rr_prod(N, (2, 3)), s_inv(rr_prod(N, (1, 4))))
    return result(ratio == prod, f"exact through q^{N-1}", {"identity": ratio == prod})

def r07():
    """(9): F(x) = G(x)/((1-xq)(1-xq^2)...) satisfies F(x) = F(xq) + xqF(xq^2) and
    F(x) = 1 + xq/(1-q) + x^2q^4/((1-q)(1-q^2)) + ... ; checked as G(x) = (xq;q)_inf * sum x^n q^{n^2}/(q;q)_n."""
    N = NQ
    G = G_biv(N)
    S = b_zero(N)
    n = 0
    while n * n <= N:
        S = b_add(S, b_mul(b_mono(1, n, n * n, N), b_from_q(q_poch_inv(n, N), N))); n += 1
    poch = b_xq_poch(1, N, N)
    lhs = b_mul(poch, S)
    # functional equation on the sum side
    fe = b_add(b_subx(S, 1), b_mul(b_mono(1, 1, 1, N), b_subx(S, 2)))
    return result(lhs == G and fe == S, f"exact in x and q through q^{N}", {"G=(xq;q)F": lhs == G, "F(x)=F(xq)+xqF(xq^2)": fe == S})

def r08():
    """(10): 1 + q/(1-q) + q^4/((1-q)(1-q^2)) + ... = (1-q^2-q^3+q^9+q^11-...)/((1-q)(1-q^2)(1-q^3)...)
    = 1/((1-q)(1-q^4)(1-q^6)(1-q^9)(1-q^11)...)."""
    N = NU
    s = rr_sum(N, 0)
    mid = s_mul(theta_G1(N), partitions(N))
    pr = rr_prod(N, (1, 4))
    return result(s == mid == pr, f"exact through q^{N-1}", {"sum=theta/(q;q)": s == mid, "=product": mid == pr})

def r09():
    """(11): 1 + q^2/(1-q) + q^6/((1-q)(1-q^2)) + ... = (1-q)G(q)/((1-q)(1-q^2)...)
    = (1-q-q^4+q^7+q^13-...)/((1-q)(1-q^2)...) = 1/((1-q^2)(1-q^3)(1-q^7)(1-q^8)(1-q^12)...)."""
    N = NU
    s = rr_sum(N, 1)
    mid = s_mul(theta_qGq(N), partitions(N))
    pr = rr_prod(N, (2, 3))
    return result(s == mid == pr, f"exact through q^{N-1}", {"sum=theta/(q;q)": s == mid, "=product": mid == pr})

CHECKS = {"P26-R01": r01, "P26-R02": r02, "P26-R02b": r02b, "P26-R03": r03, "P26-R04": r04,
          "P26-R05": r05, "P26-R06": r06, "P26-R07": r07, "P26-R08": r08, "P26-R09": r09}

_cache = {}
def _seq(name, fn, N):
    def g(n):
        key = name
        if key not in _cache or len(_cache[key]) <= n:
            _cache[key] = fn(max(N, n + 1))
        return _cache[key][n]
    return g

SEQUENCES = {
    "P26-R08-RR G coeffs (parts = +-1 mod 5)": (_seq("G", lambda N: rr_prod(N, (1, 4)), 2000), 2000),
    "P26-R09-RR H coeffs (parts = +-2 mod 5)": (_seq("H", lambda N: rr_prod(N, (2, 3)), 2000), 2000),
    "P26-R04-G(1) theta coeffs": (_seq("t1", theta_G1, 2000), 2000),
    "P26-R04-(1-q)G(q) theta coeffs": (_seq("t2", theta_qGq, 2000), 2000),
    "P26-R05-continued fraction coeffs": (_seq("cf", cf_series, 400), 400),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P26_checks.json"))
