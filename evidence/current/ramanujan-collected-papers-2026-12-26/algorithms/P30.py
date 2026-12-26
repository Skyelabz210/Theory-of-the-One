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
# P30  Congruence properties of partitions (Math. Z. 9, 1921; posthumous manuscript)
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
N0 = 500            # length of the modular-form series used in identity checks

_cache = {}
def sig(k, N=N0):
    key = ("s", k, N)
    if key not in _cache:
        _cache[key] = sigma_table(N, k)
    return _cache[key]

def Phi(r, s, N=N0):
    """(1.51) Phi_{r,s}(x) = sum_m sum_n m^r n^s x^{mn} = sum_n n^r sigma_{s-r}(n) x^n."""
    sg = sig(s - r, N)
    return [n ** r * sg[n] for n in range(N)]

def PQR(N=N0):
    P_ = s_add(s_one(N), s_scale(Phi(0, 1, N), -24))
    Q_ = s_add(s_one(N), s_scale(Phi(0, 3, N), 240))
    R_ = s_add(s_one(N), s_scale(Phi(0, 5, N), -504))
    return P_, Q_, R_

def theta_op(a):
    """x d/dx."""
    return [n * c for n, c in enumerate(a)]

def mod_eq(a, b, m):
    return all((x - y) % m == 0 for x, y in zip(a, b))

def is_thetaJ_mod(a, m):
    """a = x dJ/dx + m J for integer series J  <=>  m | a_n whenever m | n."""
    return all(a[n] % m == 0 for n in range(0, len(a), m))

def f_series(N=N0):
    return euler(N)

