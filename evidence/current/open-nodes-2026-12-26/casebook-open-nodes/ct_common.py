# ct_common.py: shared helpers for casebookT. Exact integer arithmetic; no floats on result paths.
# Symbols by residue tables / Jacobi reciprocity (no Euler criterion); inverses by pow(a, -1, m).
import numpy as np, csv
from fractions import Fraction
from math import isqrt
import itertools

TAB = "/home/claude/agents/casebookT/tab"
UP = "/home/claude/agents/_shared/uploads_named"


def load_p(l, N):
    return np.fromfile(f"{TAB}/p_{l}_{N}.bin", dtype=np.uint8)


def jacobi(a, n):
    """Jacobi symbol (a/n), n odd positive, by reciprocity."""
    a %= n
    r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            r = -r
        a %= n
    return r if n == 1 else 0


_SYM = {}


def sym_table(m):
    """Legendre symbol (x/m), x = 0..m-1, m an odd prime, from the set of squares."""
    if m not in _SYM:
        sq = set((i * i) % m for i in range(1, m))
        _SYM[m] = np.array([0] + [1 if x in sq else -1 for x in range(1, m)], dtype=np.int64)
    return _SYM[m]


def cls_of(n, l):
    """class of -A on lane l, A = 24n-1: 0 tower, -1 law, +1 pole."""
    return sym_table(l)[(1 - 24 * n) % l]


def primes_upto(limit):
    s = np.ones(limit + 1, dtype=bool)
    s[:2] = False
    for i in range(2, isqrt(limit) + 1):
        if s[i]:
            s[i * i::i] = False
    return np.nonzero(s)[0].tolist()


def squarefree_flags(N):
    """flag[n] = 1 iff A = 24n-1 is squarefree (n = 0..N)."""
    flag = np.ones(N + 1, dtype=np.uint8)
    for p in primes_upto(isqrt(24 * N) + 1):
        if p < 5:
            continue
        p2 = p * p
        n0 = pow(24, -1, p2)
        flag[n0::p2] = 0
    return flag


