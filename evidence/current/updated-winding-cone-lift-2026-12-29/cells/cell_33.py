# Cell 33 of the session notebook (notebook.ipynb in this folder).
# The Archimedes lead: sections of the cone against the enclosing cylinder, the sphere as cylinder minus double cone, the content parabola of a steady source, sections on the 36 x 37 x 73 and 7 x 11 …
# Run run_4591w9f8rka8s4a5tvkatv2q7r, admitted 2026-12-29 18:58:41 UTC, 0.3 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, time
import numpy as np
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
LOG = os.path.join(CACHE, 'log_archimedes_sections.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
PRE = """PREREGISTERED (29 Dec 2026, afternoon). The Archimedes lead: whole-number sections of the cone.
A1 (cone in cylinder). In d open directions the sites a disturbance can reach in t windings are those within t steps (sum of the d coordinate distances). With A_t their number and the cylinder taken as the last section repeated: sum_{t=0..T} A_t / ((T+1) A_T) is (T+1)/(2T+1) for d = 1, (2T^2+4T+3)/(3(2T^2+2T+1)) for d = 2, and tends to 1/(d+1): one third at two open directions, as for Archimedes' cone in its cylinder.
A2 (sphere = cylinder minus double cone, section by section). With square sections in two directions, cylinder (2T+1)^2 and double cone (2|t|+1)^2 for t = -T..T, the difference is 4 (T(T+1) - |t|(|t|+1)), the whole-number form of R^2 - z^2. The three totals tend to 1 : 2 : 3.
A3 (the content of a steady source is a parabola). Under the wave law with a unit source switched on at winding 0, the total field at winding K is exactly K(K+1)/2 in 1, 2 and 3 open directions (weights 1; 1/2 each; 1/3 each), and 5 times that for a source of strength 5. Its running total over the enclosing rectangle is exactly (T+2)/(3(T+1)), which tends to one third.
A4 (the trays). On the trays 36 x 37 x 73 and on the lanes 7 x 11 x 13 the sections equal the open-space sections until the first tray wraps: last equal winding 17 and 3; every site is reached at winding 72 and 14.
A5 (the spiral). A source X is the point at angle g/M of a turn and radius K + g/M = X/M: radius grows one winding per turn. The sum of g^2 over one turn divided by M^3 is exactly (M-1)(2M-1)/(6 M^2), which tends to one third.
KILL: one T, K or t where a stated equality fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()
def ball(d, t):                                   # sites of Z^d within t steps
    if d == 0: return 1
    return sum(ball(d - 1, t - abs(x)) for x in range(-t, t + 1))
import functools; ball = functools.lru_cache(None)(ball)
P('== A1 the cone inside its cylinder ==')
ok1 = all(Fr(sum(ball(1, t) for t in range(T + 1)), (T + 1)*ball(1, T)) == Fr(T + 1, 2*T + 1) for T in range(0, 200))
ok2 = all(Fr(sum(ball(2, t) for t in range(T + 1)), (T + 1)*ball(2, T)) == Fr(2*T*T + 4*T + 3, 3*(2*T*T + 2*T + 1)) for T in range(0, 200))
P('sections A_t for t = 0..6:  d = 1:', [ball(1, t) for t in range(7)], ' d = 2:', [ball(2, t) for t in range(7)], ' d = 3:', [ball(3, t) for t in range(7)])
P(f'closed forms hold for T = 0..199: d = 1 {ok1}; d = 2 {ok2}')
for d in (1, 2, 3):
    P(f'   d = {d}: cone over cylinder at T = 10, 100:', [str(Fr(sum(ball(d, t) for t in range(T + 1)), (T + 1)*ball(d, T))) for T in (10, 100)], '; millionths at T = 100:', int(Fr(sum(ball(d, t) for t in range(101)), 101*ball(d, 100))*10**6), f'(limit 1/{d+1})')
P()
P('== A2 sphere = cylinder minus double cone, section by section ==')
ok = True
for T in range(0, 400):
    cyl = [(2*T + 1)**2]*(2*T + 1); cone = [(2*abs(t) + 1)**2 for t in range(-T, T + 1)]; sph = [c - k for c, k in zip(cyl, cone)]
    ok &= all(s == 4*(T*(T + 1) - abs(t)*(abs(t) + 1)) for s, t in zip(sph, range(-T, T + 1)))
T = 100; cyl = (2*T + 1)**3; cone = sum((2*abs(t) + 1)**2 for t in range(-T, T + 1))
P(f'section identity for every T up to 399 and every t: {ok}; at T = 100: double cone / cylinder = {Fr(cone, cyl)} ({int(Fr(cone, cyl)*10**6)} millionths), sphere / cylinder = {Fr(cyl - cone, cyl)} ({int(Fr(cyl - cone, cyl)*10**6)} millionths)')
P()
P('== A3 the content of a steady source ==')
def content(d, K_max, strength=1):
    L = K_max + 2; shape = (2*L + 1,)*d; Z = lambda: np.zeros(shape, dtype=object)
    prev, cur = Z(), Z(); c0 = (L,)*d; out = []                      # field times d^K ; weights 1/d each
    for K in range(1, K_max + 1):
        nbs = sum(np.roll(cur, 1, axis=ax) + np.roll(cur, -1, axis=ax) for ax in range(d))
        new = nbs - d*d*prev                                         # d^(K) phi[K] = sum nbrs of d^(K-1) phi[K-1] - d^2 d^(K-2) phi[K-2]
        new[c0] += strength*d**K
        prev, cur = cur, new; out.append(Fr(int(cur.sum()), d**K))
    return out
t0 = time.time()
for d, KM in ((1, 60), (2, 40), (3, 22)):
    c = content(d, KM); c5 = content(d, min(KM, 12), strength=5)
    P(f'd = {d}, weights 1/{d} each, {KM} windings: total field = K(K+1)/2 at every winding: {all(v == Fr(K*(K + 1), 2) for K, v in enumerate(c, start=1))}; strength 5 gives 5 times that: {all(v == Fr(5*K*(K + 1), 2) for K, v in enumerate(c5, start=1))}')
okq = all(Fr(sum(K*(K + 1)//2 for K in range(0, T + 1)), (T + 1)*(T*(T + 1)//2)) == Fr(T + 2, 3*(T + 1)) for T in range(1, 500))
P(f'running total over the enclosing rectangle = (T+2)/(3(T+1)) for T = 1..499: {okq}; at T = 100: {Fr(102, 303)} ({int(Fr(102, 303)*10**6)} millionths)  ({time.time()-t0:.0f} s)')
P()
P('== A4 sections on the trays ==')
def torus_sections(dims):
    reach = np.zeros(dims, dtype=bool); reach[(0,)*len(dims)] = True; out = [1]
    while not reach.all():
        new = reach.copy()
        for ax in range(len(dims)): new |= np.roll(reach, 1, axis=ax) | np.roll(reach, -1, axis=ax)
        reach = new; out.append(int(reach.sum()))
    return out
for dims in ((36, 37, 73), (7, 11, 13)):
    s = torus_sections(dims); same = [t for t in range(len(s)) if s[t] == ball(3, t)]
    P(f'trays {dims} ({math.prod(dims)} sites): sections equal the open-space sections up to winding {max(same)}; first difference at {max(same)+1}: {s[max(same)+1]} against {ball(3, max(same)+1)}; every site reached at winding {len(s)-1}; sum of the sections up to the last open winding over the cylinder: {Fr(sum(s[:max(same)+1]), (max(same)+1)*s[max(same)])}')
P()
P('== A5 the spiral ==')
M = 30030; rng = np.random.default_rng(29122026_11); X = rng.integers(1 << 40, 1 << 61, size=200_000, dtype=np.int64)
g = X % M; v = X % (M + 1); K = (g - v) % (M + 1)
P('radius K + g/M equals X/M (as M K + g = X, with K read on the upper flank, sources taken modulo M(M+1)):', int(((M*K + g) == X % (M*(M + 1))).sum()), 'of 200000')
tot = Fr(sum(x*x for x in range(M)), M**3)
P(f'sum of g^2 over one turn / M^3 = (M-1)(2M-1)/(6 M^2): {tot == Fr((M - 1)*(2*M - 1), 6*M*M)}; value {tot} = {int(tot*10**9)} billionths; M-1 = {M-1} and 2M-1 = {2*M-1} are the lower flanks of the shells M and 2M')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
