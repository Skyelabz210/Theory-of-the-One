#!/usr/bin/env python3
"""d3_lattice.py -- the register's lattice arithmetic for nodes D3, D4, D5: exponent law L1, presence rules L2-L4 and C1,
same-function pairs, sign rules L7 and L8, exact tails. Exact integers and Fractions only; no floating point anywhere.
Usage: imported by d3_prediction.py, d3_scan.py, d3_t2.py, d3_nodes.py (from d3_lattice import *)."""
from fractions import Fraction as Fr
from math import comb, isqrt

PR = (2147145001, 2147024881)                      # the two lanes of the register
SER5 = ['f0', 'f1', 'psi0', 'psi1', 'F0', 'F1', 'chi0', 'chi1', 'phi0', 'phi1']
SER7 = ['G0', 'G1', 'G2']
ALLS = SER5 + SER7
FAMILY = {'f0': 'A', 'f1': 'A', 'psi0': 'A', 'psi1': 'A', 'F0': 'B', 'F1': 'B', 'chi0': 'B', 'chi1': 'B',
          'phi0': 'C', 'phi1': 'C', 'G0': 'G', 'G1': 'G', 'G2': 'G'}
FUNC = {'f0': 'f', 'f1': 'f', 'psi0': 'psi', 'psi1': 'psi', 'F0': 'F', 'F1': 'F', 'chi0': 'chi', 'chi1': 'chi',
        'phi0': 'phi', 'phi1': 'phi', 'G0': 'G', 'G1': 'G', 'G2': 'G'}
# offsets d of law L1 (register table)
D = {'f0': Fr(1, 40), 'psi0': Fr(1, 40), 'f1': Fr(9, 40), 'psi1': Fr(9, 40),
     'F0': Fr(1, 30), 'chi0': Fr(1, 30), 'phi0': Fr(1, 30), 'F1': Fr(19, 30), 'chi1': Fr(19, 30), 'phi1': Fr(-11, 30),
     'G0': Fr(1, 28), 'G1': Fr(-3, 28), 'G2': Fr(9, 28)}
NAME = {'f0': 'f0', 'f1': 'f1', 'psi0': 'ψ0', 'psi1': 'ψ1', 'F0': 'F0', 'F1': 'F1', 'chi0': 'χ0', 'chi1': 'χ1',
        'phi0': 'φ0', 'phi1': 'φ1', 'G0': 'G0', 'G1': 'G1', 'G2': 'G2'}

# the 17 combinations the register lists in P1 (Section 4 of its exact output): (l, source, target)
SEEN17 = [(53, 'G0', 'G1'), (179, 'chi1', 'chi1'), (179, 'F1', 'F1'), (251, 'G2', 'G2'), (53, 'G2', 'G0'),
          (29, 'F1', 'chi1'), (53, 'G1', 'G2'), (251, 'chi1', 'chi1'), (19, 'G2', 'G1'), (251, 'phi1', 'phi1'),
          (157, 'f0', 'f1'), (157, 'psi0', 'psi1'), (191, 'chi1', 'chi1'), (199, 'G0', 'G1'), (251, 'G1', 'G1'),
          (311, 'phi1', 'phi1'), (311, 'chi1', 'chi1')]
# the 24 same-function absent-prime combinations with at least 3 nonzero terms in the register's data
# (22 of A, B, G in its sign tables of Section 5, plus the two C pairs of Section 4)
SEEN24 = [(71, 'f1', 'f1'), (71, 'psi1', 'psi1'), (151, 'f1', 'f1'), (151, 'psi1', 'psi1'), (157, 'f0', 'f1'),
          (157, 'psi0', 'psi1'), (179, 'F1', 'F1'), (179, 'chi1', 'chi1'), (191, 'F1', 'F1'), (191, 'chi1', 'chi1'),
          (251, 'F1', 'F1'), (251, 'chi1', 'chi1'), (311, 'F1', 'F1'), (311, 'chi1', 'chi1'),
          (19, 'G2', 'G1'), (53, 'G0', 'G1'), (53, 'G1', 'G2'), (53, 'G2', 'G0'), (109, 'G1', 'G2'),
          (199, 'G0', 'G1'), (251, 'G1', 'G1'), (251, 'G2', 'G2'), (251, 'phi1', 'phi1'), (311, 'phi1', 'phi1')]
SEVEN_PRIMES = [71, 151, 157, 179, 191, 251, 311]   # the seven order-5 primes of P3 (at least 3 nonzero terms)


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


def leg(a, l):
    """Legendre / Jacobi symbol (a/l) for odd l by quadratic reciprocity (no Euler criterion, no Fermat)."""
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


