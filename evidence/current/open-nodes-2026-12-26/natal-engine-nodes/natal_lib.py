#!/usr/bin/env python3
"""natal_lib.py  --  houses and cusps on the CRAM contract, generic (no birth data in this file).

Import:  sys.path.insert(0, '<folder of this file>'); import natal_lib as nl
A chart is a Chart(lat, lon_east, X) built from a spec file:  nl.Chart.from_spec('spec.json')
  spec = {"label": "...", "utc": [y, m, d, hh, mm, ss], "lat": "num/den", "lon_east": "num/den"}

What is in here (all exact integers, rationals as Fractions of integers; no floating point on any path):
  ct, M            the repository's own contract module (AGENTS.md of Theory-of-the-One), run as written
  E                a value on the contract: a State moved only by maps applied to every tray (the Update Law);
                   the star pair lifts itself before a step; admission at every ingest and every read.
                   bound_mode 'n1' is the first run's lifting bound; 'balanced' counts the winding from the signed shell reading.
  JK / HK / EK     judge (plain exact integers, records every sign read), hint kernel (plain integers, records nothing), engine
  trig providers   Series (alternating partial sums with pi between two integers) and RB (two rational points of the circle,
                   rational tangent of the half angle, each certified by an engine sign read)
  systems          meridian, morinus, regiomontanus, campanus, topocentric, koch, alcabitius, placidus (+ MC, ASC)
  chart()          clocks (boundary-read path or native through declared sisters) then the cusp cells
Rules kept: A1 no floating point (the IEEE 754 comparisons live in natal_baseline_ieee754.py, functions baseline_ieee754_*),
A2 no Garner / mixed radix, no Fermat inverse (pow(x, -1, m) only), K derived at the read by one subtraction, never stored.
"""
import sys, json, time, hashlib
from math import gcd, lcm, factorial, floor, ceil, isqrt
from fractions import Fraction as Fr

AG = '/home/claude/skyelabz210/theory-of-the-one/AGENTS.md'
ct = type(sys)('cram_contract')
_AGSRC = open(AG).read()
exec(compile(_AGSRC, AG, 'exec'), ct.__dict__)          # the contract module as written, the way n1_natal_on_contract.py loads it
M = ct.M
AG_SHA256 = hashlib.sha256(_AGSRC.encode()).hexdigest()

# ---------------------------------------------------------------- the model, as exact integers (first run's model)
C = 3155760000                               # seconds in a Julian century = 86400 x 36525 = 2^7 3^4 5^4 487
RING = 1296000                               # arcseconds in a turn
QQ = RING * 10 ** 7 * C ** 3                 # one turn, in units of 1e-7 arcsecond / C^3
REV = RING * 10 ** 7
PI50 = 314159265358979323846264338327950288419716939937510   # floor(pi x 10^50)
J2000 = 2451545 * 86400


def u7(s):
    v = Fr(s) * 10 ** 7
    assert v.denominator == 1
    return int(v)


POLY = {  # a0 + a1 T + a2 T^2 + a3 T^3, arcseconds x 1e7, T = Julian centuries of UT from J2000.0
    'gmst': [15 * u7('67310.54841'), 15 * u7('3164400184.812866'), 15 * u7('0.093104'), 15 * u7('-0.0000062')],
    'eps': [u7('84381.448'), u7('-46.8150'), u7('-0.00059'), u7('0.001813')],
    'l': [u7('485866.733'), 1325 * REV + u7('715922.633'), u7('31.310'), u7('0.064')],
    'lp': [u7('1287099.804'), 99 * REV + u7('1292581.224'), u7('-0.577'), u7('-0.012')],
    'F': [u7('335778.877'), 1342 * REV + u7('295263.137'), u7('-13.257'), u7('0.011')],
    'D': [u7('1072261.307'), 1236 * REV + u7('1105601.328'), u7('-6.891'), u7('0.019')],
    'Om': [u7('450160.280'), -(5 * REV + u7('482890.539')), u7('7.455'), u7('0.008')],
}
NUT = [(0, 0, 0, 0, 1, -171996, 92025), (-2, 0, 0, 2, 2, -13187, 5736), (0, 0, 0, 2, 2, -2274, 977),
       (0, 0, 0, 0, 2, 2062, -895), (0, 1, 0, 0, 0, 1426, 54), (0, 0, 1, 0, 0, 712, -7),
       (-2, 1, 0, 2, 2, -517, 224), (0, 0, 0, 2, 1, -386, 200), (0, 0, 1, 2, 2, -301, 129),
       (-2, -1, 0, 2, 2, 217, -95), (-2, 0, 1, 0, 0, -158, 0), (-2, 0, 0, 2, 1, 129, -70),
       (0, 0, -1, 2, 2, 123, -53), (2, 0, 0, 0, 0, 63, 0), (0, 0, 1, 0, 1, 63, -33),
       (2, 0, -1, 2, 2, -59, 26), (0, 0, -1, 0, 1, -58, 32), (0, 0, 1, 2, 1, -51, 27),
       (-2, 0, 2, 0, 0, 48, 0), (0, 0, -2, 2, 1, 46, -24)]
