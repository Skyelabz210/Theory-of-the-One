# Cell 28 of the session notebook (notebook.ipynb in this folder).
# Three gravity nodes: the carry as the source of the winding field, multiplication as a map of the cone, and the exact fall-off law by number of open directions (exact solves in 1, 2, 3 directions)
# Run run_63ffm43apmsffsnagcyap83k1a, admitted 2026-12-29 18:44:42 UTC, 0.2 s, status failed.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, time
import numpy as np
from fractions import Fraction as Fr
from itertools import product, combinations_with_replacement
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_gravity_nodes.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
def factor(n):
    f = {}; d = 2
    while d*d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f

PRE = """PREREGISTERED (29 Dec 2026, afternoon). Three nodes of the gravity search.
C1 (source of the winding field). W = U + U^-1 - U^M - U^-M is the wave operator of the lift. The flank readings obey it with no source. For the winding read on the upper flank, W K = [g = M-1] - [g = 0]; for the phase, W g = M([g = 0] - [g = M-1]). So the winding field obeys the wave law with a source, and the source is the carry: a unit pair of opposite signs on the two sides of the wrap.
C2 (multiplication as a map of the cone). Multiplying every source by Y multiplies the lower flank reading by u(Y) and the upper by v(Y), so two sources with equal v keep equal v and two with equal u keep equal u. Whole-number pairs with g^2 - K^2 = 1 and 0 <= K <= g: only (1, 0).
C3 (fall-off by open directions). For the static equation 2d phi(x) - (sum of the 2d neighbours) = unit source at the origin in d open directions, the total outward pull across the surface of the box of half-side r is exactly 1 for every r, whatever the far boundary. So the mean pull across that surface is exactly 1/(2d (2r+1)^(d-1)): constant for d = 1, inverse first power for d = 2, inverse square for d = 3. Checked by exact solves with the field pinned to zero at half-side L, d = 1, 2, 3, L = 6 and L = 10.
MUTANTS: C1 with winding step M+1 in place of M; C2 with two sources that differ by a multiple of M (not on an edge); C3 on a box that does not hold the source (total pull 0, not 1).
KILL: one source in C1, C2; one box in C3."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()
M = 30030; rng = np.random.default_rng(29122026_7); n = 200_000

P('== C1 the carry is the source of the winding field ==')
kk = rng.integers(1 << 20, 1 << 40, size=4000, dtype=np.int64)
X0 = np.concatenate([rng.integers(1 << 40, 1 << 61, size=n, dtype=np.int64), kk[:2000]*M + (M - 1), kk[2000:]*M])
g = X0 % M; u = X0 % (M - 1); v = X0 % (M + 1)
def at(e): return (g + e) % M, (u + e) % (M - 1), (v + e) % (M + 1)       # readings stepped together
Kr = lambda gg, vv: (gg - vv) % (M + 1)                                  # one subtraction, upper flank
def Wop(S):
    a, b, c, d = at(1), at(-1), at(S), at(-S)
    wk = (Kr(a[0], a[2]) + Kr(b[0], b[2]) - Kr(c[0], c[2]) - Kr(d[0], d[2])) % (M + 1)
    wg = a[0] + b[0] - c[0] - d[0]
    wu = (a[1] + b[1] - c[1] - d[1]) % (M - 1); wv = (a[2] + b[2] - c[2] - d[2]) % (M + 1)
    return wk, wg, wu, wv
wk, wg, wu, wv = Wop(M)
top = (g == M - 1).astype(np.int64); bot = (g == 0).astype(np.int64)
P(f'sources {len(X0)} ({int(top.sum())} at g = M-1, {int(bot.sum())} at g = 0)')
P('flank readings obey the law with no source: lower', int((wu == 0).sum()), '; upper', int((wv == 0).sum()), 'of', len(X0))
P('W K = [g = M-1] - [g = 0] on', int((wk == (top - bot) % (M + 1)).sum()), 'of', len(X0), '; W g = M([g = 0] - [g = M-1]) on', int((wg == M*(bot - top)).sum()), 'of', len(X0))
P('away from the wrap W K = 0 on', int(((wk == 0) & (top + bot == 0)).sum()), 'of', int((top + bot == 0).sum()))
wk2, wg2, _, _ = Wop(M + 1)
P('mutant, winding step M+1: W K = [g = M-1] - [g = 0] on', int((wk2 == (top - bot) % (M + 1)).sum()), 'of', len(X0))
P()

P('== C2 multiplication maps each edge family to itself ==')
X = rng.integers(1, 1 << 30, size=n, dtype=np.int64); Y = rng.integers(1, 1 << 30, size=n, dtype=np.int64); t = rng.integers(1, 1 << 10, size=n, dtype=np.int64)
Xv = X + t*(M + 1); Xu = X + t*(M - 1); Xm = X + t*M
P('same upper-flank reading before:', bool(np.all(Xv % (M + 1) == X % (M + 1))), '; after multiplying by Y:', int(((Xv*Y) % (M + 1) == (X*Y) % (M + 1)).sum()), 'of', n)
P('same lower-flank reading before:', bool(np.all(Xu % (M - 1) == X % (M - 1))), '; after multiplying by Y:', int(((Xu*Y) % (M - 1) == (X*Y) % (M - 1)).sum()), 'of', n)
P('each reading is scaled by the reading of Y: lower', bool(np.all((X*Y) % (M - 1) == ((X % (M - 1))*(Y % (M - 1))) % (M - 1))), '; upper', bool(np.all((X*Y) % (M + 1) == ((X % (M + 1))*(Y % (M + 1))) % (M + 1))))
P('mutant, sources differing by a multiple of M: upper reading still equal after multiplying on', int(((Xm*Y) % (M + 1) == (X*Y) % (M + 1)).sum()), '; lower on', int(((Xm*Y) % (M - 1) == (X*Y) % (M - 1)).sum()), 'of', n)
phi_ = lambda m: math.prod((q - 1)*q**(e - 1) for q, e in factor(m).items())
P('invertible scalings: lower flank', phi_(M - 1), '; upper flank', phi_(M + 1), '; pairs', phi_(M - 1)*phi_(M + 1))
P('whole-number pairs with g^2 - K^2 = 1, 0 <= K <= g <= 3000:', [(a, b) for a in range(0, 3001) for b in (math.isqrt(a*a - 1),) if a >= 1 and b*b == a*a - 1])
P()

P('== C3 fall-off by number of open directions: exact solves ==')
def solve_box(d, L):
    reps = list(combinations_with_replacement(range(L), d)); idx = {r: i for i, r in enumerate(reps)}; m = len(reps)
    A = np.empty((m, m + 1), dtype=object); A[:] = 0
    for r, i in idx.items():
        A[i, i] += 2*d
        for ax in range(d):
            for s in (-1, 1):
                y = list(r); y[ax] += s; c = tuple(sorted(abs(q) for q in y))
                if c[-1] < L: A[i, idx[c]] -= 1
        if r[-1] == 0: A[i, m] = 1
    prev = 1
    for k in range(m):
        if A[k, k] == 0:
            j = next(i for i in range(k + 1, m) if A[i, k] != 0); A[[k, j]] = A[[j, k]]
        piv = A[k, k]
        for i in range(k + 1, m):
            A[i, k+1:] = (A[i, k+1:]*piv - A[i, k]*A[k, k+1:])//prev; A[i, k] = 0
        prev = piv
    x = [None]*m
    for i in range(m - 1, -1, -1):
        x[i] = (Fr(int(A[i, m])) - sum(Fr(int(A[i, j]))*x[j] for j in range(i + 1, m) if A[i, j] != 0))/Fr(int(A[i, i]))
    sol = {r: x[i] for r, i in idx.items()}
    return lambda p: sol.get(tuple(sorted(abs(q) for q in p)), Fr(0)) if max(abs(q) for q in p) < L else Fr(0)
def box_pull(phi, d, r, centre=None):
    c0 = centre or (0,)*d; tot = Fr(0); bonds = 0
    for off in product(range(-r, r + 1), repeat=d):
        if max(abs(q) for q in off) != r: continue
        x = tuple(a + b for a, b in zip(c0, off))
        for ax in range(d):
            for s in (-1, 1):
                if off[ax] == s*r:
                    y = list(x); y[ax] += s; tot += phi(x) - phi(tuple(y)); bonds += 1
    return tot, bonds
t0 = time.time(); keep = {}
for d in (1, 2, 3):
    for L in (6, 10):
        phi = solve_box(d, L); keep[(d, L)] = phi
        res = [box_pull(phi, d, r) for r in range(0, L)]
        ok1 = all(p == 1 for p, _ in res); okb = all(b == 2*d*(2*r + 1)**(d - 1) for r, (_, b) in enumerate(res))
        okeq = all(2*d*phi(x) - sum(phi(tuple(x[i] + (s if i == ax else 0) for i in range(d))) for ax in range(d) for s in (-1, 1)) == (1 if not any(x) else 0) for x in product(range(-(L - 1), L), repeat=d)) if (2*L - 1)**d <= 8000 else 'not run'
        P(f'd = {d}, field pinned to zero at half-side {L}: static equation holds at every site: {okeq}; total outward pull across the box of half-side r is exactly 1 for r = 0..{L-1}: {ok1}; bonds across the surface = 2d(2r+1)^(d-1): {okb}; field next to the source {phi((1,) + (0,)*(d - 1))}')
P(f'({time.time()-t0:.0f} s for the six exact solves)')
phi3 = keep[(3, 10)]; pm, _ = box_pull(phi3, 3, 1, centre=(4, 0, 0)); pm2, _ = box_pull(phi3, 3, 2, centre=(5, 3, 0))
P('mutant, boxes that do not hold the source (d = 3, L = 10): total outward pull', pm, 'and', pm2)
P('mean pull across the box of half-side r, exact, for r = 1, 2, 3, 4:')
for d in (1, 2, 3):
    P(f'   d = {d}:', [str(Fr(1, 2*d*(2*r + 1)**(d - 1))) for r in (1, 2, 3, 4)])
P('d = 3, L = 10: pull along an axis between r and r+1, as a multiple of the mean pull across that box, in thousandths:', [int((phi3((r, 0, 0)) - phi3((r + 1, 0, 0)))*6*(2*r + 1)**2*1000) for r in range(1, 7)])
P('d = 3, L = 10: field at (4,3,0) over field at (5,0,0) (equal distance 5), in thousandths:', int(phi3((4, 3, 0))/phi3((5, 0, 0))*1000), '; at (2,2,1) over (3,0,0) (equal distance 3):', int(phi3((2, 2, 1))/phi3((3, 0, 0))*1000))
P()
P('== the exponent by half-side, with the lift seated at shells 1, 8, 27 (22 components of the earlier run) ==')
cs = [3, 5, 7, 8, 11, 13, 17, 19, 23, 29, 31, 37, 43, 59, 73, 79, 151, 383, 509, 3041, 30029, 810809]
opn = lambda h: sum(1 for c in cs if c > 2*h + 1)
for k in (3, 2, 1):
    hs = [h for h in range(0, 410000) if opn(h) == k]
    P(f'   {k} open directions for half-sides {hs[0]}..{hs[-1]}: mean pull falls as the power {k - 1} of the box side')
P('   open directions at half-sides 1, 10, 36, 100:', [opn(h) for h in (1, 10, 36, 100)])
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
