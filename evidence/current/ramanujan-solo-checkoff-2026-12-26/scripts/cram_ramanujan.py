#!/usr/bin/env python3
"""Ramanujan's solo equations run on a CRAM instance.  Exact integers only (A1); no Garner, no mixed radix (A2).

What runs where
  Trays   Safe Basis lanes 2,3,5,7,11,13 (unbroken); extension lanes 17,19; the shell 30,030; six sister trays
          34,57,115,203,341,481 (each a Safe Basis prime times an outside prime: Claude's pick, taken from the
          applied-choices ledger row L-12; together they guard every lane and hook lanes 2 and 11); the star pair
          30,031 and its other orientation 30,029; and the lifted star P = 30,030 x 30,031 with P + 1, P - 1.
  Map     every tray is moved by the same map (the Update Law): series are added, multiplied, inverted, shifted
          on each tray in that tray's own arithmetic.  Nothing is computed on the number line and reduced after.
  Lock    an equation L = R is two sources read on every tray; it holds when every reading agrees at every address.
          "L = R + l J" (Ramanujan's notation in his 1921 paper) is the same lock asked on lane l only.
  Admit   each state is admitted by the repository's own instance-contract module (AGENTS.md, loaded verbatim):
          lanes against shell, sisters in lock, defect check on the star pair.
  Read    the integer is read at the boundary only: X = g + P*K, K by one subtraction on the star pair
          (30,030 / 30,031 first; the lifted pair when the contract refuses the first).
  Judge   an exact-integer run of the same equation, by a different multiplication (packed big integers),
          kept outside the tray path.  It judges the equation and the reads.
"""
import os, sys, types, time
import numpy as np
from math import gcd, isqrt

S6 = (2, 3, 5, 7, 11, 13)
M = 30030
EXT = (17, 19)
SIS = (34, 57, 115, 203, 341, 481)
ADJ, LOW = M + 1, M - 1
P1 = M * (M + 1)
RUNG1 = (P1, P1 + 1, P1 - 1)
TRAYS = S6 + EXT + (M,) + SIS + (ADJ, LOW) + RUNG1
BIG = set(RUNG1)

REPO = os.environ.get('TOTO_REPO', '/home/claude/skyelabz210/theory-of-the-one')


def load_contract():
    src = open(os.path.join(REPO, 'AGENTS.md'), encoding='utf-8').read()
    mod = types.ModuleType('cram_instance_contract')
    exec(compile(src, 'AGENTS.md', 'exec'), mod.__dict__)
    return mod