def r01():
    """(1.11)-(1.13), (1.52)-(1.53): P = 1-24(x/(1-x)+2x^2/(1-x^2)+...), Q = 1+240(...n^3...), R = 1-504(...n^5...);
    the double sum (1.51) equals sum n^r sigma_{s-r}(n) x^n; Phi_{0,s} = sum n^s x^n/(1-x^n)."""
    N = 200
    ok = True
    for r, s in [(0, 1), (1, 2), (2, 5), (3, 6), (0, 7)]:
        dbl = [0] * N
        for m in range(1, N):
            for n in range(1, (N - 1) // m + 1):
                dbl[m * n] += m ** r * n ** s
        ok &= dbl == Phi(r, s, N)
    lam = [0] * N        # sum n^s x^n/(1-x^n) for s=3
    for n in range(1, N):
        for k in range(n, N, n):
            lam[k] += n ** 3
    ok &= lam == Phi(0, 3, N)
    return result(ok, f"exact through x^{N-1}", {})

def r02():
    """(1.2)-(1.3): f(x) = (1-x)(1-x^2)... = 1 - x - x^2 + x^5 + x^7 - ... = 1 + sum (-1)^n (x^{n(3n-1)/2} + x^{n(3n+1)/2})."""
    N = 3000
    return result(euler(N) == euler_direct(N), f"exact through x^{N-1}", {})

def r03():
    """(1.4): Q^3 - R^2 = 1728 x (f(x))^24."""
    P_, Q_, R_ = PQR()
    lhs = s_sub(s_pow(Q_, 3), s_pow(R_, 2))
    rhs = s_scale(s_shift(s_pow(f_series(), 24), 1), 1728)
    return result(lhs == rhs, f"exact through x^{N0-1}", {})

IDS = {
    "1.61": ("Q^2 = 1 + 480 Phi_{0,7}", lambda P_, Q_, R_: s_pow(Q_, 2), lambda: s_add(s_one(N0), s_scale(Phi(0, 7), 480))),
    "1.62": ("QR = 1 - 264 Phi_{0,9}", lambda P_, Q_, R_: s_mul(Q_, R_), lambda: s_add(s_one(N0), s_scale(Phi(0, 9), -264))),
    "1.63": ("441Q^3 + 250R^2 = 691 + 65520 Phi_{0,11}", lambda P_, Q_, R_: s_add(s_scale(s_pow(Q_, 3), 441), s_scale(s_pow(R_, 2), 250)),
             lambda: s_add(s_scale(s_one(N0), 691), s_scale(Phi(0, 11), 65520))),
    "1.71": ("Q - P^2 = 288 Phi_{1,2}", lambda P_, Q_, R_: s_sub(Q_, s_pow(P_, 2)), lambda: s_scale(Phi(1, 2), 288)),
    "1.72": ("PQ - R = 720 Phi_{1,4}", lambda P_, Q_, R_: s_sub(s_mul(P_, Q_), R_), lambda: s_scale(Phi(1, 4), 720)),
    "1.73": ("Q^2 - PR = 1008 Phi_{1,6}", lambda P_, Q_, R_: s_sub(s_pow(Q_, 2), s_mul(P_, R_)), lambda: s_scale(Phi(1, 6), 1008)),
    "1.74": ("Q(PQ - R) = 720 Phi_{1,8}", lambda P_, Q_, R_: s_mul(Q_, s_sub(s_mul(P_, Q_), R_)), lambda: s_scale(Phi(1, 8), 720)),
    "1.81": ("3PQ - 2R - P^3 = 1728 Phi_{2,3}", lambda P_, Q_, R_: s_sub(s_sub(s_scale(s_mul(P_, Q_), 3), s_scale(R_, 2)), s_pow(P_, 3)),
             lambda: s_scale(Phi(2, 3), 1728)),
    "1.82": ("P^2Q - 2PR + Q^2 = 1728 Phi_{2,5}", lambda P_, Q_, R_: s_add(s_sub(s_mul(s_pow(P_, 2), Q_), s_scale(s_mul(P_, R_), 2)), s_pow(Q_, 2)),
             lambda: s_scale(Phi(2, 5), 1728)),
    "1.83": ("2PQ^2 - P^2R - QR = 1728 Phi_{2,7}", lambda P_, Q_, R_: s_sub(s_sub(s_scale(s_mul(P_, s_pow(Q_, 2)), 2), s_mul(s_pow(P_, 2), R_)), s_mul(Q_, R_)),
             lambda: s_scale(Phi(2, 7), 1728)),
    "1.91": ("6P^2Q - 8PR + 3Q^2 - P^4 = 6912 Phi_{3,4}",
             lambda P_, Q_, R_: s_sub(s_add(s_sub(s_scale(s_mul(s_pow(P_, 2), Q_), 6), s_scale(s_mul(P_, R_), 8)), s_scale(s_pow(Q_, 2), 3)), s_pow(P_, 4)),
             lambda: s_scale(Phi(3, 4), 6912)),
    "1.92": ("P^3Q - 3P^2R + 3PQ^2 - QR = 3456 Phi_{3,6}",
             lambda P_, Q_, R_: s_sub(s_add(s_sub(s_mul(s_pow(P_, 3), Q_), s_scale(s_mul(s_pow(P_, 2), R_), 3)), s_scale(s_mul(P_, s_pow(Q_, 2)), 3)), s_mul(Q_, R_)),
             lambda: s_scale(Phi(3, 6), 3456)),
    "1.93": ("15PQ^2 - 20P^2R + 10P^3Q - 4QR - P^5 = 20736 Phi_{4,5}",
             lambda P_, Q_, R_: s_sub(s_sub(s_add(s_sub(s_scale(s_mul(P_, s_pow(Q_, 2)), 15), s_scale(s_mul(s_pow(P_, 2), R_), 20)),
                                                   s_scale(s_mul(s_pow(P_, 3), Q_), 10)), s_scale(s_mul(Q_, R_), 4)), s_pow(P_, 5)),
             lambda: s_scale(Phi(4, 5), 20736)),
}

def _mk_id(key):
    def fn():
        P_, Q_, R_ = PQR()
        txt, L, Rr = IDS[key]
        lhs = L(P_, Q_, R_); rhs = Rr()
        d = [n for n in range(N0) if lhs[n] != rhs[n]]
        return result(not d, f"exact through x^{N0-1}", {"identity": txt, "first_difference": d[:3]})
    return fn

def mono(P_, Q_, R_, l, m, n, N):
    out = s_one(N)
    if l: out = s_mul(out, s_pow(P_, l, N))
    if m: out = s_mul(out, s_pow(Q_, m, N))
    if n: out = s_mul(out, s_pow(R_, n, N))
    return out

def solve_exact(cols, target, neq):
    """least-structure exact solve: find K with sum K_i cols[i][e] = target[e] for e < neq (Fractions)."""
    u = len(cols)
    A = [[Fraction(cols[i][e]) for i in range(u)] + [Fraction(target[e])] for e in range(neq)]
    row = 0; piv = []
    for c in range(u):
        pr = next((r for r in range(row, neq) if A[r][c] != 0), None)
        if pr is None:
            continue
        A[row], A[pr] = A[pr], A[row]
        inv = 1 / A[row][c]
        A[row] = [v * inv for v in A[row]]
        for r in range(neq):
            if r != row and A[r][c] != 0:
                fac = A[r][c]
                A[r] = [a - fac * b for a, b in zip(A[r], A[row])]
        piv.append(c); row += 1
    if any(all(A[r][c] == 0 for c in range(u)) and A[r][u] != 0 for r in range(neq)):
        return None
    K = [Fraction(0)] * u
    for r, c in enumerate(piv):
        K[c] = A[r][u]
    return K

def _poly_claim(allow_const_for_r0):
    N = 160
    P_, Q_, R_ = PQR(N)
    out = {}
    ok = True
    for w in range(4, 21, 2):
        for r in range(0, w):
            s = w - 1 - r
            if not (r < s):
                continue
            mons = [(l, m, n) for l in range(0, r + 2) for m in range(0, w // 4 + 1) for n in range(0, w // 6 + 1)
                    if 2 * l + 4 * m + 6 * n == w]
            if allow_const_for_r0 and r == 0:
                mons = mons + [(0, 0, 0)]
            cols = [mono(P_, Q_, R_, l, m, n, N) for (l, m, n) in mons]
            target = Phi(r, s, N)
            K = solve_exact(cols, target, min(N, len(mons) + 40))
            good = False
            if K is not None:
                comb = [sum(K[i] * cols[i][e] for i in range(len(mons))) for e in range(N)]
                good = all(comb[e] == target[e] for e in range(N))
            ok &= good
            out[f"({r},{s})"] = good
    return ok, out

def r04():
    """Statement (in Hardy's bracketed insertion, quoting No. 18): when r+s is odd and r < s,
    Phi_{r,s} = sum K_{l,m,n} P^l Q^m R^n with l <= 1 + min(r, s), 2l + 4m + 6n = r + s + 1.
    Literal test (homogeneous, no constant term) for every such (r, s) with r + s + 1 <= 20."""
    ok, out = _poly_claim(False)
    bad = [k for k, v in out.items() if not v]
    return result(ok, "all (r,s), r<s, r+s odd, r+s+1 <= 20; exact through x^159",
                  {"per_pair": out, "failing_pairs": bad,
                   "diagnosis": "every failure has r = 0: Phi_{0,s} is not homogeneous (e.g. Phi_{0,3} = (Q-1)/240)"})

def r04b():
    """Same statement with r = 0 allowed a constant term (the form his tables actually use, e.g. Q = 1 + 240 Phi_{0,3})."""
    ok, out = _poly_claim(True)
    return result(ok, "all (r,s), r<s, r+s odd, r+s+1 <= 20; exact through x^159", {"per_pair": out})

def r05():
    """Footnote quoting Ramanujan's Table I (No. 18), last formula:
    7709321041217 + 32640 Phi_{0,31} = 764412173217 Q^8 + 5323905468000 Q^5 R^2 + 1621003400000 Q^2 R^4."""
    N = 200
    P_, Q_, R_ = PQR(N)
    lhs = s_add(s_scale(s_one(N), 7709321041217), s_scale(Phi(0, 31, N), 32640))
    rhs = s_add(s_add(s_scale(s_pow(Q_, 8), 764412173217), s_scale(s_mul(s_pow(Q_, 5), s_pow(R_, 2)), 5323905468000)),
                s_scale(s_mul(s_pow(Q_, 2), s_pow(R_, 4)), 1621003400000))
    return result(lhs == rhs, f"exact through x^{N-1}", {})

# ---- section 2, modulus 5 ----
def r06():
    """Section 2: Q = 1 + 5J;  R = P + 5J (since n^5 - n = 0 mod 5);  Q^3 - R^2 = Q - P^2 + 5J;
    (2.1) 1728 x f(x)^24 = 288 sum n sigma_1(n) x^n + 5J;  (1-x)^25 = 1 - x^25 + 5J;  f(x)^25 = f(x^25) + 5J;
    (2.2) f(x)^24 = f(x^25)/f(x) + 5J."""
    N = N0
    P_, Q_, R_ = PQR(N); f = f_series(N)
    c = {}
    c["Q=1"] = mod_eq(Q_, s_one(N), 5)
    c["R=P"] = mod_eq(R_, P_, 5)
    c["Q3-R2=Q-P2"] = mod_eq(s_sub(s_pow(Q_, 3), s_pow(R_, 2)), s_sub(Q_, s_pow(P_, 2)), 5)
    c["2.1"] = mod_eq(s_scale(s_shift(s_pow(f, 24), 1), 1728), s_scale(Phi(1, 2, N), 288), 5)
    one_x = s_sub(s_one(N), s_shift(s_one(N), 1))
    c["(1-x)^25"] = mod_eq(s_pow(one_x, 25), s_sub(s_one(N), s_shift(s_one(N), 25)), 5)
    c["f^25=f(x^25)"] = mod_eq(s_pow(f, 25), s_subst(f, 25), 5)
    c["2.2"] = mod_eq(s_pow(f, 24), s_mul(s_subst(f, 25), s_inv(f)), 5)
    return result(all(c.values()), f"coefficientwise mod 5 through x^{N-1}", c)

def r07():
    """(2.3): 1728 x f(x^25)(1 + p(1)x + p(2)x^2 + ...) = 1728 x f(x)^24 + 5J = 288 sum n sigma_1(n) x^n + 5J;
    times 2: x(1 - x^25 - x^50 + x^125 + ...)(1 + p(1)x + ...) = sum n sigma_1(n) x^n + 5J."""
    N = N0
    f = f_series(N); p = partitions(N)
    a = s_scale(s_shift(s_mul(s_subst(f, 25), p), 1), 1728)
    b = s_scale(Phi(1, 2, N), 288)
    c2 = s_shift(s_mul(s_subst(f, 25), p), 1)
    return result(mod_eq(a, b, 5) and mod_eq(c2, Phi(1, 2, N), 5), f"mod 5 through x^{N-1}", {})

def _pent_offsets(m, shift, N):
    """offsets m^2 k(3k-1)/2 + shift, k in Z, with signs (-1)^k."""
    out = []
    for k in range(-200, 201):
        e = m * m * (k * (3 * k - 1) // 2) + shift
        if 0 <= e < N:
            out.append((e, m1(k)))
    return sorted(out)

def _lhs_conv(p, offs, n):
    return sum(s * p[n - e] for e, s in offs if e <= n)

def r08():
    """(2.4): p(n-1) - p(n-26) - p(n-51) + p(n-126) + p(n-176) - p(n-301) - ... = n sigma_1(n) (mod 5),
    1, 26, 51, ... being 25n(3n-1)/2 + 1, 25n(3n+1)/2 + 1, i.e. (5n-1)(15n-2)/2, (5n+1)(15n+2)/2."""
    N = 4000
    p = partitions(N); s1 = sigma_table(N, 1)
    offs = _pent_offsets(5, 1, N)
    forms = sorted({(5 * k - 1) * (15 * k - 2) // 2 for k in range(0, 40)} | {(5 * k + 1) * (15 * k + 2) // 2 for k in range(1, 40)})
    forms = [e for e in forms if e < N]
    bad = [n for n in range(1, N) if (_lhs_conv(p, offs, n) - n * s1[n]) % 5]
    return result(not bad and [e for e, _ in offs] == forms and [e for e, _ in offs][:6] == [1, 26, 51, 126, 176, 301],
                  f"1 <= n < {N}", {"first_offsets": [(e, s) for e, s in offs[:7]], "fail": bad[:3]})

def r09():
    """(2.5): p(5m - 1) = 0 (mod 5)."""
    p = partitions(20000)
    bad = first_nonzero_mod(p, 5, range(4, 20000, 5))
    return result(bad is None, "5m-1 < 20000", {"fail": bad})

# ---- section 3, modulus 7 ----
def r10():
    """Section 3: R = 1 + 7J;  Q^2 = P + 7J;  (Q^3 - R^2)^2 = (PQ - 1 + 7J)^2 = P^2Q^2 - 2PQ + 1 + 7J = P^3 - 2PQ + R + 7J;
    from (1.72),(1.81): P^3 - 2PQ + R = 144 sum (5 n sigma_3(n) - 12 n^2 sigma_1(n)) x^n = sum (n^2 sigma_1(n) - n sigma_3(n)) x^n + 7J;
    (3.1) (Q^3 - R^2)^2 = sum (n^2 sigma_1 - n sigma_3) x^n + 7J;  (3.2) f(x)^48 = f(x^49)/f(x) + 7J."""
    N = N0
    P_, Q_, R_ = PQR(N); f = f_series(N)
    c = {}
    c["R=1"] = mod_eq(R_, s_one(N), 7)
    c["Q2=P"] = mod_eq(s_pow(Q_, 2), P_, 7)
    D = s_sub(s_pow(Q_, 3), s_pow(R_, 2))
    c["(Q3-R2)^2=P^3-2PQ+R"] = mod_eq(s_pow(D, 2), s_add(s_sub(s_pow(P_, 3), s_scale(s_mul(P_, Q_), 2)), R_), 7)
    ex = s_add(s_sub(s_pow(P_, 3), s_scale(s_mul(P_, Q_), 2)), R_)
    c["exact 144(...)"] = ex == s_scale(s_sub(s_scale(Phi(1, 4, N), 5), s_scale(Phi(2, 3, N), 12)), 144)
    c["3.1"] = mod_eq(s_pow(D, 2), s_sub(Phi(2, 3, N), Phi(1, 4, N)), 7)
    c["3.2"] = mod_eq(s_pow(f, 48), s_mul(s_subst(f, 49), s_inv(f)), 7)
    return result(all(c.values()), f"mod 7 through x^{N-1}", c)

def r11():
    """(3.3): x^2 f(x^49)/f(x) = x^2 f(x)^48 + 7J = 1728^2 x^2 f(x)^48 + 7J = (Q^3-R^2)^2 + 7J = sum (n^2 sigma_1 - n sigma_3) x^n + 7J."""
    N = N0
    P_, Q_, R_ = PQR(N); f = f_series(N); p = partitions(N)
    a = s_shift(s_mul(s_subst(f, 49), p), 2)
    b = s_scale(s_shift(s_pow(f, 48), 2), 1728 ** 2)
    D2 = s_pow(s_sub(s_pow(Q_, 3), s_pow(R_, 2)), 2)
    ok = mod_eq(a, b, 7) and b == D2 and mod_eq(D2, s_sub(Phi(2, 3, N), Phi(1, 4, N)), 7)
    return result(ok, f"mod 7 through x^{N-1}", {"1728^2 x^2 f^48 == (Q^3-R^2)^2 exactly": b == D2})

def r12():
    """(3.4): p(n-2) - p(n-51) - p(n-100) + p(n-247) + p(n-345) - p(n-590) - ... = n^2 sigma_1(n) - n sigma_3(n) (mod 7),
    2, 51, 100, ... of the forms (7n-1)(21n-4)/2, (7n+1)(21n+4)/2."""
    N = 4000
    p = partitions(N); s1 = sigma_table(N, 1); s3 = sigma_table(N, 3)
    offs = _pent_offsets(7, 2, N)
    forms = sorted({(7 * k - 1) * (21 * k - 4) // 2 for k in range(0, 30)} | {(7 * k + 1) * (21 * k + 4) // 2 for k in range(1, 30)})
    forms = [e for e in forms if e < N]
    bad = [n for n in range(1, N) if (_lhs_conv(p, offs, n) - (n * n * s1[n] - n * s3[n])) % 7]
    return result(not bad and [e for e, _ in offs] == forms and [e for e, _ in offs][:6] == [2, 51, 100, 247, 345, 590],
                  f"1 <= n < {N}", {"first_offsets": offs[:7], "fail": bad[:3]})

def r13():
    """(3.5): p(7m - 2) = 0 (mod 7)."""
    p = partitions(20000)
    bad = first_nonzero_mod(p, 7, range(5, 20000, 7))
    return result(bad is None, "7m-2 < 20000", {"fail": bad})

# ---- section 4, modulus 11 ----
def r14():
    """(4.1) QR = 1 + 11J;  (4.2) Q^3 - 3R^2 = 441Q^3 + 250R^2 + 11J = 691 + 65520(...) + 11J = -2 + 48(x/(1-x) + ...) + 11J = -2P + 11J."""
    N = N0
    P_, Q_, R_ = PQR(N)
    c = {}
    c["4.1"] = mod_eq(s_mul(Q_, R_), s_one(N), 11)
    a = s_sub(s_pow(Q_, 3), s_scale(s_pow(R_, 2), 3))
    b = s_add(s_scale(s_pow(Q_, 3), 441), s_scale(s_pow(R_, 2), 250))
    c["Q3-3R2=441Q3+250R2"] = mod_eq(a, b, 11)
    c["=-2+48Phi01"] = mod_eq(a, s_add(s_scale(s_one(N), -2), s_scale(Phi(0, 1, N), 48)), 11)
    c["=-2P"] = mod_eq(a, s_scale(P_, -2), 11)
    return result(all(c.values()), f"mod 11 through x^{N-1}", c)

def r15():
    """(4.3): (Q^3-R^2)^5 = (Q^3-3R^2)^5 - Q(Q^3-3R^2)^3 - R(Q^3-3R^2)^2 + 6QR + 11J = P^5 - 3P^3Q - 4P^2R + 6QR + 11J;
    Hardy's bracket: with a = Q^3, b = R^2,  (a-3b)^5 - ab(a-3b)^3 - ab^2(a-3b)^2 + 6a^2b^3
    = Q^15 - 16Q^12R^2 + 98Q^9R^4 - 285Q^6R^6 + 423Q^3R^8 - 243R^10 = (Q^3-R^2)^5 + 11J."""
    N = 300
    P_, Q_, R_ = PQR(N)
    D = s_sub(s_pow(Q_, 3), s_pow(R_, 2)); E = s_sub(s_pow(Q_, 3), s_scale(s_pow(R_, 2), 3))
    lhs = s_pow(D, 5)
    mid = s_add(s_sub(s_sub(s_pow(E, 5), s_mul(Q_, s_pow(E, 3))), s_mul(R_, s_pow(E, 2))), s_scale(s_mul(Q_, R_), 6))
    fin = s_add(s_sub(s_sub(s_pow(P_, 5), s_scale(s_mul(s_pow(P_, 3), Q_), 3)), s_scale(s_mul(s_pow(P_, 2), R_), 4)), s_scale(s_mul(Q_, R_), 6))
    # Hardy's polynomial identity in a, b (exact, over Z): expand
    def pexp(c3, terms):
        return terms
    # polynomial in (a,b) as dict
    def pmul(X, Y):
        Z = {}
        for (i1, j1), c1 in X.items():
            for (i2, j2), c2 in Y.items():
                Z[(i1 + i2, j1 + j2)] = Z.get((i1 + i2, j1 + j2), 0) + c1 * c2
        return {k: v for k, v in Z.items() if v}
    def ppow(X, e):
        Z = {(0, 0): 1}
        for _ in range(e): Z = pmul(Z, X)
        return Z
    def padd(*Xs):
        Z = {}
        for X in Xs:
            for k, v in X.items(): Z[k] = Z.get(k, 0) + v
        return {k: v for k, v in Z.items() if v}
    def psc(X, c): return {k: c * v for k, v in X.items()}
    amb = {(1, 0): 1, (0, 1): -3}
    hb = padd(ppow(amb, 5), psc(pmul({(1, 1): 1}, ppow(amb, 3)), -1), psc(pmul({(1, 2): 1}, ppow(amb, 2)), -1), {(2, 3): 6})
    printed = {(5, 0): 1, (4, 1): -16, (3, 2): 98, (2, 3): -285, (1, 4): 423, (0, 5): -243}
    target = ppow({(1, 0): 1, (0, 1): -1}, 5)
    hb_mod = all((hb.get(k, 0) - target.get(k, 0)) % 11 == 0 for k in set(hb) | set(target))
    c = {"(Q3-R2)^5 = bracket (mod 11)": mod_eq(lhs, mid, 11), "= P^5-3P^3Q-4P^2R+6QR (mod 11)": mod_eq(lhs, fin, 11),
         "Hardy expansion exact": hb == printed, "Hardy expansion = (a-b)^5 mod 11": hb_mod}
    return result(all(c.values()), f"mod 11 through x^{N-1}; exact polynomial algebra", c)

def r16():
    """Bracket: -1*(1.74) + 3*(1.83) - 4*(1.92) - 1*(1.93), rejecting multiples of 11:
    P^5 - 3P^3Q - 4P^2R + 6QR = -5Phi_{1,8} + 3Phi_{2,7} + 3Phi_{3,6} - Phi_{4,5} + 11J;
    (4.4) (Q^3-R^2)^5 = -sum (5n sigma_7 - 3n^2 sigma_5 - 3n^3 sigma_3 + n^4 sigma_1) x^n + 11J;  (4.5) f^120 = f(x^121)/f(x) + 11J."""
    N = 300
    P_, Q_, R_ = PQR(N); f = f_series(N)
    fin = s_add(s_sub(s_sub(s_pow(P_, 5), s_scale(s_mul(s_pow(P_, 3), Q_), 3)), s_scale(s_mul(s_pow(P_, 2), R_), 4)), s_scale(s_mul(Q_, R_), 6))
    combo = s_add(s_add(s_scale(Phi(1, 8, N), -5), s_scale(Phi(2, 7, N), 3)), s_sub(s_scale(Phi(3, 6, N), 3), Phi(4, 5, N)))
    D5 = s_pow(s_sub(s_pow(Q_, 3), s_pow(R_, 2)), 5)
    s7, s5, s3, s1 = sigma_table(N, 7), sigma_table(N, 5), sigma_table(N, 3), sigma_table(N, 1)
    r44 = [-(5 * n * s7[n] - 3 * n * n * s5[n] - 3 * n ** 3 * s3[n] + n ** 4 * s1[n]) for n in range(N)]
    c = {"bracket": mod_eq(fin, combo, 11), "4.4": mod_eq(D5, r44, 11),
         "4.5": mod_eq(s_pow(f, 120), s_mul(s_subst(f, 121), s_inv(f)), 11)}
    return result(all(c.values()), f"mod 11 through x^{N-1}", c)

def r17():
    """Combining (4.4),(4.5): x^5 f(x^121)/f(x) = x^5 f^120 + 11J = 1728^5 x^5 f^120 + 11J = (Q^3-R^2)^5 + 11J
    = -sum (5n sigma_7 - 3n^2 sigma_5 - 3n^3 sigma_3 + n^4 sigma_1) x^n + 11J."""
    N = 300
    f = f_series(N); p = partitions(N)
    P_, Q_, R_ = PQR(N)
    a = s_shift(s_mul(s_subst(f, 121), p), 5)
    b = s_scale(s_shift(s_pow(f, 120), 5), 1728 ** 5)
    D5 = s_pow(s_sub(s_pow(Q_, 3), s_pow(R_, 2)), 5)
    return result(mod_eq(a, b, 11) and b == D5, f"mod 11 through x^{N-1}", {"1728^5 x^5 f^120 == (Q^3-R^2)^5 exactly": b == D5})

def r18():
    """(4.6): p(n-5) - p(n-126) - p(n-247) + p(n-610) + p(n-852) - p(n-1457) - ...
    = -n^4 sigma_1(n) + 3n^3 sigma_3(n) + 3n^2 sigma_5(n) - 5n sigma_7(n) (mod 11),
    5, 126, 247, ... of the forms (11n-2)(33n-5)/2, (11n+2)(33n+5)/2."""
    N = 4000
    p = partitions(N)
    s7, s5, s3, s1 = sigma_table(N, 7), sigma_table(N, 5), sigma_table(N, 3), sigma_table(N, 1)
    offs = _pent_offsets(11, 5, N)
    forms = sorted({(11 * k - 2) * (33 * k - 5) // 2 for k in range(0, 20)} | {(11 * k + 2) * (33 * k + 5) // 2 for k in range(1, 20)})
    forms = [e for e in forms if e < N]
    bad = [n for n in range(1, N) if (_lhs_conv(p, offs, n) - (-n ** 4 * s1[n] + 3 * n ** 3 * s3[n] + 3 * n * n * s5[n] - 5 * n * s7[n])) % 11]
    return result(not bad and [e for e, _ in offs] == forms and [e for e, _ in offs][:6] == [5, 126, 247, 610, 852, 1457],
                  f"1 <= n < {N}", {"first_offsets": offs[:7], "fail": bad[:3]})

def r19():
    """(4.7): p(11m - 5) = 0 (mod 11)."""
    p = partitions(20000)
    bad = first_nonzero_mod(p, 11, range(6, 20000, 11))
    return result(bad is None, "11m-5 < 20000", {"fail": bad})

# ---- section 5 ----
def r20():
    """(5.11)-(5.13): with theta = x d/dx:  theta P = (P^2 - Q)/12,  theta Q = (PQ - R)/3,  theta R = (PR - Q^2)/2."""
    N = N0
    P_, Q_, R_ = PQR(N)
    a = s_scale(theta_op(P_), 12) == s_sub(s_pow(P_, 2), Q_)
    b = s_scale(theta_op(Q_), 3) == s_sub(s_mul(P_, Q_), R_)
    c = s_scale(theta_op(R_), 2) == s_sub(s_mul(P_, R_), s_pow(Q_, 2))
    return result(a and b and c, f"exact through x^{N-1}", {"5.11": a, "5.12": b, "5.13": c})

def r21():
    """[By straightforward calculation] 864 theta^4 P = P^5 - 10P^3Q - 15PQ^2 + 20P^2R + 4QR,
    72 theta^3 Q = 5P^3Q + 15PQ^2 - 15P^2R - 5QR,  24 theta^2 R = -14PQ^2 + 7P^2R + 7QR."""
    N = 300
    P_, Q_, R_ = PQR(N)
    t = theta_op
    a = s_scale(t(t(t(t(P_)))), 864) == s_add(s_sub(s_sub(s_add(s_pow(P_, 5), s_scale(s_mul(s_pow(P_, 3), Q_), -10)), s_scale(s_mul(P_, s_pow(Q_, 2)), 15)),
                                                     s_scale(s_mul(s_pow(P_, 2), R_), -20)), s_scale(s_mul(Q_, R_), 4))
    b = s_scale(t(t(t(Q_))), 72) == s_sub(s_sub(s_add(s_scale(s_mul(s_pow(P_, 3), Q_), 5), s_scale(s_mul(P_, s_pow(Q_, 2)), 15)),
                                                s_scale(s_mul(s_pow(P_, 2), R_), 15)), s_scale(s_mul(Q_, R_), 5))
    c = s_scale(t(t(R_)), 24) == s_add(s_add(s_scale(s_mul(P_, s_pow(Q_, 2)), -14), s_scale(s_mul(s_pow(P_, 2), R_), 7)), s_scale(s_mul(Q_, R_), 7))
    return result(a and b and c, f"exact through x^{N-1}", {"864 theta^4 P": a, "72 theta^3 Q": b, "24 theta^2 R": c,
                  "reading": "OCR shows '864 theta^? P'; weight forces theta^4 P, theta^3 Q, theta^2 R; confirmed exactly"})

def r22():
    """(5.2): multiplying by 1, 8, 2, adding, rejecting multiples of 11:  P^5 - 3P^3Q + 2P^2R = x dJ/dx + 11J;
    (5.11): 6P^2R - 6QR = 72 x R dP/dx;  differentiating (4.2) and using (4.1):
    72 x R dP/dx = 36 x R(-3Q^2 dQ/dx + 6R dR/dx) + 11J = -108 x Q dQ/dx + 216 x R^2 dR/dx + 11J;
    (5.3) 6P^2R - 6QR = x dJ/dx + 11J;  hence P^5 - 3P^3Q - 4P^2R + 6QR = x dJ/dx + 11J and (5.4) (Q^3-R^2)^5 = x dJ/dx + 11J."""
    N = 400
    P_, Q_, R_ = PQR(N)
    t = theta_op
    s52 = s_add(s_sub(s_pow(P_, 5), s_scale(s_mul(s_pow(P_, 3), Q_), 3)), s_scale(s_mul(s_pow(P_, 2), R_), 2))
    combo = s_add(s_add(s_scale(t(t(t(t(P_)))), 864), s_scale(s_scale(t(t(t(Q_))), 72), 8)), s_scale(s_scale(t(t(R_)), 24), 2))
    c = {}
    c["1,8,2 combination = (5.2) LHS mod 11"] = mod_eq(combo, s52, 11)
    c["5.2"] = is_thetaJ_mod(s52, 11)
    s53 = s_sub(s_scale(s_mul(s_pow(P_, 2), R_), 6), s_scale(s_mul(Q_, R_), 6))
    c["6P2R-6QR = 72 R theta P (exact)"] = s53 == s_scale(s_mul(R_, t(P_)), 72)
    c["72R thetaP = 36R(-3Q^2 thetaQ + 6R thetaR) mod 11"] = mod_eq(s_scale(s_mul(R_, t(P_)), 72),
        s_scale(s_mul(R_, s_add(s_scale(s_mul(s_pow(Q_, 2), t(Q_)), -3), s_scale(s_mul(R_, t(R_)), 6))), 36), 11)
    c["= -108 Q thetaQ + 216 R^2 thetaR mod 11"] = mod_eq(s_scale(s_mul(R_, t(P_)), 72),
        s_add(s_scale(s_mul(Q_, t(Q_)), -108), s_scale(s_mul(s_pow(R_, 2), t(R_)), 216)), 11)
    c["5.3"] = is_thetaJ_mod(s53, 11)
    fin = s_add(s_sub(s_sub(s_pow(P_, 5), s_scale(s_mul(s_pow(P_, 3), Q_), 3)), s_scale(s_mul(s_pow(P_, 2), R_), 4)), s_scale(s_mul(Q_, R_), 6))
    c["(5.2)-(5.3)"] = fin == s_sub(s52, s53) and is_thetaJ_mod(fin, 11)
    c["5.4"] = is_thetaJ_mod(s_pow(s_sub(s_pow(Q_, 3), s_pow(R_, 2)), 5), 11)
    return result(all(c.values()), f"mod 11 through x^{N-1} (x dJ/dx + 11J  <=>  11 | a_n whenever 11 | n)", c)

def r23():
    """Final step of section 5: x^5 f(x^121)/f(x) = x^5 f^120 + 11J = (Q^3-R^2)^5 + 11J = x dJ/dx + 11J;
    the coefficient of x^{11m} on the right is a multiple of 11, so (4.7) follows."""
    N = 6000
    f = euler(N); p = partitions(N)
    a = s_shift(s_mul(s_subst(f, 121), p), 5)
    ok = is_thetaJ_mod(a, 11)
    return result(ok, f"x^{{11m}} coefficients, 11m < {N}", {})

CHECKS = {"P30-R01": r01, "P30-R02": r02, "P30-R03": r03}
for i, key in enumerate(IDS):
    CHECKS[f"P30-R{4 + i:02d}"] = _mk_id(key)
_nxt = 4 + len(IDS)
for fn in [r04, r04b, r05, r06, r07, r08, r09, r10, r11, r12, r13, r14, r15, r16, r17, r18, r19, r20, r21, r22, r23]:
    CHECKS[f"P30-R{_nxt:02d}"] = fn; _nxt += 1

_sc = {}
def _sq(name, fn, n, N=2000):
    if name not in _sc or len(_sc[name]) <= n:
        _sc[name] = fn(max(N, n + 1))
    return _sc[name][n]
SEQUENCES = {
    "P30-P coeffs (1-24 sum sigma_1)": (lambda n: _sq("P", lambda N: PQR(N)[0], n), 2000),
    "P30-Q coeffs (1+240 sum sigma_3)": (lambda n: _sq("Q", lambda N: PQR(N)[1], n), 2000),
    "P30-R coeffs (1-504 sum sigma_5)": (lambda n: _sq("R", lambda N: PQR(N)[2], n), 2000),
    "P30-1.4 coeffs x f^24 (tau)": (lambda n: _sq("tau", lambda N: s_shift(s_pow(euler(N), 24), 1), n), 2000),
    "P30-p(n)": (lambda n: _sq("p", partitions, n), 2000),
    "P30-2.3 coeffs x f(x^25)/f(x)": (lambda n: _sq("x25", lambda N: s_shift(s_mul(s_subst(euler(N), 25), partitions(N)), 1), n), 2000),
    "P30-3.3 coeffs x^2 f(x^49)/f(x)": (lambda n: _sq("x49", lambda N: s_shift(s_mul(s_subst(euler(N), 49), partitions(N)), 2), n), 2000),
    "P30-4.5 coeffs x^5 f(x^121)/f(x)": (lambda n: _sq("x121", lambda N: s_shift(s_mul(s_subst(euler(N), 121), partitions(N)), 5), n), 2000),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P30_checks.json"))
