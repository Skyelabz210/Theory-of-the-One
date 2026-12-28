"""Exact q-series toolkit: every coefficient is a Python int (A1: no floating point anywhere).

A series is a list of ints c[0..N], meaning sum c[i] q^i truncated at q^N.
Every operation below is exact modulo q^(N+1). Products and divisions by
cyclotomic-type factors (1 +- q^k), (1 - q^k + q^2k), (1 + q^k + q^2k) are done
by O(N) recurrences, so nothing is ever approximated.
"""


def zero(N):
    return [0] * (N + 1)


def one(N):
    s = zero(N)
    s[0] = 1
    return s


def add(*ss):
    N = len(ss[0]) - 1
    return [sum(s[i] for s in ss) for i in range(N + 1)]


def scal(c, a):
    return [c * x for x in a]


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def shift(a, d):
    """multiply by q^d (d may be negative: then the low terms must be zero)."""
    N = len(a) - 1
    if d >= 0:
        return [0] * d + a[: N + 1 - d] if d <= N else zero(N)
    d = -d
    assert all(x == 0 for x in a[:d]), "negative shift would drop nonzero terms"
    return a[d:] + [0] * d


def neg_q(a):
    """q -> -q"""
    return [x if i % 2 == 0 else -x for i, x in enumerate(a)]


def dilate(a, m):
    """q -> q^m, keeping the same truncation N."""
    N = len(a) - 1
    s = zero(N)
    for i in range(0, N // m + 1):
        s[i * m] = a[i]
    return s


def mul(a, b):
    N = len(a) - 1
    s = zero(N)
    nzb = [(j, y) for j, y in enumerate(b) if y]
    for i, x in enumerate(a):
        if x:
            for j, y in nzb:
                if i + j > N:
                    break
                s[i + j] += x * y
    return s


def mul_1pm(a, k, sign):
    """multiply by (1 + sign*q^k)"""
    s = a[:]
    for i in range(len(a) - 1, k - 1, -1):
        s[i] += sign * a[i - k]
    return s


def div_1pm(a, k, sign):
    """divide by (1 + sign*q^k): c[i] = a[i] - sign*c[i-k]"""
    c = a[:]
    for i in range(k, len(a)):
        c[i] -= sign * c[i - k]
    return c


def div_cyc3(a, k, sign):
    """divide by (1 + sign*q^k + q^2k); sign=-1 gives 1-q^k+q^2k, sign=+1 gives 1+q^k+q^2k"""
    c = a[:]
    for i in range(len(a)):
        if i >= k:
            c[i] -= sign * c[i - k]
        if i >= 2 * k:
            c[i] -= c[i - 2 * k]
    return c


def inverse(a):
    """1/a for a[0] = +-1 (exact over Z)."""
    N = len(a) - 1
    assert a[0] in (1, -1)
    c = zero(N)
    c[0] = a[0]
    for i in range(1, N + 1):
        s = sum(a[j] * c[i - j] for j in range(1, i + 1) if a[j])
        c[i] = -s * a[0]
    return c


# ---------- infinite products and theta functions ----------

def poch_inf(a, m, N, sign=-1):
    """(sign... ) prod_{k>=0} (1 + sign*q^(a+k m)), i.e. (q^a;q^m)_inf for sign=-1, (-q^a;q^m)_inf for +1"""
    s = one(N)
    e = a
    while e <= N:
        s = mul_1pm(s, e, sign)
        e += m
    return s


def inv_poch_inf(a, m, N, sign=-1):
    s = one(N)
    e = a
    while e <= N:
        s = div_1pm(s, e, sign)
        e += m
    return s


def euler(N, m=1):
    """(q^m;q^m)_inf via pentagonal numbers (exact)."""
    s = zero(N)
    k = 0
    while True:
        done = True
        for kk in ([0] if k == 0 else [k, -k]):
            e = m * kk * (3 * kk - 1) // 2
            if e <= N:
                s[e] += (-1) ** (kk % 2)
                done = False
        if done and k > 0:
            break
        k += 1
    return s


def theta3(N):
    s = zero(N)
    n = 0
    while n * n <= N:
        s[n * n] += 1 if n == 0 else 2
        n += 1
    return s


def theta4(N):
    """1 - 2q + 2q^4 - 2q^9 + ...  (Ramanujan writes exactly this)"""
    s = zero(N)
    n = 0
    while n * n <= N:
        s[n * n] += 1 if n == 0 else 2 * (-1) ** n
        n += 1
    return s


def psi_R(N):
    """Ramanujan's psi(q) = 1 + q + q^3 + q^6 + ... (triangular numbers)"""
    s = zero(N)
    n = 0
    while n * (n + 1) // 2 <= N:
        s[n * (n + 1) // 2] += 1
        n += 1
    return s


def G_RR(N):
    """Rogers-Ramanujan G(q) = 1/((q;q^5)(q^4;q^5))"""
    return div_prod(one(N), [(1, 5), (4, 5)])


def H_RR(N):
    return div_prod(one(N), [(2, 5), (3, 5)])


def div_prod(a, residues):
    """divide a by prod over (r,m) of (q^r;q^m)_inf"""
    N = len(a) - 1
    c = a[:]
    for r, m in residues:
        e = r
        while e <= N:
            c = div_1pm(c, e, -1)
            e += m
    return c


def first_mismatch(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None
