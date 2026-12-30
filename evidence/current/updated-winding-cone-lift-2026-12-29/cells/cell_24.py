# Cell 24 of the session notebook (notebook.ipynb in this folder).
# Gravity checks on the updated winding: lane flank pairs, static sector, switched-on source and its cone, exact energy and lane weights, shell multiple as cone slope, base-M mirror, open directions
# Run run_herxhf70xz87xbfep32pgpxm6n, admitted 2026-12-29 14:39:04 UTC, 1.3 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib
import numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_gravity_on_the_cone.txt'); open(LOG,'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG,'a') as f: f.write(s+'\n')
def egcd(a, b):
    x0, x1, y0, y1 = 1, 0, 0, 1
    while b:
        q = a//b; a, b = b, a - q*b; x0, x1 = x1, x0 - q*x1; y0, y1 = y1, y0 - q*y1
    return a, x0, y0
def inv_mod(a, m):
    g, x, _ = egcd(a % m, m); assert g == 1; return x % m
def factor(n):
    f = {}; d = 2
    while d*d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f
def lmul(a, b):
    out = {}
    for i, x in a.items():
        for j, y in b.items(): out[i+j] = out.get(i+j, 0) + x*y
    return {k: c for k, c in out.items() if c}

PRE = """PREREGISTERED (29 Dec 2026). Gravity checks on the updated winding. U = step every tray by 1; T = U^M = one winding; S_p = U^(e_p) = one step of lane p alone (e_p = lane idempotent).
G1 lane flanks: S_p + S_p^-1 - T - T^-1 = -T^-1 (U^(M-e_p) - 1)(U^(M+e_p) - 1). So a field F[X mod (M-e_p)] + H[X mod (M+e_p)] satisfies phi(X+e_p) + phi(X-e_p) = phi(X+M) + phi(X-M). Both lane trays overlap the Safe Basis with d = M/p; the contract's overlapping-sister read gives K mod (p-k) and K mod (p+k), k = (M/p)^-1 mod p.
G2 static sector: a field of the primary reading alone is unchanged by T; on it the winding part of the wave law is zero.
G3 switched-on source at phase g0 from winding 0, field zero before: phi[K](d) = floor((K+1-|d|)/2) for |d| <= K-1 and 0 outside; inside, the two-site slope equals the static slope: 2 phi(d) - 2 phi(d+2) = 2 for 0 <= d <= K-3.
G4 energy E = sum (phi[K+1]-phi[K])^2 + w sum over directions and sites of (D phi[K+1])(D phi[K]) is the same at every winding, for any weight w. Three directions (lanes 7, 11, 13), unit disturbance: at w = 1 the field passes 10^20 within 60 windings; at w = 1/3 it stays below 10.
G5 shell multiple = cone slope: at shell 8M the step 8M+1 fixes the upper flank reading, moves phase by 1 and winding by 8 (9 on a phase wrap); fields on the flanks 8M-1, 8M+1 satisfy the wave law with winding step 8, not with winding step 1 (mutant).
G6 the mirror: with base-M digits d0..d4 of the source, lower flank reading = (d0+d1+d2+d3+d4) mod (M-1), upper = (d0-d1+d2-d3+d4) mod (M+1).
G7 open directions: prime-power components of the lcm of all trays; open at half-side h = components above 2h+1. Reproduce 36..74 for the standard seven with upper flanks M+1, 8M+1, 27M+1; then with both flanks seated (5 x lower, 13 x upper).
KILL: one source or one winding where a stated equality fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

M = 30030; LANES = [2, 3, 5, 7, 11, 13]; STD7 = [34, 57, 115, 203, 341, 481, 584]
rng = np.random.default_rng(29122026_4); n = 200_000
X0 = rng.integers(1 << 40, 1 << 61, size=n, dtype=np.int64); g = X0 % M; K0 = X0//M

P('== G1 each lane has its own pair of flank trays ==')
E = {p: ((M//p)*inv_mod(M//p, p)) % M for p in LANES}
P('lane idempotents by extended Euclid:', E, '; their sum', sum(E.values()), '= 1 +', (sum(E.values()) - 1)//M, 'x M')
P('  lane | e_p   | lower tray M-e_p | upper tray M+e_p | d = gcd with M | reads K mod | identity | wave law on 200000 | K reads exact (lower, upper)')
for p in LANES:
    e = E[p]; lo, up = M - e, M + e; k = e//(M//p)
    ident = ({e: 1, -e: 1, M: -1, -M: -1} == lmul(lmul({-M: -1}, {M - e: 1, 0: -1}), {M + e: 1, 0: -1}))
    F = rng.integers(-1000, 1001, size=lo, dtype=np.int64); H = rng.integers(-1000, 1001, size=up, dtype=np.int64)
    rl, ru = X0 % lo, X0 % up
    phi = lambda s: F[(rl + s) % lo] + H[(ru + s) % up]
    wave = int(((phi(e) + phi(-e) - phi(M) - phi(-M)) == 0).sum())
    reads = []
    for A, r in ((lo, rl), (up, ru)):
        d = math.gcd(M, A); a = A//d
        if a == 1: reads.append('none (a = 1)')
        else:
            lock = bool(np.all((r - g) % d == 0)); kk = (((r - g)//d) * inv_mod(M//d, a)) % a
            reads.append(f'{int((kk == K0 % a).sum())} (lock {lock})')
    P(f'  {p:4d} | {e:5d} | {lo:6d} = {M//p} x {p-k:2d} | {up:6d} = {M//p} x {p+k:2d} | {M//p:5d} | {p-k}, {p+k} | {ident} | {wave} | {reads[0]}, {reads[1]}')
P()

P('== G2 static sector ==')
G = rng.integers(-1000, 1001, size=M, dtype=np.int64)
P('field of the primary reading alone: unchanged by one winding forward and back on', int(((G[(g + M) % M] == G[g]) & (G[(g - M) % M] == G[g])).sum()), 'of', n, '; so on it the wave law is the phase operator alone')
P()

P('== G3 a source switched on at winding 0 ==')
g0 = 15015; dd = (np.arange(M) - g0 + M//2) % M - M//2; ad = np.abs(dd)
prev = np.zeros(M, dtype=np.int64); cur = np.zeros(M, dtype=np.int64); src = np.zeros(M, dtype=np.int64); src[g0] = 1
ok_form = ok_out = ok_slope = True; Tmax = 1000
for K in range(1, Tmax + 1):
    nxt = np.roll(cur, 1) + np.roll(cur, -1) - prev + src; prev, cur = cur, nxt
    ok_form &= bool(np.array_equal(cur, np.where(ad <= K - 1, (K + 1 - ad)//2, 0)))
    ok_out &= bool(np.all(cur[ad > K - 1] == 0))
    if K >= 3:
        idx = np.arange(0, K - 2)
        ok_slope &= bool(np.all(2*cur[(g0 + idx) % M] - 2*cur[(g0 + idx + 2) % M] == 2))
P(f'{Tmax} windings: closed form holds at every winding and site: {ok_form}; zero outside |d| <= K-1: {ok_out}; inside, two-site slope equals the static slope at every site: {ok_slope}')
P('field at winding 1000: at the source', int(cur[g0]), '; 10 steps away', int(cur[g0 + 10]), '; 998 steps away', int(cur[g0 + 998]), '; 999 steps away', int(cur[g0 + 999]), '; 1000 steps away', int(cur[g0 + 1000]))
P()

P('== G4 exact energy, and the weight of three directions ==')
nr = 1001; p0 = np.array([int(x) for x in rng.integers(-1000, 1001, size=nr)], dtype=object); p1 = np.array([int(x) for x in rng.integers(-1000, 1001, size=nr)], dtype=object)
D = lambda f, ax=0: np.roll(f, -1, axis=ax) - f
E1 = lambda a, b: int(((a - b)*(a - b)).sum() + (D(a)*D(b)).sum())
e0 = E1(p1, p0); okE = True
for K in range(500):
    p2 = np.roll(p1, 1) + np.roll(p1, -1) - p0; p0, p1 = p1, p2; okE &= (E1(p1, p0) == e0)
P(f'one direction, weight 1, ring of {nr}, random whole-number start, 500 windings: energy {e0} at every winding: {okE}')
shape = (7, 11, 13)
def run3(scaled):
    a0 = np.zeros(shape, dtype=object); a0[:] = 0; a1 = np.zeros(shape, dtype=object); a1[:] = 0; a1[0, 0, 0] = 1   # phi[-1] = 0, phi[0] = unit
    mx = []; ok = True; e_first = None
    for K in range(60):
        nb = sum(np.roll(a1, 1, axis=ax) + np.roll(a1, -1, axis=ax) for ax in range(3))
        a2 = (nb - 9*a0) if scaled else (nb - 4*a1 - a0)          # scaled: N[K] = 3^K phi[K], weight 1/3 each
        if scaled: en = int(((a2 - 3*a1)*(a2 - 3*a1)).sum() + sum((D(a2, ax)*D(a1, ax)).sum() for ax in range(3)))
        else: en = int(((a2 - a1)*(a2 - a1)).sum() + sum((D(a2, ax)*D(a1, ax)).sum() for ax in range(3)))
        if e_first is None: e_first = en
        ok &= (en == e_first*(9**K if scaled else 1))
        a0, a1 = a1, a2; mx.append(max(abs(int(v)) for v in a1.flat))
    return mx, ok, e_first
mx1, ok1, ef1 = run3(False); mx3, ok3, ef3 = run3(True)
P(f'three directions (lanes 7, 11, 13; {7*11*13} sites), weight 1 each: energy {ef1} at every winding: {ok1}; largest |field| at winding 60 has {len(str(mx1[-1]))} digits; first winding above 10^20: {next(i + 1 for i, v in enumerate(mx1) if v > 10**20)}')
below = all(v < 10*3**(i + 1) for i, v in enumerate(mx3))
P(f'three directions, weight 1/3 each: energy conserved at every winding (whole numbers, scaled by 9^K): {ok3}; largest |field| below 10 at all 60 windings: {below}; largest |field| over the 60 windings, in thousandths: {max((1000*v)//3**(i + 1) for i, v in enumerate(mx3))}')
P()

P('== G5 the shell multiple is the slope of the cone ==')
c = 8; S = c*M; lo, up = S - 1, S + 1
F = rng.integers(-1000, 1001, size=lo, dtype=np.int64); H = rng.integers(-1000, 1001, size=up, dtype=np.int64)
rl, ru = X0 % lo, X0 % up
phi = lambda s: F[(rl + s) % lo] + H[(ru + s) % up]
P(f'shell {S}: fields on the flanks {lo}, {up}: phi(X+1) + phi(X-1) = phi(X+8M) + phi(X-8M) on', int(((phi(1) + phi(-1) - phi(S) - phi(-S)) == 0).sum()), 'of', n, '; mutant with one winding (M) in place of eight holds on', int(((phi(1) + phi(-1) - phi(M) - phi(-M)) == 0).sum()))
Kr = lambda gg, ss: (c*(gg - ss)) % up                              # K by one subtraction on the upper flank, multiplier c
g2 = (g + (S + 1) % M) % M; ru2 = (ru + (S + 1)) % up; dK = (Kr(g2, ru2) - Kr(g, ru)) % up
P(f'step 8M+1 on all readings: upper flank reading unchanged: {bool(np.array_equal(ru2, ru))}; phase moves by 1: {bool(np.all((g2 - g) % M == 1))}; winding read moves by 8 where the phase does not wrap: {bool(np.all(dK[g < M - 1] == 8))}; by 9 where it wraps: {bool(np.all(dK[g == M - 1] == 9))} ({int((g == M - 1).sum())} wraps in the sample)')
P()

P('== G6 the mirror: digit sum and alternating digit sum in base M ==')
t = X0.copy(); dig = []
for i in range(5): dig.append(t % M); t = t//M
P('five base-M digits cover the sources:', bool(np.all(t == 0)), '; lower flank reading = digit sum mod M-1 on', int(((dig[0] + dig[1] + dig[2] + dig[3] + dig[4]) % (M - 1) == X0 % (M - 1)).sum()), '; upper flank reading = alternating digit sum mod M+1 on', int(((dig[0] - dig[1] + dig[2] - dig[3] + dig[4]) % (M + 1) == X0 % (M + 1)).sum()), 'of', n)
P()

P('== G7 open directions with the cone lift seated ==')
def comps(trays):
    f = {}
    for A in trays:
        for q, ex in factor(A).items(): f[q] = max(f.get(q, 0), ex)
    return sorted(q**ex for q, ex in f.items())
def window3(cs):
    s = sorted(cs, reverse=True); c3, c4 = s[2], s[3]; return -(-(c4 - 1)//2), (c3 - 2)//2
base = [M] + STD7
up_only = base + [k*M + 1 for k in (1, 8, 27)]
both = base + [5*(k*M - 1) for k in (1, 8, 27)] + [13*(k*M + 1) for k in (1, 8, 27)]
for name, tr in (('standard seven + upper flanks at shells 1, 8, 27', up_only), ('standard seven + both flanks seated (5 x lower, 13 x upper)', both)):
    cs = comps(tr); lo3, hi3 = window3(cs)
    brute = [h for h in range(0, 3000) if sum(1 for x in cs if x > 2*h + 1) == 3]
    P(f'{name}: {len(cs)} components {cs}')
    P(f'   exactly three open for half-sides {lo3}..{hi3} ({hi3 - lo3 + 1} sizes); direct count agrees: {brute[0] == lo3 and brute[-1] == hi3 and len(brute) == hi3 - lo3 + 1}; open at half-side 100: {sum(1 for x in cs if x > 201)}, at 1000: {sum(1 for x in cs if x > 2001)}')
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