SIX = (34, 57, 115, 203, 341, 481)           # sisters for coverage (his ledger row L-12)
A_CAL = 86400 * 7 * lcm(37960, 2880000)      # the calendar sister
SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn',
         'Aquarius', 'Pisces']


class Undecided(Exception):
    pass


class Straddle(Exception):
    pass


class PolarRefusal(Exception):
    """The Placidus family (semi-arc systems) has no bracket here: refused, never a wrong cell."""
    pass


class WitnessRefused(Exception):
    """A rational point offered as a bracket was not certified by the sign read: refused (fail closed)."""
    pass


def jdn(y, m, d):
    a = (14 - m) // 12
    yy, mm = y + 4800 - a, m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045


def parse_fr(s):
    if isinstance(s, (int,)):
        return Fr(s)
    a = str(s).split('/')
    return Fr(int(a[0]), int(a[1])) if len(a) == 2 else Fr(a[0])


class Chart:
    """An instant (UT seconds since Julian Day 0.0) and a place (latitude north, longitude east, exact fractions of degrees)."""
    def __init__(self, utc, lat, lon_east, label='chart'):
        y, mo, d, hh, mi, ss = utc
        self.utc, self.label = tuple(utc), label
        self.lat, self.lon_east = parse_fr(lat), parse_fr(lon_east)
        self.JDN = jdn(y, mo, d)
        self.X = self.JDN * 86400 - 43200 + hh * 3600 + mi * 60 + ss
        v = self.lon_east * 3600 * 10 ** 7
        assert v.denominator == 1
        self.LON7 = int(v)

    @classmethod
    def from_spec(cls, path):
        s = json.load(open(path))
        return cls(s['utc'], s['lat'], s['lon_east'], s.get('label', 'chart'))

    def at(self, dt_seconds):
        """The same place, dt seconds later."""
        c = Chart.__new__(Chart)
        c.__dict__.update(self.__dict__)
        c.X = self.X + dt_seconds
        return c


# ---------------------------------------------------------------- kernels
def rung_of(P):
    t, Q = 0, M
    while Q < P:
        Q *= Q + 1
        t += 1
    return t


def _signed(c, n):
    return c if 2 * c < n else c - n


