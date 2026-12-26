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
# P25  Some properties of p(n), the number of partitions of n (1919)
# Ramanujan's own statements, checked exactly.
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
NP = 20000                       # p(n) known exactly for n < NP
_P = None
def P():
    global _P
    if _P is None:
        _P = partitions(NP)
    return _P

def r01():
    """(1) p(4), p(9), p(14), p(19), ... = 0 (mod 5)."""
    p = P(); idx = range(4, NP, 5)
    bad = first_nonzero_mod(p, 5, idx)
    return result(bad is None, f"all n=5m+4 < {NP}", {"first_failure": bad, "count": len(idx)})

def _table(mod, start, step):
    p = P(); idx = range(start, NP, step)
    bad = first_nonzero_mod(p, mod, idx)
    return result(bad is None, f"all n={step}m+{start} < {NP}", {"modulus": mod, "first_failure": bad, "count": len(idx)})

def r02(): return _table(7, 5, 7)
def r03(): return _table(11, 6, 11)
def r04(): return _table(25, 24, 25)
def r05(): return _table(35, 19, 35)
def r06(): return _table(49, 47, 49)
def r07(): return _table(55, 39, 55)
def r08(): return _table(77, 61, 77)
def r09(): return _table(121, 116, 121)
def r10(): return _table(125, 99, 125)

def r10b():
    """The listed values themselves, exactly as printed in (1)-(10)."""
    p = P()
    listed = {5: [4, 9, 14, 19], 7: [5, 12, 19, 26], 11: [6, 17, 28, 39], 25: [24, 49, 74, 99],
              35: [19, 54, 89, 124], 49: [47, 96, 145, 194], 55: [39, 94, 149], 77: [61, 138],
              121: [116], 125: [99]}
    bad = [(m, n) for m, ns in listed.items() for n in ns if p[n] % m]
    return result(not bad, "every printed value in (1)-(10)", {"failures": bad,
                  "values": {str(m): {str(n): p[n] for n in ns} for m, ns in listed.items()}})

def _delta_list(bound):
    out = []
    a = 0
    while 5 ** a <= bound:
        b = 0
        while 5 ** a * 7 ** b <= bound:
            c = 0
            while 5 ** a * 7 ** b * 11 ** c <= bound:
                out.append((5 ** a * 7 ** b * 11 ** c, a, b, c))
                c += 1
            b += 1
        a += 1
    return sorted(out)

def r11():
    """Conjecture as written: delta = 5^a 7^b 11^c, 24 lambda = 1 (mod delta) =>
    p(lambda), p(lambda+delta), ... = 0 (mod delta).  Tested for every delta whose
    progression has at least one term below NP."""
    p = P()
    report = []
    first_fail = None
    for d, a, b, c in _delta_list(NP - 1):
        if d == 1:
            continue
        lam = pow(24, -1, d)          # least positive lambda with 24*lambda = 1 mod d
        terms = list(range(lam, NP, d))
        fails = [n for n in terms if p[n] % d]
        entry = dict(delta=d, a=a, b=b, c=c, lam=lam, terms_tested=len(terms), failures=len(fails),
                     first_failing_n=fails[0] if fails else None)
        if fails:
            n0 = fails[0]
            v7 = 0; x = p[n0]
            while x % 7 == 0:
                x //= 7; v7 += 1
            entry["v7_of_p(first_fail)"] = v7
            entry["p(first_fail) mod delta"] = p[n0] % d
            entry["p(first_fail)"] = p[n0]
            if first_fail is None:
                first_fail = entry
        report.append(entry)
    failing = [e for e in report if e["failures"]]
    holding = [e for e in report if not e["failures"]]
    # all failures carry b >= 3 ?
    all_b3 = all(e["b"] >= 3 for e in failing)
    return result(False if failing else True,
                  f"every delta=5^a7^b11^c <= {NP-1}, all terms lambda+k*delta < {NP}",
                  {"first_failing_delta": first_fail, "n_delta_tested": len(report),
                   "n_delta_failing": len(failing), "n_delta_holding": len(holding),
                   "every_failing_delta_has_b_ge_3": all_b3,
                   "failing_deltas": [(e["delta"], e["a"], e["b"], e["c"], e["first_failing_n"]) for e in failing],
                   "holding_deltas": [e["delta"] for e in holding],
                   "note": "his evidence was MacMahon's table n<=200; the first lambda for 7^3 is 243 > 200"})

