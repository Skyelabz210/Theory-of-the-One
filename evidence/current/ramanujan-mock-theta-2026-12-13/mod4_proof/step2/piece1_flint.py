"""Exact check of Y(q) - Y(-q) = -2 q E(q^2) rho(q^2) through the valence bound, with exact integers (python-flint fmpz_series).
Y = (q^2 theta_{2,8,2}(q^5,q^6,q) + q theta_{2,8,2}(q^8,q^3,q)) / (Jbar_{0,30}^2 theta4), Hickerson-Mortenson Thm 0.4 theta part of psi0."""
import sys, time; sys.path.insert(0, '.')
from fractions import Fraction as Fr
import flint
from pf import PF, poch, jfun
from theta282 import theta282
TOP = int(sys.argv[1])            # check all exponents <= TOP
Jb = jfun(-1, 0, 30); th4 = jfun(1, 1, 2)
den = Jb * Jb * th4
Yq = [PF(1, 2) * t / den for t in theta282(1, 5, 1, 6)] + [PF(1, 1) * t / den for t in theta282(1, 8, 1, 3)]
T0 = PF(-2, 1) * poch(4, 4, 3) * poch(6, 6, 2) * poch(10, 10, 1) * poch(2, 2, -4) * poch(12, 12, -1) \
     * poch(10, 2) * poch(10, 8) * poch(10, 4, -1) * poch(10, 6, -1)
es = [t.e for t in Yq] + [T0.e]
assert all(e.denominator == 1 for e in es), "non-integral exponents"
emin = int(min(es)); L = TOP - emin + 1
flint.ctx.cap = L
print("terms", len(Yq), "exponent range", emin, int(max(es)), "series length", L, flush=True)
cacheE, cacheT = {}, {}
def Ev(v):
    if v not in cacheE:
        c = [0]*L; k = 0
        while True:                                   # pentagonal: sum (-1)^k q^{v k(3k-1)/2}, k in Z
            done = True
            for kk in ((k, -k) if k else (0,)):
                ex = v*kk*(3*kk-1)//2
                if ex < L: c[ex] += (-1)**(kk % 2); done = False
            if done and k > 0: break
            k += 1
        cacheE[v] = flint.fmpz_series(c)
    return cacheE[v]
def Th(v, u):                                         # (q^u, q^{v-u}, q^v; q^v)_inf = sum (-1)^n q^{v n(n-1)/2 + u n}
    if (v, u) not in cacheT:
        c = [0]*L; n = 0
        while True:
            done = True
            for nn in ((n, -n) if n else (0,)):
                ex = v*nn*(nn-1)//2 + u*nn
                if 0 <= ex < L: c[ex] += (-1)**(nn % 2); done = False
            if done and n > 2: break
            n += 1
        cacheT[(v, u)] = flint.fmpz_series(c)
    return cacheT[(v, u)]
def term_series(t):
    aE, aT = {}, {}
    by = {}
    for (v, u), p in t.fac.items(): by.setdefault(v, {})[u] = p
    for v, dd in by.items():
        for u, p in dd.items():
            if u == v: aE[v] = aE.get(v, 0) + p
            elif 2*u == v: aE[u] = aE.get(u, 0) + p; aE[v] = aE.get(v, 0) - p
            elif u < v - u:
                assert dd.get(v - u, 0) == p
                aT[(v, u)] = aT.get((v, u), 0) + p; aE[v] = aE.get(v, 0) - p
    s = flint.fmpz_series([1])
    for v, a in aE.items():
        if a: s = s * (Ev(v) ** a if a > 0 else (1 / Ev(v)) ** (-a))
    for k, a in aT.items():
        if a: s = s * (Th(*k) ** a if a > 0 else (1 / Th(*k)) ** (-a))
    return s, int(t.e) - emin, t.c
from math import lcm
D = 1
for t in Yq + [T0]: D = lcm(D, t.c.denominator)
print('common denominator of term constants', D)
t0 = time.time()
tot = flint.fmpz_poly(0)
for i, t in enumerate(Yq):
    s, sh, c = term_series(t)
    tot += flint.fmpz_poly(s.coeffs()).left_shift(sh) * int(c * D)
    if i % 10 == 0: print("term", i, round(time.time() - t0), "s", flush=True)
tot = tot.truncate(L)
co = tot.coeffs() + [0]*(L - len(tot.coeffs()))
diff = [2*int(x) if (j + emin) % 2 else 0 for j, x in enumerate(co)]
s, sh, c = term_series(T0)
coT = s.coeffs()
for j in range(min(len(coT), L - sh)): diff[j + sh] -= int(c * D) * int(coT[j])
bad = [j + emin for j, x in enumerate(diff) if x]
print("exponents checked:", emin, "to", TOP, "; nonzero coefficients of Y(q)-Y(-q)+2qE(q^2)rho(q^2):", len(bad), bad[:10])
print("largest coefficient size (bits) in D*Y(q):", max(abs(int(x)).bit_length() for x in co))
print("time", round(time.time() - t0), "s")
