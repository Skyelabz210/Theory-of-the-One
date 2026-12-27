#!/usr/bin/env python3
"""d3_step0_check.py -- step 0 of the postD3 run: check the eight rows written by gen_extra (Q:phi0, Q:phi1 by relation and direct; order-3 Q:f and Q:psi
direct and by closed forms) against direct series computed here as exact Python integers, for the first M+1 coefficients, in both lanes.
Also compares the rows with each other over the whole window and prints the first coefficients.
Usage: python3 d3_step0_check.py EXTRA_DIR N M     (EXTRA_DIR holds extra_<prime>_<N>.bin; M = 2000 in the run). Exact integers only."""
import sys
import numpy as np

EXTRA, N, M = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
PR = (2147145001, 2147024881)


def euler(M):
    e = [0] * (M + 1)
    k = 0
    while True:
        g1, g2 = k * (3 * k - 1) // 2, k * (3 * k + 1) // 2
        if g1 > M:
            break
        s = -1 if k & 1 else 1
        e[g1] += s
        if k and g2 <= M:
            e[g2] += s
        k += 1
    return e


def times(A, B, M):
    out = [0] * (M + 1)
    nzb = [(j, b) for j, b in enumerate(B) if b]
    for i, a in enumerate(A):
        if a:
            for j, b in nzb:
                if i + j > M:
                    break
                out[i + j] += a * b
    return out


def mono(e, M):
    T = [0] * (M + 1)
    if e <= M:
        T[e] = 1
    return T


def mul_1p(T, j):          # multiply by (1 + q^j)
    for t in range(len(T) - 1, j - 1, -1):
        T[t] += T[t - j]


def div_1p(T, j):          # divide by (1 + q^j)
    for t in range(j, len(T)):
        T[t] -= T[t - j]


def div_1m(T, j):          # divide by (1 - q^j)
    for t in range(j, len(T)):
        T[t] += T[t - j]


def add(A, B):
    return [a + b for a, b in zip(A, B)]


# direct definitions, term by term, from scratch (no recurrence between terms)
phi0 = [0] * (M + 1)
phi1 = [0] * (M + 1)
f3 = [0] * (M + 1)
psi3 = [0] * (M + 1)
n = 0
while n * n <= M:
    T = mono(n * n, M)                         # phi0 = sum q^(n^2) (-q;q^2)_n
    for j in range(n):
        mul_1p(T, 2 * j + 1)
    phi0 = add(phi0, T)
    T = mono(n * n, M)                         # f = sum q^(n^2) / (-q;q)_n^2
    for j in range(1, n + 1):
        div_1p(T, j)
        div_1p(T, j)
    f3 = add(f3, T)
    if n >= 1:
        T = mono(n * n, M)                     # psi = sum_(n>=1) q^(n^2) / (q;q^2)_n
        for j in range(1, n + 1):
            div_1m(T, 2 * j - 1)
        psi3 = add(psi3, T)
    n += 1
n = 0
while (n + 1) ** 2 <= M:
    T = mono((n + 1) ** 2, M)                  # phi1 = sum q^((n+1)^2) (-q;q^2)_n
    for j in range(n):
        mul_1p(T, 2 * j + 1)
    phi1 = add(phi1, T)
    n += 1
E = euler(M)
exact = {'phi0': times(E, phi0, M), 'phi1': times(E, phi1, M), 'f': times(E, f3, M), 'psi': times(E, psi3, M)}
print('first coefficients (exact integers, M = %d):' % M)
for nm, s in (('phi0', phi0), ('phi1', phi1), ('f order 3', f3), ('psi order 3', psi3)):
    print(f"   {nm:12s} {s[:14]}")
for nm in exact:
    print(f"   Q:{nm:9s} {exact[nm][:14]}")
NAMES = [('phi0', 'Q:phi0 by relation'), ('phi1', 'Q:phi1 by relation'), ('phi0', 'Q:phi0 direct'), ('phi1', 'Q:phi1 direct'),
         ('f', 'Q:f order 3 direct'), ('psi', 'Q:psi order 3 direct'), ('f', 'Q:f order 3 Watson form'), ('psi', 'Q:psi order 3 theta4^2 route')]
tot_bad = 0
for P in PR:
    X = np.fromfile(f'{EXTRA}/extra_{P}_{N}.bin', dtype=np.uint32).reshape(8, N + 1)
    for i, (key, label) in enumerate(NAMES):
        ex = np.array([v % P for v in exact[key]], dtype=np.int64)
        bad = int(np.count_nonzero(X[i, :M + 1].astype(np.int64) != ex))
        tot_bad += bad
        print(f"prime {P}  row {i} {label:30s} against the exact direct series, coefficients 0..{M}: {bad} differ")
    full = [int(np.count_nonzero(X[a] != X[b])) for a, b in ((0, 2), (1, 3), (4, 6), (5, 7))]
    print(f"prime {P}  whole window 0..{N}: relation vs direct phi0 {full[0]}, phi1 {full[1]}; f direct vs Watson {full[2]}; psi direct vs theta4^2 route {full[3]} coefficients differ")
    tot_bad += sum(full)
    # control: raise one coefficient of the direct phi0 row by 1 and see it counted
    y = X[2].copy()
    y[M // 2] = (int(y[M // 2]) + 1) % P
    print(f"prime {P}  control, one coefficient of the direct phi0 row raised by 1: {int(np.count_nonzero(y != X[0]))} differ from the relation row")
print('TOTAL differences over all checks (controls excluded):', tot_bad)