# ------------------------------------------------------------------ the exact judge (outside the tray path)
class Z:
    """A power series with exact integer coefficients, to N terms. Multiplication packs each series into one
    big integer (signed digits of B bits) and multiplies once."""
    N = 0
    __slots__ = ('a',)

    def __init__(self, a):
        self.a = a

    @classmethod
    def fn(cls, f):
        return cls([int(f(n)) for n in range(cls.N)])

    @classmethod
    def const(cls, c):
        return cls([c] + [0] * (cls.N - 1))

    def __add__(self, o):
        if isinstance(o, int):
            a = self.a[:]; a[0] += o; return Z(a)
        return Z([u + v for u, v in zip(self.a, o.a)])

    __radd__ = __add__

    def __neg__(self):
        return Z([-u for u in self.a])

    def __sub__(self, o):
        if isinstance(o, int):
            return self + (-o)
        return Z([u - v for u, v in zip(self.a, o.a)])

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if isinstance(o, int):
            return Z([u * o for u in self.a])
        N = self.N
        a, b = self.a, o.a
        ma = max(map(abs, a)); mb = max(map(abs, b))
        if ma == 0 or mb == 0:
            return Z([0] * N)
        B = ma.bit_length() + mb.bit_length() + N.bit_length() + 2
        B += (-B) % 8
        nb = B // 8

        def pack(v):
            pos = b''.join((u if u > 0 else 0).to_bytes(nb, 'little') for u in v)
            neg = b''.join((-u if u < 0 else 0).to_bytes(nb, 'little') for u in v)
            return int.from_bytes(pos, 'little') - int.from_bytes(neg, 'little')

        c = pack(a) * pack(b)
        H = 1 << (B - 1)
        off = int.from_bytes(H.to_bytes(nb, 'little') * (2 * N), 'little')
        raw = (c + off).to_bytes(nb * 2 * N + 8, 'little')
        return Z([int.from_bytes(raw[i * nb:(i + 1) * nb], 'little') - H for i in range(N)])

    __rmul__ = __mul__

    def __pow__(self, e):
        r = None; b = self
        while e:
            if e & 1:
                r = b if r is None else r * b
            e >>= 1
            if e:
                b = b * b
        return r if r is not None else Z.const(1)

    def shift(self, k):
        return Z(([0] * k + self.a)[:self.N])

    def dil(self, k):
        a = [0] * self.N
        for i in range(0, (self.N + k - 1) // k):
            a[i * k] = self.a[i]
        return Z(a)

    def theta(self):
        return Z([n * u for n, u in enumerate(self.a)])

    def mulbin(self, n, c=1):
        """times (1 + c x^n)"""
        if n >= self.N:
            return self
        a = self.a
        return Z(a[:n] + [u + c * v for u, v in zip(a[n:], a[:self.N - n])])

    def div1m(self, n):
        """divided by (1 - x^n): times (1 + x^n)(1 + x^2n)(1 + x^4n)..."""
        r = self
        while n < self.N:
            r = r.mulbin(n, 1); n *= 2
        return r

    def divc(self, n, c):
        """divided by (1 - c x^n): times (1 + c x^n)(1 + c^2 x^2n)(1 + c^4 x^4n)..."""
        r = self
        while n < self.N:
            r = r.mulbin(n, c); n *= 2; c = c * c
        return r

    def inv(self):
        assert self.a[0] == 1
        g = Z.const(1)
        prec = 1
        while prec < self.N:
            prec *= 2
            g = g * (2 - self * g)
        return g

    def pick(self, a, b):
        """coefficients at a*m + b, m = 0, 1, ..."""
        v = self.a[b::a]
        return Z(v + [0] * (self.N - len(v))), len(v)


# ------------------------------------------------------------------ the trays
class T:
    """The same series as readings on every tray. c[m] is the reading mod m at each address."""
    N = 0
    __slots__ = ('c',)

    def __init__(self, c):
        self.c = c

    @classmethod
    def fn(cls, f):
        vals = [int(f(n)) for n in range(cls.N)]
        return cls({m: np.fromiter((v % m for v in vals), dtype=np.int64, count=cls.N) for m in TRAYS})

    @classmethod
    def const(cls, c):
        d = {}
        for m in TRAYS:
            a = np.zeros(cls.N, dtype=np.int64); a[0] = c % m; d[m] = a
        return cls(d)

    def __add__(self, o):
        if isinstance(o, int):
            d = {m: a.copy() for m, a in self.c.items()}
            for m in d:
                d[m][0] = (int(d[m][0]) + o % m) % m          # o may be past 64 bits: reduce it on the tray first
            return T(d)
        return T({m: (a + o.c[m]) % m for m, a in self.c.items()})

    __radd__ = __add__

    def __neg__(self):
        return T({m: (-a) % m for m, a in self.c.items()})

    def __sub__(self, o):
        if isinstance(o, int):
            return self + (-o)
        return T({m: (a - o.c[m]) % m for m, a in self.c.items()})

    def __rsub__(self, o):
        return (-self) + o

    @staticmethod
    def _mul(a, b, m, N):
        if m not in BIG:
            return np.convolve(a, b)[:N] % m
        na, nb = np.count_nonzero(a), np.count_nonzero(b)
        if nb < na:
            a, b = b, a
        acc = np.zeros(N, dtype=np.int64)
        for i in np.flatnonzero(a):
            acc[i:] = (acc[i:] + int(a[i]) * b[:N - i]) % m
        return acc

    def __mul__(self, o):
        if isinstance(o, int):
            return T({m: (a * (o % m)) % m for m, a in self.c.items()})
        N = self.N
        return T({m: T._mul(a, o.c[m], m, N) for m, a in self.c.items()})

    __rmul__ = __mul__

    def __pow__(self, e):
        r = None; b = self
        while e:
            if e & 1:
                r = b if r is None else r * b
            e >>= 1
            if e:
                b = b * b
        return r if r is not None else T.const(1)

    def shift(self, k):
        d = {}
        for m, a in self.c.items():
            b = np.zeros(self.N, dtype=np.int64)
            if k < self.N:
                b[k:] = a[:self.N - k]
            d[m] = b
        return T(d)

    def dil(self, k):
        d = {}
        for m, a in self.c.items():
            b = np.zeros(self.N, dtype=np.int64)
            b[::k] = a[:(self.N + k - 1) // k]
            d[m] = b
        return T(d)

    def theta(self):
        idx = np.arange(self.N, dtype=np.int64)
        return T({m: (a * (idx % m)) % m for m, a in self.c.items()})

    def mulbin(self, n, c=1):
        if n >= self.N:
            return self
        d = {}
        for m, a in self.c.items():
            b = a.copy()
            b[n:] = (a[n:] + (c % m) * a[:self.N - n]) % m
            d[m] = b
        return T(d)

    def div1m(self, n):
        r = self
        while n < self.N:
            r = r.mulbin(n, 1); n *= 2
        return r

    def divc(self, n, c):
        r = self
        while n < self.N:
            r = r.mulbin(n, c); n *= 2; c = c * c
        return r

    def inv(self):
        for m, a in self.c.items():
            assert a[0] == 1 % m
        g = T.const(1)
        prec = 1
        while prec < self.N:
            prec *= 2
            g = g * (2 - self * g)
        return g

    def pick(self, a, b):
        d = {}
        cnt = 0
        for m, arr in self.c.items():
            v = arr[b::a]
            cnt = len(v)
            w = np.zeros(self.N, dtype=np.int64); w[:cnt] = v
            d[m] = w
        return T(d), cnt


# ------------------------------------------------------------------ arithmetic tables (written states, exact)
def sigma_tables(N, kmax):
    SIG = [[0] * (N + 1) for _ in range(kmax + 1)]
    for d in range(1, N + 1):
        pw = [d ** k for k in range(kmax + 1)]
        for n in range(d, N + 1, d):
            for k in range(kmax + 1):
                SIG[k][n] += pw[k]
    return SIG


def pent(n):
    """coefficient of x^n in (1-x)(1-x^2)(1-x^3)..."""
    # n = k(3k-1)/2 or k(3k+1)/2
    d = 24 * n + 1
    r = isqrt(d)
    if r * r != d:
        return 0
    # r = 6k -+ 1
    if (r + 1) % 6 == 0:
        k = (r + 1) // 6
    elif (r - 1) % 6 == 0:
        k = (r - 1) // 6
    else:
        return 0
    return -1 if k % 2 else 1


def tri3(n):
    """coefficient of x^n in {(1-x)(1-x^2)...}^3 = 1 - 3x + 5x^3 - 7x^6 + ... (Jacobi)"""
    d = 8 * n + 1
    r = isqrt(d)
    if r * r != d:
        return 0
    k = (r - 1) // 2
    return (-1) ** k * (2 * k + 1)


def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b'\x00\x00'
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


# ------------------------------------------------------------------ comparing, admitting, reading
class Bench:
    def __init__(self, N, log):
        self.N = N
        Z.N = N; T.N = N
        self.log = log
        self.ct = load_contract()
        self.cfg = self.ct.Config(SIS, EXT)
        self.rows = []
        self.event = 0

    def controls(self):
        rep = self.ct.run_controls(self.cfg)
        return rep

    # -- one state from tray readings, admitted by the contract; returns (rung, X) or (None, None)
    def admit_read(self, t, n, src):
        ct = self.ct
        R = ct.Reading
        ev = n
        lanes = {p: R(p, int(t.c[p][n]), src, ev) for p in S6 + EXT}
        g = R(M, int(t.c[M][n]), src, ev)
        sis = {a: R(a, int(t.c[a][n]), src, ev) for a in SIS}
        adj = R(ADJ, int(t.c[ADJ][n]), src, ev)
        low = R(LOW, int(t.c[LOW][n]), src, ev)
        st = ct.State(self.cfg, lanes, g, sis, adj, low, src, ev, ())
        try:
            st.admit()
            return 0, st.boundary_X()
        except ct.ContractViolation as v:
            if '(T03f)' not in str(v):
                raise
        star = tuple(R(mm, int(t.c[mm][n]), src, ev) for mm in RUNG1)
        st = ct.State(self.cfg, lanes, g, sis, adj, low, src, ev, star)
        try:
            st.admit()
            return 1, st.boundary_X()
        except ct.ContractViolation as v:
            if '(T03f)' not in str(v):
                raise
        return None, None

    @staticmethod
    def lane_view(t, l):
        """the readings on lane l: the lane's own tray, or the view of the sister tray that carries l"""
        if l in t.c:
            return t.c[l]
        a = next(a for a in SIS if a % l == 0)
        return t.c[a] % l

    def run(self, ids, text, fn, kind='eq', lo=0, hi=None, note='', read=True):
        """kind: 'eq' exact equality; ('lane', l) equality on lane l only (Ramanujan's '+ l J');
        ('zero', l, step, start) coefficients at start + step*m read 0 on lane l."""
        t0 = time.time()
        hi = self.N if hi is None else min(hi, self.N)
        zL, zR = fn(self.zns)
        tL, tR = fn(self.tns)
        res = dict(ids=ids, text=text, kind=str(kind), lo=lo, hi=hi, note=note)
        idx = list(range(lo, hi))
        if kind == 'eq':
            res['judge_mismatch'] = sum(1 for n in idx if zL.a[n] != zR.a[n])
            res['tray_mismatch'] = int(sum(int(np.count_nonzero(tL.c[m][lo:hi] != tR.c[m][lo:hi])) for m in TRAYS))
            res['trays'] = len(TRAYS)
            res['nonzero'] = sum(1 for n in idx if zL.a[n] != 0)
            r0 = r1 = beyond = bad = 0
            if read:
                for n in idx:
                    rung, X = self.admit_read(tL, n, 'L')
                    if rung is None:
                        beyond += 1
                    else:
                        if rung == 0:
                            r0 += 1
                        else:
                            r1 += 1
                        if X != zL.a[n]:
                            bad += 1
            res.update(read_rung0=r0, read_rung1=r1, past_rung1=beyond, read_differs=bad)
            ok = res['judge_mismatch'] == 0 and res['tray_mismatch'] == 0 and bad == 0
        elif kind[0] == 'lane':
            l = kind[1]
            res['judge_mismatch'] = sum(1 for n in idx if (zL.a[n] - zR.a[n]) % l)
            res['tray_mismatch'] = int(np.count_nonzero(self.lane_view(tL, l)[lo:hi] != self.lane_view(tR, l)[lo:hi]))
            res['trays'] = 1
            res['nonzero'] = sum(1 for n in idx if zL.a[n] % l)
            # control: on which other Safe Basis lanes does the same statement happen to hold?
            res['also_holds_on'] = [p for p in S6 if p != l and not np.count_nonzero(tL.c[p][lo:hi] != tR.c[p][lo:hi])]
            ok = res['judge_mismatch'] == 0 and res['tray_mismatch'] == 0
        else:  # ('class0', l, step, start): L at start + step*m reads 0 on lane l
            _, l, step, start = kind
            ks = [n for n in range(start, hi, step) if n >= lo]
            res['judge_mismatch'] = sum(1 for n in ks if zL.a[n] % l)
            lv = self.lane_view(tL, l)
            res['tray_mismatch'] = int(sum(1 for n in ks if lv[n] != 0))
            res['trays'] = 1
            res['nonzero'] = sum(1 for n in idx if zL.a[n] % l)
            res['addresses'] = len(ks)
            ok = res['judge_mismatch'] == 0 and res['tray_mismatch'] == 0
        res['addresses'] = res.get('addresses', len(idx))
        res['holds'] = ok
        res['seconds'] = round(time.time() - t0, 2)
        self.rows.append(res)
        self.log(self.fmt(res))
        return res

    @staticmethod
    def fmt(r):
        s = f"{'HOLDS' if r['holds'] else 'FAILS':5s} {r['ids']:<34s} {r['kind'][:18]:<18s} addr {r['addresses']:>5d} "
        s += f"judge {r['judge_mismatch']:>5d} trays {r['tray_mismatch']:>6d}"
        if 'read_rung0' in r:
            s += f" | K-read rung0 {r['read_rung0']:>4d} rung1 {r['read_rung1']:>4d} past {r['past_rung1']:>4d} differ {r['read_differs']}"
        if 'also_holds_on' in r and r['also_holds_on']:
            s += f" | also on lanes {r['also_holds_on']}"
        s += f" | {r['text'][:70]}"
        if r['note']:
            s += f"  [{r['note']}]"
        return s
