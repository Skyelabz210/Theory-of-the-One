#!/usr/bin/env python3
"""d3_scan.py -- prefix scan of the lattice-admissible pairs on the two-lane arrays (library for the register reproduction and nodes D3, D4, D5).
Residues modulo the two primes of the register; a pair matches at n when both lanes agree with the same sign +-1. numpy is used for integer arrays only.
Usage: imported by d3_repro.py and d3_nodes.py.  Data = the register's arrays (SHARED) and the eight extra rows written by gen_extra (SCR)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_lattice import *

SHARED = '/home/claude/agents/_shared/arrays'
SCR = '/home/claude/agents/postD3'
ROW = {'E': 0, 'f0': 1, 'f1': 2, 'psi0': 3, 'psi1': 4, 'F0': 5, 'F1': 6, 'chi0': 7, 'chi1': 8, 'G0': 9, 'G1': 10, 'G2': 11}
EXROW = {'phi0': 0, 'phi1': 1, 'phi0d': 2, 'phi1d': 3, 'f3': 4, 'psi3': 5, 'f3c': 6, 'psi3c': 7}


class Data:
    def __init__(self, N=4_000_000):
        self.N = N
        self.mm = [np.memmap(f'{SHARED}/ser_{P}_{N}.bin', dtype=np.uint32, mode='r').reshape(23, N + 1) for P in PR]
        self.ex = [np.memmap(f'{SCR}/extra_{P}_{N}.bin', dtype=np.uint32, mode='r').reshape(8, N + 1) for P in PR]

    def row(self, name, lane):
        if name in ROW:
            return self.mm[lane][ROW[name]]
        return self.ex[lane][EXROW[name]]


def gather(data, l, F, G, r, t, K):
    n = np.arange(K, dtype=np.int64)
    a = [data.row(F, i)[l * l * n + r].astype(np.int64) for i in (0, 1)]
    b = [data.row(G, i)[n + t].astype(np.int64) for i in (0, 1)]
    return a, b


def first_bad(a, b, s, K):
    L = K
    for i in (0, 1):
        bad = np.flatnonzero((a[i] - s * b[i]) % PR[i])
        if bad.size and bad[0] < L:
            L = int(bad[0])
    return L


def prefix(data, l, F, G, r, t, NF=None, NG=None, sign=None):
    """longest common prefix of Q:F(l^2 n + r) and s Q:G(n + t) in both lanes; s = the better of +-1 (+1 on a tie) unless `sign` is given.
    Returns dict K, L, sign, nz (nonzero source terms before the first failure, lane 1), hold (L == K), d1, d2 (centered difference at the break)."""
    NF = data.N if NF is None else NF
    NG = data.N if NG is None else NG
    K = kterms(l, r, t, NF, NG)
    if K <= 0:
        return None
    a, b = gather(data, l, F, G, r, t, K)
    best = None
    for s in ((1, -1) if sign is None else (sign,)):
        L = first_bad(a, b, s, K)
        if best is None or L > best[0]:
            best = (L, s)
    L, s = best
    out = dict(K=K, L=L, sign=s, nz=int(np.count_nonzero(a[0][:L])), hold=(L == K), d1=None, d2=None)
    if L < K:
        out['d1'] = center(int(a[0][L]) - s * int(b[0][L]), PR[0])
        out['d2'] = center(int(a[1][L]) - s * int(b[1][L]), PR[1])
    return out


def scan(data, primes, win=None):
    """every lattice-admissible pair at the given primes; win(series) gives the window of a series (default: the data's own)."""
    rows = []
    for l in primes:
        for c in combos(l):
            NF = win(c['F']) if win else data.N
            NG = win(c['G']) if win else data.N
            res = prefix(data, l, c['F'], c['G'], c['r'], c['t'], NF, NG)
            if res is None:
                continue
            row = dict(c)
            row.update(res)
            rows.append(row)
    return rows


def predicted_laws(l):
    """the register's closure laws at the prime l: {(source, target): sign} for A (L5, L7), B (L5, L7), G (L6, L8), C (C2, C4); r, t from L1."""
    P = {}
    e5 = eps5(l)
    if leg(10, l) == -1:
        sw = l % 5 in (2, 3)
        for X in ('f0', 'f1', 'psi0', 'psi1'):
            Y = X[:-1] + ('1' if X.endswith('0') else '0') if sw else X
            P[(X, Y)] = kappa5(X, Y) * e5
    if leg(5, l) == -1:
        P[('F0', 'F1')] = e5
        P[('chi0', 'chi1')] = e5
    if leg(7, l) == -1:
        c = min(l % 7, 7 - l % 7)
        G7 = {1: {'G0': 'G0', 'G1': 'G1', 'G2': 'G2'}, 2: {'G0': 'G2', 'G1': 'G0', 'G2': 'G1'}, 3: {'G0': 'G1', 'G1': 'G2', 'G2': 'G0'}}[c]
        for X, Y in G7.items():
            P[(X, Y)] = kappa7(X, Y) * eps7(l)
    if present('C', l):
        s01 = -e5 * leg(2, l)
        P[('phi0', 'phi1')] = s01
        P[('phi1', 'phi0')] = -s01
    return P


def clock(data, l, which, eps, N=None):
    """order-3 relation Q:X(l^2 M) = eps Q:X(M), M = 0 .. K-1 with K = floor(N/l^2) + 1: (K, first failing M or None, difference lane 1, lane 2)."""
    N = data.N if N is None else N
    K = N // (l * l) + 1
    M = np.arange(K, dtype=np.int64)
    first = None
    for lane in (0, 1):
        a = data.row(which, lane)[l * l * M].astype(np.int64)
        b = data.row(which, lane)[M].astype(np.int64)
        bad = np.flatnonzero((a - eps * b) % PR[lane])
        if bad.size and (first is None or bad[0] < first):
            first = int(bad[0])
    if first is None:
        return K, None, None, None
    d = [center(int(data.row(which, lane)[l * l * first]) - eps * int(data.row(which, lane)[first]), PR[lane]) for lane in (0, 1)]
    return K, first, d[0], d[1]
