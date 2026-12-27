#!/usr/bin/env python3
"""n11_laws_on_the_long_window.py -- the closure laws on the register's own window (q^1,400,000, its two lanes), whole series and parts.

Run:  python3 -I n11_laws_on_the_long_window.py DIR N
DIR holds ser_<prime>.bin written by gen_q_series.c. Residues modulo the two primes of the register; a relation holds when it
holds on every available term in both lanes. numpy is used for integer arrays only (int64 residues); no floating point.
Tests: (1) every law the register's rules predict, primes 5 to 337, on the whole series (control);
       (2) the same laws on the piece from the one series (with the constant of its form) and so on the product part;
       (3) the pair the register does not list: Q:F1 -> Q:F0 - (q;q), Q:chi1 -> Q:chi0 - 2(q;q), sign -eps5(l).
"""
import sys
from math import isqrt
import numpy as np
from fractions import Fraction as Fr

DIR, N = sys.argv[1], int(sys.argv[2])
PR = (2147145001, 2147024881)
NAMES = ['f0', 'f1', 'psi0', 'psi1', 'F0', 'F1', 'chi0', 'chi1', 'G0', 'G1', 'G2']
CONST = {'F0': 1, 'chi0': 2, 'G0': 2}
FAMILY = {'f0': 'A', 'f1': 'A', 'psi0': 'A', 'psi1': 'A', 'F0': 'B', 'F1': 'B', 'chi0': 'B', 'chi1': 'B', 'G0': 'G', 'G1': 'G', 'G2': 'G'}
DOFF = {'f0': Fr(1, 40), 'psi0': Fr(1, 40), 'f1': Fr(9, 40), 'psi1': Fr(9, 40), 'F0': Fr(1, 30), 'chi0': Fr(1, 30), 'F1': Fr(19, 30), 'chi1': Fr(19, 30),
        'G0': Fr(1, 28), 'G1': Fr(-3, 28), 'G2': Fr(9, 28)}
G7 = {1: {'G0': 'G0', 'G1': 'G1', 'G2': 'G2'}, 2: {'G0': 'G2', 'G1': 'G0', 'G2': 'G1'}, 3: {'G0': 'G1', 'G1': 'G2', 'G2': 'G0'}}
LOG = []


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


def leg(a, l):
    a %= l
    if a == 0:
        return 0
    x, y, t = a, l, 1
    while x:
        while x % 2 == 0:
            x //= 2
            if y % 8 in (3, 5):
                t = -t
        x, y = y, x
        if x % 4 == 3 and y % 4 == 3:
            t = -t
        x %= y
    return t if y == 1 else 0


def rt(F, G, l):
    for t in (0, 1):
        r = l * l * (t + DOFF[G]) - DOFF[F]
        if r.denominator == 1 and 0 <= r < l * l:
            return int(r), t
    return None


def predicted(l):
    P = {}
    e5 = 1 if l % 5 in (1, 2) else -1
    e7 = 1 if l % 7 in (1, 3, 5) else -1
    if leg(10, l) == -1:
        sw = l % 5 in (2, 3)
        for X in ('f0', 'f1', 'psi0', 'psi1'):
            tg = X[:-1] + ('1' if X.endswith('0') else '0') if sw else X
            P[(X, tg)] = (-1 if (sw and X in ('f1', 'psi1')) else 1) * e5
    if leg(5, l) == -1:
        P[('F0', 'F1')] = e5
        P[('chi0', 'chi1')] = e5
    if leg(7, l) == -1:
        for X, Y in G7[min(l % 7, 7 - l % 7)].items():
            P[(X, Y)] = (-1 if (X, Y) in (('G1', 'G2'), ('G2', 'G1')) else 1) * e7
    return P


LANES = []
for P in PR:
    mm = np.fromfile(f'{DIR}/ser_{P}.bin', dtype=np.uint32).reshape(23, N + 1).astype(np.int64)
    E = mm[0]
    Q = {nm: mm[1 + i] for i, nm in enumerate(NAMES)}
    PK = {nm: (mm[12 + i] + CONST.get(nm, 0) * E) % P for i, nm in enumerate(NAMES)}        # the piece with the constant of its form
    QK = {nm: (Q[nm] - CONST.get(nm, 0) * E) % P for nm in NAMES}                           # the series with its constant taken off
    LANES.append(dict(P=P, E=E, Q=Q, PK=PK, QK=QK))

