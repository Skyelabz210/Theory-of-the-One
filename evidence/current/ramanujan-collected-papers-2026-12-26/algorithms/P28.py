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
# P28  Congruence properties of partitions (Proc. LMS Records, 13 March 1919)
# ===========================================================================
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
NP = 12000
NT = 6000
_P = None; _T = None
def P():
    global _P
    if _P is None:
        _P = partitions(NP)
    return _P

def T():
    """tau(n): sum tau(n) x^n = x{(1-x)(1-x^2)...}^24; T()[n] = tau(n), tau(0) = 0."""
    global _T
    if _T is None:
        _T = s_shift(s_pow(euler(NT), 24), 1)
    return _T

def _prog(seq, mod, step, start, lim):
    bad = first_nonzero_mod(seq, mod, range(start, lim, step))
    return bad

def r01():
    """p(5n+4) = 0 (mod 5), p(7n+5) = 0 (mod 7) (proved in No. 25)."""
    p = P()
    a = _prog(p, 5, 5, 4, NP); b = _prog(p, 7, 7, 5, NP)
    return result(a is None and b is None, f"n < {NP}", {"mod5_fail": a, "mod7_fail": b})

def r02():
    """p(11n+6) = 0 (mod 11)."""
    a = _prog(P(), 11, 11, 6, NP)
    return result(a is None, f"n < {NP}", {"fail": a})

def r03():
    """p(25n+24) = 0 (mod 25)."""
    a = _prog(P(), 25, 25, 24, NP)
    return result(a is None, f"n < {NP}", {"fail": a})

def r04():
    """p(49n+19), p(49n+33), p(49n+40), p(49n+47) = 0 (mod 49)."""
    p = P()
    out = {r: _prog(p, 49, 49, r, NP) for r in (19, 33, 40, 47)}
    # completeness: which residues r mod 49 have p(49n+r) = 0 mod 49 for all n < NP
    allr = [r for r in range(49) if _prog(p, 49, 49, r, NP) is None]
    return result(all(v is None for v in out.values()), f"n < {NP}",
                  {"fail_by_residue": out, "all_residues_with_property": allr})

def r05():
    """p(121n+116) = 0 (mod 121)."""
    a = _prog(P(), 121, 121, 116, NP)
    return result(a is None, f"n < {NP}", {"fail": a})

def r06():
    """'There are no equally simple properties for any moduli involving primes other than these three.'
    Read as: no congruence p(ln + r) = 0 (mod l) for a prime l not in {5, 7, 11}; tested also for every
    modulus M <= 60 that has a prime factor outside {5,7,11}: no r with p(Mn+r) = 0 (mod M) for all n."""
    p = P()
    found = []
    primes = [l for l in range(2, 200) if all(l % d for d in range(2, isqrt(l) + 1)) and l not in (5, 7, 11)]
    for l in primes:
        for r in range(l):
            if _prog(p, l, l, r, NP) is None:
                found.append(("prime", l, r))
    for M in range(2, 61):
        m = M
        for q in (5, 7, 11):
            while m % q == 0:
                m //= q
        if m == 1:
            continue
        for r in range(M):
            if _prog(p, M, M, r, NP) is None:
                found.append(("M", M, r))
    return result(not found, f"primes l < 200 (l != 5,7,11), progressions ln+r; moduli M <= 60; n < {NP}",
                  {"congruences_found": found})

def r07():
    """tau(n) defined by sum tau(n) x^n = x{(1-x)(1-x^2)...}^24: tau(5n) = 0 (mod 5)."""
    t = T()
    a = first_nonzero_mod(t, 5, range(5, NT, 5))
    return result(a is None, f"n < {NT}", {"fail": a, "tau(1..10)": t[1:11]})

def r08():
    """tau(7n), tau(7n+3), tau(7n+5), tau(7n+6) = 0 (mod 7)."""
    t = T()
    out = {r: first_nonzero_mod(t, 7, range(r if r else 7, NT, 7)) for r in (0, 3, 5, 6)}
    return result(all(v is None for v in out.values()), f"n < {NT}", {"fail_by_residue": out})

def r09():
    """tau(23n + nu) = 0 (mod 23) for nu in 5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22."""
    t = T()
    nus = (5, 7, 10, 11, 14, 15, 17, 19, 20, 21, 22)
    out = {r: first_nonzero_mod(t, 23, range(r, NT, 23)) for r in nus}
    qnr = sorted(set(range(1, 23)) - {(x * x) % 23 for x in range(1, 23)})
    return result(all(v is None for v in out.values()), f"n < {NT}",
                  {"fail_by_residue": out, "his_list_equals_quadratic_nonresidues_mod_23": list(nus) == qnr})

CHECKS = {"P28-R01": r01, "P28-R02": r02, "P28-R03": r03, "P28-R04": r04, "P28-R05": r05,
          "P28-R06": r06, "P28-R07": r07, "P28-R08": r08, "P28-R09": r09}

SEQUENCES = {
    "P28-p(n)": (lambda n: P()[n], 2000),
    "P28-R04-p(49n+19)": (lambda n: P()[49 * n + 19], 200),
    "P28-R04-p(49n+33)": (lambda n: P()[49 * n + 33], 200),
    "P28-R04-p(49n+40)": (lambda n: P()[49 * n + 40], 200),
    "P28-R07-tau(n)": (lambda n: T()[n], 2000),
}

if __name__ == "__main__":
    run_all(CHECKS, os.path.join(_HERE, "..", "outputs", "P28_checks.json"))
