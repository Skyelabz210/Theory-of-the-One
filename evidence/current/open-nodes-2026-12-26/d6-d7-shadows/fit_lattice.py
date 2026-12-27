#!/usr/bin/env python3
# shadowD6D7  fit_lattice.py   (node S8: is a stored row a signed count of lattice points on a form x^2 - D y^2 inside a cone?)
# For a stored row c(N) (lane 1, residues mod P) and a guess  x^2 - D y^2 = m0*N + c0 ,  cone  den*|y| < num*x , x > 0 ,
# unknown weight w(x mod mx, y mod my) in Z (found exactly by Gaussian elimination modulo P, then lifted to small integers).
# Accept only if the lifted weights reproduce EVERY coefficient c(N), N <= N0, exactly.  Exact integers only (no floating point).
# Usage: executed in a compute cell: exec(open('/home/claude/results/shadowD6D7/fit_lattice.py').read())
import numpy as np, time
from math import isqrt, gcd
P = 2147145001
T0 = time.time()

def stored(row, N0, file='ser'):
    if file == 'ser':
        a = np.memmap('/home/claude/agents/_shared/arrays/ser_%d_4000000.bin' % P, dtype='<u4', mode='r').reshape(23, 4000001)
        v = np.asarray(a[row][:N0 + 1], dtype=np.int64)
    else:
        a = np.memmap('/home/claude/agents/shadowD6D7/work/phi_%d_4000000.bin' % P, dtype='<u4', mode='r').reshape(2, 4000001)
        v = np.asarray(a[row][:N0 + 1], dtype=np.int64)
    return np.where(v > P // 2, v - P, v)

def design(D, m0, c0, num, den, mx, my, N0):
    """count matrix: rows N = 0..N0, columns = classes (x mod mx, y mod my); points: x>0, den*|y| < num*x, x^2 - D y^2 = m0 N + c0"""
    Mmax = m0 * N0 + c0
    # den|y| < num x  =>  D y^2 < D (num x/den)^2 ; norm = x^2 - D y^2 > x^2 (1 - D num^2/den^2) ; need positive-norm cone: D num^2 < den^2
    assert D * num * num < den * den, 'cone not inside the positive-norm region'
    xmax = isqrt(Mmax * den * den // (den * den - D * num * num)) + 2
    A = np.zeros((N0 + 1, mx * my), dtype=np.int64)
    for y in range(-(xmax * num // den + 1), xmax * num // den + 2):
        ay = abs(y)
        xmin = (den * ay) // num + 1            # den*|y| < num*x
        x = np.arange(xmin, xmax + 1, dtype=np.int64)
        M = x * x - D * y * y - c0
        ok = (M >= 0) & (M % m0 == 0) & (den * ay < num * x)
        x = x[ok]; Nn = M[ok] // m0
        keep = Nn <= N0
        x = x[keep]; Nn = Nn[keep]
        cls = (x % mx) * my + (y % my)
        np.add.at(A, (Nn, cls), 1)
    return A

def solve_mod(A, c, P, nrows):
    """solve A w = c (mod P) using the first nrows equations, Gaussian elimination; returns w (free columns set 0) and the pivot columns"""
    n = A.shape[1]
    M = np.concatenate([A[:nrows] % P, (c[:nrows] % P)[:, None]], axis=1).astype(np.int64)
    piv = []
    r = 0
    for col in range(n):
        nz = np.flatnonzero(M[r:, col] % P)
        if nz.size == 0: continue
        k = r + nz[0]
        M[[r, k]] = M[[k, r]]
        inv = pow(int(M[r, col]), -1, P)
        M[r] = (M[r] * inv) % P
        for i in range(M.shape[0]):
            if i != r and M[i, col]:
                M[i] = (M[i] - M[i, col] * M[r]) % P
        piv.append(col); r += 1
        if r == M.shape[0]: break
    w = np.zeros(n, dtype=np.int64)
    for i, col in enumerate(piv):
        w[col] = M[i, n]
    return w, piv

def try_fit(name, c, D, m0, c0, num, den, mx, my, N0, nrows=None):
    A = design(D, m0, c0, num, den, mx, my, N0)
    nrows = nrows or min(N0 + 1, 3 * mx * my)
    w, piv = solve_mod(A, c, P, nrows)
    wl = np.where(w > P // 2, w - P, w)
    res = (A @ wl) - c                         # exact integers: residual over all N <= N0
    bad = int(np.count_nonzero(res))
    print('%-14s D=%d form x^2-%d y^2 = %d N + %d  cone %d|y|<%d x  classes (x mod %d, y mod %d): rank %d of %d, max|w| = %d, residual nonzero at %d of %d coefficients' %
          (name, D, D, m0, c0, den, num, mx, my, len(piv), mx * my, int(np.abs(wl).max()), bad, N0 + 1))
    return wl, bad

if __name__ == '__main__':
    N0 = 6000
    cF0 = stored(5, N0); cF1 = stored(6, N0); cf0 = stored(1, N0)
    print('sanity (A family): Q:f0 on x^2-10y^2 = 40N+1, cone 5|y|<x, classes (x mod 10, y mod 4)')
    try_fit('Q:f0', cf0, 10, 40, 1, 1, 5, 10, 4, N0)
    print('family B guess scan: Q:F0 on x^2 - 5 y^2 = 30 N + 1')
    for (num, den) in [(1, 5), (1, 4), (1, 3), (1, 2), (2, 5), (3, 5), (1, 1), (2, 3), (3, 4)]:
        if 5 * num * num >= den * den: continue
        for (mx, my) in [(10, 12), (30, 12)]:
            try_fit('Q:F0', cF0, 5, 30, 1, num, den, mx, my, N0)
    print('elapsed', round(time.time() - T0, 1), 's')