def present(fam, l):
    """presence rules of the register: L2 (A), L3 (B), L4 (G), C1 (C)."""
    if fam == 'A':
        return leg(10, l) == -1
    if fam == 'B':
        return leg(5, l) == -1
    if fam == 'G':
        return leg(7, l) == -1
    if fam == 'C':
        return leg(5, l) == -1 and (l % 24) not in (7, 13)
    raise ValueError(fam)


def admissible(F, G, l):
    """L1: r = l^2 (t + d_G) - d_F must be an integer with 0 <= r < l^2, t in {0, 1}. Returns (r, t) or None."""
    delta = l * l * D[G] - D[F]
    if delta.denominator != 1:
        return None
    dl = int(delta)
    for t in (0, 1):
        r = l * l * t + dl
        if 0 <= r < l * l:
            return r, t
    return None


def kterms(l, r, t, NF, NG):
    """number of n >= 0 with l^2 n + r <= NF (source window) and n + t <= NG (target window)."""
    if r > NF or t > NG:
        return 0
    return min((NF - r) // (l * l) + 1, NG - t + 1)


def combos(l):
    """every lattice-admissible ordered pair (source, target) of orders 5 and 7 at the prime l."""
    out = []
    for F in ALLS:
        for G in ALLS:
            a = admissible(F, G, l)
            if a is None:
                continue
            fam = FAMILY[F]
            out.append(dict(l=l, F=F, G=G, r=a[0], t=a[1], fam=fam, same=(FUNC[F] == FUNC[G]), present=present(fam, l)))
    return out


# ---- sign rules of the register -------------------------------------------------------------------------------------
def eps5(l):
    return 1 if l % 5 in (1, 2) else -1


def eps7(l):
    return 1 if l % 7 in (1, 3, 5) else -1


def kappa5(F, G):
    """kappa of L7 as written: -1 only for f1->f0 and psi1->psi0, +1 for every other pair."""
    return -1 if (F, G) in (('f1', 'f0'), ('psi1', 'psi0')) else 1


def kappa7(F, G):
    """kappa of L8: -1 only for G1->G2 and G2->G1."""
    return -1 if (F, G) in (('G1', 'G2'), ('G2', 'G1')) else 1


def l7_sign(l, F, G):
    return kappa5(F, G) * eps5(l)


def l8_sign(l, F, G):
    return kappa7(F, G) * eps7(l)


def p3_sign(l, F, G):
    """P3: -kappa * eps5(l) * (s/l), s = 10 for family A and 5 for family B."""
    s = 10 if FAMILY[F] == 'A' else 5
    return -kappa5(F, G) * eps5(l) * leg(s, l)


# ---- exact statistics -----------------------------------------------------------------------------------------------
def hyper_tail(Npop, Kpop, n, k):
    """exact P(X >= k), X ~ hypergeometric: n drawn from Npop of which Kpop are marked."""
    tot = comb(Npop, n)
    num = sum(comb(Kpop, i) * comb(Npop - Kpop, n - i) for i in range(k, min(n, Kpop) + 1))
    return Fr(num, tot)


def binom_tail(n, k):
    """exact one-sided tail P(X >= k) for X ~ Binomial(n, 1/2)."""
    return Fr(sum(comb(n, i) for i in range(k, n + 1)), 2 ** n)


def sci(fr, digits=4):
    """decimal scientific notation of a non-negative Fraction by integer arithmetic only (no floats), e.g. 3.5275e-4."""
    fr = Fr(fr)
    if fr == 0:
        return '0'
    e = len(str(fr.numerator)) - len(str(fr.denominator))
    while fr < Fr(10) ** e:
        e -= 1
    while fr >= Fr(10) ** (e + 1):
        e += 1
    m = fr / Fr(10) ** e * 10 ** digits
    mi = (m.numerator * 2 + m.denominator) // (2 * m.denominator)
    if mi >= 10 ** (digits + 1):
        mi //= 10
        e += 1
    s = str(mi)
    return f"{s[0]}.{s[1:]}e{e}"


def squarefree(x):
    x = abs(x)
    if x < 1:
        return False
    p = 2
    while p * p <= x:
        if x % (p * p) == 0:
            return False
        p += 1
    return True


def fundamental(lim):
    """fundamental discriminants d with |d| <= lim, d not 0 or 1 (the 75 characters of P4 for lim = 120)."""
    out = []
    for d in range(-lim, lim + 1):
        if d in (0, 1):
            continue
        if d % 4 == 1 and squarefree(d):
            out.append(d)
        elif d % 4 == 0 and (d // 4) % 4 in (2, 3) and squarefree(d // 4):
            out.append(d)
    return out


def center(x, P):
    x %= P
    return x - P if x > P // 2 else x
