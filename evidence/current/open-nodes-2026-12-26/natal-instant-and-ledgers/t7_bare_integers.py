#!/usr/bin/env python3
"""t7_bare_integers.py  --  T7: which seconds of the stated minute make the bare integers read nonzero on lanes 3 and 5.

Run:  nice -n 10 python3 -I t7_bare_integers.py BIRTH_JSON OUT_DIR
  Lines that start 'H| ' are the hold/ log (they carry readings that depend on the instant); the other lines are public.

The test (record row T7): the bare integers of n9_residue_through_mock_thetas.py (a = the UTC instant in seconds since
Julian Day 0.0; b = a - J2000.0; cubic 1 to 7 = the sidereal-angle, obliquity and five nutation-argument polynomials) were
read at a whole minute, which is a multiple of 60 s, and read 0 on lanes 3 and 5. Here the instant is stated to the second:
the 60 candidate seconds of the minute. For every second, every integer is ingested on the contract, its lanes are read,
and the mock-theta pattern at the root it selects is read from the table of exact series results (n9's method: a residue
r on lane p is a p-th root of unity, order 1 when r = 0 and order p otherwise).
Part A is n9's own model (every clock on UTC, units of one second). Part B is the model of N6 (UT1 and TT ledger integers,
units of one tick, S1), whose integers are the ones the engine of N6 forms.
Pass for an integer at a second: lane 3 and lane 5 both read nonzero. Fail: still 0.
"""
import sys, os, json, time, importlib.util
from fractions import Fraction as Fr
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('natal_instant', os.path.join(HERE, 'natal_instant.py'))
ni = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ni)
BIRTH_JSON, OUT = sys.argv[1], sys.argv[2]
HOLD_DIR = os.path.join(OUT, 'hold')
os.makedirs(HOLD_DIR, exist_ok=True)
PUB, HOLD = [], []


def pub(s=''):
    print(s, flush=True)
    PUB.append(s)


def hold(s=''):
    print('H| ' + s, flush=True)
    HOLD.append(s)


# ---------------------------------------------------------------- exact arithmetic in Q(zeta_m) (n9's, unchanged)
def cyclo(m, _c={}):
    if m in _c:
        return _c[m]
    p = [-1] + [0] * (m - 1) + [1]
    for d in range(1, m):
        if m % d == 0:
            b = cyclo(d)
            q = [0] * (len(p) - len(b) + 1)
            a = p[:]
            for i in range(len(q) - 1, -1, -1):
                q[i] = a[i + len(b) - 1] // b[-1]
                for j, bj in enumerate(b):
                    a[i + j] -= q[i] * bj
            p = q
    _c[m] = p
    return p


