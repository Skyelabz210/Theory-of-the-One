"""Shared loaders for the order 5 / 7 CRAM run. The coefficient files in the repo are the source's own two-lane storage
(residues mod P1 = 2147145001 and P2 = 2147024881); each coefficient is decoded once by the symmetric lift of each
lane, and the two lanes must agree (this is the data's storage, not a CRAM step). Exact integers only."""
import os, sys, hashlib
import numpy as np
from fractions import Fraction as Fr

_UP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
REPO = os.environ.get("TOT_REPO") or (_UP if os.path.isdir(os.path.join(_UP, "evidence", "current")) else "/home/user/tot")
RS = os.path.join(REPO, "evidence", "current", "remainder-study-2026-12-23")
D4M = os.path.join(RS, "data", "data4m")
D14 = os.path.join(RS, "data", "data1400k")
P1, P2 = 2147145001, 2147024881
HERE = os.path.dirname(os.path.abspath(__file__))
KERNEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kernel")

DSH = {'f0': Fr(1, 40), 'f1': Fr(9, 40), 'psi0': Fr(1, 40), 'psi1': Fr(9, 40),
       'F0': Fr(1, 30), 'F1': Fr(19, 30), 'chi0': Fr(1, 30), 'chi1': Fr(19, 30), 'phi0': Fr(1, 30), 'phi1': Fr(-11, 30),
       'G0': Fr(1, 28), 'G1': Fr(-3, 28), 'G2': Fr(9, 28)}
FAMS = {'A': ['f0', 'f1', 'psi0', 'psi1'], 'B': ['F0', 'F1', 'chi0', 'chi1'], 'C': ['phi0', 'phi1'], 'G': ['G0', 'G1', 'G2']}
CG = {'G0': 1, 'G1': -3, 'G2': 9}
_cache = {}


def path(name, lane):
    d = D4M if os.path.exists(os.path.join(D4M, f"{name}.P1.u32")) else D14
    return os.path.join(d, f"{name}.{lane}.u32")


def lift(name):
    if name in _cache:
        return _cache[name]
    a = np.fromfile(path(name, "P1"), dtype='<u4').astype(np.int64)
    b = np.fromfile(path(name, "P2"), dtype='<u4').astype(np.int64)
    la = np.where(a > P1 // 2, a - P1, a)
    lb = np.where(b > P2 // 2, b - P2, b)
    if not (la == lb).all():
        raise SystemExit(f"STOP: storage lanes P1/P2 disagree for {name}")
    _cache[name] = la
    return la


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 22), b''):
            h.update(blk)
    return h.hexdigest()


def isp(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def leg(a, p):
    """Legendre symbol from the lane's own square set (the image of the Q operator), not Euler's criterion."""
    a %= p
    if a == 0:
        return 0
    return 1 if a in {(x * x) % p for x in range(1, p)} else -1


def present(fam, l):
    if fam == 'A':
        return leg(10, l) == -1
    if fam == 'B':
        return leg(5, l) == -1
    if fam == 'C':
        return leg(5, l) == -1 and l % 24 not in (7, 13)
    if fam == 'G':
        return leg(7, l) == -1


def factor(N):
    f = {}
    p = 2
    while p * p <= N:
        while N % p == 0:
            f[p] = f.get(p, 0) + 1
            N //= p
        p += 1
    if N > 1:
        f[N] = f.get(N, 0) + 1
    return f


def split_primes_G(lo=3, hi=400):
    return [l for l in range(lo, hi) if isp(l) and l not in (2, 7) and leg(7, l) == 1]


def git_head():
    try:
        return open(os.path.join(REPO, ".git", "HEAD")).read().strip()
    except OSError:
        return "?"