# oracle: Q:f0 and Q:f1 against the double sums (an independent formula), every coefficient
for nm, lin, fac in (('f0', 1, lambda n: 4 * n + 2), ('f1', 3, lambda n: 2 * n + 1)):
    out = np.zeros(N + 1, dtype=np.int64)
    n = 0
    while (3 * n * n + lin * n) // 2 <= N:
        j = np.arange(-n, n + 1)
        e = n * (5 * n + lin) // 2 - j * j
        sg = np.where(j % 2 == 0, 1, -1)
        k = e <= N
        np.add.at(out, e[k], sg[k])
        k2 = e + fac(n) <= N
        np.subtract.at(out, e[k2] + fac(n), sg[k2])
        n += 1
    say(f"oracle: Q:{nm} from the C program against the double sum, {N + 1} coefficients, lanes that differ anywhere: {sum(1 for L in LANES if np.any((L['Q'][nm] - out) % L['P']))} of 2")


def law(key_s, key_t, F, G, l, r, t, sign):
    """(terms, nonzero in lane 1, first failing n over both lanes or None)."""
    m = l * l
    n = np.arange((N - r) // m + 1)
    j = n + t
    k = j <= N
    n, j = n[k], j[k]
    fail, nz = None, 0
    for i, L in enumerate(LANES):
        a = L[key_s][F][m * n + r]
        b = L[key_t][G][j]
        bad = np.nonzero((a - sign * b) % L['P'])[0]
        if len(bad) and (fail is None or bad[0] < fail):
            fail = int(bad[0])
        if i == 0:
            nz = int(np.count_nonzero(a))
    return len(n), nz, fail


PRIMES = [p for p in range(5, 338) if all(p % d for d in range(2, isqrt(p) + 1))]
say(f"window q^{N}, lanes {PR[0]} and {PR[1]}, primes 5 to 337: {len(PRIMES)} primes")
say('')
say('1. THE LAWS THE REGISTER PREDICTS, WHOLE SERIES (control)')
whole, apart = {}, {}
fails = []
for l in PRIMES:
    for (F, G), sg in predicted(l).items():
        r, t = rt(F, G, l)
        a = law('Q', 'Q', F, G, l, r, t, sg)
        b = law('PK', 'PK', F, G, l, r, t, sg)
        fam = FAMILY[F]
        whole.setdefault(fam, [0, 0])
        whole[fam][0] += a[2] is None
        whole[fam][1] += 1
        if a[2] is not None:
            fails.append((l, F, G, a))
        apart.setdefault((l, fam), []).append((b[2] is None, a[0], a[1], b[2]))
say('   ' + ';  '.join(f"family {fam}: {v[0]} of {v[1]} hold on every term in both lanes" for fam, v in sorted(whole.items())))
say(f"   laws that fail somewhere: {[(l, F, G, 'first failing n = %d of %d terms' % (a[2], a[0])) for l, F, G, a in fails] if fails else 'none'}")
say('')
say('2. THE SAME LAWS ON THE PIECE FROM THE ONE SERIES (with the constant of its form); the product part obeys a law exactly when the piece does')
rows = {}
for (l, fam), v in sorted(apart.items()):
    n_ok = sum(1 for x in v if x[0])
    rows.setdefault(fam, []).append((l, n_ok, len(v), v[0][1], min(x[2] for x in v)))
for fam in 'ABG':
    ap = [l for l, k, n, *_ in rows[fam] if k == n]
    tg = [l for l, k, n, *_ in rows[fam] if k == 0]
    mixed = [(l, k, n) for l, k, n, *_ in rows[fam] if 0 < k < n]
    say(f"   family {fam}: {len(rows[fam])} primes carry it")
    say(f"      every law closes apart ({len(ap)}): {ap}")
    say(f"      no law closes apart ({len(tg)}): {tg}")
    say(f"      some do ({len(mixed)}): {mixed}")
    rule = {'A': lambda l: l % 8 in (5, 7), 'G': lambda l: l % 4 == 3}.get(fam)
    if rule:
        new = [l for l, *_ in rows[fam] if l > 17]
        good = [l for l in new if (l in ap) == rule(l) and not any(l == m[0] for m in mixed)]
        say(f"      Claude's reading ({'l = 5 or 7 mod 8' if fam == 'A' else 'l = 3 mod 4'}), made from l <= 17: agrees at {len(good)} of {len(new)} primes above 17; misses {[l for l in new if l not in good]}")
        say(f"      fewest terms at a prime above 17: {min(x[3] for x in rows[fam] if x[0] > 17)}; fewest nonzero: {min(x[4] for x in rows[fam] if x[0] > 17)}")
# family B: which quadratic character separates apart from together?
apB = [l for l, k, n, *_ in rows['B'] if k == n]
tgB = [l for l, k, n, *_ in rows['B'] if k == 0]


def fundamental(lim):
    out = []
    for d in range(-lim, lim + 1):
        if d in (0, 1):
            continue
        def sqfree(x):
            x = abs(x)
            return all(x % (p * p) for p in range(2, isqrt(x) + 1))
        if d % 4 == 1 and sqfree(d):
            out.append(d)
        elif d % 4 == 0 and (d // 4) % 4 in (2, 3) and sqfree(d // 4):
            out.append(d)
    return out


FD = fundamental(120)
sep = []
for d in FD:
    va = {leg(d, l) for l in apB}
    vt = {leg(d, l) for l in tgB}
    if len(va) == 1 and len(vt) == 1 and va != vt and 0 not in va | vt:
        sep.append((d, 'apart when (d/l) = %+d' % next(iter(va))))
say(f"   family B, fundamental discriminants |d| <= 120 tried: {len(FD)}; those that separate the {len(apB)} apart primes from the {len(tgB)} together primes exactly: {sep if sep else 'none'}")
say(f"      by residue of l: apart {sorted({l % 40 for l in apB})} mod 40;  together {sorted({l % 40 for l in tgB})} mod 40")
say(f"      a coin would separate {len(apB) + len(tgB)} primes exactly with one of {len(FD)} characters about {len(FD)} x 2 / 2^{len(apB) + len(tgB)} times")
say('')
say('3. THE PAIR THE REGISTER DOES NOT LIST: Q:F1(l^2 n + r) = -eps5(l) (Q:F0(n) - (q;q)(n)),  Q:chi1(l^2 n + r) = -eps5(l) (Q:chi0(n) - 2 (q;q)(n)),  r = (l^2 - 19)/30')
tot = [0, 0]
ctl = 0
minnz = None
lines = []
for l in PRIMES:
    if leg(5, l) != -1:
        continue
    e5 = 1 if l % 5 in (1, 2) else -1
    row = []
    for F, G in (('F1', 'F0'), ('chi1', 'chi0')):
        r, t = rt(F, G, l)
        g = law('Q', 'QK', F, G, l, r, t, -e5)
        c1 = law('Q', 'QK', F, G, l, r, t, e5)
        c2 = law('Q', 'Q', F, G, l, r, t, -e5)
        c3 = law('Q', 'Q', F, G, l, r, t, e5)
        tot[0] += g[2] is None
        tot[1] += 1
        ctl += sum(1 for c in (c1, c2, c3) if c[2] is None)
        minnz = g[1] if minnz is None else min(minnz, g[1])
        row.append(f"{F}->{G} {'holds' if g[2] is None else 'FAILS at n = %d' % g[2]} ({g[0]} terms, {g[1]} nonzero)")
    lines.append(f"   l = {l:>3} (r = {(l * l - 19) // 30}, sign {'+' if -e5 > 0 else '-'}): " + ';  '.join(row))
for x in lines:
    say(x)
say(f"   holds at {tot[0]} of {tot[1]} (prime, pair) cases, both lanes, every term; fewest nonzero terms in a case: {minnz}")
say(f"   controls (other sign; constant left on the target; both) that hold: {ctl} of {3 * tot[1]}")
open(f'{DIR}/laws_long_window_log.txt', 'w').write('\n'.join(LOG) + '\n')
