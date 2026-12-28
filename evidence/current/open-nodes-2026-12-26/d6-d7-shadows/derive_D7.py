#!/usr/bin/env python3
# shadowD6D7  derive_D7.py   (nodes S2, S3, S4, S5 and register node D7)
# Derives, from the lattice data printed in Zwegers' thesis (Lemma 4.8, Lemma 4.11, Prop. 4.5; cited in REPORT.md), the closure pair, the shift (r, t) and the sign of
# "multiplication by l", for every prime l = 5..337, in exact arithmetic (Fractions, integers, Jacobi symbols by reciprocity; no floating point, no Fermat).
# Then compares (i) with the register's laws L2-L8, C1-C4 coded literally and (ii) with the whole-window holds measured in prefix_scan_all.csv.
# Usage: executed in a compute cell from /home/claude/results/ (needs shadowD6D7/prefix_scan_all.csv):  exec(open('/home/claude/results/shadowD6D7/derive_D7.py').read())
from fractions import Fraction as F
import csv, itertools, time
from math import isqrt

T0 = time.time()
def primes_upto(m):
    s = [True] * (m + 1); s[0] = s[1] = False
    for i in range(2, isqrt(m) + 1):
        if s[i]:
            for j in range(i * i, m + 1, i): s[j] = False
    return [i for i in range(m + 1) if s[i]]
PRIMES = [p for p in primes_upto(337) if p >= 5]

def jacobi(a, n):
    a %= n; r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: r = -r
        a %= n
    return r if n == 1 else 0

# ---------------------------------------------------------------- lattice data quoted from Zwegers (thesis, Chapter 4)
def sgn(x): return (x > 0) - (x < 0)
class Lat:
    def __init__(self, A, c1, c2, cosets):
        self.A = [[F(v) for v in row] for row in A]; self.c1 = [F(v) for v in c1]; self.c2 = [F(v) for v in c2]; self.cosets = cosets
    def B(self, u, v): return sum(u[i] * self.A[i][j] * v[j] for i in range(2) for j in range(2))
    def Q(self, u): return self.B(u, u) / 2
    def weight(self, nu): return sgn(self.B(nu, self.c1)) - sgn(self.B(nu, self.c2))   # in {2, 0, -2}
    def phase(self, name, nu): return self.B(nu, self.cosets[name][1]) % 1              # exponent of e^{2 pi i B(nu, b)} mod 1

I2 = [[1, 0], [0, 1]]
def aut_group(lat):
    cand = []
    for m in itertools.product([-1, 0, 1], repeat=4):
        g = [[m[0], m[1]], [m[2], m[3]]]
        if abs(g[0][0] * g[1][1] - g[0][1] * g[1][0]) != 1: continue
        # g^T A g = A
        ok = all(sum(g[k][i] * lat.A[k][l] * g[l][j] for k in range(2) for l in range(2)) == lat.A[i][j] for i in range(2) for j in range(2))
        if ok: cand.append(g)
    return cand
def apply(g, v): return [g[0][0] * v[0] + g[0][1] * v[1], g[1][0] * v[0] + g[1][1] * v[1]]

# Lemma 4.8: A = diag(5,-2), c1 = (2,5), c2 = (-2,5).  f0: nu in (1/10, 0)+Z^2, b = (0, 1/4);  f1: (3/10, 0), b = (0, 1/4)
LAT_A = Lat([[5, 0], [0, -2]], [2, 5], [-2, 5], {'f0': ([F(1, 10), F(0)], [F(0), F(1, 4)]), 'f1': ([F(3, 10), F(0)], [F(0), F(1, 4)])})
# Lemma 4.8 (rows F0(q^(1/2)), F1(q^(1/2))): nu in (1/5, 1/4)+Z^2, b = (1/2, 1);  (2/5, 1/4)+Z^2, b = (1/2, 2)     [object (q^2;q^2)inf F(q), see REPORT]
LAT_B = Lat([[5, 0], [0, -2]], [2, 5], [-2, 5], {'F0': ([F(1, 5), F(1, 4)], [F(1, 2), F(1)]), 'F1': ([F(2, 5), F(1, 4)], [F(1, 2), F(2)])})
# Lemma 4.11 (rows phi0(q^(1/2)), phi1(q^(1/2))): A = diag(5,-3), c1 = (3,5), c2 = (-3,5); nu in (1/5, 1/6)+Z^2, (2/5, 1/6)+Z^2, b = (0, 1/6)
LAT_C = Lat([[5, 0], [0, -3]], [3, 5], [-3, 5], {'phi0': ([F(1, 5), F(1, 6)], [F(0), F(1, 6)]), 'phi1': ([F(2, 5), F(1, 6)], [F(0), F(1, 6)])})
# Prop. 4.5 / Hickerson (seventh order): A = (3 4;4 3), c1 = (-3,4), c2 = (-4,3); G0: nu in (1/14)e + Z^2, b = (1/14)e; G2: (3/14)e, b = (5/14)e; G1: (5/14)e, b = (3/14)e   (e = (1,1))
def ee(a): return [F(a, 14), F(a, 14)]
LAT_G = Lat([[3, 4], [4, 3]], [-3, 4], [-4, 3], {'G0': (ee(1), ee(1)), 'G2': (ee(3), ee(5)), 'G1': (ee(5), ee(3))})