def hecke(S, l, q):
    """T(q^2) f[A] = f[q^2 A] + (-3A/q) q^-2 f[A] + [q^2|A] q^-3 f[A/q^2]  (my reading of B-34 / L-52).
    S indexed by n (A = 24n-1), values mod l. Returns T indexed by n = 0..M, M = (top + d)//q^2, d = (q^2-1)/24."""
    top = len(S) - 1
    q2 = q * q
    d = (q2 - 1) // 24
    M = (top + d) // q2
    n = np.arange(1, M + 1, dtype=np.int64)
    A = 24 * n - 1
    S64 = S if S.dtype == np.int64 else S.astype(np.int64)
    t1 = S64[q2 * n - d]
    e = sym_table(q)[(3 - 72 * n) % q]
    iq2 = pow(q2, -1, l)
    iq3 = pow(q2 * q, -1, l)
    t2 = (e * iq2 % l) * S64[n]
    sel = (A % q2 == 0)
    t3 = np.zeros(M, dtype=np.int64)
    if sel.any():
        n3 = (A[sel] // q2 + 1) // 24
        t3[sel] = iq3 * S64[n3]
    T = np.zeros(M + 1, dtype=np.int64)
    T[1:] = (t1 + t2 + t3) % l
    return T


def tpowers(S, l, q, dmax):
    out = [S.astype(np.int64)]
    for _ in range(dmax):
        out.append(hecke(out[-1], l, q))
    return out


def law_mult(l, q):
    return jacobi(3, q) * pow(q * q, -1, l) * (1 + q) % l


def read_csv(name):
    with open(f"{UP}/{name}", newline="") as f:
        return list(csv.DictReader(f))


def load_lam():
    """LAM[(lane, parity, q)] = lambda_q on the lane (mod lane)."""
    rows = read_csv("square_relation_multipliers_by_lane_and_prime.csv")
    return {(int(r["lane"]), r["depth_parity"], int(r["prime_q"])): int(r["lambda_q_on_the_lane"]) for r in rows}, rows


def dec(fr, digits=7):
    """exact decimal of a Fraction by integer arithmetic (rounded half up)."""
    fr = Fraction(fr)
    sign = "-" if fr < 0 else ""
    v = abs(fr) * 10 ** digits + Fraction(1, 2)
    k = v.numerator // v.denominator
    s = str(k).rjust(digits + 1, "0")
    return sign + s[:-digits] + "." + s[-digits:]


def ca_trend(ns, zs, scores):
    """exact Cochran-Armitage trend statistic Z^2 (chi-square, 1 df) and the sign of the trend."""
    N = sum(ns)
    Z = sum(zs)
    if N == 0 or Z == 0 or Z == N:
        return None
    sn = sum(s * n for s, n in zip(scores, ns))
    pz = Fraction(Z, N)
    T = Fraction(sum(s * z for s, z in zip(scores, zs))) - pz * sn
    var = pz * (1 - pz) * (sum(s * s * n for s, n in zip(scores, ns)) - Fraction(sn * sn, N))
    return T * T / var, (1 if T > 0 else -1 if T < 0 else 0)


def z2_vs(c, n, z):
    """exact binomial z^2 of z successes in n against a point share c."""
    c = Fraction(c)
    return Fraction((z - n * c) ** 2) / (n * c * (1 - c))


def s_trunc(l, terms=8):
    prod = Fraction(1)
    for i in range(1, terms + 1):
        prod *= 1 - Fraction(1, l ** (2 * i - 1))
    return 1 - prod


def t6_counts(p, l, N, flag, nblocks=10, chunk=1 << 23):
    """squarefree law-class addresses n in 1..N: totals and counts per top-anchored block
    block i = (N>>(i+1), N>>i]. returns (tot_n, tot_z, ns, zs)."""
    b = [N >> i for i in range(nblocks + 1)]
    ns = [0] * nblocks
    zs = [0] * nblocks
    tot_n = 0
    tot_z = 0
    sym = sym_table(l)
    for a in range(1, N + 1, chunk):
        e = min(a + chunk, N + 1)
        n = np.arange(a, e, dtype=np.int64)
        m = (sym[(1 - 24 * n) % l] == -1) & (flag[a:e] == 1)
        z = m & (p[a:e] == 0)
        cm = np.cumsum(m, dtype=np.int64)
        cz = np.cumsum(z, dtype=np.int64)
        tot_n += int(cm[-1])
        tot_z += int(cz[-1])
        for i in range(nblocks):
            lo, hi = b[i + 1] + 1, b[i]
            x, y = max(lo, a), min(hi, e - 1)
            if x > y:
                continue
            ns[i] += int(cm[y - a] - (cm[x - a - 1] if x > a else 0))
            zs[i] += int(cz[y - a] - (cz[x - a - 1] if x > a else 0))
    return tot_n, tot_z, ns, zs


def solve_monic(cols, target, l):
    """find c with sum_j c_j cols[j] + target = 0 (mod l) on all rows. returns (status, c, rank).
    status: 'unique' (rank d, consistent), 'underdetermined', 'inconsistent'."""
    d = len(cols)
    cur = np.stack(list(cols) + [target], axis=1).astype(np.int64) % l
    R = cur.shape[0]
    used = np.zeros(R, dtype=bool)
    piv = []
    for c in range(d):
        cand = np.nonzero((cur[:, c] != 0) & (~used))[0]
        if len(cand) == 0:
            continue
        r = int(cand[0])
        inv = pow(int(cur[r, c]), -1, l)
        cur[r] = (cur[r] * inv) % l
        f = cur[:, c].copy()
        f[r] = 0
        cur = (cur - np.outer(f, cur[r])) % l
        used[r] = True
        piv.append((c, r))
    rank = len(piv)
    rest = ~used
    if rest.any() and np.any(cur[rest, d] != 0):
        return "inconsistent", None, rank
    if rank < d:
        return "underdetermined", None, rank
    coef = [0] * d
    for c, r in piv:
        coef[c] = int((-cur[r, d]) % l)
    return "unique", coef, rank


def mism(cols, target, l, coef):
    res = target.copy()
    for cj, col in zip(coef, cols):
        res = res + cj * col
    return int(np.count_nonzero(res % l))


def fewest_mismatches(cols, target, l, cap=3_000_000):
    """brute force over all monic polynomials of degree len(cols); returns (min mismatches, a minimizing coef tuple)."""
    d = len(cols)
    if l ** d > cap:
        return None, None
    best = None
    arg = None
    for coef in itertools.product(range(l), repeat=d):
        m = mism(cols, target, l, coef)
        if best is None or m < best:
            best, arg = m, coef
    return best, arg


def rows_for(l, q, M, want_cls):
    """row indices n = 1..M with class want_cls and q^2 not dividing A."""
    n = np.arange(1, M + 1, dtype=np.int64)
    A = 24 * n - 1
    return n[(cls_of(n, l) == want_cls) & (A % (q * q) != 0)]
