"""Parity of mock theta coefficients read off a prime factorization (my observation).

Found while scanning: the coefficients of Ramanujan's third-order psi(q) are odd exactly when
24n - 1 = p^(4k+1) * m^2 with p prime. This script tests that law and searches the same
shape of law, a(n) odd  <=>  A n + B = p^(4k+1) m^2 (one prime to an odd power, that power
= 1 mod 4), for every function, over A in {8,12,24,40,60,120,168} and all B with |B| < A.
Integers only; factorization by trial division.
"""
import sys
from mock import *

N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000


def factorint(m):
    f, d = {}, 2
    while d * d <= m:
        while m % d == 0:
            f[d] = f.get(d, 0) + 1
            m //= d
        d += 1 if d == 2 else 2
    if m > 1:
        f[m] = f.get(m, 0) + 1
    return f


_cache = {}


def shape(m):
    """True iff m = p^(4k+1) * square with p prime."""
    if m in _cache:
        return _cache[m]
    if m <= 1:
        _cache[m] = False
        return False
    op = [(p, e) for p, e in factorint(m).items() if e % 2]
    r = len(op) == 1 and op[0][1] % 4 == 1
    _cache[m] = r
    return r


fams = {"f (3rd)": f3, "phi (3rd)": phi3, "psi (3rd)": psi3, "chi (3rd)": chi3,
        "omega (Watson)": omega3, "nu (Watson)": nu3,
        "f0": f0, "f1": f1, "phi0": phi0, "phi1": phi1, "psi0": psi0, "psi1": psi1,
        "chi0": chi0, "chi1": chi1, "F0": F0, "F1": F1,
        "7th (i)": F7_0, "7th (ii)": F7_1, "7th (iii)": F7_2}

print(f"depth q^{N}")
psi = psi3(N)
ok = sum(1 for n in range(1, N + 1) if (psi[n] % 2 == 1) == shape(24 * n - 1))
print(f"psi(q): a(n) odd <=> 24n-1 = p^(4k+1) m^2 : agrees for {ok} of {N} coefficients (n=1..{N})")

M = min(N, 2500)
print(f"\nsearch over all functions (n up to {M}):")
for name, fn in fams.items():
    a = fn(M)
    hits = []
    for A in (8, 12, 24, 40, 60, 120, 168):
        for B in range(-A + 1, A):
            n0 = 0
            while A * n0 + B <= 1:
                n0 += 1
            if all((a[n] % 2 == 1) == shape(A * n + B) for n in range(n0, M + 1)):
                hits.append(f"{A}n{B:+d} (n>={n0})")
    print(f"  {name:>14}: {', '.join(hits) if hits else 'no law of this shape'}")

# Watson's omega and nu have very few odd coefficients; they follow a square law instead
from math import isqrt
om, nu = omega3(N), nu3(N)
is_sq = lambda m: m >= 0 and isqrt(m) ** 2 == m
ok_om = sum(1 for n in range(N + 1) if (om[n] % 2 == 1) == ((3 * n + 2) % 2 == 0 and is_sq((3 * n + 2) // 2)))
ok_nu = sum(1 for n in range(N + 1) if (nu[n] % 2 == 1) == is_sq(3 * n + 1))
print(f"\nomega(q): a(n) odd <=> 3n+2 = 2k^2 : agrees for {ok_om} of {N+1} coefficients")
print(f"nu(q):    a(n) odd <=> 3n+1 = k^2  : agrees for {ok_nu} of {N+1} coefficients")
for name, fn, A, B in (("psi0", psi0, 60, -1), ("psi1", psi1, 60, 11), ("F0", F0, 120, -1), ("F1", F1, 120, 71)):
    a = fn(N)
    n0 = 1 if B < 0 else 0
    ok = sum(1 for n in range(n0, N + 1) if (a[n] % 2 == 1) == shape(A * n + B))
    print(f"{name}: a(n) odd <=> {A}n{B:+d} = p^(4k+1) m^2 : agrees for {ok} of {N + 1 - n0} coefficients")
