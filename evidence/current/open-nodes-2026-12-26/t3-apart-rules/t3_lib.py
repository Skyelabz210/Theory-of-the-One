#!/usr/bin/env python3
"""t3_lib.py -- shared exact-integer code of node T3 (do the piece and the product part of a mock theta series close apart? rules tested at primes above 337).

Usage: not run by itself; the t3_*.py scripts of this folder load it by path:
    spec = importlib.util.spec_from_file_location('t3_lib', '/path/to/t3_lib.py'); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
Arrays: 23 rows x (N+1) little-endian uint32 residues per lane, written by gen_q_series.c: row 0 = (q;q); rows 1-11 = Q:f0 f1 psi0 psi1 F0 F1 chi0 chi1 G0 G1 G2;
rows 12-22 = Q:piece (c q^s g(q^a; q^m)) for the same eleven. Exact integers only: numpy int64 residues, Fractions for the offsets d of law L1,
Legendre symbols by reciprocity (no Fermat or Euler power). No floating point on any path.
"""
import numpy as np
from fractions import Fraction as Fr
from math import isqrt, gcd

D_ARR = '/home/claude/agents/_shared/arrays'
PR = (2147145001, 2147024881)
NAMES = ['f0', 'f1', 'psi0', 'psi1', 'F0', 'F1', 'chi0', 'chi1', 'G0', 'G1', 'G2']
CONST = {'F0': 1, 'chi0': 2, 'G0': 2}
FAMILY = {'f0': 'A', 'f1': 'A', 'psi0': 'A', 'psi1': 'A', 'F0': 'B', 'F1': 'B', 'chi0': 'B', 'chi1': 'B', 'G0': 'G', 'G1': 'G', 'G2': 'G'}
DOFF = {'f0': Fr(1, 40), 'psi0': Fr(1, 40), 'f1': Fr(9, 40), 'psi1': Fr(9, 40), 'F0': Fr(1, 30), 'chi0': Fr(1, 30), 'F1': Fr(19, 30), 'chi1': Fr(19, 30),
        'G0': Fr(1, 28), 'G1': Fr(-3, 28), 'G2': Fr(9, 28)}
G7 = {1: {'G0': 'G0', 'G1': 'G1', 'G2': 'G2'}, 2: {'G0': 'G2', 'G1': 'G0', 'G2': 'G1'}, 3: {'G0': 'G1', 'G1': 'G2', 'G2': 'G0'}}


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def leg(a, l):
    """Legendre / Jacobi symbol (a/l) by quadratic reciprocity (l odd positive)."""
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
    """Law L1: r = l^2 (t + d_G) - d_F must be an integer with 0 <= r < l^2, t in {0, 1}."""
    for t in (0, 1):
        r = l * l * (t + DOFF[G]) - DOFF[F]
        if r.denominator == 1 and 0 <= r < l * l:
            return int(r), t
    return None


def predicted(l):
    """The register's laws at the prime l (L2 to L8): {(source, target): sign}."""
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


def open_lanes(N, D=D_ARR):
    lanes = []
    for P in PR:
        mm = np.memmap('%s/ser_%d_%d.bin' % (D, P, N), dtype=np.uint32, mode='r', shape=(23, N + 1))
        lanes.append({'P': P, 'mm': mm})
    return lanes


def vals(L, key, nm, idx):
    """Residues at the positions idx. key Q: Q:X; PK: the piece with the constant of its form (Q:piece + const (q;q)); R: the product part Q:X - PK."""
    mm, P = L['mm'], L['P']
    i = NAMES.index(nm)
    q = mm[1 + i, idx].astype(np.int64)
    if key == 'Q':
        return q
    c = CONST.get(nm, 0)
    pk = mm[12 + i, idx].astype(np.int64)
    if c:
        pk = (pk + c * mm[0, idx].astype(np.int64)) % P
    if key == 'PK':
        return pk
    if key == 'R':
        return (q - pk) % P
    raise ValueError(key)


def window(l, r, N):
    """The test window of a law: n = 0 .. K-1 with l^2 n + r <= N (K = 0 when r > N). Returns K."""
    if r > N:
        return 0
    return (N - r) // (l * l) + 1