def derive_pairs(lat, l, names, kmax=3):
    """For every ordered pair (X, Y): sign (+1/-1) with  Q:X(l^2 n + r) = sign * Q:Y(n + t) + extras, or None if multiplication by l carries coset(Y) into no coset of X
    with a constant ratio of lattice weights.  Exact (Fractions)."""
    out = {}
    group = aut_group(lat)
    for X in names:
        for Y in names:
            sX, bX = lat.cosets[X]; sY, bY = lat.cosets[Y]
            found = set()
            for g in group:
                img = apply(g, [l * v for v in sY])
                if not all((img[i] - sX[i]).denominator == 1 for i in range(2)): continue
                ratios = set(); n_samples = 0
                for k in itertools.product(range(-kmax, kmax + 1), repeat=2):
                    nuY = [sY[0] + k[0], sY[1] + k[1]]
                    wY = lat.weight(nuY)
                    if wY == 0: continue
                    nuX = apply(g, [l * v for v in nuY])
                    wX = lat.weight(nuX)
                    assert wX != 0
                    dphase = (lat.phase(X, nuX) - lat.phase(Y, nuY)) % 1
                    ratios.add((F(wX, wY), dphase)); n_samples += 1
                if n_samples == 0 or len(ratios) != 1: continue
                (wr, dph), = ratios
                if dph == 0: found.add(int(wr))
                elif dph == F(1, 2): found.add(-int(wr))
            if len(found) == 1: out[(X, Y)] = found.pop()
            elif len(found) > 1: out[(X, Y)] = 'AMBIGUOUS'
    return out

# ---------------------------------------------------------------- the register's laws, coded literally from its text
def eps5(l): return 1 if l % 5 in (1, 2) else -1
def eps7(l): return 1 if l % 7 in (1, 3, 5) else -1
def register_laws(l):
    """dict (X, Y) -> sign for every law L2-L8, C1-C4 at the prime l"""
    L = {}
    if jacobi(10, l) == -1:                      # L2: family A present iff (10/l) = -1
        for X, Y in ([('f0', 'f0'), ('f1', 'f1'), ('psi0', 'psi0'), ('psi1', 'psi1')] if l % 5 in (1, 4) else [('f0', 'f1'), ('f1', 'f0'), ('psi0', 'psi1'), ('psi1', 'psi0')]):
            kappa = -1 if (X, Y) in (('f1', 'f0'), ('psi1', 'psi0')) else 1
            L[(X, Y)] = kappa * eps5(l)
    if jacobi(5, l) == -1:                       # L3: family B iff (5/l) = -1 ; L5: F0->F1, chi0->chi1 (only l = +-2 mod 5)
        L[('F0', 'F1')] = eps5(l); L[('chi0', 'chi1')] = eps5(l)
    if jacobi(7, l) == -1 and l != 7:            # L4, L6, L8
        c = min(l % 7, 7 - l % 7)
        pair = {1: [('G0', 'G0'), ('G1', 'G1'), ('G2', 'G2')], 2: [('G0', 'G2'), ('G1', 'G0'), ('G2', 'G1')], 3: [('G0', 'G1'), ('G1', 'G2'), ('G2', 'G0')]}[c]
        for X, Y in pair:
            kappa = -1 if (X, Y) in (('G1', 'G2'), ('G2', 'G1')) else 1
            L[(X, Y)] = kappa * eps7(l)
    if jacobi(5, l) == -1 and l % 24 not in (7, 13):        # C1 ; C2 ; C3 ; C4
        s = -eps5(l) * jacobi(2, l)
        L[('phi0', 'phi1')] = s; L[('phi1', 'phi0')] = -s
    return L

def data_holds():
    H = {}
    for row in csv.DictReader(open('shadowD6D7/prefix_scan_all.csv')):
        if row['first_failing_n(-1=holds on whole window)'] == '-1':
            H[(int(row['l']), row['source'], row['target'], 1 if row['sign'] == '+' else -1)] = (int(row['K_terms']), int(row['nonzero_terms_before_first_failure']))
    return H

