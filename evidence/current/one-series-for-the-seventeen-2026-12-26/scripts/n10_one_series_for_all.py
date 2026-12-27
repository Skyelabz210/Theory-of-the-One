#!/usr/bin/env python3
"""n10_one_series_for_all.py -- does one two-variable series give all seventeen, and what does that say about the laws register?

Run:  python3 -I n10_one_series_for_all.py app_conversions.json app_inputs_exact.json out.json

The one series (the rank series already in the repository's radial review, and its second form):
    R(w; q) = sum_{n>=0} q^(n^2) / prod_{j=1..n} (1 - w q^j)(1 - q^j / w)
    g(x; q) = sum_{n>=0} q^(n(n+1)) / prod_{j=0..n} (1 - x q^j) prod_{j=1..n+1} (1 - q^j / x)        R(w; q) = (1 - w)(1 + w g(w; q))
    U(w; q) = sum_{n>=0} q^(n+1) prod_{j=1..n} (1 - w q^j)(1 - q^j / w)        (the sum that stops at a root)
Everything here is exact: integers for coefficients, rational coefficients in the field of a root. No floating point.
What other sessions already hold is not redone: R at w = -1, i, e^(i pi/3) against f, phi, chi; the rank modulo 7 against
the order-7 series; the chi0 and chi1 relations to q^2000; the closure laws of the register at l = 5, 7, 11, 13.
"""
import importlib.util, sys, json, time
from fractions import Fraction as Fr
from math import gcd

import os as _os0
# edited at assembly (27 Dec 2026): the folder of this file, where mt_fields.py sits (was the work machine's /home/claude/ram/work)
sys.path.insert(0, _os0.path.dirname(_os0.path.abspath(__file__)))
from mt_fields import Field, show, at_root

LOG = []
T0 = time.time()


def say(s=''):
    print(s, flush=True)
    LOG.append(s)


# ------------------------------------------------------------------ integer power series, built term by term
def apply(T, ops, D, lo):
    for op, j in ops:
        if op == 's':
            if lo + j > D:
                return D + 1
            if j:
                T[:] = [0] * j + T[:D + 1 - j]
            lo += j
        elif op == '/-':
            for t in range(lo + j, D + 1):
                T[t] += T[t - j]
        elif op == '/+':
            for t in range(lo + j, D + 1):
                T[t] -= T[t - j]
        elif op == '*-':
            for t in range(D, lo + j - 1, -1):
                T[t] -= T[t - j]
        elif op == '*+':
            for t in range(D, lo + j - 1, -1):
                T[t] += T[t - j]
        elif op == '/c':                      # divide by 1 - q^j + q^(2j)
            for t in range(lo + j, D + 1):
                T[t] += T[t - j] - (T[t - 2 * j] if t - 2 * j >= lo else 0)
    return lo


# name: (first index, operations that make the first term from 1, operations that make term n from term n - 1)
SPEC = {
    'f':    (0, [], lambda n: [('s', 2 * n - 1), ('/+', n), ('/+', n)]),
    'phi':  (0, [], lambda n: [('s', 2 * n - 1), ('/+', 2 * n)]),
    'psi':  (1, [('s', 1), ('/-', 1)], lambda n: [('s', 2 * n - 1), ('/-', 2 * n - 1)]),
    'chi':  (0, [], lambda n: [('s', 2 * n - 1), ('/c', n)]),
    'f0':   (0, [], lambda n: [('s', 2 * n - 1), ('/+', n)]),
    'phi0': (0, [], lambda n: [('s', 2 * n - 1), ('*+', 2 * n - 1)]),
    'psi0': (0, [('s', 1)], lambda n: [('s', n + 1), ('*+', n)]),
    'chi0': (0, [], lambda n: [('s', 1), ('*-', n), ('/-', 2 * n - 1), ('/-', 2 * n)]),
    'F0':   (0, [], lambda n: [('s', 4 * n - 2), ('/-', 2 * n - 1)]),
    'f1':   (0, [], lambda n: [('s', 2 * n), ('/+', n)]),
    'phi1': (0, [('s', 1)], lambda n: [('s', 2 * n + 1), ('*+', 2 * n - 1)]),
    'psi1': (0, [], lambda n: [('s', n), ('*+', n)]),
    'chi1': (0, [('/-', 1)], lambda n: [('s', 1), ('*-', n), ('/-', 2 * n), ('/-', 2 * n + 1)]),
    'F1':   (0, [('/-', 1)], lambda n: [('s', 4 * n), ('/-', 2 * n + 1)]),
    'G0':   (0, [], lambda n: [('s', 2 * n - 1), ('*-', n), ('/-', 2 * n - 1), ('/-', 2 * n)]),
    'G1':   (1, [('s', 1), ('/-', 1)], lambda n: [('s', 2 * n - 1), ('*-', n - 1), ('/-', 2 * n - 2), ('/-', 2 * n - 1)]),
    'G2':   (0, [('/-', 1)], lambda n: [('s', 2 * n), ('*-', n), ('/-', 2 * n), ('/-', 2 * n + 1)]),
}
ORDER3, ORDER5, ORDER7 = ['f', 'phi', 'psi', 'chi'], ['f0', 'f1', 'F0', 'F1', 'phi0', 'phi1', 'psi0', 'psi1', 'chi0', 'chi1'], ['G0', 'G1', 'G2']


def series(name, D):
    start, t0, step = SPEC[name]
    T = [0] * (D + 1)
    T[0] = 1
    lo = apply(T, t0, D, 0)
    tot = [0] * (D + 1)
    n = start
    while lo <= D:
        for t in range(lo, D + 1):
            tot[t] += T[t]
        n += 1
        lo = apply(T, step(n), D, lo)
    return tot


