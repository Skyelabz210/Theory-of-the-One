#!/usr/bin/env python3
# shadowD6D7  lattice_check.py   (node S1 and the support test of node S8)
# S1: rebuild Q:f0, Q:f1 (A = diag(5,-2), Zwegers Lemma 4.8) and Q:G0, Q:G1, Q:G2 (A = (3 4;4 3), Zwegers Prop. 4.5 / Hickerson) as signed lattice counts in exact
#     integers and compare with the stored rows, every coefficient q^0..q^4,000,000, both lanes.
# S8: support test: for which quadratic field D is every nonzero coefficient of a stored row supported on N with  v_p(M(N)) even  at every prime p <= 3000 with (D/p) = -1.
# Usage: executed in a compute cell from /home/claude/results/ :  exec(open('/home/claude/results/shadowD6D7/lattice_check.py').read())
import numpy as np, time
from math import isqrt
LANES = [2147145001, 2147024881]
NMAX = 4000000
T0 = time.time()

def jacobi(a, n):                      # Jacobi symbol by reciprocity (no Fermat, no pow)
    a %= n; r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: r = -r
        a %= n
    return r if n == 1 else 0

def lattice_A(a, c0):
    """Zwegers Lemma 4.8, nu in (a/10, 0) + Z^2, A = diag(5,-2):  x = 10 nu_1 = a mod 10, j = nu_2, norm x^2 - 40 j^2 = 40 N + c0, weight sgn(x) (-1)^j on |j| < |x|/10."""
    ser = np.zeros(NMAX + 1, dtype=np.int64)
    for j in range(0, NMAX + 1):
        xmin = 10 * j + 1
        xmax = isqrt(40 * NMAX + c0 + 40 * j * j)
        if xmax < xmin: break
        x = np.arange(xmin, xmax + 1, dtype=np.int64)
        m = x % 10
        sel = (m == a) | (m == 10 - a)
        x = x[sel]; m = m[sel]
        Nn = (x * x - 40 * j * j - c0)
        ok = (Nn >= 0) & (Nn % 40 == 0)
        assert ok.all(), 'norm not 40N + c0'
        Nn = Nn // 40
        keep = Nn <= NMAX
        w = np.where(m[keep] == a, 1, -1).astype(np.int64) * (1 if j % 2 == 0 else -1)
        mult = 1 if j == 0 else 2           # +j and -j
        np.add.at(ser, Nn[keep], w * mult)
    return ser