def main():
    H = data_holds()
    print('whole-window holds read from the scan: %d' % len(H))
    fams = [('A', LAT_A, ['f0', 'f1']), ('B', LAT_B, ['F0', 'F1']), ('C', LAT_C, ['phi0', 'phi1']), ('G', LAT_G, ['G0', 'G1', 'G2'])]
    rows = []
    tot = {'pair_sign_ok': 0, 'pair_sign_bad': 0}
    mism = []
    for l in PRIMES:
        reg = register_laws(l)
        entry = {'l': l, 'l%5': l % 5, 'l%7': l % 7, 'l%24': l % 24, '(10/l)': jacobi(10, l), '(5/l)': jacobi(5, l), '(7/l)': jacobi(7, l), '(2/l)': jacobi(2, l), '(3/l)': jacobi(3, l), '(15/l)': jacobi(15, l)}
        derived = {}
        for fam, lat, names in fams:
            if (fam in ('A', 'B', 'C') and l == 5) or (fam == 'G' and l == 7): continue           # L9: no order-5 law at l = 5, no order-7 law at l = 7
            d = derive_pairs(lat, l, names)
            for (X, Y), s in d.items():
                if X != Y and fam in ('A', 'B', 'C', 'G') and False: continue
                derived[(X, Y)] = s
        # presence by inertness in the lattice field (A: 10, G: 7), the support field of the stored rows (B: 5, see S8) ; C: not derived (observed)
        present = {'A': jacobi(10, l) == -1, 'G': jacobi(7, l) == -1 and l != 7, 'B': jacobi(5, l) == -1, 'C': None}
        # derived laws: pair + sign from the lattice, for present families; psi and chi take the pair/sign of f and F (same shadow rows up to a common factor, Prop. 4.14, G_{5,2} = -G_{5,1})
        dl = {}
        for (X, Y), s in derived.items():
            if s is None or s == 'AMBIGUOUS': continue
            if X in ('f0', 'f1') and present['A']:
                dl[(X, Y)] = s
                dl[(X.replace('f', 'psi'), Y.replace('f', 'psi'))] = s
            if X in ('F0', 'F1') and present['B'] and l % 5 in (2, 3):
                dl[(X, Y)] = s
                dl[(X.replace('F', 'chi'), Y.replace('F', 'chi'))] = s
            if X in ('G0', 'G1', 'G2') and present['G']: dl[(X, Y)] = s
            if X in ('phi0', 'phi1'): dl[('lat', X, Y)] = s
        entry['derived'] = dl
        entry['register'] = reg
        entry['holds'] = {(X, Y, s): v for (ll, X, Y, s), v in H.items() if ll == l}
        rows.append(entry)
    return rows

ROWS = main()
# ---------------------------------------------------------------- comparisons
def fam_of(X): return 'A' if X in ('f0', 'f1', 'psi0', 'psi1') else 'B' if X in ('F0', 'F1', 'chi0', 'chi1') else 'C' if X in ('phi0', 'phi1') else 'G'
cmp = {f: {'primes_present_register': 0, 'primes_present_derived': 0, 'pair_sign_equal_register': 0, 'pair_sign_unequal': 0, 'data_holds_equal_derived': 0, 'data_holds_unequal': 0} for f in 'ABCG'}
unequal = []
for e in ROWS:
    l = e['l']
    for f in 'ABG':
        reg = {k: v for k, v in e['register'].items() if fam_of(k[0]) == f}
        der = {k: v for k, v in e['derived'].items() if len(k) == 2 and fam_of(k[0]) == f}
        hold = {(X, Y): s for (X, Y, s) in e['holds'] if fam_of(X) == f}
        if reg: cmp[f]['primes_present_register'] += 1
        if der: cmp[f]['primes_present_derived'] += 1
        if reg == der: cmp[f]['pair_sign_equal_register'] += 1
        else:
            cmp[f]['pair_sign_unequal'] += 1; unequal.append((l, f, 'derived vs register', sorted(der.items()), sorted(reg.items())))
        if der == hold: cmp[f]['data_holds_equal_derived'] += 1
        else:
            cmp[f]['data_holds_unequal'] += 1; unequal.append((l, f, 'derived vs data', sorted(der.items()), sorted(hold.items())))
    # family C: register vs data, and the lattice-derived pair/sign vs register
    reg = {k: v for k, v in e['register'].items() if fam_of(k[0]) == 'C'}
    hold = {(X, Y): s for (X, Y, s) in e['holds'] if fam_of(X) == 'C'}
    if reg: cmp['C']['primes_present_register'] += 1
    if reg == hold: cmp['C']['data_holds_equal_derived'] += 1
    else:
        cmp['C']['data_holds_unequal'] += 1; unequal.append((l, 'C', 'register vs data', sorted(reg.items()), sorted(hold.items())))
for f in 'ABCG': print(f, cmp[f])
print('unequal cases (first 12):'); [print('  ', u) for u in unequal[:12]]
print('elapsed', round(time.time() - T0, 1), 's')
