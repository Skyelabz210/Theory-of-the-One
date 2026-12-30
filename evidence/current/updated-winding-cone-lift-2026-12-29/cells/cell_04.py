# Cell 4 of the session notebook (notebook.ipynb in this folder).
# Independent checks of the odd-order values: reflection to a product-only lap sum, finite-field evaluation at 37 and 73, lap identity
# Run run_9te0rn509hgcvj9ear3zypdzth, admitted 2026-12-28 17:50:42 UTC, 0.4 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math
from collections import Counter
if 'odd_T' not in globals() or 'inv_mod' not in globals(): raise RuntimeError("kernel state lost: rerun the previous cells")
LOG = []
def P(*a):
    s = " ".join(str(v) for v in a); print(s); LOG.append(s)

def lap_W(h):                                   # W_h = sum_{m=0}^{h-1} z^(m+1) ((1+z)...(1+z^m))^2 mod the cyclotomic polynomial: products only, no inverse
    ph = Phi(h); mul = lambda a, b: prem(pmul(a, b), ph)
    W = [0] * (len(ph) - 1); prod = prem([1], ph)
    for m in range(h):
        if m >= 1:
            fac = prem(vec([0, m], h), ph); prod = mul(mul(prod, fac), fac)
        W = [u + v for u, v in zip(W, mul(prem(vec([m + 1], h), ph), prod))]
    return W

P("== R5. One lap sum for every order: W_h = sum_{m=0}^{h-1} z^(m+1) ((1+z)(1+z^2)...(1+z^m))^2 ==")
P("reflection (mine): for odd h, (1+z)...(1+z^(h-1)) = 1 gives 1/((1+z)...(1+z^n)) = z^(-m(m+1)/2) (1+z)...(1+z^m) with m = h-1-n, so the n-th term of T_h is z^(m+1) ((1+z)...(1+z^m))^2: T_h = W_h")
okodd = True
for h in (1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 37, 73):
    same = (lap_W(h) == odd_T(h)[0]); okodd &= same
P("T_h (computed with inverses) equals W_h (products only) for h = 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 37, 73:", okodd)
okeven = all([-4 * c for c in lap_W(2 * k)] == for_value(k) for k in (1, 2, 3, 6, 9, 18, 37, 73))
P("even order 2k: the full lap sum equals the half lap sum of the quoted theorem (terms vanish from m = k on), so compensated value = -4 W_2k; checked for 2k = 2, 4, 6, 12, 18, 36, 74, 146:", okeven)
P("so on every root of unity of order h:  odd h: f(z) = (4/3) W_h (series converges on the circle);  even h: compensated radial value = -4 W_h")
for h in (3, 5, 7, 11, 13, 17, 19, 36, 37, 73):
    W = lap_W(h); cnt = Counter(W)
    P(f"W_{h} = {show(W)}   coefficient sum {sum(W)}, values used {dict(sorted(cnt.items()))}")

def field_check(h, p):
    T = lap_W(h); roots = []
    for z in range(2, p):
        acc = 1
        for _ in range(h): acc = acc * z % p
        if acc == 1: roots.append(z)
    good = lapok = 0
    for z in roots:
        zp = [1]
        for _ in range(2 * h): zp.append(zp[-1] * z % p)
        den = 1; s1 = 0; s2 = 0
        for n in range(2 * h):
            if n >= 1: den = den * (1 + zp[n % h]) % p
            term = zp[(n * n) % h] * inv_mod(den * den % p, p) % p
            if n < h: s1 = (s1 + term) % p
            else: s2 = (s2 + term) % p
        poly = sum(c * zp[i] for i, c in enumerate(T)) % p
        good += (s1 == poly); lapok += ((4 * s2) % p == s1)
    return len(roots), good, lapok
for h, p in ((37, 149), (73, 293), (13, 53), (7, 29)):
    nr, good, lapok = field_check(h, p)
    P(f"order {h} inside the integers mod {p}: {nr} primitive roots; first lap of the series (modular inverses) equals W_{h} evaluated there: {good} of {nr}; second lap times 4 equals the first lap: {lapok} of {nr}")

h = 36; ph = Phi(h); mul = lambda a, b: prem(pmul(a, b), ph); W36 = lap_W(36); norm = prem([1], ph)
for g in range(1, h):
    if math.gcd(g, h) == 1:
        conj = [0] * h
        for i, c in enumerate(W36): conj[(g * i) % h] += c
        norm = mul(norm, prem(conj, ph))
nv = norm[0]; fac = []; t = nv; d = 2
while d * d <= t:
    while t % d == 0: fac.append(d); t //= d
    d += 1
if t > 1: fac.append(t)
P(f"product of W_36 over its 12 conjugates: {show(norm)}; {nv} = {' x '.join(map(str, fac))}; times 4^12 = {nv * 4**12}")
cache = os.path.join(os.environ.get("CS_WORKDIR", os.getcwd()), ".cache")
open(os.path.join(cache, "log_ramanujan2.txt"), "w").write("\n".join(LOG))