def r11b():
    """Where exactly the 7^b part breaks: for b = 1..4 the exact 7-adic valuation
    of p(lambda + k 7^b), minimum over all terms below NP."""
    p = P()
    out = {}
    for b in range(1, 5):
        d = 7 ** b
        lam = pow(24, -1, d)
        vals = []
        for n in range(lam, NP, d):
            x = p[n]; v = 0
            while x % 7 == 0:
                x //= 7; v += 1
            vals.append(v)
        out[f"7^{b}"] = {"lam": lam, "terms": len(vals), "min_v7": min(vals), "conjectured_v7": b, "floor((b+2)/2)": (b + 2) // 2}
    ok = all(out[f"7^{b}"]["min_v7"] >= (b + 2) // 2 for b in range(1, 5))
    return result(ok, "7-adic valuations of p on the 7^b progressions, n < NP",
                  {"per_b": out, "holds_means": "min valuation >= floor((b+2)/2) for every b (measured, not his statement)"})

def r12():
    """(11): x{(1-x)(1-x^2)...}^4 = x(1-3x+5x^3-7x^6+...)(1-x-x^2+x^5+...)
    = sum (-1)^{mu+nu}(2mu+1) x^{1+mu(mu+1)/2+nu(3nu+1)/2}; and the coefficient
    of x^{5n} in it is a multiple of 5."""
    N = 6000
    lhs = s_shift(s_pow(euler(N), 4), 1)
    rhs = [0] * N
    mu = 0
    while mu * (mu + 1) // 2 + 1 < N + 40:
        nu = -200
        for nu in range(-200, 201):
            e = 1 + mu * (mu + 1) // 2 + nu * (3 * nu + 1) // 2
            if 0 <= e < N:
                rhs[e] += m1(mu + nu) * (2 * mu + 1)
        mu += 1
    # (x;x)^3 Jacobi form
    j3 = [0] * N
    mu = 0
    while mu * (mu + 1) // 2 < N:
        j3[mu * (mu + 1) // 2] += m1(mu) * (2 * mu + 1); mu += 1
    ok_j = j3 == s_pow(euler(N), 3)
    ok = lhs == rhs and ok_j
    bad5 = [n for n in range(0, N, 5) if lhs[n] % 5]
    return result(ok and not bad5, f"exact to x^{N-1}", {"identity": ok, "jacobi_cube": ok_j,
                  "x^{5n}_coeffs_not_div_5": bad5[:5]})

def r13():
    """(12): 1+mu(mu+1)/2+nu(3nu+1)/2 = 0 (mod 5) => (2mu+1)^2+2(nu+1)^2 = 0 (mod 5)
    => 2mu+1 = nu+1 = 0 (mod 5); and squares mod 5 / twice squares as stated."""
    imp = all(((2 * m + 1) ** 2 + 2 * (v + 1) ** 2) % 5 == 0 for m in range(10) for v in range(-10, 10)
              if (2 + m * (m + 1) + v * (3 * v + 1)) % 10 == 0)
    # use 2*(exponent) to avoid halves: 2 + mu(mu+1) + nu(3nu+1) = 2*exponent
    only = all((2 * m + 1) % 5 == 0 and (v + 1) % 5 == 0 for m in range(5) for v in range(5)
               if ((2 * m + 1) ** 2 + 2 * (v + 1) ** 2) % 5 == 0)
    sq = sorted({(x * x) % 5 for x in range(5)}); tsq = sorted({(2 * x * x) % 5 for x in range(5)})
    return result(imp and only and sq == [0, 1, 4] and tsq == [0, 2, 3], "all residues mod 5 (and mod 10 for the halving)",
                  {"squares_mod5": sq, "twice_squares_mod5": tsq})

def r14():
    """All coefficients of (1-x^5)(1-x^10).../{(1-x)(1-x^2)...}^5 except the first are multiples of 5;
    likewise (1-x^7)(1-x^14).../{(1-x)...}^7 mod 7."""
    N = 4000
    a = s_mul(s_subst(euler(N), 5), s_pow(euler(N), -5))
    b = s_mul(s_subst(euler(N), 7), s_pow(euler(N), -7))
    ba = [n for n in range(1, N) if a[n] % 5]; bb = [n for n in range(1, N) if b[n] % 7]
    return result(not ba and not bb, f"exact to x^{N-1}", {"mod5_fail": ba[:5], "mod7_fail": bb[:5]})

def r15():
    """Section 2 conclusion: coefficient of x^{5n} in x(1-x^5)(1-x^10).../((1-x)(1-x^2)...)
    is a multiple of 5, hence (1) for x/((1-x)(1-x^2)...)."""
    N = 6000
    s = s_shift(s_mul(s_subst(euler(N), 5), s_inv(euler(N))), 1)
    bad = [n for n in range(0, N, 5) if s[n] % 5]
    return result(not bad, f"x^{{5n}}, 5n < {N}", {"fail": bad[:5]})

def r16():
    """(13): x^2{(1-x)(1-x^2)...}^6 = sum (-1)^{mu+nu}(2mu+1)(2nu+1) x^{2+mu(mu+1)/2+nu(nu+1)/2},
    mu, nu >= 0; the coefficient of x^{7n} is divisible by 49; the residue step mod 7."""
    N = 6000
    lhs = s_shift(s_pow(euler(N), 6), 2)
    rhs = [0] * N
    tri = []
    m = 0
    while m * (m + 1) // 2 < N:
        tri.append(m); m += 1
    for mu in tri:
        for nu in tri:
            e = 2 + mu * (mu + 1) // 2 + nu * (nu + 1) // 2
            if e < N:
                rhs[e] += m1(mu + nu) * (2 * mu + 1) * (2 * nu + 1)
    bad = [n for n in range(0, N, 7) if lhs[n] % 49]
    step = all((2 * a + 1) % 7 == 0 and (2 * c + 1) % 7 == 0 for a in range(14) for c in range(14)
               if (4 + a * (a + 1) + c * (c + 1)) % 14 == 0)
    return result(lhs == rhs and not bad and step, f"exact to x^{N-1}",
                  {"identity": lhs == rhs, "x^{7n}_not_div_49": bad[:5], "residue_step": step})

def r17():
    """Section 3 conclusion: coefficient of x^{7n} in x^2(1-x^7)(1-x^14).../((1-x)(1-x^2)...)
    is a multiple of 7, which proves (2)."""
    N = 6000
    s = s_shift(s_mul(s_subst(euler(N), 7), s_inv(euler(N))), 2)
    bad = [n for n in range(0, N, 7) if s[n] % 7]
    return result(not bad, f"x^{{7n}}, 7n < {N}", {"fail": bad[:5]})

def r18():
    """Corollary (5): p(35m+19) = 0 (mod 35)."""
    return _table(35, 19, 35)

def xi_series(N):
    """xi = (1-x)(1-x^4)(1-x^6)(1-x^9).../((1-x^2)(1-x^3)(1-x^7)(1-x^8)...)."""
    num = s_one(N); den = s_one(N)
    for k in range(1, N):
        if k % 5 in (1, 4):
            for n in range(N - 1, k - 1, -1):
                num[n] -= num[n - k]
        elif k % 5 in (2, 3):
            for n in range(N - 1, k - 1, -1):
                den[n] -= den[n - k]
    return s_mul(num, s_inv(den))

def r19():
    """(14): (1-x^{1/5})(1-x^{2/5})(1-x^{3/5}).../((1-x^5)(1-x^10)...) = 1/xi - x^{1/5} - x^{2/5} xi.
    Checked with y = x^{1/5}:  (y;y) = (y^25;y^25) (1/xi(y^5) - y - y^2 xi(y^5))."""
    N = 5000
    xi = xi_series(N // 5 + 2)
    xi5 = s_subst(xi, 5, N); ixi5 = s_subst(s_inv(xi), 5, N)
    rhs = s_mul(s_subst(euler(N), 25, N), s_sub(s_sub(ixi5, s_shift(s_one(N), 1)), s_shift(xi5, 2)))
    return result(rhs == euler(N), f"exact to y^{N-1}", {"identity": rhs == euler(N)})

def r20():
    """Reciprocal of 1/xi - t - t^2 xi (t = x^{1/5}) as printed:
    (xi^-4 + t xi^-3 + 2t^2 xi^-2 + 3t^3 xi^-1 + 5t^4 - 3t^5 xi + 2t^6 xi^2 - t^7 xi^3 + t^8 xi^4)/(xi^-5 - 11 t^5 - t^10 xi^5).
    Exact Laurent-polynomial identity in (t, xi): (1/xi - t - t^2 xi) * numerator = xi^-5 - 11t^5 - t^10 xi^5."""
    # represent as dict {(t_exp, xi_exp): coeff}
    A = {(0, -1): 1, (1, 0): -1, (2, 1): -1}
    Nm = {(0, -4): 1, (1, -3): 1, (2, -2): 2, (3, -1): 3, (4, 0): 5, (5, 1): -3, (6, 2): 2, (7, 3): -1, (8, 4): 1}
    prod = {}
    for (a1, b1), c1 in A.items():
        for (a2, b2), c2 in Nm.items():
            k = (a1 + a2, b1 + b2); prod[k] = prod.get(k, 0) + c1 * c2
    prod = {k: v for k, v in prod.items() if v}
    target = {(0, -5): 1, (5, 0): -11, (10, 5): -1}
    return result(prod == target, "exact polynomial identity", {"product": {str(k): v for k, v in prod.items()}})

def r21():
    """(15)+(16)+(17): (1-x^5)(1-x^10)...{p(4)+p(9)x+...} = 5/(xi^-5 - 11x - x^2 xi^5);
    (16) xi^-5 - 11x - x^2 xi^5 = {(1-x)(1-x^2)...}^6/{(1-x^5)(1-x^10)...}^6;
    (17) p(4)+p(9)x+p(14)x^2+... = 5{(1-x^5)(1-x^10)...}^5/{(1-x)(1-x^2)...}^6."""
    N = 3000
    p = partitions(5 * N + 5)
    lhs17 = [p[5 * m + 4] for m in range(N)]
    rhs17 = s_scale(eta_quot(N, [(5, 5), (1, -6)]), 5)
    xi = xi_series(N); ixi = s_inv(xi)
    d16 = s_sub(s_sub(s_pow(ixi, 5), s_shift(s_scale(s_one(N), 11), 1)), s_shift(s_pow(xi, 5), 2))
    r16 = eta_quot(N, [(1, 6), (5, -6)])
    lhs15 = s_mul(s_subst(euler(N), 5), lhs17)
    rhs15 = s_scale(s_inv(d16), 5)
    return result(lhs17 == rhs17 and d16 == r16 and lhs15 == rhs15, f"exact to x^{N-1}",
                  {"(15)": lhs15 == rhs15, "(16)": d16 == r16, "(17)": lhs17 == rhs17})

def r22():
    """(18): p(5)+p(12)x+p(19)x^2+... = 7{(1-x^7)...}^3/{(1-x)...}^4 + 49x{(1-x^7)...}^7/{(1-x)...}^8."""
    N = 3000
    p = partitions(7 * N + 6)
    lhs = [p[7 * m + 5] for m in range(N)]
    rhs = s_add(s_scale(eta_quot(N, [(7, 3), (1, -4)]), 7), s_scale(s_shift(eta_quot(N, [(7, 7), (1, -8)]), 1), 49))
    return result(lhs == rhs, f"exact to x^{N-1}", {"identity": lhs == rhs})

def r23():
    """From (16)/(17): p(4)x+p(9)x^2+p(14)x^3+... = 5 x{(1-x^5)...}^5/{(1-x)...}^6, and
    'the coefficient of x^{5m} on the right is a multiple of 5' => p(25m+24) = 0 (mod 25).
    The printed split: 5 * [x(1-x^5)(1-x^10).../((1-x)(1-x^2)...)] * {(1-x^5)...}^4/{(1-x)...}^5."""
    N = 3000
    core = s_shift(eta_quot(N, [(5, 5), (1, -6)]), 1)         # without the factor 5
    bad = [n for n in range(0, N, 5) if core[n] % 5]
    split = s_mul(s_shift(eta_quot(N, [(5, 1), (1, -1)]), 1), eta_quot(N, [(5, 4), (1, -5)]))
    p = P(); badp = first_nonzero_mod(p, 25, range(24, NP, 25))
    return result(not bad and split == core and badp is None, f"x^{{5m}}, 5m < {N}; p(25m+24), n < {NP}",
                  {"x5m_not_div_5": bad[:5], "split_identity": split == core, "p_fail": badp})

def r24():
    """The mod-49 step: p(5)x+p(12)x^2+... = 7x{(1-x^7)...}^3/{(1-x)...}^4 + 49x^2{...}^7/{...}^8
    and 7x(x^7)^3/(x)^4 = 7 x(1-3x+5x^3-7x^6+...)*(series in x^7) mod 49, whence p(49m+47) = 0 (mod 49)."""
    N = 3000
    t1 = s_shift(eta_quot(N, [(7, 3), (1, -4)]), 1)          # coefficient of 7
    bad = [n for n in range(0, N, 7) if t1[n] % 7]
    # (x^7)^3/(x)^4 = (x^7)^2 (x)^3 * (x^7)/(x)^7 ; check mod 7 equals (x^7)^2 (x)^3
    a = eta_quot(N, [(7, 3), (1, -4)]); b = eta_quot(N, [(7, 2), (1, 3)])
    congr = all((u - v) % 7 == 0 for u, v in zip(a, b))
    p = P(); badp = first_nonzero_mod(p, 49, range(47, NP, 49))
    return result(not bad and congr and badp is None, f"exact to x^{N-1}; p(49m+47), n < {NP}",
                  {"x7m_not_div_7": bad[:5], "mod7_reduction_to_jacobi_cube": congr, "p_fail": badp})

def r25():
    """Closing claim: 'I have since found proofs of (3), (7), and (8)' (p(11n+6) mod 11,
    p(55n+39) mod 55, p(77n+61) mod 77) - stated without proof; checked numerically."""
    a = _table(11, 6, 11); b = _table(55, 39, 55); c = _table(77, 61, 77)
    return result(a["holds"] and b["holds"] and c["holds"], f"n < {NP}", {"(3)": a["detail"], "(7)": b["detail"], "(8)": c["detail"]})

CHECKS = {f"P25-R{int(k[1:3]):02d}" + (k[3:] if len(k) > 3 else ""): v for k, v in [
    ("r01", r01), ("r02", r02), ("r03", r03), ("r04", r04), ("r05", r05), ("r06", r06), ("r07", r07),
    ("r08", r08), ("r09", r09), ("r10", r10), ("r10b", r10b), ("r11", r11), ("r11b", r11b), ("r12", r12),
    ("r13", r13), ("r14", r14), ("r15", r15), ("r16", r16), ("r17", r17), ("r18", r18), ("r19", r19),
    ("r20", r20), ("r21", r21), ("r22", r22), ("r23", r23), ("r24", r24), ("r25", r25)]}

def _seq_from(fn):
    cache = {}
    def g(n):
        if n not in cache:
            cache.clear(); cache.update(enumerate(fn(max(n + 1, 2000))))
        return cache[n]
    return g

SEQUENCES = {
    "P25-p(n)": (lambda n: P()[n], 2000),
    "P25-R01-p(5n+4)": (lambda n: P()[5 * n + 4], 1000),
    "P25-R02-p(7n+5)": (lambda n: P()[7 * n + 5], 1000),
    "P25-R03-p(11n+6)": (lambda n: P()[11 * n + 6], 1000),
    "P25-R04-p(25n+24)": (lambda n: P()[25 * n + 24], 400),
    "P25-R06-p(49n+47)": (lambda n: P()[49 * n + 47], 300),
    "P25-R09-p(121n+116)": (lambda n: P()[121 * n + 116], 150),
    "P25-R12-coeffs x(x;x)^4": (_seq_from(lambda N: s_shift(s_pow(euler(N), 4), 1)), 2000),
    "P25-R16-coeffs x^2(x;x)^6": (_seq_from(lambda N: s_shift(s_pow(euler(N), 6), 2)), 2000),
    "P25-R14-coeffs (x^5;x^5)/(x;x)^5": (_seq_from(lambda N: s_mul(s_subst(euler(N), 5), s_pow(euler(N), -5))), 2000),
    "P25-R19-coeffs xi (Rogers-Ramanujan quotient)": (_seq_from(xi_series), 2000),
    "P25-R19-coeffs 1/xi": (_seq_from(lambda N: s_inv(xi_series(N))), 2000),
    "P25-R21-coeffs 5(x^5;x^5)^5/(x;x)^6": (_seq_from(lambda N: s_scale(eta_quot(N, [(5, 5), (1, -6)]), 5)), 2000),
    "P25-R22-coeffs 7(x^7)^3/(x)^4": (_seq_from(lambda N: s_scale(eta_quot(N, [(7, 3), (1, -4)]), 7)), 2000),
    "P25-R22-coeffs 49x(x^7)^7/(x)^8": (_seq_from(lambda N: s_scale(s_shift(eta_quot(N, [(7, 7), (1, -8)]), 1), 49)), 2000),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P25_checks.json"))
