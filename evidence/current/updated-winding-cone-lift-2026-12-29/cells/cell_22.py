# Cell 22 of the session notebook (notebook.ipynb in this folder).
# Laws of the updated winding in CRAM: subtraction on both sides, midpoint law, null steps, wave law and operator identity, causal spread, composition
# Run run_23w206nynbyb96ts1wnq6tnzw0, admitted 2026-12-29 14:30:50 UTC, 0.8 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time, random
import numpy as np
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_winding_laws.txt'); open(LOG,'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG,'a') as f: f.write(s+'\n')
def factor(n):
    f = {}; d = 2
    while d*d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f

PRE = """PREREGISTERED (29 Dec 2026). The updated winding: shell M = 30030 with both flanks, seated as composite sisters 5 x (M-1) and 13 x (M+1).
g = primary reading; u = lower flank reading (mod M-1); v = upper flank reading (mod M+1); K = floor(X/M).
L1 subtraction: K = u - g (mod M-1) and K = g - v (mod M+1). No multiplier, no inverse.
L2 midpoint: u holds g + K and v holds g - K. Exactly when K <= g <= M-2-K the two flanks alone give both: g = (u+v)/2, K = (u-v)/2.
L3 null steps: stepping every tray by M+1 leaves v fixed (u moves 2); stepping by M-1 leaves u fixed (v moves -2).
L4 wave law: for any whole-number tables F, H the field phi = F[u] + H[v] satisfies phi(X+1) + phi(X-1) = phi(X+M) + phi(X-M). A function of g alone does not.
L5 operator identity in the winding step U: U + U^-1 - U^M - U^-M = - U^-M (U^(M-1) - 1)(U^(M+1) - 1), and the same with cM in place of M.
L6 causal spread: a unit disturbance under phi[K+1](g) = phi[K](g+1) + phi[K](g-1) - phi[K-1](g) stays inside |g - g0| <= K, with fronts of size 1 moving one phase step per winding.
L7 composition: multiplying two sources multiplies u and multiplies v; in (phase, winding) pairs that is (g1 g2 + K1 K2, g1 K2 + K1 g2), which keeps g^2 - K^2 multiplicative.
MUTANTS that must fail: plus signs in L4 (the elliptic combination); L2 outside its window; L3 with step M.
KILL: one source where a law fails inside its stated range."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

M = 30030; LANES = [2, 3, 5, 7, 11, 13]; STD7 = [34, 57, 115, 203, 341, 481, 584]
TLO, TUP = 5*(M - 1), 13*(M + 1); SIS = STD7 + [TLO, TUP]
PAIRS = [(A, B, math.gcd(A, B)) for i, A in enumerate(SIS) for B in SIS[i+1:] if math.gcd(A, B) > 1]
def load(X): return {'g': X % M, 'lane': {p: X % p for p in LANES}, 's': {A: X % A for A in SIS}}
def step(st, e, only=None):
    if only is not None:
        s = dict(st['s']); s[only] = (s[only] + e % only) % only; return {'g': st['g'], 'lane': st['lane'], 's': s}
    return {'g': (st['g'] + e % M) % M, 'lane': {p: (st['lane'][p] + e % p) % p for p in LANES}, 's': {A: (st['s'][A] + e % A) % A for A in SIS}}
def gate(st):
    ok = np.ones(len(st['g']), dtype=bool)
    for p in LANES: ok &= (st['lane'][p] == st['g'] % p)
    for A in SIS: ok &= ((st['s'][A] - st['g']) % math.gcd(M, A) == 0)
    for A, B, gg in PAIRS: ok &= ((st['s'][A] - st['s'][B]) % gg == 0)
    return ok
U_ = lambda st: st['s'][TLO] % (M - 1)
V_ = lambda st: st['s'][TUP] % (M + 1)
rng = np.random.default_rng(29122026_3); n = 200_000
X0 = rng.integers(1 << 40, 1 << 61, size=n, dtype=np.int64); st0 = load(X0); K0 = X0//M

P('== setup and controls (instance contract) ==')
cov = sorted(set().union(*[set(factor(math.gcd(M, A)).keys()) for A in SIS]))
P('primary S6', LANES, 'M', M, '; sisters', SIS, '; d =', [math.gcd(M, A) for A in SIS], '; lanes guarded', cov, '; coprime sisters: 0')
P('valid sources accepted:', int(gate(st0).sum()), 'of', n, '(each loaded at its own offset; steps act on readings, all trays together; K read at the boundary only)')
m1 = {**st0, 's': {**st0['s'], 34: (st0['s'][34] + 1) % 34}}
m3 = {**st0, 's': {**st0['s'], TLO: np.roll(st0['s'][TLO], 1)}}
m4 = {**st0, 'lane': {**st0['lane'], 2: (st0['lane'][2] + 1) % 2}}
P('controls refused: tray 34 off by one', int((~gate(m1)).sum()), '; lower flank tray stepped alone', int((~gate(step(st0, 1, only=TLO))).sum()), '; foreign reading on the lower flank tray (arithmetic only)', int((~gate(m3)).sum()), '; lane 2 off by one', int((~gate(m4)).sum()))
P()

P('== L1 the winding by one modular subtraction, on each side ==')
P('lower: K = u - g mod', M - 1, ': exact', int(((U_(st0) - st0['g']) % (M - 1) == K0 % (M - 1)).sum()), 'of', n)
P('upper: K = g - v mod', M + 1, ': exact', int(((st0['g'] - V_(st0)) % (M + 1) == K0 % (M + 1)).sum()), 'of', n)
P('straight from the composite tray readings, no reduction first: lower', int(((st0['s'][TLO] - st0['g']) % (M - 1) == K0 % (M - 1)).sum()), '; upper', int(((st0['g'] - st0['s'][TUP]) % (M + 1) == K0 % (M + 1)).sum()))
P()

P('== L2 midpoint: the two flanks alone give phase and winding ==')
Kd = rng.integers(0, 3000, size=n, dtype=np.int64); gd = rng.integers(0, M, size=n, dtype=np.int64); Xd = gd + M*Kd; sd = load(Xd)
u, v = U_(sd), V_(sd); inside = (Kd <= gd) & (gd <= M - 2 - Kd)
hit = ((u + v) == 2*gd) & ((u - v) == 2*Kd)
P(f'sources with windings below 3000: {int(inside.sum())} inside K <= g <= M-2-K, {int((~inside).sum())} outside')
P(f'inside: g = (u+v)/2 and K = (u-v)/2 on {int((hit & inside).sum())} of {int(inside.sum())}; outside (mutant): holds on {int((hit & ~inside).sum())} of {int((~inside).sum())}')
P(f'inside, u = g + K and v = g - K as whole numbers: {bool(np.all(u[inside] == (gd + Kd)[inside]) and np.all(v[inside] == (gd - Kd)[inside]))}')
P()

P('== L3 null steps ==')
sa = step(st0, M + 1); sb = step(st0, M - 1); sc = step(st0, M)
P('step M+1: locks hold', bool(gate(sa).all()), '; v unchanged', bool(np.array_equal(V_(sa), V_(st0))), '; u moves by 2', bool(np.all((U_(sa) - U_(st0)) % (M - 1) == 2)))
P('step M-1: locks hold', bool(gate(sb).all()), '; u unchanged', bool(np.array_equal(U_(sb), U_(st0))), '; v moves by -2', bool(np.all((V_(sb) - V_(st0)) % (M + 1) == (M + 1) - 2)))
P('mutant, step M: u unchanged on', int((U_(sc) == U_(st0)).sum()), '; v unchanged on', int((V_(sc) == V_(st0)).sum()), 'of', n)
P()

P('== L4 wave law ==')
F = rng.integers(-1000, 1001, size=M - 1, dtype=np.int64); H = rng.integers(-1000, 1001, size=M + 1, dtype=np.int64); G = rng.integers(-1000, 1001, size=M, dtype=np.int64)
phi = lambda st: F[U_(st)] + H[V_(st)]
sp, sm, sP, sM = step(st0, 1), step(st0, -1), step(st0, M), step(st0, -M)
wave = phi(sp) + phi(sm) - phi(sP) - phi(sM)
ell = phi(sp) + phi(sm) + phi(sP) + phi(sM) - 4*phi(st0)
gw = G[sp['g']] + G[sm['g']] - G[sP['g']] - G[sM['g']]
P(f'phi = F[u] + H[v], random whole-number tables: phi(X+1) + phi(X-1) - phi(X+M) - phi(X-M) = 0 on {int((wave == 0).sum())} of {n}')
P(f'mutant, plus signs (elliptic combination) = 0 on {int((ell == 0).sum())} of {n}; a function of the phase g alone gives 0 under the wave combination on {int((gw == 0).sum())} of {n}')
P()

P('== L5 operator identity (exact whole-number polynomial arithmetic in U) ==')
def lmul(a, b):
    out = {}
    for i, x in a.items():
        for j, y in b.items(): out[i+j] = out.get(i+j, 0) + x*y
    return {k: c for k, c in out.items() if c}
for c in (1, 2, 4, 8, 27):
    S = c*M; lhs = {1: 1, -1: 1, S: -1, -S: -1}
    rhs = lmul(lmul({-S: -1}, {S - 1: 1, 0: -1}), {S + 1: 1, 0: -1})
    P(f'  shell {S}: U + U^-1 - U^S - U^-S = -U^-S (U^(S-1) - 1)(U^(S+1) - 1): {lhs == rhs}')
ell = {1: 1, -1: 1, M: 1, -M: 1, 0: -4}
P('  the elliptic operator U + U^-1 + U^M + U^-M - 4 at U^(M-1) = 1 (a function of the lower flank): reduces to', {k % (M - 1): 0 for k in ell} and (lambda r: {k: c for k, c in r.items() if c})({e: sum(c for k, c in ell.items() if k % (M - 1) == e) for e in set(k % (M - 1) for k in ell)}), '(not zero)')
P()

P('== L6 causal spread on the phase ring, time = winding ==')
g0 = 15015; prev = np.zeros(M, dtype=np.int64); cur = np.zeros(M, dtype=np.int64); cur[g0] = 1; okc = True; okp = True; Tmax = 1000
d = (np.arange(M) - g0 + M//2) % M - M//2
for K in range(1, Tmax + 1):
    nxt = np.roll(cur, 1) + np.roll(cur, -1) - prev; prev, cur = cur, nxt
    okc &= bool(np.all(cur[np.abs(d) > K] == 0)) and cur[(g0 + K) % M] == 1 and cur[(g0 - K) % M] == 1
    okp &= bool(np.array_equal(cur, ((np.abs(d) <= K) & ((d - K) % 2 == 0)).astype(np.int64)))
P(f'{Tmax} windings from a unit disturbance at g0 = {g0}: nothing outside |g - g0| <= K and both fronts equal 1 at every winding: {okc}; the field is 1 on every second site inside the cone and 0 elsewhere: {okp}')
P()

P('== L7 composition ==')
Xa = rng.integers(1, 1 << 30, size=n, dtype=np.int64); Xb = rng.integers(1, 1 << 30, size=n, dtype=np.int64)
sa_, sb_, sz_ = load(Xa), load(Xb), load(Xa*Xb)
g1, K1, g2, K2 = Xa % M, Xa//M, Xb % M, Xb//M
a_ = g1*g2 + K1*K2; b_ = g1*K2 + K1*g2
P('product source passes every lock:', bool(gate(sz_).all()), '; u(XY) = u(X) u(Y):', bool(np.all(U_(sz_) == (U_(sa_)*U_(sb_)) % (M - 1))), '; v(XY) = v(X) v(Y):', bool(np.all(V_(sz_) == (V_(sa_)*V_(sb_)) % (M + 1))))
P('pair law: u(XY) = a + b and v(XY) = a - b with a = g1 g2 + K1 K2, b = g1 K2 + K1 g2:', bool(np.all(U_(sz_) == (a_ + b_) % (M - 1)) and np.all(V_(sz_) == (a_ - b_) % (M + 1))))
okb = okv = True
for i in range(2000):
    A1, B1, A2, B2 = int(g1[i]), int(K1[i]), int(g2[i]), int(K2[i]); aa, bb = A1*A2 + B1*B2, A1*B2 + B1*A2
    okb &= ((A1*A1 - B1*B1)*(A2*A2 - B2*B2) == aa*aa - bb*bb)
    if A1 and A2 and aa: okv &= (Fr(bb, aa) == (Fr(B1, A1) + Fr(B2, A2))/(1 + Fr(B1, A1)*Fr(B2, A2)))
P('(g1^2 - K1^2)(g2^2 - K2^2) = a^2 - b^2 on 2000 pairs, whole numbers:', okb, '; b/a = (K1/g1 + K2/g2)/(1 + (K1/g1)(K2/g2)) as exact fractions:', okv)
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
