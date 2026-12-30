# Cell 23 of the session notebook (notebook.ipynb in this folder).
# Ramanujan's f at the two flanks of the Safe Basis shell (finite fields, from the definition) and his 24n conditions recomputed
# Run run_kqbay3c4bpnm74x8y7b68e736x, admitted 2026-12-29 14:30:51 UTC, 7.4 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time, random
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_ramanujan_flanks.txt'); open(LOG,'w').close()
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
def is_prime(n):
    if n < 2: return False
    d = 2
    while d*d <= n:
        if n % d == 0: return False
        d += 1
    return True
random.seed(2912202611)

PRE = """PREREGISTERED (29 Dec 2026). Ramanujan's third-order f at the flanks of a shell.
W_h = sum_{m<h} z^(m+1) ((1+z)...(1+z^m))^2 at a primitive h-th root of unity z, h odd; f(z) = (4/3) W_h.
Measured closed form (section 19 of the report): W_h = (sigma/2) sum_{|nu|<=(h-1)/2} (3[3|nu] - 1) z^((1 - 4 nu^2)/24), sigma = +1 / -1 for h = 1 / 2 mod 3.
R1 at a flank h = cM + e of any multiple of the Safe Basis shell (M = 30030, e = -1 lower, +1 upper) the sign is the flank's own sign: sigma = e. So f has opposite signs on the two flanks. Tested from the definition in fields above 10^9 for c = 1, 2, 4, 8, 27.
R2 the exponents are minus products of the two neighbours of an even number: (1 - 4 nu^2)/24 = -(2nu - 1)(2nu + 1)/24; the weight-2 terms sit at -(6mu - 1)(6mu + 1)/24 = -(36 mu^2 - 1)/24.
R3 when 24 divides the shell cM, 1/24 on a flank is read by inspection: 1/24 = -e cM/24.
R4 (classical, recomputed here): the partition number p(n) is 0 mod l whenever l divides 24n - 1, for l = 5, 7, 11; Euler's product has a nonzero coefficient at n exactly when 24n + 1 is a square.
MUTANT: sign -e in R1. KILL: one flank, one root, where R1 fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

M = 30030
def field_for(h, floor=10**9):
    k = floor//h + 1
    while not is_prime(k*h + 1): k += 1
    q = k*h + 1; fh = factor(h)
    while True:
        x = random.randrange(2, q-1); g = pow(x, (q-1)//h, q)
        if all(pow(g, h//r, q) != 1 for r in fh): return q, g
def W_def(h, g, q):
    tot = 0; Pm = 1; gm = 1
    for m in range(h):
        if m: gm = gm*g % q; Pm = Pm*(1 + gm) % q
        tot = (tot + (gm*g % q)*Pm % q*Pm) % q
    return tot
def theta(h, g, q):                         # sum_{|nu|<=(h-1)/2} (3[3|nu] - 1) g^((1-4nu^2)/24)
    i24 = inv_mod(24, h); tot = 0
    for nu in range(-(h-1)//2, (h-1)//2 + 1):
        tot += (2 if nu % 3 == 0 else -1)*pow(g, ((1 - 4*nu*nu)*i24) % h, q)
    return tot % q
P('== R1 the sign of f on each flank is the flank\'s own sign ==')
t0 = time.time(); tot = bad = mut = 0
for c in (1, 2, 4, 8, 27):
    for e, side in ((-1, 'lower'), (+1, 'upper')):
        h = c*M + e; q, g = field_for(h); okh = True; mh = 0
        for k in (1, 2, 3):
            gk = pow(g, k, q); w2 = 2*W_def(h, gk, q) % q; th = theta(h, gk, q); tot += 1
            if w2 != (e*th) % q: bad += 1; okh = False
            if w2 == (-e*th) % q: mut += 1; mh += 1
        P(f'  c = {c:2d}, {side} flank h = {h} = {factor(h)}, h mod 3 = {h % 3}, field {q}: 2 W = e * theta with e = {e:+d} at 3 primitive roots: {okh}; opposite sign fits at {mh}')
P(f'R1: {tot} evaluations from the definition, failures {bad}; mutant sign fits at {mut}  ({time.time()-t0:.0f} s)')
P('every multiple of M is a multiple of 3, so cM - 1 = 2 mod 3 and cM + 1 = 1 mod 3 for every c:', all((c*M - 1) % 3 == 2 and (c*M + 1) % 3 == 1 for c in range(1, 2001)))
P()
P('== R2 the exponents as products of neighbours (c = 1 flanks) ==')
for e in (-1, +1):
    h = M + e; q, g = field_for(h); i24 = inv_mod(24, h); w2 = 2*W_def(h, g, q) % q
    third = sum(pow(g, (-(6*mu - 1)*(6*mu + 1)*i24) % h, q) for mu in range(-((h-1)//6), (h-1)//6 + 1))
    full = sum(pow(g, (-(2*nu - 1)*(2*nu + 1)*i24) % h, q) for nu in range(h))
    P(f'  h = {h}: 2 W = e [3 sum_mu z^(-(6mu-1)(6mu+1)/24) - sum_nu z^(-(2nu-1)(2nu+1)/24)]: {w2 == (e*(3*third - full)) % q}; terms in the first sum {2*((h-1)//6) + 1}, in the second {h}')
P('  the first weight-2 exponents -(36 mu^2 - 1)/24 for mu = 1, 2, 3 are -35/24, -143/24, -323/24: 35 = 5 x 7, 143 = 11 x 13, 323 = 17 x 19')
P()
P('== R3 one over 24 by inspection on the flanks of a shell that 24 divides ==')
ok24 = True
for c in (4, 8, 12, 16, 24, 100):
    for e in (-1, +1):
        h = c*M + e; ok24 &= (inv_mod(24, h) == (-e*(c*M//24)) % h)
P('  c = 4, 8, 12, 16, 24, 100 (cM divisible by 24), both flanks: 1/24 = -e cM/24:', ok24, '; at c = 4 the shell is 120120 = 24 x', 120120//24)
P()
P('== R4 the two flanks of 24n in Ramanujan\'s own subjects (recomputed) ==')
N = 4000
p = [1] + [0]*N
for n in range(1, N + 1):
    s = 0; k = 1
    while True:
        a = k*(3*k - 1)//2; b = k*(3*k + 1)//2
        if a > n: break
        s += (-1)**(k+1)*p[n - a]
        if b <= n: s += (-1)**(k+1)*p[n - b]
        k += 1
    p[n] = s
P('  partition numbers p(0..4000) by Euler\'s recurrence; p(100) =', p[100], '; p(243) =', p[243], '=', factor(p[243]) if p[243] < 10**16 else '')
eul = [0]*(N + 1); eul[0] = 1
for m in range(1, N + 1):
    for j in range(N, m - 1, -1): eul[j] -= eul[j - m]
sq = lambda x: math.isqrt(x)**2 == x
P('  Euler product prod(1 - q^m): nonzero coefficient at n exactly when 24n + 1 is a square, n = 0..4000:', all((eul[n] != 0) == sq(24*n + 1) for n in range(N + 1)), '; nonzero coefficients', sum(1 for x in eul if x), ', all +-1:', all(x in (-1, 0, 1) for x in eul))
for l in (5, 7, 11, 13, 17):
    ns = [n for n in range(1, N + 1) if (24*n - 1) % l == 0]; fails = [n for n in ns if p[n] % l]
    P(f'  l = {l}: {len(ns)} values of n below {N+1} with l dividing 24n - 1; p(n) not 0 mod l at {len(fails)}' + (f' (first n = {fails[0]})' if fails else ''))
for dlt in (25, 49, 121, 35, 55, 77, 125, 343):
    ns = [n for n in range(1, N + 1) if (24*n - 1) % dlt == 0]; fails = [n for n in ns if p[n] % dlt]
    P(f'  delta = {dlt}: {len(ns)} values with 24n = 1 mod delta; p(n) not 0 mod delta at {len(fails)}' + (f' (first n = {fails[0]})' if fails else ''))
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