def eval_law(lanes, N, F, G, l, r, t, sign, key):
    """Law  key:F(l^2 n + r) = sign * key:G(n + t)  on every n of the window, both lanes (residues, same sign).
    Returns K, first failing n (None if it holds), number of failing n, nonzero source terms (lane 1), nonvacuous terms (source or target nonzero in lane 1)."""
    K = window(l, r, N)
    if K == 0:
        return dict(K=0, first_fail=None, nfail=0, nz=0, nv=0)
    n = np.arange(K, dtype=np.int64)
    src = l * l * n + r
    tgt = n + t
    bad = np.zeros(K, dtype=bool)
    nz = nv = 0
    for i, L in enumerate(lanes):
        a = vals(L, key, F, src)
        b = vals(L, key, G, tgt)
        bad |= ((a - sign * b) % L['P']) != 0
        if i == 0:
            nz = int(np.count_nonzero(a))
            nv = int(np.count_nonzero((a != 0) | (b != 0)))
    w = np.nonzero(bad)[0]
    return dict(K=K, first_fail=(int(w[0]) if len(w) else None), nfail=int(len(w)), nz=nz, nv=nv)


def double_sum(which, N):
    """Q:f0 (which 0) and Q:f1 (which 1) as the signed double sums of the record, section 3.7 (an independent formula), exact integers."""
    lin, fac = (1, (lambda n: 4 * n + 2)) if which == 0 else (3, (lambda n: 2 * n + 1))
    out = np.zeros(N + 1, dtype=np.int64)
    n = 0
    while (3 * n * n + lin * n) // 2 <= N:
        j = np.arange(-n, n + 1, dtype=np.int64)
        e = n * (5 * n + lin) // 2 - j * j
        sg = np.where(j % 2 == 0, 1, -1)
        k = e <= N
        np.add.at(out, e[k], sg[k])
        k2 = e + fac(n) <= N
        np.subtract.at(out, e[k2] + fac(n), sg[k2])
        n += 1
    return out


def rep_form(a, b, c, l):
    """All integer (x, y) with a x^2 + b x y + c y^2 = l (positive definite form), exact integers."""
    D = b * b - 4 * a * c
    ymax = isqrt(4 * a * l // (-D))
    out = set()
    for y in range(-ymax, ymax + 1):
        disc = (b * y) ** 2 - 4 * a * (c * y * y - l)
        if disc < 0:
            continue
        s = isqrt(disc)
        if s * s != disc:
            continue
        for sg in (1, -1):
            num = -b * y + sg * s
            if num % (2 * a) == 0:
                out.add((num // (2 * a), y))
    return sorted(out)


def reduced_forms(D):
    """Primitive reduced positive definite forms (a, b, c) of discriminant D < 0."""
    out = []
    a = 1
    while 3 * a * a <= -D:
        for b in range(-a + 1, a + 1):
            num = b * b - D
            if num % (4 * a):
                continue
            c = num // (4 * a)
            if c < a or (c == a and b < 0) or gcd(gcd(a, abs(b)), c) != 1:
                continue
            out.append((a, b, c))
        a += 1
    return out


def classes_of_prime(D, l):
    """The reduced forms of discriminant D that represent the prime l."""
    return [f for f in reduced_forms(D) if rep_form(f[0], f[1], f[2], l)]


def rule_A_together(l):
    """The record's corrected rule for family A: the parts close apart unless l = x^2 + 2 y^2 with 5 dividing neither x nor y. True = together."""
    return any((x % 5 != 0 and y % 5 != 0) for x, y in rep_form(1, 0, 2, l))


def rule_B_together(l):
    """The record's rule for family B: the parts close apart unless l = 7 x^2 + 6 x y + 12 y^2 (discriminant -300). True = together."""
    return len(rep_form(7, 6, 12, l)) > 0


def rule_B_apart_alt(l):
    """The record's second statement of the B rule: apart when l = 2 mod 3 or l = 3 x^2 + 25 y^2."""
    return l % 3 == 2 or len(rep_form(3, 0, 25, l)) > 0


def rule_G_apart(l):
    """Claude's reading for family G (made from l <= 17): apart when l = 3 mod 4."""
    return l % 4 == 3


def present(l, fam):
    return {'A': leg(10, l) == -1, 'B': leg(5, l) == -1, 'G': leg(7, l) == -1}[fam]