def lattice_G(a, M0):
    """Zwegers Prop. 4.5 / Hickerson: nu in (a/14) e + Z^2, A = (3 4;4 3), e = (1,1); u = 14 nu_1, w = 14 nu_2 (both = a mod 14);
    norm M = 3u^2 + 8uw + 3w^2 = 392 N + M0 ;  weight (sgn u + sgn w)/2 * (-1)^(r+s), u = 14 r + a, w = 14 s + a."""
    ser = np.zeros(NMAX + 1, dtype=np.int64)
    Mmax = 392 * NMAX + M0
    R = isqrt(Mmax // 3) // 14 + 3
    rr = np.arange(0, R + 1, dtype=np.int64)
    r, s = np.meshgrid(rr, rr, indexing='ij')
    for quadrant in (+1, -1):
        if quadrant > 0: rq, sq = r, s
        else: rq, sq = -1 - r, -1 - s
        u = 14 * rq + a; w = 14 * sq + a
        M = 3 * u * u + 8 * u * w + 3 * w * w
        sel = (M <= Mmax)
        Ms = M[sel]; rs = rq[sel]; ss = sq[sel]
        d = Ms - M0
        assert (d % 392 == 0).all(), 'norm not 392 N + M0'
        Nn = d // 392
        assert (Nn >= 0).all()
        sign = np.where(((rs + ss) % 2) == 0, 1, -1).astype(np.int64) * quadrant
        np.add.at(ser, Nn, sign)
    return ser

def stored_rows(P):
    a = np.memmap('/home/claude/agents/_shared/arrays/ser_%d_%d.bin' % (P, NMAX), dtype='<u4', mode='r').reshape(23, NMAX + 1)
    return a

def centered(v, P):
    v = np.asarray(v, dtype=np.int64)
    return np.where(v > P // 2, v - P, v)

def S1():
    built = {'f0': (lattice_A(1, 1), 1), 'f1': (lattice_A(3, 9), 2), 'G0': (lattice_G(1, 14), 9), 'G2': (lattice_G(3, 126), 11), 'G1': (lattice_G(5, -42), 10)}
    print('lattice sums built in', round(time.time() - T0, 1), 's; largest |count| per row:', {k: int(np.abs(v[0]).max()) for k, v in built.items()})
    out = {}
    for P in LANES:
        st = stored_rows(P)
        for k, (ser, row) in built.items():
            diff = int(np.count_nonzero(centered(st[row], P) != ser))
            out[(P, k)] = diff
            print('S1  lane', P, ' Q:%s lattice sum vs stored row: coefficients that differ: %d of %d' % (k, diff, NMAX + 1))
    return built, out

def spf_sieve(m):
    spf = np.zeros(m + 1, dtype=np.int32)
    return spf

def support_test(P, row, cname, Mfun, Nlim, fields, plist):
    """nonzero coefficients of the stored row at N <= Nlim; for each field D: count N with some prime p in plist, (D/p) = -1, v_p(M(N)) odd."""
    st = stored_rows(P)
    r = centered(st[row][:Nlim + 1], P) if row is not None else None
    return r

def S8():
    # rows: name -> (lane-row accessor, M(N) as function of N array, offsets)
    P = LANES[0]
    st = stored_rows(P)
    ph = np.memmap('/home/claude/agents/shadowD6D7/work/phi_%d_%d.bin' % (P, NMAX), dtype='<u4', mode='r').reshape(2, NMAX + 1)
    Nlim = 200000
    Ns = np.arange(Nlim + 1, dtype=np.int64)
    rows = {
        'Q:f0  (M=40N+1)': (centered(st[1][:Nlim + 1], P), 40 * Ns + 1),
        'Q:f1  (M=40N+9)': (centered(st[2][:Nlim + 1], P), 40 * Ns + 9),
        'Q:psi0 (M=40N+1)': (centered(st[3][:Nlim + 1], P), 40 * Ns + 1),
        'Q:F0  (M=30N+1)': (centered(st[5][:Nlim + 1], P), 30 * Ns + 1),
        'Q:F1  (M=30N+19)': (centered(st[6][:Nlim + 1], P), 30 * Ns + 19),
        'Q:chi0 (M=30N+1)': (centered(st[7][:Nlim + 1], P), 30 * Ns + 1),
        'Q:phi0 (M=30N+1)': (centered(ph[0][:Nlim + 1], P), 30 * Ns + 1),
        'Q:phi1 (M=30N-11)': (centered(ph[1][:Nlim + 1], P), 30 * Ns - 11),
        'Q:G0  (M=28N+1)': (centered(st[9][:Nlim + 1], P), 28 * Ns + 1),
        'Q:G1  (M=28N-3)': (centered(st[10][:Nlim + 1], P), 28 * Ns - 3),
        'Q:G2  (M=28N+9)': (centered(st[11][:Nlim + 1], P), 28 * Ns + 9),
    }
    fields = [2, 3, 5, 6, 7, 10, 14, 15, 21, 30, 35, 42, 70, 105]
    plist = [p for p in range(5, 3000) if all(p % q for q in range(2, isqrt(p) + 1))]
    print('S8  support test, lane', P, ', N <= %d, primes 5..3000; entries = nonzero coefficients that violate "v_p(M) even at every p with (D/p) = -1"; 0 means field D is consistent' % Nlim)
    print('    %-20s %8s ' % ('row', 'nonzero') + ' '.join('D=%-4d' % D for D in fields))
    table = {}
    for name, (vals, M) in rows.items():
        nzmask = (vals != 0) & (M > 0)
        Mnz = M[nzmask]
        res = []
        for D in fields:
            bad = np.zeros(Mnz.shape, dtype=bool)
            for p in plist:
                if D % p == 0: continue
                if jacobi(D, p) != -1: continue
                cur = Mnz.copy(); par = np.zeros(Mnz.shape, dtype=np.int8)
                while True:
                    m = (cur % p == 0)
                    if not m.any(): break
                    cur = np.where(m, cur // p, cur); par ^= m.astype(np.int8)
                bad |= (par == 1)
            res.append(int(bad.sum()))
        table[name] = (int(nzmask.sum()), res)
        print('    %-20s %8d ' % (name, int(nzmask.sum())) + ' '.join('%-6d' % x for x in res))
    return table

built, s1 = S1()
tab = S8()
print('done', round(time.time() - T0, 1), 's')