class E:
    """A value on the contract: a State, moved only by maps applied to every tray (Claude's extension of step_add)."""
    __slots__ = ('st', 'v', 'rid')
    cfg = None
    tag = None
    n_ops = n_lift = n_read = n_admit = n_ingest = n_X = 0
    maxP = M
    bound_mode = 'n1'
    sticky = True
    shadow = False
    tape = None
    _lifts = None
    _next = 0

    def __init__(self, st, v=None):
        self.st, self.v = st, v
        E._next += 1
        self.rid = E._next

    @classmethod
    def reset(cls, cfg, tag, bound_mode='n1', sticky=True, shadow=False, tape=None):
        cls.cfg, cls.tag = cfg, tag
        cls.n_ops = cls.n_lift = cls.n_read = cls.n_admit = cls.n_ingest = cls.n_X = 0
        cls.maxP = M
        cls.bound_mode, cls.sticky, cls.shadow, cls.tape = bound_mode, sticky, shadow, tape
        cls._next = 0

    @classmethod
    def of(cls, x):
        st = ct.State.ingest(cls.cfg, x, *cls.tag)          # admission at ingest
        cls.n_ingest += 1
        cls.n_admit += 1
        cls.maxP = max(cls.maxP, st.pair()[0].mod)
        e = cls(st, x if cls.shadow else None)
        if cls.tape is not None:
            cls.tape.append(('I', e.rid, x))
        return e

    @classmethod
    def _bound(cls, st):
        """A strict upper bound on |x| from the shell reading and the winding of the active pair (x never formed).
        'n1': (|k| + 1) P.  'balanced': the winding counted from the signed shell reading, so that a small value of either
        sign has winding 0 and its bound is its signed shell reading."""
        k = st.K_signed()
        G = st.pair()[0]
        if cls.bound_mode == 'n1':
            return G.val + 1 if k == 0 else (abs(k) + 1) * G.mod
        g, P = G.val, G.mod
        if 2 * g >= P:
            kb, r = k + 1, P - g
        else:
            kb, r = k, g
        return r + 1 if kb == 0 else (abs(kb) + 1) * P

    @classmethod
    def _fit(cls, ops, bnd):
        """The pair lifts itself before the step: every operand is read onto the star that holds the result."""
        P = max(o.st.pair()[0].mod for o in ops)
        while not bnd < P * (P // 2 - 1):
            P *= P + 1
        out = []
        lifts = []
        for o in ops:
            s = o.st
            nlft = 0
            while s.pair()[0].mod < P:
                s = s._lifted()
                cls.n_lift += 1
                nlft += 1
            lifts.append(nlft)
            out.append(s)
        cls._lifts = lifts
        if cls.sticky:                          # the first run's behaviour: the operand keeps its lifted state
            for o, s in zip(ops, out):
                o.st = s
        cls.maxP = max(cls.maxP, P)
        return out

    @classmethod
    def _emit(cls, op, s, t, const, a, b):
        cls.n_ops += 1
        R, tag = ct.Reading, cls.tag
        if t is None:
            f = {'addi': lambda x: x + const, 'muli': lambda x: x * const, 'neg': lambda x: -x}[op]
            mk = lambda r: R(r.mod, f(r.val), *tag)
            st = s.but(lanes={p: mk(r) for p, r in s.lanes.items()}, g=mk(s.g), adj=mk(s.adj), low=mk(s.low),
                       sis={m: mk(r) for m, r in s.sis.items()}, star=tuple(mk(r) for r in s.star))
        else:
            f = {'add': lambda x, y: x + y, 'sub': lambda x, y: x - y, 'mul': lambda x, y: x * y}[op]
            mk = lambda r, q: R(r.mod, f(r.val, q.val), *tag)
            st = s.but(lanes={p: mk(r, t.lanes[p]) for p, r in s.lanes.items()}, g=mk(s.g, t.g),
                       adj=mk(s.adj, t.adj), low=mk(s.low, t.low),
                       sis={m: mk(r, t.sis[m]) for m, r in s.sis.items()},
                       star=tuple(mk(r, q) for r, q in zip(s.star, t.star)))
        v = None
        if cls.shadow:
            v = {'addi': lambda: a.v + const, 'muli': lambda: a.v * const, 'neg': lambda: -a.v,
                 'add': lambda: a.v + b.v, 'sub': lambda: a.v - b.v, 'mul': lambda: a.v * b.v}[op]()
        out = cls(st, v)
        if cls.shadow:
            assert out.st.boundary_X() == out.v, f'shadow check failed at op {op}: the pair did not hold the value'
        if cls.tape is not None:
            lf = cls._lifts or [0, 0]
            cls.tape.append(('O', {'add': 0, 'sub': 1, 'mul': 2, 'addi': 3, 'muli': 4, 'neg': 5}[op], out.rid, a.rid, b.rid if b is not None else -1,
                             const if const is not None else 0, lf[0], lf[1] if len(lf) > 1 else 0))
        cls._lifts = None
        return out

    def __add__(a, o):
        if isinstance(o, int):
            (s,) = E._fit([a], E._bound(a.st) + abs(o))
            return E._emit('addi', s, None, o, a, None)
        s, t = E._fit([a, o], E._bound(a.st) + E._bound(o.st))
        return E._emit('add', s, t, None, a, o)
    __radd__ = __add__

    def __neg__(a):
        return E._emit('neg', a.st, None, None, a, None)

    def __sub__(a, o):
        if isinstance(o, int):
            return a + (-o)
        s, t = E._fit([a, o], E._bound(a.st) + E._bound(o.st))
        return E._emit('sub', s, t, None, a, o)

    def __rsub__(a, o):
        return (-a) + o

    def __mul__(a, o):
        if isinstance(o, int):
            (s,) = E._fit([a], E._bound(a.st) * max(1, abs(o)))
            return E._emit('muli', s, None, o, a, None)
        s, t = E._fit([a, o], E._bound(a.st) * E._bound(o.st))
        return E._emit('mul', s, t, None, a, o)
    __rmul__ = __mul__

    def sign(a):
        """The sign read: admission, then the winding of the active pair, one subtraction."""
        E.n_read += 1
        E.n_admit += 1
        a.st.admit()
        k = a.st.K_signed()
        if k:
            r = 1 if k > 0 else -1
        else:
            r = 1 if a.st.pair()[0].val else 0
        if E.tape is not None:
            E.tape.append(('G', a.rid, r))
        return r

    def X(a):
        """I/O boundary read of the signed integer (counted)."""
        E.n_X += 1
        E.n_admit += 1
        a.st.admit()
        return a.st.boundary_X()

    def cell(a, q, L):
        """floor(x L / q) mod L by the fifth operator: two transductions through the one sister q L, x never formed."""
        y = a * L
        E.n_admit += 1
        y.st.admit()
        c = (y.st.transduce(q * L) - y.st.transduce(q)) // q
        if E.tape is not None:
            E.tape.append(('C', y.rid, q, L, c))
        return c

    def lap(a, q, S):
        """The winding class of x over q, carried beside the cell: (x mod S - x mod q) / q, one integer division, no inverse.
        S is a declared sister, a multiple of q; the lap count is read mod S/q."""
        E.n_admit += 1
        a.st.admit()
        return (a.st.transduce(S) - a.st.transduce(q)) // q


def _bits(v):
    return abs(v).bit_length()


class JK:
    """The judge: the same expressions in plain exact integers. Records every sign read."""
    name = 'judge'
    signs, bits, ph = [], [], []
    phase = 'cusp'
    c = staticmethod(lambda x: x)

    @staticmethod
    def reset():
        JK.signs, JK.bits, JK.ph, JK.phase = [], [], [], 'cusp'

    @staticmethod
    def sign(v):
        JK.bits.append(_bits(v))
        s = (v > 0) - (v < 0)
        JK.signs.append(s)
        JK.ph.append(JK.phase)
        return s
    X = staticmethod(lambda v: v)
    cell = staticmethod(lambda v, q, L: ((v * L) // q) % L)
    cell_ceil = staticmethod(lambda v, q, L: (-((-v * L) // q)) % L)
    lap = staticmethod(lambda v, q, S: ((v % S) - (v % q)) // q)


class HK:
    """The hint kernel: plain integers, records nothing. A hint is never trusted: a read on the engine certifies it."""
    name = 'hint'
    phase = 'hint'
    c = staticmethod(lambda x: x)
    sign = staticmethod(lambda v: (v > 0) - (v < 0))
    X = staticmethod(lambda v: v)
    cell = staticmethod(lambda v, q, L: ((v * L) // q) % L)
    cell_ceil = staticmethod(lambda v, q, L: (-((-v * L) // q)) % L)


class EK:
    name = 'engine'
    signs, ph = [], []
    phase = 'cusp'
    c = staticmethod(E.of)

    @staticmethod
    def reset():
        EK.signs, EK.ph, EK.phase = [], [], 'cusp'

    @staticmethod
    def sign(v):
        s = ((v > 0) - (v < 0)) if isinstance(v, int) else v.sign()
        EK.signs.append(s)
        EK.ph.append(EK.phase)
        return s
    X = staticmethod(lambda v: v if isinstance(v, int) else v.X())
    cell = staticmethod(lambda v, q, L: v.cell(q, L))
    cell_ceil = staticmethod(lambda v, q, L: (L - (-v).cell(q, L)) % L)
    lap = staticmethod(lambda v, q, S: v.lap(q, S))


# ---------------------------------------------------------------- the parameter notch and the series bounds
class Par:
    """One parameter notch: reading cells N on the ring, lattice L = L0 x 2^g, odd degree n, pi to P decimals."""
    def __init__(s, N, g, n, P, lat):
        s.N, s.g, s.n, s.P = N, g, n, P
        s.L0 = lcm(N, (Fr(lat) / 360).denominator, 8)   # the lattice holds the latitude exactly
        s.L = s.L0 * 2 ** g
        s.plo = PI50 // 10 ** (50 - P)
        s.phi = s.plo + 1
        s.B = 10 ** P * s.L
        s.D = s.B ** n * factorial(n)                     # the one common denominator of every sine and cosine
        h = (n - 1) // 2
        s.m_lo = h if h % 2 else h - 1                    # last term negative: a lower bound
        s.m_hi = h if h % 2 == 0 else h - 1               # last term positive: an upper bound
        s.cs = [s.B ** (n - 2 * i - 1) * (factorial(n) // factorial(2 * i + 1)) for i in range(h + 1)]
        s.cc = [s.B ** (n - 2 * i) * (factorial(n) // factorial(2 * i)) for i in range(h + 1)]


def horner(A2, co, m):
    acc = co[m]
    for i in range(m - 1, -1, -1):
        acc = co[i] - A2 * acc
    return acc


def reduce_oct(L, ja, jb):
    """Octant reduction of the angle interval [ja, jb] / L turns: (octant, lo, hi) of the reduced angle in [0, L/8]."""
    e = L // 8
    sh = (ja // L) * L
    ja, jb = ja - sh, jb - sh
    o = ja // e
    if jb > (o + 1) * e:
        raise Straddle()
    rlo, rhi = (ja - o * e, jb - o * e) if o % 2 == 0 else ((o + 1) * e - jb, (o + 1) * e - ja)
    return o, rlo, rhi


OCT = {0: ('S', 1, 'C', 1), 1: ('C', 1, 'S', 1), 2: ('C', 1, 'S', -1), 3: ('S', 1, 'C', -1),
       4: ('S', -1, 'C', -1), 5: ('C', -1, 'S', -1), 6: ('C', -1, 'S', 1), 7: ('S', -1, 'C', 1)}


def series_first(K, par, rlo, rhi):
    """sin and cos bounds of a reduced angle in [rlo, rhi] / L turns: ((S0, S1), (C0, C1)) over par.D."""
    Alo, Ahi = K.c(2 * par.plo * rlo), K.c(2 * par.phi * rhi)
    A2lo, A2hi = Alo * Alo, Ahi * Ahi
    S = (Alo * horner(A2lo, par.cs, par.m_lo), Ahi * horner(A2hi, par.cs, par.m_hi))
    Cc = (horner(A2hi, par.cc, par.m_lo), horner(A2lo, par.cc, par.m_hi))
    return S, Cc


def assemble(o, S, Cc, dS, dC):
    """The factor tuples (sign, low, high, denominator) of sin and cos for octant o from the reduced bounds."""
    sv, ss, cv, cs = OCT[o]
    pick = {'S': (S, dS), 'C': (Cc, dC)}
    (a, da), (b, db) = pick[sv], pick[cv]
    return (ss, a[0], a[1], da), (cs, b[0], b[1], db)


def trig_series(K, par, ja, jb):
    """sin and cos of an angle known to lie in [ja, jb] / L turns: ((sign, low, high, den), (sign, low, high, den))."""
    o, rlo, rhi = reduce_oct(par.L, ja, jb)
    S, Cc = series_first(K, par, rlo, rhi)
    return assemble(o, S, Cc, par.D, par.D)


class Series:
    """The first run's provider: every sine and cosine is an alternating partial sum with pi between two integers."""
    kind = 'series'

    def __init__(self, K, par):
        self.K, self.par = K, par

    def trig(self, ja, jb):
        return trig_series(self.K, self.par, ja, jb)


# ---------------------------------------------------------------- the rational points of the circle (N3)
def simplest_between(lo, hi):
    """The rational of smallest denominator in the closed interval [lo, hi], by continued fractions (exact)."""
    if lo > hi:
        raise ValueError('empty interval')
    c = -((-lo.numerator) // lo.denominator)             # ceil(lo)
    if c <= hi:
        return Fr(c)
    fl = lo.numerator // lo.denominator
    r = simplest_between(1 / (hi - fl), 1 / (lo - fl))
    return fl + 1 / r


class RB:
    """Rational brackets (N3). A reduced angle in [rlo, rhi] / L turns is enclosed between two rational points of the unit
    circle, (q1^2 - p1^2, 2 p1 q1) / (p1^2 + q1^2) and likewise for p2/q2, the rational tangents of the half angle.
    The two tangents are offered as witnesses found from plain integers; each is certified by an engine sign read of the
    series bounds (t1 <= tan(rlo/2) and tan(rhi/2) <= t2), so a wrong witness is refused. The cusp reads then multiply
    short numbers. bits_margin sets how far outside the series bound the witnesses may sit."""
    kind = 'rb'

    def __init__(self, K, par, margin_bits=0, check=True, poison=None):
        self.K, self.par, self.cache, self.margin_bits, self.check = K, par, {}, margin_bits, check
        self.poison_effective = False
        self.poison = poison                              # (n, 't1' | 't2'): the n-th witness pair is moved outside its bound, to test the refusal
        self.n_cert = 0
        self.cert_bits = []
        self.witness = {}

    def _first(self, rlo, rhi):
        key = (rlo, rhi)
        if key in self.cache:
            return self.cache[key]
        par, K = self.par, self.K
        D = par.D
        (S0h, S1h), (C0h, C1h) = series_first(HK, par, rlo, rhi)
        tlo_s, thi_s = Fr(S0h, D + C1h), Fr(S1h, D + C0h)
        width = thi_s - tlo_s
        m = width if width > 0 else Fr(1, 2 ** 60)
        m = m * (2 ** self.margin_bits)
        t1 = simplest_between(max(Fr(0), tlo_s - m), tlo_s)
        t2 = simplest_between(thi_s, thi_s + m)
        if self.poison and self.poison[0] == len(self.witness):
            o1, o2 = t1, t2
            if self.poison[1] == 't1':
                t1 = simplest_between(tlo_s + m, tlo_s + 2 * m)      # above the lower bound of tan(rlo / 2): not a bracket
            else:
                t2 = simplest_between(max(Fr(0), thi_s - 2 * m), max(Fr(0), thi_s - m))
            self.poison_effective = (t1 != o1) or (t2 != o2)
        p1, q1, p2, q2 = t1.numerator, t1.denominator, t2.numerator, t2.denominator
        self.witness[key] = (p1, q1, p2, q2)
        # certificates: the engine's own series bounds against the two witnesses
        ph = K.phase
        K.phase = 'cert'
        (S0, S1), (C0, C1) = series_first(K, par, rlo, rhi)
        r1 = S0 * q1 - (C1 + D) * p1                      # t1 <= tan(rlo/2):  q1 sin - p1 (1 + cos) >= 0 on the lower bounds
        r2 = (C0 + D) * p2 - S1 * q2                      # tan(rhi/2) <= t2
        ok1, ok2 = K.sign(r1) >= 0, K.sign(r2) >= 0
        K.phase = ph
        self.n_cert += 2
        if not (ok1 and ok2):
            raise WitnessRefused(f'witness not certified at reduced angle [{rlo}, {rhi}]')
        d1, d2 = p1 * p1 + q1 * q1, p2 * p2 + q2 * q2
        s1, c1 = 2 * p1 * q1, q1 * q1 - p1 * p1
        s2, c2 = 2 * p2 * q2, q2 * q2 - p2 * p2
        den = d1 * d2
        # sin increases and cos decreases with t on [0, 1]
        Sb = (K.c(s1 * d2), K.c(s2 * d1), den)
        Cb = (K.c(c2 * d1), K.c(c1 * d2), den)
        self.cache[key] = (Sb, Cb)
        return self.cache[key]

    def trig(self, ja, jb):
        o, rlo, rhi = reduce_oct(self.par.L, ja, jb)
        (Sb, Cb) = self._first(rlo, rhi)
        return assemble(o, (Sb[0], Sb[1]), (Cb[0], Cb[1]), Sb[2], Cb[2])


# ---------------------------------------------------------------- sign reads of sums of products of bounded factors
def side(terms, lower, G):
    """The integer numerator, over G, of the lower (or upper) bound of a sum of signed products of factors.
    terms = [(coefficient, [factor, ...])]; a factor is (sign, low, high, den): sign x [low, high] / den."""
    tot = None
    for sgn, vals in terms:
        s = sgn
        Dt = 1
        for v in vals:
            s *= v[0]
            Dt *= v[3]
        use = 1 if (s > 0) == lower else 2
        p = None
        for v in vals:
            p = v[use] if p is None else p * v[use]
        p = p * ((G // Dt) * s)
        tot = p if tot is None else tot + p
    return tot


def common_den(terms):
    G = 1
    for sgn, vals in terms:
        Dt = 1
        for v in vals:
            Dt *= v[3]
        G = lcm(G, Dt)
    return G


def decide(K, terms):
    """+1 or -1 when the lower and the upper bound agree on the sign, 0 when they do not."""
    G = common_den(terms)
    if K.sign(side(terms, True, G)) > 0:
        return 1
    if K.sign(side(terms, False, G)) < 0:
        return -1
    return 0


def read_pos(K, terms):
    """One sign read: True when the sum of products is certainly positive (its lower bound is positive)."""
    return K.sign(side(terms, True, common_den(terms))) > 0


def read_neg(K, terms):
    """One sign read: True when the sum of products is certainly negative (its upper bound is negative)."""
    return K.sign(side(terms, False, common_den(terms))) < 0


def bracket(f, lo, hi):
    """f(lo) > 0 > f(hi) is assumed. Narrow by sign reads as far as the bounds decide (the first run's bisection)."""
    while hi - lo > 1:
        mid = (lo + hi) // 2
        s = f(mid)
        if s > 0:
            lo = mid
        elif s < 0:
            hi = mid
        else:
            w = max(1, (hi - lo) // 4)
            moved = False
            for p in (mid - w, mid + w):
                if lo < p < hi:
                    sp = f(p)
                    if sp > 0:
                        lo, moved = p, True
                    elif sp < 0:
                        hi, moved = p, True
            if not moved:
                break
    return lo, hi


# ---------------------------------------------------------------- the integer arctangent (a hint, never a result)
def iatan2_cell(y, x, N):
    """floor(N atan2(y, x) / (2 pi)) mod N for integers x, y (not both zero), by integer fixed point only: octant reduction,
    four tangent half-angle steps with an integer square root, an alternating series, pi from PI50. It is a candidate:
    the reads on the engine decide the cell."""
    bits = 128
    S = 1 << bits
    ax, ay = abs(x), abs(y)
    # angle in [0, 2 pi) as (octant counted by quarter turns, reduced)
    swap = ay > ax
    num, den = (ax, ay) if swap else (ay, ax)           # tan of the angle from the nearest axis, in [0, 1]
    r = (num * S) // den if den else 0
    for _ in range(4):
        r = (r * S) // (S + isqrt(S * S + r * r))
    # atan(r/S) by the alternating series
    x2 = (r * r) // S
    term, acc, k = r, 0, 0
    while term:
        acc += term // (2 * k + 1) if k % 2 == 0 else -(term // (2 * k + 1))
        term = (term * x2) // S
        k += 1
    ang = acc * 16                                      # radians x S, in [0, pi/4]
    # ang is atan(num/den); the angle of (x, y) measured from the +x axis:
    pi_fix = (PI50 * S) // 10 ** 50
    a = (pi_fix // 2 - ang) if swap else ang            # angle from +x axis within the first quadrant
    if x >= 0 and y >= 0:
        th = a
    elif x < 0 and y >= 0:
        th = pi_fix - a
    elif x < 0 and y < 0:
        th = pi_fix + a
    else:
        th = 2 * pi_fix - a
    return (th * N * 10 ** 50) // (2 * PI50 * S) % N


# ---------------------------------------------------------------- the clocks
class Ctx:
    pass


def clocks(K, par, ch, mark=None, native=False, sisters=None, lap_S=None):
    """The sidereal angle and the obliquity of the instant, as lattice cells, from the integer model.
    native=False: the first run's route, the nutation sums are read as integers at an I/O boundary (counted).
    native=True : N5. The sums stay on the trays; each cell is read by transduction through a declared sister D x L."""
    L, Dn = par.L, par.D
    tv = K.c(ch.X) + (-J2000)                 # seconds from J2000.0, shifted on every tray
    if mark:
        mark('the instant, shifted to J2000.0', [tv])
    t2 = tv * tv
    t3 = t2 * tv

    def poly(a):
        return tv * (a[1] * C * C) + t2 * (a[2] * C) + t3 * a[3] + a[0] * C ** 3
    TH = poly(POLY['gmst']) + ch.LON7 * C ** 3   # mean local sidereal angle, units 1/QQ turn
    EP = poly(POLY['eps'])                       # mean obliquity
    arg = {k: poly(POLY[k]) for k in ('D', 'lp', 'l', 'F', 'Om')}
    th_mean_cell = K.cell(TH, QQ, L)             # the Earth-rotation winding read on the lattice, by transduction
    W = K.lap(TH, QQ, lap_S) if lap_S else None  # N12: the winding class (laps of the turn) read beside the cell, mod lap_S / QQ
    if mark:
        mark('clock polynomials (sidereal angle, obliquity, five arguments)', [TH, EP] + list(arg.values()))
    plo = phi = elo = ehi = 0
    for row in NUT:
        a = None
        for key, mult in zip(('D', 'lp', 'l', 'F', 'Om'), row[:5]):
            if mult:
                a = arg[key] * mult if a is None else a + arg[key] * mult
        j = K.cell(a, QQ, L)
        (ss, sl, sh, _), (cs, cl, ch_, _) = trig_series(K, par, j, j + 1)
        cp, ce = row[5], row[6]
        if cp:
            if cp * ss > 0:
                plo, phi = plo + sl * abs(cp), phi + sh * abs(cp)
            else:
                plo, phi = plo - sh * abs(cp), phi - sl * abs(cp)
        if ce:
            if ce * cs > 0:
                elo, ehi = elo + cl * abs(ce), ehi + ch_ * abs(ce)
            else:
                elo, ehi = elo - ch_ * abs(ce), ehi - cl * abs(ce)
    if mark:
        mark('nutation sums (20 terms)', [plo, phi, elo, ehi])
    U1 = Dn * 10 ** 4 * RING                     # the sums, in turns, are plo / U1 ...
    out = dict(th_mean_cell=th_mean_cell, cells={}, width={}, native=native, W=W)
    if not native:
        # I/O boundary between the layers: the sums are read as integers, the next layer gets lattice cells
        unit = Fr(1, U1)
        dpsi = (K.X(plo) * unit, K.X(phi) * unit)
        deps = (K.X(elo) * unit, K.X(ehi) * unit)
        epm, thm = Fr(K.X(EP), QQ), Fr(K.X(TH), QQ)
        e_lo, e_hi = floor((epm + deps[0]) * L), ceil((epm + deps[1]) * L)
        sE, cE = trig_series(K, par, e_lo, e_hi)
        cosE = (Fr(K.X(cE[1]), Dn), Fr(K.X(cE[2]), Dn))
        prods = [a * b for a in dpsi for b in cosE]
        ee = (min(prods), max(prods))
        t_lo, t_hi = floor((thm + ee[0]) * L), ceil((thm + ee[1]) * L)
        shift = (t_lo // L) * L
        t_lo, t_hi = t_lo - shift, t_hi - shift
        out.update(t=(t_lo, t_hi), e=(e_lo, e_hi), dpsi=dpsi, deps=deps, ee=ee, thm=thm % 1, epm=epm, sE=sE, cE=cE)
        return out
    # native: declared sisters (QU * L and QUD * L) read the cells; no integer is formed
    QU, QUD = QQ * U1, QQ * U1 * Dn
    ne_lo, ne_hi = EP * U1 + elo * QQ, EP * U1 + ehi * QQ
    e_lo, e_hi = K.cell(ne_lo, QU, L), K.cell_ceil(ne_hi, QU, L)
    if e_hi < e_lo:
        e_hi += L
    sE, cE = trig_series(K, par, e_lo, e_hi)
    ph0 = K.phase
    K.phase = 'clock'                               # these two reads belong to the clock layer, not to the cusp layer
    s_lo, s_hi = K.sign(plo), K.sign(phi)           # the interval product rule: the signs of the two ends of dpsi
    K.phase = ph0
    cl, chh = cE[1], cE[2]
    p_lo = plo * (chh if s_lo < 0 else cl)
    p_hi = phi * (chh if s_hi >= 0 else cl)
    UD = U1 * Dn
    nt_lo, nt_hi = TH * UD + p_lo * QQ, TH * UD + p_hi * QQ
    t_lo, t_hi = K.cell(nt_lo, QUD, L), K.cell_ceil(nt_hi, QUD, L)
    if t_hi < t_lo:
        t_hi += L
    out.update(t=(t_lo, t_hi), e=(e_lo, e_hi), native_signs=(s_lo, s_hi), sE=sE, cE=cE)
    return out


def native_sisters(par):
    """The sisters N5 declares between the nutation layer and the cusp layer: D x L for the obliquity cells and the angle cells."""
    U1 = par.D * 10 ** 4 * RING
    return (QQ * U1 * par.L, QQ * U1 * par.D * par.L)


def make_cfg(par, native=False, extra=()):
    sis = SIX + (A_CAL, QQ * par.L) + (native_sisters(par) if native else ()) + tuple(extra)
    return ct.Config(sisters=sis, extension=(17, 19))