def gser(a, m, D):
    """g(q^a; q^m) = sum q^(m n (n+1)) / prod_{j=0..n} (1 - q^(mj+a))(1 - q^(mj+m-a)),  0 < a < m."""
    T = [0] * (D + 1)
    T[0] = 1
    lo = apply(T, [('/-', a), ('/-', m - a)], D, 0)
    tot = [0] * (D + 1)
    n = 0
    while lo <= D:
        for t in range(lo, D + 1):
            tot[t] += T[t]
        n += 1
        lo = apply(T, [('s', 2 * m * n), ('/-', m * n + a), ('/-', m * n + m - a)], D, lo)
    return tot


def gminus(D):
    """2 g(-1; q) = sum q^(n(n+1)) / ((-q;q)_n (-q;q)_(n+1)), an integer series."""
    T = [0] * (D + 1)
    T[0] = 1
    lo = apply(T, [('/+', 1)], D, 0)
    tot = [0] * (D + 1)
    n = 0
    while lo <= D:
        for t in range(lo, D + 1):
            tot[t] += T[t]
        n += 1
        lo = apply(T, [('s', 2 * n), ('/+', n), ('/+', n + 1)], D, lo)
    return tot


def pent(D):
    out, k = [(0, 1)], 1
    while k * (3 * k - 1) // 2 <= D:
        s = -1 if k % 2 else 1
        out.append((k * (3 * k - 1) // 2, s))
        if k * (3 * k + 1) // 2 <= D:
            out.append((k * (3 * k + 1) // 2, s))
        k += 1
    return out


def qtimes(A, D):
    """(q;q)_infinity times A: the register's Q:X."""
    out = [0] * (D + 1)
    for e, s in pent(D):
        if s == 1:
            for n in range(e, D + 1):
                out[n] += A[n - e]
        else:
            for n in range(e, D + 1):
                out[n] -= A[n - e]
    return out


def smul(A, B, D):
    out = [0] * (D + 1)
    for i, x in enumerate(A):
        if x:
            for j in range(0, D + 1 - i):
                if B[j]:
                    out[i + j] += x * B[j]
    return out


def alt(A):
    return [(-a if n % 2 else a) for n, a in enumerate(A)]


def shifted(A, s, c=1):
    return [0] * s + [c * x for x in A[:len(A) - s]]


# ------------------------------------------------------------------ 1. the two forms of the one series, in two variables
def two_variable(D2):
    off = D2 + 2
    W = 2 * off + 1
    zero = lambda: [[0] * W for _ in range(D2 + 1)]

    def dw(c, j, lo):                         # divide by 1 - w q^j
        for t in range(lo + j, D2 + 1):
            s, d = c[t - j], c[t]
            for m in range(1, W):
                d[m] += s[m - 1]

    def dwi(c, j, lo):                        # divide by 1 - q^j / w
        for t in range(lo + j, D2 + 1):
            s, d = c[t - j], c[t]
            for m in range(W - 1):
                d[m] += s[m + 1]
    A, B = zero(), zero()
    n = 0
    while n * n <= D2:
        c = zero()
        c[n * n][off] = 1
        for j in range(1, n + 1):
            dw(c, j, n * n)
            dwi(c, j, n * n)
        for t in range(D2 + 1):
            for m in range(W):
                A[t][m] += c[t][m]
        n += 1
    B[0][off] += 1
    B[0][off + 1] -= 1
    n = 0
    while n * (n + 1) <= D2:
        c = zero()
        c[n * (n + 1)][off + 1] = 1
        for j in range(1, n + 1):
            dw(c, j, n * (n + 1))
        for j in range(1, n + 2):
            dwi(c, j, n * (n + 1))
        for t in range(D2 + 1):
            for m in range(W):
                B[t][m] += c[t][m]
        n += 1
    nonzero = sum(1 for t in range(D2 + 1) for m in range(W) if A[t][m])
    diff = sum(1 for t in range(D2 + 1) for m in range(W) if A[t][m] != B[t][m])
    return nonzero, diff


say('1. THE TWO FORMS OF THE ONE SERIES, AS SERIES IN q WHOSE COEFFICIENTS ARE POLYNOMIALS IN w AND 1/w')
D2 = 80
nz, df = two_variable(D2)
say(f"   R(w; q) against (1 - w)(1 + w g(w; q)), every power of q up to {D2} and every power of w: {nz} nonzero coefficients compared, {df} differ")

# ------------------------------------------------------------------ 2. the seventeen from the one series
DI = 200
SER = {nm: series(nm, DI) for nm in SPEC}
DIVS = {n: [d for d in range(1, n + 1) if n % d == 0] for n in range(1, DI + 1)}


def as_product(S, maxT=40):
    """Is S = lead * q^e0 * prod (1 - q^n)^(e_n) with integer e_n that repeat with a period? Returns the reading or None."""
    e0 = next((i for i, x in enumerate(S) if x), None)
    if e0 is None:
        return 'zero'
    if e0 > 8:
        return None
    L = S[e0]
    P = S[e0:]
    if any(x % L for x in P):
        return None
    P = [x // L for x in P]
    nmax = len(P) - 1
    b, e = [0] * (nmax + 1), [0] * (nmax + 1)
    for n in range(1, nmax + 1):
        v = n * P[n] - sum(b[k] * P[n - k] for k in range(1, n))
        b[n] = v
        t = -v - sum(d * e[d] for d in DIVS[n] if d < n)
        if t % n:
            return None
        e[n] = t // n
        if abs(e[n]) > 8:
            return None
    for T in range(1, maxT + 1):
        if nmax >= 3 * T and all(e[i] == e[i + T] for i in range(1, nmax - T + 1)):
            return dict(lead=L, e0=e0, period=T, exps=e[1:T + 1], checked_to=nmax)
    return None


GS = {(a, m): gser(a, m, DI) for (a, m) in ((1, 4), (1, 5), (2, 5), (1, 10), (2, 10), (3, 10), (4, 10), (1, 7), (2, 7), (3, 7))}


def find_forms(name, pairs):
    hits = []
    for lab, S0 in (('q', SER[name]), ('-q', alt(SER[name]))):
        for (a, m) in pairs:
            G = GS[(a, m)]
            for s in range(0, 5):
                for c in (1, -1, 2, -2, 3, -3):
                    for k in (0, 1, 2, -1):
                        S = S0[:]
                        S[0] -= k
                        for n in range(s, DI + 1):
                            S[n] -= c * G[n - s]
                        pr = as_product(S)
                        if pr:
                            hits.append(dict(arg=lab, c=c, s=s, a=a, m=m, k=k, rem=pr))
    return hits


def fmt_form(name, h):
    x = f"{name}({h['arg']})"
    g = f"{'' if abs(h['c']) == 1 else abs(h['c'])}{'q^%d ' % h['s'] if h['s'] > 1 else ('q ' if h['s'] == 1 else '')}g(q^{h['a']}; q^{h['m']})"
    out = f"{x} = {h['k'] if h['k'] else ''}{' + ' if h['k'] and h['c'] > 0 else (' - ' if h['c'] < 0 else '')}{g}"
    r = h['rem']
    if r == 'zero':
        return out + '      (nothing left over)'
    return out + f"  {'+' if r['lead'] > 0 else '-'} {'' if abs(r['lead']) == 1 else abs(r['lead'])}{'q^%d ' % r['e0'] if r['e0'] > 1 else ('q ' if r['e0'] == 1 else '')}prod (1 - q^n)^e(n),  e repeats with period {r['period']}: {r['exps']}"


say('')
say(f'2. THE SEVENTEEN FROM THE ONE SERIES (integer coefficients, every power of q up to {DI})')
say('   order 3')
H = gminus(DI)
say(f"   f(q) = 2 - 2 g(-1; q): coefficients that differ: {sum(1 for n in range(DI + 1) if SER['f'][n] != (2 if n == 0 else 0) - H[n])} of {DI + 1}")
say(f"   psi(q) = q g(q; q^4): coefficients that differ: {sum(1 for n in range(DI + 1) if SER['psi'][n] != ([0] + GS[(1, 4)])[n])} of {DI + 1}")
say('   phi(q) = R(i; q) and chi(q) = R(e^(i pi/3); q) hold factor by factor: (1 - i q^j)(1 + i q^j) = 1 + q^(2j), and (1 - w q^j)(1 - q^j/w) = 1 - q^j + q^(2j) when w + 1/w = 1')
# the relations of the 1920 letter that tie phi, psi, chi to f by a product (so w = -1 alone reaches all four)
th4 = [0] * (DI + 1)
n = 0
while n * n <= DI:
    th4[n * n] = 1 if n == 0 else (2 if n % 2 == 0 else -2)
    n += 1
inv_m = [0] * (DI + 1)
inv_m[0] = 1
for j in range(1, DI + 1):
    apply(inv_m, [('/+', j)], DI, 0)
B1 = smul(th4, inv_m, DI)                    # theta4(q) / (-q;q)_infinity
th43 = [0] * (DI + 1)
n = 0
while 3 * n * n <= DI:
    th43[3 * n * n] = 1 if n == 0 else (2 if n % 2 == 0 else -2)
    n += 1
part = [0] * (DI + 1)
part[0] = 1
for j in range(1, DI + 1):
    apply(part, [('/-', j)], DI, 0)
B3 = smul(smul(th43, th43, DI), part, DI)   # theta4(q^3)^2 / (q;q)_infinity
r1 = sum(1 for n in range(DI + 1) if 2 * alt(SER['phi'])[n] - SER['f'][n] != B1[n])
r2 = sum(1 for n in range(DI + 1) if SER['f'][n] + 4 * alt(SER['psi'])[n] != B1[n])
r3 = sum(1 for n in range(DI + 1) if 4 * SER['chi'][n] - SER['f'][n] != 3 * B3[n])
say(f"   2 phi(-q) - f(q) = theta4(q)/(-q;q): {r1} differ;  f(q) + 4 psi(-q) = the same product: {r2} differ;  4 chi(q) - f(q) = 3 theta4(q^3)^2/(q;q): {r3} differ")
FORMS = {'f': dict(arg='q', c=-2, s=0, a=0, m=1, k=2, rem='zero'), 'psi': dict(arg='q', c=1, s=1, a=1, m=4, k=0, rem='zero')}
ALLHITS = {}
for grp, names, pairs in (('order 5', ORDER5, [(1, 5), (2, 5), (1, 10), (2, 10), (3, 10), (4, 10)]), ('order 7', ORDER7, [(1, 7), (2, 7), (3, 7)])):
    say(f'   {grp}: search over c in +-1, +-2, +-3; shift q^0..q^4; constant -1..2; argument q or -q; what is left over must be one product whose exponents repeat')
    for nm in names:
        hits = find_forms(nm, pairs)
        ALLHITS[nm] = hits
        if not hits:
            say(f'   {nm}: no form of this shape found')
            continue
        hits.sort(key=lambda h: (h['arg'] != 'q', abs(h['c']), h['s']))
        FORMS[nm] = hits[0]
        say('   ' + fmt_form(nm, hits[0]) + (f"      [{len(hits)} forms found]" if len(hits) > 1 else ''))
        for h in hits[1:]:
            say('        also: ' + fmt_form(nm, h))
got = [nm for nm in ORDER3 + ORDER5 + ORDER7 if nm in FORMS or nm in ('phi', 'chi')]
say(f"   reached from the one series: {len(got)} of 17  (f, phi, chi by setting w; psi and the order-5 and order-7 series by setting x to a power of q)")

# ------------------------------------------------------------------ 3. the register's offsets and pairs from the index of the one series
say('')
say('3. THE REGISTER AGAINST THE INDEX (s, a, m) OF THE ONE SERIES:  X = constant + c q^s g(q^a; q^m) + product')
REG_OFF = {'f': Fr(-1, 24), 'psi': Fr(-1, 24), 'f0': Fr(-1, 60), 'psi0': Fr(-1, 60), 'f1': Fr(11, 60), 'psi1': Fr(11, 60), 'F0': Fr(-1, 120), 'chi0': Fr(-1, 120),
           'phi0': Fr(-1, 120), 'F1': Fr(71, 120), 'chi1': Fr(71, 120), 'phi1': Fr(-49, 120), 'G0': Fr(-1, 168), 'G1': Fr(-25, 168), 'G2': Fr(47, 168)}
say('   offset of X in the register (law L1, column "offset of X itself")  against  3a(m - a)/(2m) - m/24 - s')
ok = 0
for nm, off in REG_OFF.items():
    h = FORMS.get(nm)
    if not h:
        say(f'   {nm:<5} no form')
        continue
    pred = Fr(3 * h['a'] * (h['m'] - h['a']), 2 * h['m']) - Fr(h['m'], 24) - h['s']
    ok += pred == off
    say(f"   {nm:<5} s = {h['s']}, a = {h['a']}, m = {h['m']:>2}:  formula {str(pred):>8}   register {str(off):>8}   {'equal' if pred == off else 'DIFFERENT'}")
say(f'   equal: {ok} of {len(REG_OFF)}   (the formula was read off the three order-7 rows; the other {len(REG_OFF) - 3} rows test it)')


def cls(nm):
    h = FORMS[nm]
    fr = Fr(h['a'], h['m'])
    p = fr.denominator
    c = fr.numerator % p
    return p, min(c, p - c)


say('   pairs (laws L5, L6, C2): source at l^2 n + r, target at n + t.  Rule from the one series: class of source = +- l times class of target, where class = a/m')
REGPAIRS = []
for l5 in (1, 2, 3, 4):
    swap = l5 in (2, 3)
    for X in ('f', 'psi'):
        for i in '01':
            REGPAIRS.append((5, l5, X + i, X + (('1' if i == '0' else '0') if swap else i)))
    if swap:
        REGPAIRS += [(5, l5, 'F0', 'F1'), (5, l5, 'chi0', 'chi1'), (5, l5, 'phi0', 'phi1'), (5, l5, 'phi1', 'phi0')]
G7 = {1: {'G0': 'G0', 'G1': 'G1', 'G2': 'G2'}, 2: {'G0': 'G2', 'G1': 'G0', 'G2': 'G1'}, 3: {'G0': 'G1', 'G1': 'G2', 'G2': 'G0'}}
for l7 in range(1, 7):
    for s_, t_ in G7[min(l7, 7 - l7)].items():
        REGPAIRS.append((7, l7, s_, t_))
good = 0
for p, lr, s_, t_ in REGPAIRS:
    (ps, cs), (pt, ctg) = cls(s_), cls(t_)
    good += ps == p and pt == p and (cs - lr * ctg) % p in (0,) or (ps == p and pt == p and (cs + lr * ctg) % p == 0)
say(f'   register pairs that obey the rule: {good} of {len(REGPAIRS)}')
say('   classes: ' + ', '.join(f"{nm} {cls(nm)[1]}/{cls(nm)[0]}" for nm in ORDER5 + ORDER7 if nm in FORMS))
extra = [(s_, t_) for s_, t_ in (('F1', 'F0'), ('chi1', 'chi0')) if (cls(s_)[1] - 2 * cls(t_)[1]) % 5 in (0,) or (cls(s_)[1] + 2 * cls(t_)[1]) % 5 == 0]
say(f'   pairs the rule allows at l = +-2 mod 5 that the register does not list: {extra}   (tested in part 6)')

# ------------------------------------------------------------------ 4. the rank read on lane 5 against order 5
def rank_mod(p, D):
    tot = [[0] * p for _ in range(D + 1)]
    n = 0
    while n * n <= D:
        c = [[0] * p for _ in range(D + 1)]
        c[n * n][0] = 1
        lo = n * n
        for j in range(1, n + 1):
            for t in range(lo + j, D + 1):
                s, d = c[t - j], c[t]
                for r in range(p):
                    d[r] += s[r - 1]
            for t in range(lo + j, D + 1):
                s, d = c[t - j], c[t]
                for r in range(p):
                    d[r] += s[(r + 1) % p]
        for t in range(lo, D + 1):
            for r in range(p):
                tot[t][r] += c[t][r]
        n += 1
    return tot


say('')
say('4. THE RANK READ ON LANE 5 (number of partitions of n whose rank is r modulo 5), AGAINST ORDER 5')
K5 = 39
N5 = rank_mod(5, 5 * K5 + 4)
assert all(sum(N5[n]) == part[n] for n in range(5 * K5 + 5))
c0, c1 = SER['chi0'], SER['chi1']
a1 = [N5[5 * n][1] - N5[5 * n][0] for n in range(K5 + 1)]
a2 = [2 * N5[5 * n + 3][2] - N5[5 * n + 3][1] - N5[5 * n + 3][0] for n in range(K5 + 1)]
say(f"   N(1,5,5n) - N(0,5,5n) against chi0(n): n = 1..{K5}: {sum(1 for n in range(1, K5 + 1) if a1[n] != c0[n])} differ; at n = 0 the left side is {a1[0]} and chi0(0) is {c0[0]}  (so the series on the left is chi0 - 2)")
say(f"   2 N(2,5,5n+3) - N(1,5,5n+3) - N(0,5,5n+3) against chi1(n): n = 0..{K5}: {sum(1 for n in range(K5 + 1) if a2[n] != c1[n])} differ")
say('   scan: c0 N(0,5,5n+s) + c1 N(1,5,5n+s) + c2 N(2,5,5n+s) for the six combinations with c0 + c1 + c2 = 0 and |c| <= 2, s in 0..4, against + or - each order-5 series with shift -1, 0, +1:')
found5 = []
for s_ in range(5):
    for cc in ((1, -1, 0), (1, 0, -1), (0, 1, -1), (2, -1, -1), (-1, 2, -1), (-1, -1, 2)):
        Dn = [sum(cc[i] * N5[5 * n + s_][i] for i in range(3)) for n in range(K5 + 1)]
        if not any(Dn[1:K5]):
            found5.append(f"({cc[0]:+d},{cc[1]:+d},{cc[2]:+d}) on 5n+{s_}: 0 at every n >= 1")
            continue
        for nm in ORDER5:
            for sh in (-1, 0, 1):
                for sg in (1, -1):
                    if all(Dn[n] == sg * SER[nm][n + sh] for n in range(1, K5)):
                        at0 = Dn[0] == sg * SER[nm][sh] if sh >= 0 else True
                        found5.append(f"({cc[0]:+d},{cc[1]:+d},{cc[2]:+d}) on 5n+{s_} = {'+' if sg > 0 else '-'}{nm}(n{'%+d' % sh if sh else ''}) for n = 1..{K5 - 1}{'' if at0 else ' (not at n = 0: left ' + str(Dn[0]) + ', right ' + str(sg * SER[nm][sh]) + ')'}")
for x in found5:
    say('      ' + x)
if not found5:
    say('      none')

# ------------------------------------------------------------------ 5. chi0, chi1 by the relation (node D2 of the register); the C run is in the cell
say('')
say('5. chi0 AND chi1 FROM THE OTHER SERIES (node D2). Checked to q^2000 in the session of 19 December; here only as the starting point of the two-lane run')
d1 = sum(1 for n in range(DI + 1) if c0[n] != 2 * SER['F0'][n] - alt(SER['phi0'])[n])
d2 = sum(1 for n in range(DI) if c1[n] != 2 * SER['F1'][n] + alt(SER['phi1'])[n + 1])
say(f"   chi0(q) = 2 F0(q) - phi0(-q): {d1} differ up to q^{DI};   chi1(q) = 2 F1(q) + phi1(-q)/q: {d2} differ up to q^{DI - 1}")
say('   the argument of phi changes to -q, which is why no relation at one argument was found among the Q: series (the register says so under D2)')

# ------------------------------------------------------------------ 6. the closure laws: the whole series, the piece from the one series, what is left
say('')
DB = 12000
say(f'6. THE CLOSURE LAWS OF THE REGISTER, ON THE WHOLE SERIES AND ON ITS TWO PARTS (exact integers to q^{DB}; chi0 and chi1 built by the relation of part 5)')
t6 = time.time()
BIG = {nm: series(nm, DB) for nm in ORDER5 + ORDER7 if nm not in ('phi0', 'phi1', 'chi0', 'chi1')}
ph0, ph1 = alt(series('phi0', DB)), alt(series('phi1', DB + 1))
BIG['chi0'] = [2 * BIG['F0'][n] - ph0[n] for n in range(DB + 1)]
BIG['chi1'] = [2 * BIG['F1'][n] + ph1[n + 1] for n in range(DB + 1)]
E = qtimes([1] + [0] * DB, DB)
QF = {nm: qtimes(BIG[nm], DB) for nm in BIG}
PIECE, REST, PIECEK, RESTK = {}, {}, {}, {}
for nm in BIG:
    h = FORMS.get(nm)
    if h and h['arg'] == 'q':
        PIECE[nm] = qtimes(shifted(gser(h['a'], h['m'], DB), h['s'], h['c']), DB)
        REST[nm] = [x - y for x, y in zip(QF[nm], PIECE[nm])]
        PIECEK[nm] = [x + h['k'] * e for x, e in zip(PIECE[nm], E)]
        RESTK[nm] = [x - h['k'] * e for x, e in zip(REST[nm], E)]
say(f"   series built in {time.time() - t6:.0f} s; pieces for: {sorted(PIECE)}; constants of the forms: " + ', '.join(f"{nm} {FORMS[nm]['k']}" for nm in sorted(PIECE) if FORMS[nm]['k']))
DOFF = {'f0': Fr(1, 40), 'psi0': Fr(1, 40), 'f1': Fr(9, 40), 'psi1': Fr(9, 40), 'F0': Fr(1, 30), 'chi0': Fr(1, 30), 'F1': Fr(19, 30), 'chi1': Fr(19, 30),
        'G0': Fr(1, 28), 'G1': Fr(-3, 28), 'G2': Fr(9, 28)}
FAMILY = {'f0': 'A', 'f1': 'A', 'psi0': 'A', 'psi1': 'A', 'F0': 'B', 'F1': 'B', 'chi0': 'B', 'chi1': 'B', 'G0': 'G', 'G1': 'G', 'G2': 'G'}


def leg(a, l):
    a %= l
    if a == 0:
        return 0
    x, y, t = a, l, 1                         # Jacobi symbol by reciprocity, no powering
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


def run_law(S, Tg, l, r, t, sign, sub=None, k=0):
    m, n, terms, nzc, fail = l * l, 0, 0, 0, None
    while m * n + r <= DB and n + t <= DB:
        a_ = S[m * n + r]
        b_ = sign * (Tg[n + t] - (k * sub[n + t] if sub else 0))
        terms += 1
        nzc += a_ != 0
        if a_ != b_ and fail is None:
            fail = n
        n += 1
    return terms, nzc, fail


PRIMES = (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
tot = dict(full=[0, 0], piece=[0, 0], piecek=[0, 0])
apart = {}
say('   columns: whole series | the piece c q^s g alone | the piece with the constant of its form (the product part is then what is left)')
for l in PRIMES:
    for (F, G), sg in sorted(predicted(l).items(), key=lambda z: (FAMILY[z[0][0]], z[0])):
        r, t = rt(F, G, l)
        a_ = run_law(QF[F], QF[G], l, r, t, sg)
        b_ = run_law(PIECE[F], PIECE[G], l, r, t, sg)
        c_ = run_law(PIECEK[F], PIECEK[G], l, r, t, sg)
        d_ = run_law(RESTK[F], RESTK[G], l, r, t, sg)
        assert (c_[2] is None) == (d_[2] is None) or a_[2] is not None
        for key, v in (('full', a_), ('piece', b_), ('piecek', c_)):
            tot[key][0] += v[2] is None
            tot[key][1] += 1
        apart.setdefault((l, FAMILY[F]), []).append(c_[2] is None)
        w = lambda v: 'holds' if v[2] is None else f'fails at n = {v[2]}'
        say(f"   l = {l:>2} {FAMILY[F]}  Q:{F}({l * l}n + {r}) = {'+' if sg > 0 else '-'}Q:{G}(n{' + 1' if t else ''}), {a_[0]} terms, {a_[1]} nonzero:  {w(a_)} | {w(b_)} | {w(c_)}")
say(f"   whole series: {tot['full'][0]} of {tot['full'][1]} laws hold on every term;  piece alone: {tot['piece'][0]} of {tot['piece'][1]};  piece with its constant: {tot['piecek'][0]} of {tot['piecek'][1]}")
say('   when do the piece and the product part each obey the law by themselves? (every law of the family at that prime, piece with its constant)')
say("   Claude's reading, made from l <= 17 before the larger primes were run: family A when l = 5 or 7 mod 8; family G when l = 3 mod 4; family B: no reading")
agree = {'A': [0, 0], 'G': [0, 0]}
for (l, fam), v in sorted(apart.items()):
    obs = all(v)
    rule = (l % 8 in (5, 7)) if fam == 'A' else ((l % 4 == 3) if fam == 'G' else None)
    if rule is not None and l > 17:
        agree[fam][0] += obs == rule
        agree[fam][1] += 1
    say(f"      l = {l:>2} family {fam}: {sum(v)} of {len(v)} laws close apart{'' if rule is None else ';  reading says ' + ('apart' if rule else 'together only') + ('' if obs == rule or (not obs and not rule) else '  <- differs') + ('' if l <= 17 else '  (new prime)')}")
say(f"      new primes (l > 17) that agree with the reading: family A {agree['A'][0]} of {agree['A'][1]}, family G {agree['G'][0]} of {agree['G'][1]}")
say('   the two pairs the class rule allows and the register does not list (l = +-2 mod 5): target with the constant of its form taken off, sign -eps5(l)')
newlaw = [0, 0]
for l in PRIMES:
    if leg(5, l) != -1:
        continue
    e5 = 1 if l % 5 in (1, 2) else -1
    for F, G in (('F1', 'F0'), ('chi1', 'chi0')):
        r, t = rt(F, G, l)
        k = FORMS[G]['k']
        good_ = run_law(QF[F], QF[G], l, r, t, -e5, E, k)
        ctrl = [run_law(QF[F], QF[G], l, r, t, sg_, E, k_) for sg_, k_ in ((e5, k), (-e5, 0), (e5, 0), (-e5, k - 1 if k > 1 else k + 1))]
        newlaw[0] += good_[2] is None
        newlaw[1] += 1
        say(f"      l = {l:>2}  Q:{F}({l * l}n + {r}) = {'+' if -e5 > 0 else '-'}(Q:{G}(n) - {k}(q;q)(n)): {'holds' if good_[2] is None else 'fails at n = %d' % good_[2]} on {good_[0]} terms ({good_[1]} nonzero);  controls (other sign; constant left on; both; constant off by one) hold: {sum(1 for c in ctrl if c[2] is None)} of 4")
say(f"      holds at {newlaw[0]} of {newlaw[1]} (prime, pair) cases")
for l in (7, 13, 17):
    r, t = rt('F0', 'F1', l)
    say(f"      (q;q) on the progression {l * l}n + {r} of the listed law F0 -> F1: nonzero coefficients {sum(1 for n in range((DB - r) // (l * l) + 1) if E[l * l * n + r])} (a constant on the source side cannot show there)")

# ------------------------------------------------------------------ 7. (q;q) times f0 and f1 as signed counts on a norm form
say('')
say('7. Q:f0 AND Q:f1 AS DOUBLE SUMS (Andrews 1986), THE FORM BEHIND "PRESENT WHEN 10 IS NOT A SQUARE MODULO l"')


def hecke(D, lin, fac):
    out = [0] * (D + 1)
    n = 0
    while (3 * n * n + lin * n) // 2 <= D:
        for j in range(-n, n + 1):
            e = n * (5 * n + lin) // 2 - j * j
            sg = -1 if j % 2 else 1
            if e <= D:
                out[e] += sg
            if e + fac(n) <= D:
                out[e + fac(n)] -= sg
        n += 1
    return out


h0 = hecke(DB, 1, lambda n: 4 * n + 2)
h1 = hecke(DB, 3, lambda n: 2 * n + 1)
say(f"   Q:f0 = sum_(n >= 0, |j| <= n) (-1)^j (1 - q^(4n+2)) q^(n(5n+1)/2 - j^2): {sum(1 for n in range(DB + 1) if h0[n] != QF['f0'][n])} of {DB + 1} coefficients differ")
say(f"   Q:f1 = sum_(n >= 0, |j| <= n) (-1)^j (1 - q^(2n+1)) q^(n(5n+3)/2 - j^2): {sum(1 for n in range(DB + 1) if h1[n] != QF['f1'][n])} of {DB + 1} coefficients differ")
say('   40 N + 1 = (10n + 1)^2 - 10 (2j)^2 and 40 N + 9 = (10n + 3)^2 - 10 (2j)^2: the register offsets d = 1/40 and 9/40 are these two constants over 40')

# ------------------------------------------------------------------ 8. the chart through the one series
say('')
say('8. THE CHART THROUGH THE ONE SERIES')
# guard added at assembly (27 Dec 2026): section 8 needs the chart's two input files (arguments 1 and 2), which are not in this
# repository; without them the run ends here, after sections 1 to 7, instead of stopping on the open() below.
import os as _os
if len(sys.argv) < 4 or not (_os.path.isfile(sys.argv[1]) and _os.path.isfile(sys.argv[2])):
    say('   the chart inputs (arguments 1 and 2) are not available here: section 8 is not run. Sections 1 to 7 above are complete.')
    say(f"   total time {time.time() - T0:.0f} s")
    sys.exit(0)
spec = importlib.util.spec_from_file_location('n1', '/home/claude/ram/work/n1_natal_on_contract.py')
m1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m1)
ct, M = m1.ct, m1.M
app = json.load(open(sys.argv[1]))
ex = json.load(open(sys.argv[2]))['res']
m1.BIRTH['lat'], m1.BIRTH['lon_east'] = Fr(str(app['lat'])), Fr(str(app['lng']))
m1.LON7 = int(m1.BIRTH['lon_east'] * 3600 * 10 ** 7)
gotv = {}
m1.JK.signs.clear()
m1.JK.bits.clear()
m1.chart(m1.JK, m1.Par(1296000, 7, 11, 13), m1.X0, None, lambda st, vs: gotv.__setitem__(st, list(vs)))
vals = [('a', m1.X0), ('b = a - c', gotv['the instant, shifted to J2000.0'][0])] + \
       [(f'cubic {i + 1}', v) for i, v in enumerate(gotv['clock polynomials (sidereal angle, obliquity, five arguments)'])]
cn = ['ASC', 'cusp 2', 'cusp 3', 'IC', 'cusp 5', 'cusp 6', 'DSC', 'cusp 8', 'cusp 9', 'MC', 'cusp 11', 'cusp 12']
vals += list(zip(cn, ex['E1_placidus'])) + [(e['body'], int(e['longitude_arcsec'])) for e in app['ledger']]
cfg = ct.Config(sisters=(34, 57, 115, 203, 341, 481), extension=(17, 19))
ctl = ct.run_controls(cfg)
say(f"   contract controls on the configuration: {all(v is True or isinstance(v, (str, int)) for v in ctl.values())}")


# 8a. the two forms give the same exact value at the chart's roots
def gen_R(K, w, wi, qe):
    n, den = 0, K.one
    while True:
        if n:
            f1, f2 = K.sub(K.one, K.mul(w, K.z(qe * n))), K.sub(K.one, K.mul(wi, K.z(qe * n)))
            if f1 == K.zero or f2 == K.zero:
                while True:
                    yield None
            den = K.mul(den, K.mul(f1, f2))
        yield K.mul(K.z(qe * n * n), K.inv(den))
        n += 1


def gen_g(K, w, wi, qe):
    n = 0
    f0 = K.mul(K.sub(K.one, w), K.sub(K.one, K.mul(wi, K.z(qe))))
    den = f0
    while True:
        if n:
            f1, f2 = K.sub(K.one, K.mul(w, K.z(qe * n))), K.sub(K.one, K.mul(wi, K.z(qe * (n + 1))))
            den = K.mul(den, K.mul(f1, f2))
        if den == K.zero:
            while True:
                yield None
        yield K.mul(K.z(qe * n * (n + 1)), K.inv(den))
        n += 1


say('   a. R(w; q) and (1 - w)(1 + w g(w; q)) summed exactly at a root q, with w fixed (C = the terms shrink block by block and the sum is exact)')
same = cnt = 0
for wname, worder in (('-1', 2), ('i', 4), ('e^(i pi/3)', 6)):
    for k in (1, 3, 5, 7, 11, 13) if worder == 2 else ((1, 3, 5) if worder == 4 else (2, 3)):
        Nf = worder * k // gcd(worder, k)
        K = Field(Nf)
        w, wi, qe = K.z(Nf // worder), K.z(-(Nf // worder)), Nf // k
        A = at_root(K, gen_R(K, w, wi, qe), 2 * k)
        Bv = at_root(K, gen_g(K, w, wi, qe), 2 * k)
        if A[0] == 'C' and Bv[0] == 'C':
            rhs = K.mul(K.sub(K.one, w), K.add(K.one, K.mul(w, Bv[1])))
            cnt += 1
            same += rhs == A[1]
            say(f"      w = {wname:<11} q of order {k:>2}: R settles, g settles, the two values are {'equal' if rhs == A[1] else 'DIFFERENT'}{'  ' + show(A[1]) if K.d <= 4 else ''}")
        else:
            say(f"      w = {wname:<11} q of order {k:>2}: R {A[0]} ({A[2]}), g {Bv[0]} ({Bv[2]})")
say(f"      equal: {same} of {cnt}")


# 8b. the sum that stops, lane by lane
def U_at(K, a, r):
    """U(x^a; x^r) for the root x of the field: (value, number of terms)."""
    tot, prod, n = K.zero, K.one, 0
    while True:
        if n:
            prod = K.mul(prod, K.mul(K.sub(K.one, K.z(a + r * n)), K.sub(K.one, K.z(-a + r * n))))
            if prod == K.zero:
                return tot, n
        tot = K.add(tot, K.mul(prod, K.z(r * (n + 1))))
        n += 1
        if n > 4 * K.m:
            return None, n


say('   b. the sum that stops, U(w; q), with w and q both read on one lane p: w = x^a, q = x^(reading), x the p-th root')
BASE, moved, count_ok, tot_cases = {}, 0, 0, 0
for p in (3, 5, 7, 11, 13):
    K = Field(p)
    for a in range(1, p):
        for r in range(1, p):
            BASE[(p, a, r)] = U_at(K, a, r)
    for a in range(1, p):
        for r in range(1, p):
            tot_cases += 1
            c = a * pow(r, -1, p) % p
            v, nt = BASE[(p, a, r)]
            count_ok += nt == min(c, p - c)
            moved += v == K.sigma(BASE[(p, c, 1)][0], r)
    say(f"      lane {p:>2}: U(x^a; x) for a = 1..{(p - 1) // 2}: " + ';  '.join(f"a = {a}: {BASE[(p, a, 1)][1]} term{'s' if BASE[(p, a, 1)][1] > 1 else ''}, {show(BASE[(p, a, 1)][0])}" for a in range(1, (p - 1) // 2 + 1)))
say(f"      number of terms = the smaller of a/reading and -a/reading on the lane: {count_ok} of {tot_cases};  value at reading r = the value at reading 1 moved by x -> x^r: {moved} of {tot_cases}")
K11 = Field(11)
v11 = BASE[(11, 1, 1)][0]
lhs = tuple(-x for x in K11.mul(K11.mul(K11.sub(K11.one, K11.z(1)), K11.sub(K11.one, K11.z(-1))), v11))
say(f"      lane 11, a = 1, reading 1: -(1 - w)(1 - 1/w) U = (1 - x)^2, the value in the repository README: {lhs == K11.mul(K11.sub(K11.one, K11.z(1)), K11.sub(K11.one, K11.z(1)))}")
u1 = K11.zero
prod = K11.one
for n in range(11):
    if n:
        f = K11.sub(K11.one, K11.z(n))
        prod = K11.mul(prod, K11.mul(f, f))
    u1 = K11.add(u1, K11.mul(prod, K11.z(n + 1)))
want = K11.red([43, 22, 22, 22, 31, 22, 33, 19, 22, 7])
say(f"      w = 1 at the 11th root: equals 43 + 22x + 22x^2 + 22x^3 + 31x^4 + 22x^5 + 33x^6 + 19x^7 + 22x^8 + 7x^9 of the radial review: {u1 == want}")
say(f"      {'value':<10} " + ' '.join(f"{'lane ' + str(p):>12}" for p in (3, 5, 7, 11, 13)) + '     (reading on the lane -> number of terms of U at a = 1;  - = the lane reads 0, no read there)')
rows = []
for nm, v in vals:
    st = ct.State.ingest(cfg, v, 'chart', 0)
    rd = {p: st.lanes[p].val for p in (2, 3, 5, 7, 11, 13)}
    cells = []
    for p in (3, 5, 7, 11, 13):
        r = rd[p]
        cells.append(f"{r:>2} -> -" if r == 0 else f"{r:>2} -> {BASE[(p, 1, r)][1]}")
    rows.append(dict(value=nm, lanes=rd, terms={p: (None if rd[p] == 0 else BASE[(p, 1, rd[p])][1]) for p in (3, 5, 7, 11, 13)}))
    say(f"      {nm:<10} " + ' '.join(f"{c:>12}" for c in cells))
blind = sum(1 for r in rows for p in (3, 5, 7, 11, 13) if r['lanes'][p] == 0)
say(f"      reads made: {sum(1 for r in rows for p in (3, 5, 7, 11, 13) if r['lanes'][p])} of {5 * len(rows)} (value, lane) cells; {blind} cells read 0 on their lane")
a0 = rows[0]
say(f"      the source integer a (lanes 3 and 5 read 0, it is a whole minute of 60 s): lane 7 reading {a0['lanes'][7]}: U = {show(BASE[(7, 1, a0['lanes'][7])][0])};  lane 11 reading {a0['lanes'][11]}: U = {show(BASE[(11, 1, a0['lanes'][11])][0])};  lane 13 reading {a0['lanes'][13]}: U = {show(BASE[(13, 1, a0['lanes'][13])][0])}")
say(f"   total time {time.time() - T0:.0f} s")
json.dump(dict(forms={k: {kk: (vv if kk != 'rem' else vv) for kk, vv in v.items()} for k, v in FORMS.items()}, rows=rows, log=LOG), open(sys.argv[3], 'w'), indent=1, default=str)
