# Cell 29 of the session notebook (notebook.ipynb in this folder).
# T1, T2, T4: exact distance law in 1, 2, 3 open directions and on the lanes 7, 11, 13; which reading is the source (the carry); multiplication as a symmetry of the wave law
# Run run_aw4fh17mt6d2hhtmrx7v87nj1j, admitted 2026-12-29 18:51:43 UTC, 4.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, time
import numpy as np
from fractions import Fraction as Fr
from itertools import product, combinations_with_replacement
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_gravity_T1_T2_T4.txt'); open(LOG, 'w').close()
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
PRE = """PREREGISTERED (29 Dec 2026, afternoon). Experiments T1, T2, T4 of the pasted plan, on the cone lift.
T2a (the source of the winding field). W = U + U^-1 - U^M - U^-M. The flank readings obey W = 0. For the winding read on the upper flank, W K = [g = M-1] - [g = 0] = carry(X,1) - carry(X-1,1); for the phase, W g = -M W K. The source is the carry.
T2b (which readings compose). Additive and multiplicative on every pair: g, u, v. Not additive: K; its defect K(A+B) - K(A) - K(B) is the carry, equal to [g_A + g_B >= M], and it obeys the cocycle rule carry(A,B) + carry(A+B,C) = carry(B,C) + carry(A,B+C). I = g^2 - K^2 is neither additive nor multiplicative on the sources themselves.
T4 (composition and the cone). Multiplying by Y scales u by u(Y) and v by v(Y): edges go to edges, and a flank field composed with the multiplication still obeys the wave law. Whole-number pairs with g^2 - K^2 = 1: only (1, 0).
T1a (distance law, exact). Static equation 2d phi - (2d neighbours) = unit source, d open directions: the total outward pull across the box of half-side r is exactly 1 whatever the far boundary, so the mean pull is exactly 1/(2d (2r+1)^(d-1)). Exact solves, field pinned to zero at half-side L: d = 1, 2 (L = 6, 10), d = 3 (L = 6, 10, 12).
T1b (point values, d = 3). N(r) = r (r+1) (phi(r,0,0) - phi(r+1,0,0)) is constant for a potential C/r. Reported exactly for r = 1..6 at L = 10 and L = 12; prediction: the spread of N over r = 2..5 is smaller at L = 12 than at L = 10.
T1c (the machine's own three lanes). On the torus of lanes 7, 11, 13 with the uniform background, the exact solution obeys L phi = source - 1/1001 under the real lane steps e_7, e_11, e_13 of the Safe Basis, and the total outward pull across the box of half-side r is exactly 1 - (2r+1)^3/1001 for r = 0..3.
MUTANTS: T2a with winding step M+1; T4 with sources differing by a multiple of M; T1a on a box that does not hold the source.
KILL: one source, pair or box where a stated equality fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()
M = 30030; rng = np.random.default_rng(29122026_8); n = 200_000

P('== T2a the carry is the source of the winding field ==')
kk = rng.integers(1 << 20, 1 << 40, size=4000, dtype=np.int64)
X0 = np.concatenate([rng.integers(1 << 40, 1 << 61, size=n, dtype=np.int64), kk[:2000]*M + (M - 1), kk[2000:]*M])
g = X0 % M; u = X0 % (M - 1); v = X0 % (M + 1)
at = lambda e: ((g + e) % M, (u + e) % (M - 1), (v + e) % (M + 1))
Kr = lambda gg, vv: (gg - vv) % (M + 1)
def Wop(S):
    a, b, c, d = at(1), at(-1), at(S), at(-S)
    return ((Kr(a[0], a[2]) + Kr(b[0], b[2]) - Kr(c[0], c[2]) - Kr(d[0], d[2])) % (M + 1), a[0] + b[0] - c[0] - d[0], (a[1] + b[1] - c[1] - d[1]) % (M - 1), (a[2] + b[2] - c[2] - d[2]) % (M + 1))
wk, wg, wu, wv = Wop(M); hi = (g == M - 1).astype(np.int64); lo = (g == 0).astype(np.int64)
P(f'sources {len(X0)} ({int(hi.sum())} at g = M-1, {int(lo.sum())} at g = 0); flank readings obey W = 0: lower {int((wu == 0).sum())}, upper {int((wv == 0).sum())}')
P(f'W K = [g = M-1] - [g = 0] on {int((wk == (hi - lo) % (M + 1)).sum())} of {len(X0)}; W g = -M W K on {int((wg == M*(lo - hi)).sum())}; mutant with winding step M+1 fits on {int((Wop(M + 1)[0] == (hi - lo) % (M + 1)).sum())} (all of them away from the wrap)')
P()
P('== T2b which readings compose ==')
A = rng.integers(1, 1 << 28, size=n, dtype=np.int64); B = rng.integers(1, 1 << 28, size=n, dtype=np.int64); C = rng.integers(1, 1 << 28, size=n, dtype=np.int64)
rd = lambda X: (X % M, X % (M - 1), X % (M + 1)); Kw = lambda X: (X % M - X % (M + 1)) % (M + 1)      # whole winding while it is below M+1
ga, ua, va = rd(A); gb, ub, vb = rd(B); gs, us, vs = rd(A + B); gp, up, vp = rd(A*B)
P('additive on', n, 'pairs: g', int((gs == (ga + gb) % M).sum()), '; u', int((us == (ua + ub) % (M - 1)).sum()), '; v', int((vs == (va + vb) % (M + 1)).sum()), '; K', int((Kw(A + B) == Kw(A) + Kw(B)).sum()))
P('multiplicative on', n, 'pairs: g', int((gp == (ga*gb) % M).sum()), '; u', int((up == (ua*ub) % (M - 1)).sum()), '; v', int((vp == (va*vb) % (M + 1)).sum()), '; K (mod M+1)', int((Kw(A*B) == (Kw(A)*Kw(B)) % (M + 1)).sum()))
car = lambda X, Y: Kw(X + Y) - Kw(X) - Kw(Y)
cab = car(A, B)
P('carry(A,B) = K(A+B) - K(A) - K(B): values', sorted(set(int(x) for x in np.unique(cab))), '; equal to [g_A + g_B >= M] on', int((cab == (ga + gb >= M)).sum()), '; cocycle rule holds on', int((cab + car(A + B, C) == car(B, C) + car(A, B + C)).sum()), 'of', n)
one = np.ones_like(X0); Xs = X0 % (1 << 40)
P('source of the winding field = carry(X,1) - carry(X-1,1) on', int(((car(Xs, 1) - car(Xs - 1, 1)) == ((Xs % M == M - 1).astype(np.int64) - (Xs % M == 0).astype(np.int64))).sum()), 'of', len(Xs))
Iw = lambda X: int(X % M)**2 - int(X//M)**2
smp = [(int(a), int(b)) for a, b in zip(A[:5000], B[:5000])]
P('I = g^2 - K^2 on 5000 pairs: I(A+B) = I(A) + I(B) on', sum(1 for a, b in smp if Iw(a + b) == Iw(a) + Iw(b)), '; I(AB) = I(A) I(B) on', sum(1 for a, b in smp if Iw(a*b) == Iw(a)*Iw(b)))
P()
P('== T4 multiplication and the cone ==')
X = rng.integers(1, 1 << 30, size=n, dtype=np.int64); Y = rng.integers(1, 1 << 30, size=n, dtype=np.int64); t = rng.integers(1, 1 << 10, size=n, dtype=np.int64)
P('sources on one upper edge stay on one edge after multiplying:', int((((X + t*(M + 1))*Y) % (M + 1) == (X*Y) % (M + 1)).sum()), '; on one lower edge:', int((((X + t*(M - 1))*Y) % (M - 1) == (X*Y) % (M - 1)).sum()), 'of', n, '; mutant (differing by a multiple of M): upper', int((((X + t*M)*Y) % (M + 1) == (X*Y) % (M + 1)).sum()), ', lower', int((((X + t*M)*Y) % (M - 1) == (X*Y) % (M - 1)).sum()))
Y0 = 1234567; uy, vy = Y0 % (M - 1), Y0 % (M + 1)
F = rng.integers(-1000, 1001, size=M - 1, dtype=np.int64); H = rng.integers(-1000, 1001, size=M + 1, dtype=np.int64)
psi = lambda e: F[(((u + e) % (M - 1))*uy) % (M - 1)] + H[(((v + e) % (M + 1))*vy) % (M + 1)]
P(f'a flank field composed with multiplication by {Y0} (readings {uy}, {vy}; units: {math.gcd(uy, M - 1) == 1 and math.gcd(vy, M + 1) == 1}) still obeys the wave law on', int(((psi(1) + psi(-1) - psi(M) - psi(-M)) == 0).sum()), 'of', len(X0))
phi_ = lambda m: math.prod((q - 1)*q**(e - 1) for q, e in factor(m).items())
P('invertible scalings: lower flank', phi_(M - 1), ', upper flank', phi_(M + 1), '; whole-number pairs with g^2 - K^2 = 1, 0 <= K <= g <= 3000:', [(a, math.isqrt(a*a - 1)) for a in range(1, 3001) if math.isqrt(a*a - 1)**2 == a*a - 1])
P()

def bareiss_solve(A):
    m = A.shape[0]; prev = 1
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
    return x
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
    x = bareiss_solve(A); sol = {r: x[i] for r, i in idx.items()}
    return lambda p: sol[tuple(sorted(abs(q) for q in p))] if max(abs(q) for q in p) < L else Fr(0)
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
P('== T1a the distance law by number of open directions: exact solves ==')
t0 = time.time(); keep = {}
for d, Ls in ((1, (6, 10)), (2, (6, 10)), (3, (6, 10, 12))):
    for L in Ls:
        phi = solve_box(d, L); keep[(d, L)] = phi; res = [box_pull(phi, d, r) for r in range(0, L)]
        okeq = all(2*d*phi(x) - sum(phi(tuple(x[i] + (s if i == ax else 0) for i in range(d))) for ax in range(d) for s in (-1, 1)) == (1 if not any(x) else 0) for x in product(range(-(L - 1), L), repeat=d))
        P(f'd = {d}, field pinned to zero at half-side {L}: static equation at every site: {okeq}; total outward pull exactly 1 for r = 0..{L-1}: {all(p == 1 for p, _ in res)}; bonds = 2d(2r+1)^(d-1): {all(b == 2*d*(2*r + 1)**(d - 1) for r, (_, b) in enumerate(res))}; field beside the source in millionths: {int(phi((1,) + (0,)*(d - 1))*10**6)}')
P(f'({time.time()-t0:.0f} s for the seven exact solves)')
p10, p12 = keep[(3, 10)], keep[(3, 12)]
P('mutant, boxes that do not hold the source (d = 3, L = 10): total outward pull', box_pull(p10, 3, 1, centre=(4, 0, 0))[0], 'and', box_pull(p10, 3, 2, centre=(5, 3, 0))[0])
P('mean pull across the box of half-side r = 1, 2, 3, 4:  d = 1:', [str(Fr(1, 2)) for r in (1, 2, 3, 4)], ' d = 2:', [str(Fr(1, 4*(2*r + 1))) for r in (1, 2, 3, 4)], ' d = 3:', [str(Fr(1, 6*(2*r + 1)**2)) for r in (1, 2, 3, 4)])
P()
P('== T1b point values in three directions ==')
Nr = lambda phi, r: phi((r, 0, 0)) - phi((r + 1, 0, 0))
n10 = [int(r*(r + 1)*Nr(p10, r)*10**5) for r in range(1, 7)]; n12 = [int(r*(r + 1)*Nr(p12, r)*10**5) for r in range(1, 7)]
P('N(r) = r(r+1)(phi(r,0,0) - phi(r+1,0,0)) in hundred-thousandths, r = 1..6:  L = 10:', n10, '  L = 12:', n12)
P('spread of N over r = 2..5:  L = 10:', max(n10[1:5]) - min(n10[1:5]), '  L = 12:', max(n12[1:5]) - min(n12[1:5]), '; smaller at L = 12:', (max(n12[1:5]) - min(n12[1:5])) < (max(n10[1:5]) - min(n10[1:5])))
P('r phi(r,0,0) in hundred-thousandths, r = 1..6:  L = 10:', [int(r*p10((r, 0, 0))*10**5) for r in range(1, 7)], '  L = 12:', [int(r*p12((r, 0, 0))*10**5) for r in range(1, 7)])
P('same distance, different direction (L = 12), ratio in thousandths: (2,2,1)/(3,0,0):', int(p12((2, 2, 1))/p12((3, 0, 0))*1000), '; (4,3,0)/(5,0,0):', int(p12((4, 3, 0))/p12((5, 0, 0))*1000), '; (4,4,2)/(6,0,0):', int(p12((4, 4, 2))/p12((6, 0, 0))*1000))
P('pull along an axis as a multiple of the mean pull across the box (L = 12), thousandths, r = 1..6:', [int(Nr(p12, r)*6*(2*r + 1)**2*1000) for r in range(1, 7)])
P()
P('== T1c the lanes 7, 11, 13 of the Safe Basis, with the uniform background ==')
dims = (7, 11, 13); V = 1001; fold = lambda x: tuple(min(a % p, p - a % p) for a, p in zip(x, dims))
reps = list(product(range(4), range(6), range(7))); idx = {r: i for i, r in enumerate(reps)}; m = len(reps)
A3 = np.empty((m, m + 1), dtype=object); A3[:] = 0
for r, i in idx.items():
    A3[i, i] += 6
    for ax in range(3):
        for s in (-1, 1):
            y = list(r); y[ax] += s; A3[i, idx[fold(y)]] -= 1
    A3[i, m] = (V - 1) if r == (0, 0, 0) else -1                       # V times (source - 1/V)
A3[m - 1, :] = 0
for r, i in idx.items(): A3[m - 1, i] = math.prod(1 if a == 0 else 2 for a in r)      # total of the field = 0 replaces one dependent equation
x3 = bareiss_solve(A3); solT = {r: x3[i]/V for r, i in idx.items()}; phiT = lambda x: solT[fold(x)]
eqok = all(6*phiT(x) - sum(phiT(tuple(x[i] + (s if i == ax else 0) for i in range(3))) for ax in range(3) for s in (-1, 1)) == (Fr(V - 1, V) if not any(x) else Fr(-1, V)) for x in product(range(7), range(11), range(13)))
P(f'exact solve on {V} sites ({m} unknowns after folding): L phi = source - 1/{V} at every site: {eqok}; field at the source in millionths: {int(phiT((0, 0, 0))*10**6)}')
E = {7: 25740, 11: 16380, 13: 6930}; XS = rng.integers(1 << 40, 1 << 61, size=20000, dtype=np.int64); XS[:200] = (XS[:200]//1001)*1001
okstep = all(bool(np.all(((XS + s*E[p]) % q) == ((XS % q) + (s if q == p else 0)) % q)) for p in E for s in (-1, 1) for q in (2, 3, 5, 7, 11, 13))
Dn = math.lcm(*[f.denominator for f in solT.values()]); tab = np.empty(dims, dtype=object)
for x in product(range(7), range(11), range(13)): tab[x] = int(phiT(x)*Dn)
val = lambda Z: tab[Z % 7, Z % 11, Z % 13]
lhsm = 6*val(XS) - sum(val(XS + s*E[p]) for p in E for s in (-1, 1)); rhsm = np.array([Dn*(V - 1)//V if z % V == 0 else -Dn//V for z in XS.tolist()], dtype=object)
P(f'on the machine: each lane step e_p moves lane p by one and no other lane: {okstep}; L phi = source - 1/{V} under the lane steps on {int((lhsm == rhsm).sum())} of {len(XS)} sources ({int(sum(1 for z in XS.tolist() if z % V == 0))} of them at the source)')
resT = [box_pull(phiT, 3, r) for r in range(0, 4)]
P('total outward pull across the box of half-side r = 0..3:', [str(p) for p, _ in resT], '; equals 1 - (2r+1)^3/1001:', all(p == 1 - Fr((2*r + 1)**3, V) for r, (p, _) in enumerate(resT)))
P()
P('== the distance law by half-side, with the lift seated at shells 1, 8, 27 ==')
cs = [3, 5, 7, 8, 11, 13, 17, 19, 23, 29, 31, 37, 43, 59, 73, 79, 151, 383, 509, 3041, 30029, 810809]; opn = lambda h: sum(1 for c in cs if c > 2*h + 1)
for k in (3, 2, 1):
    hs = [h for h in range(0, 410000) if opn(h) == k]; P(f'   {k} open directions for half-sides {hs[0]}..{hs[-1]}: the mean pull falls as the power {k - 1} of the box side')
P('   open directions at half-sides 1, 10, 36, 100:', [opn(h) for h in (1, 10, 36, 100)])
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
