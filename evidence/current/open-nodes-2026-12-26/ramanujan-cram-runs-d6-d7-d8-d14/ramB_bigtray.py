"""ramB: trays above the first lift.  Loaded with exec() into the harness namespace, after cram_ramanujan.py and the test files.

The harness class T keeps, for each tray and address, one reading in an int64 array.  Above the first lift the tray moduli
(P_t, P_t + 1, P_t - 1), with P_0 = 30,030 and P_t = P_(t-1) (P_(t-1) + 1), do not fit in 64 bits (P_2 is 8.13e17 and a product of two
readings is 6.6e35).  On those trays the readings are Python integers in object arrays and a product on a tray is one
Kronecker-packed multiplication (one big integer per series, one multiplication, every slot reduced on THAT tray's own modulus).
Every tray runs on its own modulus; nothing is formed on the number line and reduced after; no mixed radix, no Garner, no
inverse by Fermat (the harness inverts a series by Newton steps, which need no modular inverse).  Which trays a run uses is the
module-level TRAYS (read by T.fn and T.const): with_trays(mods) switches it for a block.

Contents
  star_moduli(t)              the three trays of rung t: (P_t, P_t + 1, P_t - 1)
  with_trays(mods)            context manager: run a block on exactly these trays
  patched T                   dtype-aware fn / const / _mul / shift / dil / theta / pick (the int64 paths are unchanged)
  dconv, gather               helpers of tests_wide.py, redefined for object arrays
  ladder_read(B, t, bigs, n, src)
                              the contract's admission at the shell, at the first lift, then at each higher lift in turn:
                              State.admit() (O8, T05, T03f); a T03f refusal sends the reading to the next lift, any other
                              refusal is raised; the integer is State.boundary_X() (K derived at the read)
  needed_rung(B, x)           the smallest t whose interval holds x (the contract's own _inside test); for cross-checks only
"""
import numpy as np

LIM64 = 1 << 31


def _dt(m):
    return np.int64 if m < LIM64 else object


def star_moduli(t):
    P = M
    for _ in range(t):
        P = P * (P + 1)
    return (P, P + 1, P - 1)


class with_trays:
    def __init__(self, mods):
        self.mods = tuple(mods)

    def __enter__(self):
        g = globals()
        self.old = (g['TRAYS'], g['BIG'])
        g['TRAYS'] = self.mods
        return self

    def __exit__(self, *a):
        g = globals()
        g['TRAYS'], g['BIG'] = self.old


def _kron_mul(a, b, m, N):
    """first N coefficients of the product of two series of residues mod m, reduced mod m (one packed multiplication)"""
    nb = (2 * m.bit_length() + N.bit_length() + 8) // 8 + 1
    pa = int.from_bytes(b''.join(int(u).to_bytes(nb, 'little') for u in a), 'little')
    pb = int.from_bytes(b''.join(int(u).to_bytes(nb, 'little') for u in b), 'little')
    c = (pa * pb) & ((1 << (8 * nb * N)) - 1)
    raw = c.to_bytes(nb * N, 'little')
    out = np.empty(N, dtype=object)
    for i in range(N):
        out[i] = int.from_bytes(raw[i * nb:(i + 1) * nb], 'little') % m
    return out


_old_mul = T._mul


def _mul_static(a, b, m, N):
    if _dt(m) is object:
        return _kron_mul(a, b, m, N)
    return _old_mul(a, b, m, N)


def _fn(cls, f):
    vals = [int(f(n)) for n in range(cls.N)]
    return cls({m: np.array([v % m for v in vals], dtype=_dt(m)) for m in TRAYS})


def _const(cls, c):
    d = {}
    for m in TRAYS:
        a = np.zeros(cls.N, dtype=_dt(m))
        a[0] = c % m
        d[m] = a
    return cls(d)


def _shift(self, k):
    d = {}
    for m, a in self.c.items():
        b = np.zeros(self.N, dtype=a.dtype)
        if k < self.N:
            b[k:] = a[:self.N - k]
        d[m] = b
    return T(d)


