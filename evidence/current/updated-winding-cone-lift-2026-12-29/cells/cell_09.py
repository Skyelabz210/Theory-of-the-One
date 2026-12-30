# Cell 9 of the session notebook (notebook.ipynb in this folder).
# Gravity assumptions under the instance contract: lawful steps, independent directions as components of the locked machine, open-direction counts, energy identity on the Safe Basis torus
# Run run_36tj5as4y5wy9q8k3t9xt6qtck, admitted 2026-12-29 13:29:54 UTC, 4.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time
import numpy as np
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_t13_directions.txt'); open(LOG,'w').close()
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

PRE = """PREREGISTERED (29 Dec 2026). Locked machine = Safe Basis S6 (M = 30030) with sisters, all stepped together.
D1 every lawful step is a power of the winding step U; the independent directions are the coprime components of L = lcm of all trays; the step of one component is U^E with E its idempotent; the engine step is their product.
D2 with trays 36, 37, 73 on the Safe Basis, 37 and 73 are new directions and 36 only deepens lanes 2 and 3 (to 4 and 9); as a star lift by itself (36, 37, 73) has three directions.
D3 the number of open directions at box half-side h is the number of components larger than 2h+1.
D4 on the Safe Basis torus the lanewise operator built from lawful steps has the energy identities E_min = -(1/2) rho.phi and E(phi+delta) - E(phi) = (1/2) delta.L.delta >= 0, in integers.
KILL: a component step that moves a second component or breaks a lock; a control that passes when it must refuse; an identity off by one unit."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

M = 30030; LANES = [2, 3, 5, 7, 11, 13]
STD7 = [34, 57, 115, 203, 341, 481, 584]            # the seven sisters of the dccms contract set-up
STAR = [36, 37, 73]
SIS = STD7 + STAR

# ---------- configuration gates (before runtime) ----------
P('== setup and configuration gates ==')
def coverage(sis):
    cov = set()
    for A in sis: cov |= set(factor(math.gcd(M, A)).keys())
    return sorted(cov)
def Rred(sis):
    R = 1
    for A in sis:
        a = A//math.gcd(M, A); R = R*a//math.gcd(R, a)
    return R
P('primary S6 =', LANES, 'M =', M)
for name, sis in [('bare star drop {36, 37, 73}', STAR), ('standard seven', STD7), ('standard seven + 36, 37, 73', SIS)]:
    cov = coverage(sis); R = Rred(sis)
    P(f'{name}: lanes guarded {cov}; covers S6: {cov == LANES}; even sister: {any(A % 2 == 0 for A in sis)}; sister on lane 11: {any(A % 11 == 0 for A in sis)}; R = lcm(A/d) = {R}')
P('coverage gate: the bare drop guards lanes 2 and 3 only, so by the contract it does not run alone. It runs on top of the standard seven.')
P('sisters, d = gcd(M, A), reduced period a = A/d:', [(A, math.gcd(M, A), A//math.gcd(M, A)) for A in SIS])
P('481 = 13 * 37 and 584 = 8 * 73: the standard seven already carry 37 and 73.')
L = M
for A in SIS: L = L*A//math.gcd(L, A)
comps = sorted(p**e for p, e in factor(L).items())
P('L = lcm of all trays =', L, '= M * R:', L == M*Rred(SIS)); P('coprime components of L:', comps)
P()

# ---------- load sources (I/O boundary), then readings only ----------
rng = np.random.default_rng(20261229); n = 200_000
X0 = rng.integers(1, L, size=n, dtype=np.int64)       # the sources; each source's own offset, none started at 0
src = np.arange(n, dtype=np.int64)                    # source tag (SameSource binding)
def load(X):
    return {'g': X % M, 'lane': {p: X % p for p in LANES}, 's': {A: X % A for A in SIS}}
def step(st, e):                                      # lawful update: every tray adds e mod its own modulus
    return {'g': (st['g'] + e % M) % M, 'lane': {p: (st['lane'][p] + e % p) % p for p in LANES}, 's': {A: (st['s'][A] + e % A) % A for A in SIS}}
def defect(st, A, a):                                 # contract formula, literal: D_a = r_a - r_A - A*(kappa_full mod a), kappa_full = (g - r_A) mod M
    kf = (st['g'] - st['s'][A]) % M
    return (st['lane'][a] - st['s'][A] - A*(kf % a)) % a
def gate(st, tag_primary, tag_sister):
    ok = np.ones(len(st['g']), dtype=bool)
    for p in LANES: ok &= (st['lane'][p] == st['g'] % p)
    for A in SIS:
        d = math.gcd(M, A)
        ok &= ((st['s'][A] - st['g']) % d == 0)
    for i, A in enumerate(SIS):
        for B in SIS[i+1:]:
            gg = math.gcd(A, B)
            if gg > 1: ok &= ((st['s'][A] - st['s'][B]) % gg == 0)
    for A in SIS:
        if math.gcd(M, A) == 1:
            ok &= (tag_primary == tag_sister[A])
            for a in LANES:
                if (A - 1) % a == 0: ok &= (defect(st, A, a) == 0)
    return ok
tags = {A: src for A in SIS}
st0 = load(X0)
P('== mandatory negative controls ==')
P('valid sources accepted:', int(gate(st0, src, tags).sum()), 'of', n)
m1 = {**st0, 's': {**st0['s'], 36: (st0['s'][36] + 1) % 36}}
P('1 incompatible pair (tray 36 off by 1 against the primary): refused', int((~gate(m1, src, tags)).sum()), 'of', n)
m2 = {**st0, 's': {**st0['s'], 34: (st0['s'][34] + 1) % 34}}
P('2 single-tray step (tray 34 stepped alone): refused', int((~gate(m2, src, tags)).sum()), 'of', n)
perm = np.roll(np.arange(n), 1)
m3 = {**st0, 's': {**st0['s'], 37: st0['s'][37][perm]}}; t3 = {**tags, 37: src[perm]}
P('3 foreign-source splice on coprime sister 37: refused', int((~gate(m3, src, t3)).sum()), 'of', n, '| with the source tag ignored, arithmetic alone refuses', int((~gate(m3, src, tags)).sum()))
m4 = {**st0, 'lane': {**st0['lane'], 2: (st0['lane'][2] + 1) % 2}}
P('4 lane reading off by one (lane 2): refused', int((~gate(m4, src, tags)).sum()), 'of', n)
P('defect formula, literal, on valid sources: lanes where it passes all, by coprime anchor:')
extra = {30031: X0 % 30031, 240241: X0 % 240241, 810811: X0 % 810811}
for A in (37, 73, 30031, 240241, 810811):
    res = {}
    for a in LANES:
        sA = st0['s'][A] if A in st0['s'] else extra[A]
        kf = (st0['g'] - sA) % M
        D = (st0['lane'][a] - sA - A*(kf % a)) % a
        res[a] = int((D == 0).sum())
    P(f'   A = {A}: passes per lane', res, '| lanes with A = 1 mod a:', [a for a in LANES if (A - 1) % a == 0])
P()

# ---------- K reads (applied) ----------
P('== K reads at the boundary (applied; oracle is the judge outside the path) ==')
K0 = X0//M
def kread(st):
    out = {}
    for A in SIS:
        d = math.gcd(M, A); a = A//d; m = M//d
        if d > 1: out[A] = (((st['s'][A] - st['g']) % A)//d * inv_mod(m, a)) % a
        else:
            c = {37: 8, 73: 27}[A]                       # 37 | 8M+1, 73 | 27M+1: K = c (r - s) mod A
            out[A] = (c*(st['g'] - st['s'][A])) % A
    return out
kr = kread(st0); okk = {A: int((kr[A] == K0 % (A//math.gcd(M, A))).sum()) for A in SIS}
P('K mod a read on each sister, exact on:', okk, 'of', n, 'each')
P()

# ---------- D1: component steps ----------
P('== D1: one step per component, all trays stepped together ==')
E = {c: (L//c)*inv_mod((L//c) % c, c) for c in comps}
P('sum of the idempotents = 1 mod L:', sum(E.values()) % L == 1)
where = {}
for c in comps:
    p = list(factor(c).keys())[0]
    cand = [A for A in SIS if A % c == 0]
    where[c] = ('lane', c) if (c in LANES and not any(A % (c*p) == 0 for A in SIS)) else ('sister', cand[0])
def comp_res(st, c):
    kind, t = where[c]
    return st['lane'][t] if kind == 'lane' else st['s'][t] % c
allok = True; table = {}
for c in comps:
    st1 = step(st0, E[c]); g_ok = bool(gate(st1, src, tags).all())
    moved = [cc for cc in comps if not np.array_equal(comp_res(st1, cc), comp_res(st0, cc))]
    plus1 = bool(np.array_equal(comp_res(st1, c), (comp_res(st0, c) + 1) % c))
    oracle = bool(all(np.array_equal(st1['s'][A], (X0 + E[c]) % A) for A in SIS) and np.array_equal(st1['g'], (X0 + E[c]) % M))
    kmove = {A: int(((kread(st1)[A] - kr[A]) % (A//math.gcd(M, A)) != 0).any()) for A in SIS}
    table[c] = (E[c] % M == 0, sum(kmove.values()))
    allok &= g_ok and moved == [c] and plus1 and oracle
    P(f'  component {c:2d} (read on {where[c][0]} {where[c][1]}): locks hold {g_ok}; components moved {moved}; moved by +1 {plus1}; readings agree with the oracle {oracle}; E is a multiple of M {E[c] % M == 0}; sister K-clocks that move {sum(kmove.values())} of {len(SIS)}')
P('D1 holds for all', len(comps), 'components:', allok)
st = st0; order = list(comps); rng.shuffle(order)
for c in order: st = step(st, E[c])
st_plus1 = load(X0 + 1)
P('all component steps in a shuffled order equal the engine step +1 on every tray:', bool(all(np.array_equal(st['s'][A], st_plus1['s'][A]) for A in SIS) and np.array_equal(st['g'], st_plus1['g'])))
stm = step(st0, E[37] + M)
P('mutant step E_37 + M: components moved', [cc for cc in comps if not np.array_equal(comp_res(stm, cc), comp_res(st0, cc))])
P()

# ---------- D2, D3: directions and open counts ----------
P('== D2, D3: directions and how many stay open as the box grows ==')
def comps_of(trays):
    LL = 1
    for A in trays: LL = LL*A//math.gcd(LL, A)
    return sorted(p**e for p, e in factor(LL).items()), LL
def open_table(cs):
    out = {}
    hmax = (max(cs) - 1)//2
    for h in range(1, hmax + 1):
        k = sum(1 for c in cs if c > 2*h + 1); out.setdefault(k, []).append(h)
    return out
def mean_field(cs, h):                                  # Gauss law: (1 - |box|/V) / (boundary edges), exact
    V = math.prod(cs); side = 2*h + 1
    box = math.prod(side if c > side else c for c in cs)
    edges = sum(2*box//side for c in cs if c > side)
    return Fr(V - box, V)/edges if edges else None
cases = [('star lift alone (36, 37, 73)', [36, 37, 73], False),
         ('Safe Basis alone', LANES, True),
         ('Safe Basis + 36, 37, 73', LANES + STAR, True),
         ('Safe Basis + standard seven', LANES + STD7, True),
         ('Safe Basis + standard seven + 36', LANES + STD7 + [36], True),
         ('Safe Basis + standard seven + 36 + 181', LANES + STD7 + [36, 181], True),
         ('Safe Basis + 37, 73, 181', LANES + [37, 73, 181], True)]
for name, trays, _ in cases:
    cs, LL = comps_of(trays); ot = open_table(cs)
    def rng_s(hs): return f'{hs[0]}..{hs[-1]}' if len(hs) > 1 else f'{hs[0]}'
    P(f'{name}: components {cs}')
    P(f'    half-sides with exactly 3 open: {rng_s(ot[3]) if 3 in ot else "none"} ; 2 open: {rng_s(ot[2]) if 2 in ot else "none"} ; 1 open: {rng_s(ot[1]) if 1 in ot else "none"}')
    if 3 in ot:
        h = ot[3][0]; P(f'    mean field per boundary step at half-side {h}: {mean_field(cs, h)}')
P('next primes on the star line S_n = 6n(n-1)+1 after 73:', [6*k*(k-1)+1 for k in range(5, 12)], '(121 = 11^2 is a power of lane 11; 181 is the next one coprime to everything here)')
P()

# ---------- D4: lanewise operator on the Safe Basis torus, integers ----------
P('== D4: lanewise operator on the Safe Basis torus (30030 sites), built from lawful steps ==')
e = {p: (M//p)*inv_mod((M//p) % p, p) for p in LANES}
P('lane idempotents mod M:', e, '| sum = 1 mod M:', sum(e.values()) % M == 1)
Xs = np.arange(M, dtype=np.int64)
coords = tuple(Xs % p for p in LANES)
phi = rng.integers(-9, 10, size=M, dtype=np.int64)
cube = np.zeros(tuple(LANES), dtype=np.int64); cube[coords] = phi
same = True
for ax, p in enumerate(LANES):
    a = np.roll(phi, e[p])                               # (U^e_p phi)(X) = phi(X - e_p)
    b = np.roll(cube, 1, axis=ax)[coords]                # lane p stepped by one, others held
    same &= bool(np.array_equal(a, b))
P('U^(e_p) is the step of lane p alone, all six lanes, every site:', same)
allroll = phi.copy()
for p in LANES: allroll = np.roll(allroll, e[p])
P('the six lane steps composed are the winding step U:', bool(np.array_equal(allroll, np.roll(phi, 1))))
def Lw(f, w):
    out = np.zeros_like(f)
    for p in LANES: out += w[p]*(2*f - np.roll(f, e[p]) - np.roll(f, -e[p]))
    return out
for w in ({p: 1 for p in LANES}, {2: 1, 3: 2, 5: 3, 7: 5, 11: 7, 13: 11}):
    rho = Lw(phi, w)
    twoE = int(phi @ rho) - 2*int(phi @ rho)             # 2E(phi) = phi.L.phi - 2 phi.rho
    okmin = True; mins = []
    for t in range(20):
        dl = rng.integers(-5, 6, size=M, dtype=np.int64)
        lhs = int((phi + dl) @ Lw(phi + dl, w)) - 2*int((phi + dl) @ rho) - twoE     # 2[E(phi+dl) - E(phi)]
        quad = int(dl @ Lw(dl, w)); sq = sum(w[p]*int(((np.roll(dl, -e[p]) - dl)**2).sum()) for p in LANES)
        okmin &= (lhs == quad == sq and quad > 0); mins.append(quad)
    phi2 = rng.integers(-9, 10, size=M, dtype=np.int64); rho2 = Lw(phi2, w)
    cross = int(rho @ phi2) == int(rho2 @ phi)
    P(f'weights {list(w.values())}: total source {int(rho.sum())}; 2E(phi) = -phi.rho = {twoE}; 20 perturbations: 2*(E(phi+d) - E(phi)) = d.L.d = weighted sum of squared lane differences, all positive: {okmin} (smallest {min(mins)}); cross term symmetric: {cross}')
P('so phi with L phi = rho is the unique minimiser up to a constant, E_min = -(1/2) rho.phi, and two sources g at x and y (with the uniform background) have interaction energy -g^2 G(x - y), G the solution for a unit source.')
P()
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