def strip(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


class Field:
    def __init__(s, m):
        s.m, s.phi = m, cyclo(m)
        s.d = len(s.phi) - 1
        s.zero, s.one = s.red([Fr(0)]), s.red([Fr(1)])

    def red(s, a):
        a = [Fr(x) for x in a] + [Fr(0)] * max(0, s.d - len(a))
        for i in range(len(a) - 1, s.d - 1, -1):
            c = a[i]
            if c:
                for j in range(s.d + 1):
                    a[i - s.d + j] -= c * s.phi[j]
        return tuple(a[:s.d])

    def mul(s, a, b):
        r = [Fr(0)] * (2 * s.d)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    if y:
                        r[i + j] += x * y
        return s.red(r)

    def add(s, a, b):
        return tuple(x + y for x, y in zip(a, b))

    def sub(s, a, b):
        return tuple(x - y for x, y in zip(a, b))

    def z(s, e):
        e %= s.m
        a = [Fr(0)] * (e + 1)
        a[e] = Fr(1)
        return s.red(a)

    def inv(s, a):
        r0, r1, t0, t1 = [Fr(c) for c in s.phi], strip(a), [], [Fr(1)]
        while r1:
            q = [Fr(0)] * max(1, len(r0) - len(r1) + 1)
            r = r0[:]
            for i in range(len(r0) - len(r1), -1, -1):
                q[i] = r[i + len(r1) - 1] / r1[-1]
                for j, bj in enumerate(r1):
                    r[i + j] -= q[i] * bj
            r = strip(r)
            qt = [Fr(0)] * (len(q) + len(t1))
            for i, x in enumerate(q):
                for j, y in enumerate(t1):
                    qt[i + j] += x * y
            nt = [(t0[i] if i < len(t0) else Fr(0)) - (qt[i] if i < len(qt) else Fr(0)) for i in range(max(len(t0), len(qt)))]
            r0, r1, t0, t1 = r1, r, t1, strip(nt)
        return s.red([x / r0[0] for x in t0])

    def sigma(s, a, r):
        out = s.zero
        for i, c in enumerate(a):
            if c:
                out = s.add(out, tuple(c * x for x in s.z(i * r)))
        return out

    def rational(s, a):
        return a[0] if all(x == 0 for x in a[1:]) else None


def series(K, name):
    z, one = K.z, K.one
    pre = {}

    def P(kind, n):
        if n == 0:
            return one
        if (kind, n) not in pre:
            j = n
            f = {'1+q^j': K.add(one, z(j)), '1+q^2j': K.add(one, z(2 * j)), '1-q^(2j-1)': K.sub(one, z(2 * j - 1)),
                 '1+q^(2j-1)': K.add(one, z(2 * j - 1)), 'chi': K.add(K.sub(one, z(j)), z(2 * j))}[kind]
            pre[(kind, n)] = K.mul(P(kind, n - 1), f)
        return pre[(kind, n)]

    def R(lo, hi):
        out = one
        for j in range(lo, hi + 1):
            out = K.mul(out, K.sub(one, z(j)))
        return out
    S = {
        'f': (0, lambda n: z(n * n), lambda n: K.mul(P('1+q^j', n), P('1+q^j', n))),
        'phi': (0, lambda n: z(n * n), lambda n: P('1+q^2j', n)),
        'psi': (1, lambda n: z(n * n), lambda n: P('1-q^(2j-1)', n)),
        'chi': (0, lambda n: z(n * n), lambda n: P('chi', n)),
        'f0': (0, lambda n: z(n * n), lambda n: P('1+q^j', n)),
        'phi0': (0, lambda n: K.mul(z(n * n), P('1+q^(2j-1)', n)), lambda n: one),
        'psi0': (0, lambda n: K.mul(z((n + 1) * (n + 2) // 2), P('1+q^j', n)), lambda n: one),
        'chi0': (0, lambda n: z(n), lambda n: R(n + 1, 2 * n)),
        'F0': (0, lambda n: z(2 * n * n), lambda n: P('1-q^(2j-1)', n)),
        'f1': (0, lambda n: z(n * (n + 1)), lambda n: P('1+q^j', n)),
        'phi1': (0, lambda n: K.mul(z((n + 1) ** 2), P('1+q^(2j-1)', n)), lambda n: one),
        'psi1': (0, lambda n: K.mul(z(n * (n + 1) // 2), P('1+q^j', n)), lambda n: one),
        'chi1': (0, lambda n: z(n), lambda n: R(n + 1, 2 * n + 1)),
        'F1': (0, lambda n: z(2 * n * (n + 1)), lambda n: P('1-q^(2j-1)', n + 1)),
        '7F0': (0, lambda n: z(n * n), lambda n: R(n + 1, 2 * n)),
        '7F1': (1, lambda n: z(n * n), lambda n: R(n, 2 * n - 1)),
        '7F2': (0, lambda n: z(n * (n + 1)), lambda n: R(n + 1, 2 * n + 1)),
    }[name]
    n = S[0]
    while True:
        d = S[2](n)
        yield n, (None if d == K.zero else K.mul(S[1](n), K.inv(d)))
        n += 1


def at_root(K, name):
    T = 2 * K.m
    g = series(K, name)
    terms = []
    for _ in range(3 * T):
        n, t = next(g)
        if t is None:
            return 'S', None, f'denominator 0 at n = {n}'
        terms.append((n, t))
    vals = [t for _, t in terms]
    if all(v == K.zero for v in vals[T:]):
        tot = K.zero
        for v in vals:
            tot = K.add(tot, v)
        last = max(n for n, v in terms if v != K.zero)
        return 'T', tot, f'{sum(1 for v in vals if v != K.zero)} terms, last at n = {last}'
    i0 = next(i for i, v in enumerate(vals) if v != K.zero)
    c = K.mul(vals[i0 + T], K.inv(vals[i0]))
    if not all(vals[i + T] == K.mul(c, vals[i]) for i in range(2 * T)):
        return '?', None, 'no single block ratio'
    size = K.rational(K.mul(c, K.sigma(c, K.m - 1)))
    block = K.zero
    for v in vals[:T]:
        block = K.add(block, v)
    if size is None:
        return '?', None, 'block ratio of irrational size'
    if size < 1:
        return 'C', K.mul(block, K.inv(K.sub(K.one, c))), f'block of {T}'
    return ('P' if size == 1 else 'G'), None, f'block of {T}, ratio of size^2 {size}'


THIRD, FIFTH, SEVENTH = ['f', 'phi', 'psi', 'chi'], ['f0', 'phi0', 'psi0', 'chi0', 'F0', 'f1', 'phi1', 'psi1', 'chi1', 'F1'], ['7F0', '7F1', '7F2']
RUN = {1: THIRD + FIFTH + SEVENTH, 3: THIRD, 5: THIRD + FIFTH, 7: SEVENTH, 2: THIRD, 10: THIRD, 17: THIRD, 34: THIRD}

# ---------------------------------------------------------------- setup
T0 = time.time()
m1 = ni.load_engine()
ct = m1.ct
b = ni.load_birth(BIRTH_JSON)
md = ni.Model(m1)
site = b['sites']['app']                      # n9 used the app's coordinates
cfg = ct.Config(sisters=ni.SIX, extension=(17, 19))
pub('T7 (natalInstant): the bare integers at each of the 60 candidate seconds of the stated minute, through the mock theta functions')
pub('')
pub('SETUP')
pub('  contract: Theory-of-the-One AGENTS.md executed as written; the contract instance is n9\'s: primary S6, M = 30,030, intact; extension (17, 19)')
pub('  sisters (as n9) and the lanes they guard: ' + ', '.join(f"{a}: d = {gcd(ct.M, a)}, lanes {sorted(ct._primes_of(gcd(ct.M, a)))}" for a in cfg.sisters))
pub('  starting offset and source: each integer is ingested with source tag \'chart\' and starting offset 0 (n9\'s call); dependent register 487 for the clock integers')
pub('  K reads and transductions that run: lanes read on admission; K (winding) is read by the ingest\'s own admission; the order-10 and order-34 phases are read by the fifth operator through sisters 10 and 34 (transduction)')
t0 = time.perf_counter_ns()
ctl = ct.run_controls(cfg)
pub('  controls, run first: ' + json.dumps(ctl) + f" -> all pass: {ni.controls_ok(ctl)}  [{(time.perf_counter_ns() - t0) // 10 ** 6} ms]")

table = {}
for m in (1, 3, 5, 7, 2, 10, 17, 34):
    K = Field(m)
    for nm in RUN[m]:
        table[(nm, m)] = at_root(K, nm)
codes = lambda names, m: ''.join(table[(nm, m)][0] for nm in names)
pub(f"  table of exact series results built in the field of each root (orders 1, 2, 3, 5, 7, 10, 17, 34): {len(table)} entries, {time.time() - T0:.0f} s")
pub(f"  third-order codes at the order-1 root {codes(THIRD, 1)}, at the order-3 root {codes(THIRD, 3)}; fifth-order codes at the order-1 root {codes(FIFTH, 1)}, at the order-5 root {codes(FIFTH, 5)}; seventh-order at the order-1 root {codes(SEVENTH, 1)}, at the order-7 root {codes(SEVENTH, 7)}")
pub("  (C settles: the sum is an exact element of the field of the root; T stops; P turns; G grows; S breaks: a denominator is 0)")

# ---------------------------------------------------------------- Part A: n9's integers at every second
m1.BIRTH['lat'], m1.BIRTH['lon_east'] = site['lat'], site['lon_east']
m1.LON7 = int(site['lon_east'] * 3600 * 10 ** 7)
par = m1.Par(1296000, 7, 11, 13)
NAMES_A = ['a', 'b = a - c'] + [f'cubic {i}' for i in range(1, 8)]
A3 = [None, None, m1.POLY['gmst'][3], m1.POLY['eps'][3]] + [m1.POLY[k][3] for k in ('D', 'lp', 'l', 'F', 'Om')]


def bare_integers(x0):
    got = {}
    m1.JK.signs.clear()
    m1.JK.bits.clear()
    try:
        m1.clocks(m1.JK, par, x0, lambda st, vs: got.__setitem__(st, list(vs)))
    except (m1.Undecided, m1.Straddle):
        pass
    return [x0, got['the instant, shifted to J2000.0'][0]] + got['clock polynomials (sidereal angle, obliquity, five arguments)']


def read(v):
    st = ct.State.ingest(cfg, v, 'chart', 0)
    r = {p: st.lanes[p].val for p in (2, 3, 5, 7, 11, 13, 17, 19)}
    assert all(r[p] == v % p for p in r)
    e10, e34 = st.transduce(10), st.transduce(34)
    assert e10 == v % 10 and e34 == v % 34
    o3, o5, o7 = (1 if r[p] == 0 else p for p in (3, 5, 7))
    o10, o34 = 10 // gcd(10, e10), 34 // gcd(34, e34)
    return dict(r=r, e10=e10, e34=e34, third=codes(THIRD, o3), fifth=codes(FIFTH, o5), seventh=codes(SEVENTH, o7),
                o10=o10, f10=table[('f', o10)][0], o34=o34, f34=table[('f', o34)][0])


x_first = ni.base_instant(m1, b)
rowsA = {}
for s in range(60):
    ints = bare_integers(x_first + s)
    for nm, v in zip(NAMES_A, ints):
        rowsA[(s, nm)] = (v, read(v))
pub('')
pub('PART A  n9\'s model (every clock on UTC, one second as the unit). Each cell is the three digits [lane 2][lane 3][lane 5] read on that integer at that second.')
SHORT = ['a', 'b', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7']
pub('  c1 = sidereal angle, c2 = obliquity, c3 to c7 = the arguments D, l\', l, F, Omega (n9\'s order)')
pub('  ' + ' s | ' + ' '.join(f"{x:>4}" for x in SHORT))
for s in range(60):
    pub(f"  {s:>2} | " + ' '.join(f"{rowsA[(s, nm)][1]['r'][2]}{rowsA[(s, nm)][1]['r'][3]}{rowsA[(s, nm)][1]['r'][5]:<1}".rjust(4) for nm in NAMES_A))

# ---------------------------------------------------------------- the verdicts
pub('')
pub('PART A  VERDICT PER INTEGER (pass at a second = lane 3 and lane 5 both read nonzero; fail = still 0)')
verdict = {}
for i, nm in enumerate(NAMES_A):
    r3 = [rowsA[(s, nm)][1]['r'][3] for s in range(60)]
    r5 = [rowsA[(s, nm)][1]['r'][5] for s in range(60)]
    r2 = [rowsA[(s, nm)][1]['r'][2] for s in range(60)]
    both = [s for s in range(60) if r3[s] and r5[s]]
    z3 = [s for s in range(60) if not r3[s]]
    z5 = [s for s in range(60) if not r5[s]]
    zboth = [s for s in range(60) if not r3[s] and not r5[s]]
    verdict[nm] = len(both)
    pub(f"  {nm:<11} lane 3 nonzero at {60 - len(z3):>2} of 60 seconds | lane 5 nonzero at {60 - len(z5):>2} of 60 | lane 2 nonzero at {sum(1 for x in r2 if x):>2} of 60 | both 3 and 5 nonzero at {len(both):>2} of 60 -> {'PASS' if both else 'FAIL'}"
        f"{' | seconds where both read 0: ' + str(zboth) if 0 < len(zboth) < 60 and len(both) else ''}")
    if i < 2:
        pub(f"{'':<14}seconds with lane 3 reading 0: {z3}; with lane 5 reading 0: {z5}")
pred_ok = 0
for s in range(60):
    for i, nm in enumerate(NAMES_A):
        for p in (2, 3, 5):
            want = s % p if i < 2 else (A3[i] * s ** 3) % p
            pred_ok += 1 if rowsA[(s, nm)][1]['r'][p] == want else 0
pub(f"  structural reading: at a whole minute X = 0 mod 60 and J2000.0 = 0 mod 60, and one Julian century in seconds C = 2^7 3^4 5^4 487 carries 2, 3 and 5, so mod 2, 3, 5:")
pub(f"    a and b read s (the second); each cubic reads (its t^3 coefficient) x s^3. Predicted readings equal the observed ones in {pred_ok} of {60 * 9 * 3} (second, integer, lane) readings.")
pub(f"    t^3 coefficients in the model's units of 1e-7 arcsecond, mod 2, mod 3, mod 5: " + '; '.join(
    f"{NAMES_A[i]} {A3[i] % 2}{A3[i] % 3}{A3[i] % 5}" for i in range(2, 9)))

# ---------------------------------------------------------------- is the table generic for a whole minute? two other whole-minute instants
pub('')
pub('IS THE LANE 2, 3, 5 TABLE A PROPERTY OF THE WHOLE MINUTE? the same 60 x 9 x 3 readings at two other whole-minute instants (no birth value)')
other = [(1999, 3, 14, 8, 27), (2031, 7, 9, 19, 3)]
for (yy, mm, dd, hh, mi) in other:
    x_o = m1.jdn(yy, mm, dd) * 86400 + hh * 3600 + mi * 60 - 43200
    same = 0
    for s in range(60):
        ints = bare_integers(x_o + s)
        for nm, v in zip(NAMES_A, ints):
            same += 1 if all(v % p == rowsA[(s, nm)][1]['r'][p] for p in (2, 3, 5)) else 0
    pub(f"  whole minute at {yy:04d}-{mm:02d}-{dd:02d} {hh:02d}:{mi:02d}:00 UT: lanes 2, 3, 5 equal the table in {same} of {60 * 9} (second, integer) pairs")

# ---------------------------------------------------------------- mock-theta consequence
pub('')
pub('MOCK THETA PATTERNS READ AT THE ROOT EACH READING SELECTS (third order from lane 3, fifth order from lane 5), over the 540 (second, integer) pairs of Part A')
tal = {}
for (s, nm), (v, rd) in rowsA.items():
    for k in ('third', 'fifth'):
        tal[(k, rd[k])] = tal.get((k, rd[k]), 0) + 1
for (k, pat), n in sorted(tal.items()):
    pub(f"  {k} order pattern {pat}: {n} of 540")

# ---------------------------------------------------------------- hold: everything that depends on the instant
hold('PART A  READINGS ON ALL LANES (the values and every pattern), per second and integer')
hold(f"  {'s':>2} {'integer':<10} {'r2':>2} {'r3':>2} {'r5':>2} {'r7':>2} {'r11':>3} {'r13':>3} {'r17':>3} {'r19':>3} | e10 e34 | third  fifth        seventh | order-10 f  order-34 f")
for s in range(60):
    for nm in NAMES_A:
        v, rd = rowsA[(s, nm)]
        r = rd['r']
        hold(f"  {s:>2} {nm:<10} {r[2]:>2} {r[3]:>2} {r[5]:>2} {r[7]:>2} {r[11]:>3} {r[13]:>3} {r[17]:>3} {r[19]:>3} | {rd['e10']:>3} {rd['e34']:>3} | {rd['third']:<6} {rd['fifth']:<12} {rd['seventh']:<4} | {rd['o10']:>2} {rd['f10']} {rd['o34']:>2} {rd['f34']}")
hold('  the integer a at the first second: ' + str(rowsA[(0, 'a')][0]) + '; b: ' + str(rowsA[(0, 'b = a - c')][0]))

# ---------------------------------------------------------------- Part B: N6's integers (UT1 and TT ledger, ticks)
NAMES_B = ['X ticks', 'tv UT1', 'tv TT', 'TH', 'EP', 'D', 'lp', 'l', 'F', 'Om']
parB = ni.make_par(m1, site, 1296000, 7, 11, 13)
rowsB = {}
for s in range(60):
    inst = ni.candidate(m1, b, s, 'S1')
    got = {}
    m1.JK.signs.clear()
    m1.JK.bits.clear()
    try:
        ni.clocks2(m1, m1.JK, parB, inst, md, lambda st, vs: got.__setitem__(st, list(vs)))
    except (m1.Undecided, m1.Straddle):
        pass
    ints = [inst['x']] + got['the instant, shifted to J2000.0'] + got['clock polynomials (sidereal angle, obliquity, five arguments)']
    for nm, v in zip(NAMES_B, ints):
        rowsB[(s, nm)] = (v, read(v))
passB = {}
hold('')
hold('PART B  N6\'s model (UT1 and TT as ledger integers, one tick = 1/(86400 x 10^7) s): how many of the 60 seconds each integer passes')
for nm in NAMES_B:
    r3 = [rowsB[(s, nm)][1]['r'][3] for s in range(60)]
    r5 = [rowsB[(s, nm)][1]['r'][5] for s in range(60)]
    r2 = [rowsB[(s, nm)][1]['r'][2] for s in range(60)]
    passB[nm] = sum(1 for s in range(60) if r3[s] and r5[s])
    hold(f"  {nm:<8} lane 3 nonzero at {sum(1 for x in r3 if x):>2} of 60 | lane 5 nonzero at {sum(1 for x in r5 if x):>2} of 60 | lane 2 nonzero at {sum(1 for x in r2 if x):>2} of 60 | both 3 and 5 at {passB[nm]:>2} of 60 -> {'PASS' if passB[nm] else 'FAIL'}")
pub('')
pub(f"PART B  N6's model (UT1 and TT as ledger integers, one tick = 1/(86400 x 10^7) s), ten integers: integers with a second where lane 3 and lane 5 both read nonzero: {sum(1 for v in passB.values() if v)} of 10 (the readings depend on the ledger values, so they are in hold/)")
hold('')
hold('PART B  READINGS ON ALL LANES')
for s in range(60):
    for nm in NAMES_B:
        v, rd = rowsB[(s, nm)]
        r = rd['r']
        hold(f"  {s:>2} {nm:<8} {r[2]:>2} {r[3]:>2} {r[5]:>2} {r[7]:>2} {r[11]:>3} {r[13]:>3} {r[17]:>3} {r[19]:>3} | {rd['e10']:>3} {rd['e34']:>3} | {rd['third']:<6} {rd['fifth']:<12} {rd['seventh']:<4}")

with open(os.path.join(HOLD_DIR, 't7_rows.csv'), 'w') as f:
    f.write('part,second,integer,r2,r3,r5,r7,r11,r13,r17,r19,e10,e34,third,fifth,seventh,order10,f10,order34,f34\n')
    for part, rows, names in (('A', rowsA, NAMES_A), ('B', rowsB, NAMES_B)):
        for s in range(60):
            for nm in names:
                v, rd = rows[(s, nm)]
                r = rd['r']
                f.write(f"{part},{s},{nm},{r[2]},{r[3]},{r[5]},{r[7]},{r[11]},{r[13]},{r[17]},{r[19]},{rd['e10']},{rd['e34']},{rd['third']},{rd['fifth']},{rd['seventh']},{rd['o10']},{rd['f10']},{rd['o34']},{rd['f34']}\n")

pubverdict = [nm for nm in NAMES_A if verdict[nm] > 0]
pub('')
pub(f"T7 status, Part A: PASS for {', '.join(pubverdict) if pubverdict else 'none'}; FAIL (reads 0 on lane 5 at all 60 seconds) for {', '.join(nm for nm in NAMES_A if verdict[nm] == 0)}")
pub(f"  elapsed {time.time() - T0:.0f} s")
open(os.path.join(OUT, 't7_public_log.txt'), 'w').write('\n'.join(PUB) + '\n')
open(os.path.join(HOLD_DIR, 't7_values_log.txt'), 'w').write('\n'.join(HOLD) + '\n')