def _dil(self, k):
    d = {}
    for m, a in self.c.items():
        b = np.zeros(self.N, dtype=a.dtype)
        b[::k] = a[:(self.N + k - 1) // k]
        d[m] = b
    return T(d)


def _theta(self):
    d = {}
    for m, a in self.c.items():
        idx = np.arange(self.N, dtype=a.dtype)
        d[m] = (a * (idx % m)) % m
    return T(d)


def _pick(self, a, b):
    d = {}
    cnt = 0
    for m, arr in self.c.items():
        v = arr[b::a]
        cnt = len(v)
        w = np.zeros(self.N, dtype=arr.dtype)
        w[:cnt] = v
        d[m] = w
    return T(d), cnt


T.fn = classmethod(_fn)
T.const = classmethod(_const)
T._mul = staticmethod(_mul_static)
T.shift = _shift
T.dil = _dil
T.theta = _theta
T.pick = _pick


def dconv(a, b):
    """Dirichlet product: (a*b)(n) = sum over d | n of a(d) b(n/d), n = 1..N-1 (address 0 unused)."""
    N = a.N
    if isinstance(a, Z):
        out = [0] * N
        for d in range(1, N):
            ad = a.a[d]
            if ad:
                for k in range(1, (N - 1) // d + 1):
                    out[d * k] += ad * b.a[k]
        return Z(out)
    res = {}
    for m in a.c:
        A = a.c[m]
        Bm = b.c[m]
        out = np.zeros(N, dtype=A.dtype)
        for d in np.flatnonzero(A):
            d = int(d)
            if d == 0:
                continue
            k = (N - 1) // d
            out[d::d] = (out[d::d] + int(A[d]) * Bm[1:k + 1]) % m
        res[m] = out
    return T(res)


def gather(a, idx):
    """the sequence a(idx[0]), a(idx[1]), ... as a new sequence (padded with 0)"""
    N = a.N
    if isinstance(a, Z):
        return Z([a.a[i] for i in idx] + [0] * (N - len(idx)))
    ii = np.array(idx, dtype=np.int64)
    d = {}
    for m, arr in a.c.items():
        w = np.zeros(N, dtype=arr.dtype)
        w[:len(idx)] = arr[ii]
        d[m] = w
    return T(d)


def ladder_read(B, t, bigs, n, src):
    """t: the series on the small trays (shell, lanes, sisters, star pair, first lift); bigs: list of (rung, series) whose
    trays are star_moduli(rung), in rising rung.  Returns (rung, X) with the integer read by the contract, or (None, None)."""
    rung, X = B.admit_read(t, n, src)
    if rung is not None:
        return rung, X
    ct = B.ct
    R = ct.Reading
    ev = n
    lanes = {p: R(p, int(t.c[p][n]), src, ev) for p in S6 + EXT}
    g = R(M, int(t.c[M][n]), src, ev)
    sis = {a: R(a, int(t.c[a][n]), src, ev) for a in SIS}
    adj = R(ADJ, int(t.c[ADJ][n]), src, ev)
    low = R(LOW, int(t.c[LOW][n]), src, ev)
    for rg, tb in bigs:
        star = tuple(R(mm, int(tb.c[mm][n]), src, ev) for mm in star_moduli(rg))
        st = ct.State(B.cfg, lanes, g, sis, adj, low, src, ev, star)
        try:
            st.admit()
            return rg, st.boundary_X()
        except ct.ContractViolation as v:
            if '(T03f)' not in str(v):
                raise
    return None, None


def needed_rung(B, x):
    """smallest t with -P_t/2 < x // P_t < P_t/2 (the contract's _inside); used only to cross-check what the ladder did"""
    P = M
    t = 0
    while not B.ct._inside(x // P, P):
        P *= P + 1
        t += 1
    return t


# ------------------------------------------------------------------ the squares line on any set of trays
def mini_ns(E):
    """the namespace theta_sq, eta_term, G_delta and lam need (no Eisenstein tables): one, zero, f, keep"""
    import types
    ns = types.SimpleNamespace()
    ns.E = E
    ns.N = E.N
    ns.one = E.const(1)
    ns.zero = E.const(0)
    ns.f = E.fn(pent)
    memo = {}

    def keep(name, th):
        if name not in memo:
            memo[name] = th()
        return memo[name]
    ns.keep = keep
    return ns


def chain_on_trays(sx, mods):
    """The multiply-add of d1_squares_transduce.native_line on the trays `mods` only (the same map on every tray):
          V = (theta^(2 sx) - 1) num - G_delta 2 den ;   k_n = V(n) - sum_i m_ni k_i   (mod the tray's own modulus)
    with no integer formed between steps.  Returns the k_n per tray, the number of non-zero residues of
    V - sum_n k_n P_n over all addresses of all these trays, and the tray series KT holding the k_n at address n."""
    c = c_delta(sx)
    num, den = c.numerator, c.denominator
    nt = (sx - 1) // 4
    with with_trays(mods):
        s = mini_ns(T)
        V = (s.keep(f'phi^{2 * sx}', lambda: theta_sq(s) ** (2 * sx)) - 1) * num - G_delta(s, sx) * (2 * den)
        TT = [eta_term(s, 24 * n - 2 * sx, 4 * sx - 24 * n) for n in range(1, nt + 1)]
        unit = all(int(TT[n - 1].c[m][n]) == 1 % m and not np.any(TT[n - 1].c[m][:n]) for n in range(1, nt + 1) for m in mods)
        k = {m: [] for m in mods}
        for m in mods:
            for n in range(1, nt + 1):
                v = int(V.c[m][n])
                for i in range(1, n):
                    v -= int(TT[i - 1].c[m][n]) * k[m][i - 1]
                k[m].append(v % m)
        bad = 0
        for m in mods:
            r = V.c[m].copy()
            for n in range(1, nt + 1):
                r = (r - (TT[n - 1].c[m] * k[m][n - 1]) % m) % m
            bad += int(np.count_nonzero(r))
        KT = T.const(0)
        for m in mods:
            for n in range(1, nt + 1):
                KT.c[m][n] = k[m][n - 1]
    return dict(k=k, bad=bad, KT=KT, unit=unit, nt=nt)
