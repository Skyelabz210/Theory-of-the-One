# Cell 19 of the session notebook (notebook.ipynb in this folder).
# Flank lift in CRAM under the instance contract: both neighbours of the shell, bare and as composites with lanes 5 and 13; reads, steps, controls, fault split, reversal, next spaces
# Run run_dzzgted8366p2p7qr4ja9pemj4, admitted 2026-12-29 14:13:59 UTC, 4.1 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time
import numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_flank_lift.txt'); open(LOG,'w').close()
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

PRE = """PREREGISTERED (29 Dec 2026). FLANK LIFT (working name, mine): a shell and the space on both sides of it.
Shell multiple cM of the Safe Basis shell M = 30030; lower flank cM - 1 (there M reads as +1/c), upper flank cM + 1 (there M reads as -1/c).
Readings: g = X mod M (primary), s_lo, s_up on the two flank trays. K = floor(X / M).
F1 two reads, one subtraction each, opposite signs, multiplier c only, no inverse: K = c (s_lo - g) mod (cM-1) ; K = c (g - s_up) mod (cM+1).
F2 steps, all trays together: shell step (+M): g fixed, c*s_lo moves +1, c*s_up moves -1; engine step (+1): every reading +1.
F3 inside the common window the two reads are equal; a fault d in the shell value moves them by -c d and +c d (their mean is K, half their difference is c d); a foreign or stale reading on one flank shows as a disagreement.
F4 winding reversed (source g - K M): every tray's reading is reflected about the shell reading, s -> 2g - s; on the flanks s (2g - s) = g^2 - K^2, and M^2 = 1.
F5 the same two reads hold on the space around larger multiples: c = 2, 8, 27, c = M^2 - 1 (the product of the three neighbours M-1, M, M+1) and the next one after it.
F6 seating (the researcher's proposal of 08:10): each flank as a composite sister with a lane, lower with 5 and upper with 13, each its own tray. Claim: the read is unchanged (same subtraction, same sign, inverse still by inspection, -e c p), and each tray gains an arithmetic lock to its lane.
MUTANTS that must fail: signs swapped; multiplier c+1; flank at distance 2.
KILL: one inexact read; one control passing that must refuse; one mutant passing."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

M = 30030; LANES = [2, 3, 5, 7, 11, 13]; STD7 = [34, 57, 115, 203, 341, 481, 584]; CS = [1, 2, 8, 27]
def seating(config):
    pl, pu = {'bare': (1, 1), 'yours': (5, 13), 'swapped': (13, 5)}[config]
    meta = {}
    for c in CS:
        meta[pl*(c*M - 1)] = dict(A0=c*M - 1, c=c, e=-1, p=pl, side='lo')
        meta[pu*(c*M + 1)] = dict(A0=c*M + 1, c=c, e=+1, p=pu, side='up')
    return meta
def machine(config):
    meta = seating(config); sis = STD7 + list(meta.keys())
    pairs = [(A, B, math.gcd(A, B)) for i, A in enumerate(sis) for B in sis[i+1:] if math.gcd(A, B) > 1]
    return dict(config=config, meta=meta, sis=sis, pairs=pairs)
def load(X, mc):
    return {'g': X % M, 'lane': {p: X % p for p in LANES}, 's': {A: X % A for A in mc['sis']}}
def step(st, e, mc, only=None):
    if only is not None:
        s = dict(st['s']); s[only] = (s[only] + e % only) % only
        return {'g': st['g'], 'lane': st['lane'], 's': s}
    return {'g': (st['g'] + e % M) % M, 'lane': {p: (st['lane'][p] + e % p) % p for p in LANES}, 's': {A: (st['s'][A] + e % A) % A for A in mc['sis']}}
def defect(st, A, a, e):                 # coprime sister A = cM + e: kappa = e (g - r_A) mod M ; D_a = r_a - r_A - A (kappa mod a)
    kf = (e*(st['g'] - st['s'][A])) % M
    return (st['lane'][a] - st['s'][A] - A*(kf % a)) % a
def gate(st, mc, tagp, tags, use_tags=True):
    ok = np.ones(len(st['g']), dtype=bool)
    for p in LANES: ok &= (st['lane'][p] == st['g'] % p)
    for A in mc['sis']:
        d = math.gcd(M, A)
        if d > 1: ok &= ((st['s'][A] - st['g']) % d == 0)
        else:
            if use_tags: ok &= (tagp == tags[A])
            e = mc['meta'][A]['e']
            for a in LANES: ok &= (defect(st, A, a, e) == 0)
    for A, B, gg in mc['pairs']: ok &= ((st['s'][A] - st['s'][B]) % gg == 0)
    return ok
def kread(st, A, mc, sign=None, cmul=None):    # K = e c (g - s) mod A0 ; works on the bare flank and on the composite tray alike
    m = mc['meta'][A]; e = m['e'] if sign is None else sign; c = m['c'] if cmul is None else cmul
    return (e*c*(st['g'] - st['s'][A])) % m['A0']
def tray(mc, side, c): return next(A for A, m in mc['meta'].items() if m['side'] == side and m['c'] == c)

rng = np.random.default_rng(2912202608); n = 200_000
X0 = rng.integers(1, 1 << 61, size=n, dtype=np.int64)            # sources, each at its own offset
Xw = rng.integers(1, M*(M - 1), size=n, dtype=np.int64)          # sources inside the common window of the c = 1 flanks
src = np.arange(n, dtype=np.int64); perm = np.roll(np.arange(n), 1)

P('== setup, three seatings ==')
P('primary S6 =', LANES, 'M =', M, '; standard seven', STD7, '; flanks of cM for c =', CS)
for c in CS: P(f'   c = {c}: lower {c*M-1} = {factor(c*M-1)}, upper {c*M+1} = {factor(c*M+1)}')
MC = {cfg: machine(cfg) for cfg in ('bare', 'yours', 'swapped')}
for cfg, mc in MC.items():
    cov = set(); R = 1; cop = 0
    for A in mc['sis']:
        d = math.gcd(M, A); cov |= set(factor(d).keys()) if d > 1 else set(); a = A//d; R = R*a//math.gcd(R, a); cop += (d == 1)
    fl = [(A, math.gcd(M, A)) for A in mc['meta']]
    P(f'{cfg}: flank trays (modulus, d) {fl}')
    P(f'      lanes guarded {sorted(cov)}; sisters coprime to M (need the source tag): {cop}; sister pairs sharing a factor: {len(mc["pairs"])}; R = lcm of reduced periods has {len(str(R))} digits')
P()

P('== F6 first: is the read changed by the seating? (inverse by inspection against extended Euclid) ==')
for cfg in ('yours', 'swapped'):
    mc = MC[cfg]; okinv = True; okform = True
    st = load(X0, mc)
    for A, m in mc['meta'].items():
        p, A0, c, e = m['p'], m['A0'], m['c'], m['e']
        okinv &= (inv_mod(M//p, A0) == (-e*c*p) % A0)
        contract = (((st['s'][A] - st['g']) % A)//p * inv_mod(M//p, A0)) % A0      # the contract's overlapping-sister formula
        okform &= bool(np.array_equal(contract, kread(st, A, mc)))
    P(f'{cfg}: (M/p)^-1 mod flank = -e c p on all {len(mc["meta"])} trays: {okinv}; the contract\'s overlapping-sister read equals the one-subtraction read e c (g - s) on {n} sources per tray: {okform}')
P()

P('== mandatory negative controls, each seating (sources inside the common window) ==')
for cfg, mc in MC.items():
    st = load(Xw, mc); tags = {A: src for A in mc['sis']}
    lo1, up1 = tray(mc, 'lo', 1), tray(mc, 'up', 1); plo, pup = mc['meta'][lo1]['p'], mc['meta'][up1]['p']
    agree = lambda s_: kread(s_, lo1, mc) == kread(s_, up1, mc)
    valid = int(gate(st, mc, src, tags).sum()); ag = int(agree(st).sum())
    m1 = {**st, 's': {**st['s'], 34: (st['s'][34] + 1) % 34}}
    m2 = step(st, 1, mc, only=57)
    m2b = step(st, 1, mc, only=lo1)
    m2c = step(st, plo if plo > 1 else 1, mc, only=lo1)
    m3 = {**st, 's': {**st['s'], lo1: st['s'][lo1][perm]}}; t3 = {**tags, lo1: src[perm]}
    m3u = {**st, 's': {**st['s'], up1: st['s'][up1][perm]}}
    m4 = {**st, 'lane': {**st['lane'], 2: (st['lane'][2] + 1) % 2}}
    P(f'{cfg}: valid accepted {valid} of {n}; the two flank reads agree on {ag}')
    P(f'   1 tray 34 off by one: refused {int((~gate(m1, mc, src, tags)).sum())}')
    P(f'   2 sister 57 stepped alone: refused {int((~gate(m2, mc, src, tags)).sum())}')
    P(f'   2b lower flank tray stepped alone by 1: gates refuse {int((~gate(m2b, mc, src, tags)).sum())}; flank reads disagree on {int((~agree(m2b)).sum())}')
    if plo > 1: P(f'   2c lower flank tray stepped alone by its lane {plo}: gates refuse {int((~gate(m2c, mc, src, tags)).sum())}; flank reads disagree on {int((~agree(m2c)).sum())}')
    P(f'   3 foreign reading spliced onto the lower flank tray: with source tags, refused {int((~gate(m3, mc, src, t3)).sum()) if plo == 1 else "n/a (no coprime sister; arithmetic only)"}; arithmetic alone refuses {int((~gate(m3, mc, src, tags, use_tags=False)).sum())}; flank reads disagree on {int((~agree(m3)).sum())}')
    P(f'   3u the same on the upper flank tray: arithmetic alone refuses {int((~gate(m3u, mc, src, tags, use_tags=False)).sum())}; flank reads disagree on {int((~agree(m3u)).sum())}')
    P(f'   4 lane 2 off by one: refused {int((~gate(m4, mc, src, tags)).sum())}')
mc = MC['bare']; st = load(X0, mc); lit = {}
for side in ('lo', 'up'):
    A = tray(mc, side, 1); lit[side] = {a: int((defect(st, A, a, +1) == 0).sum()) for a in LANES}
P('bare seating, the contract\'s defect formula with its sign as written (e = +1), valid sources passing per lane: upper flank', lit['up'], '; lower flank', lit['lo'])
P('   with the flank\'s own sign e the lower flank passes on every lane:', all(int((defect(st, tray(mc, 'lo', 1), a, -1) == 0).sum()) == n for a in LANES))
P()

mc = MC['yours']; st0 = load(X0, mc); tags = {A: src for A in mc['sis']}; K0 = X0//M
P('== F1 reads (seating: yours; the other two seatings give the same numbers, checked) ==')
allsame = True; tot = 0
for cfg2 in ('bare', 'swapped'):
    st2 = load(X0, MC[cfg2])
    for c in CS:
        for side in ('lo', 'up'):
            allsame &= bool(np.array_equal(kread(st2, tray(MC[cfg2], side, c), MC[cfg2]), kread(st0, tray(mc, side, c), mc)))
for c in CS:
    lo, up = tray(mc, 'lo', c), tray(mc, 'up', c); A_lo, A_up = mc['meta'][lo]['A0'], mc['meta'][up]['A0']
    e_lo = int((kread(st0, lo, mc) == K0 % A_lo).sum()); e_up = int((kread(st0, up, mc) == K0 % A_up).sum()); tot += e_lo + e_up
    sw_lo = int((kread(st0, lo, mc, sign=+1) == K0 % A_lo).sum()); sw_up = int((kread(st0, up, mc, sign=-1) == K0 % A_up).sum())
    c1_lo = int((kread(st0, lo, mc, cmul=c+1) == K0 % A_lo).sum()); c1_up = int((kread(st0, up, mc, cmul=c+1) == K0 % A_up).sum())
    P(f'  c = {c:2d}: lower read K = c (s - g) mod {A_lo}: exact {e_lo} of {n}; upper read K = c (g - s) mod {A_up}: exact {e_up} of {n} | mutants exact: signs swapped ({sw_lo}, {sw_up}); multiplier c+1 ({c1_lo}, {c1_up})')
d2 = int((((st0['g'] - (X0 % (M + 2))) % (M + 2)) == K0 % (M + 2)).sum())
P(f'  mutant flank at distance 2 (modulus M + 2, read g - s): exact {d2} of {n}')
P(f'  F1 total exact reads {tot} of {2*len(CS)*n}; the three seatings give identical reads: {allsame}')
P()

P('== F2 steps, all trays together ==')
st1 = step(st0, M, mc); st2 = step(st0, 1, mc)
ok_shell = bool(gate(st1, mc, src, tags).all()) and bool(np.array_equal(st1['g'], st0['g']))
ok_eng = bool(gate(st2, mc, src, tags).all()) and bool(np.array_equal(st2['g'], (st0['g'] + 1) % M))
mv = []
for c in CS:
    for side, want in (('lo', 1), ('up', -1)):
        A = tray(mc, side, c); A0 = mc['meta'][A]['A0']
        mv.append(bool(np.all((c*(st1['s'][A] - st0['s'][A])) % A0 == want % A0)) and bool(np.all((kread(st1, A, mc) - kread(st0, A, mc)) % A0 == 1)))
eng = all(bool(np.array_equal(st2['s'][A], (st0['s'][A] + 1) % A)) for A in mc['sis'])
P(f'shell step: locks hold and g unchanged: {ok_shell}; c*s moves +1 on every lower flank and -1 on every upper flank, and both reads of K go up by one: {all(mv)} ({len(mv)} trays)')
P(f'engine step: locks hold and g + 1: {ok_eng}; every sister reading +1: {eng}')
P()

P('== F3 the two reads against each other ==')
stw = load(Xw, mc); lo1, up1 = tray(mc, 'lo', 1), tray(mc, 'up', 1); Kw = Xw//M
P(f'(a) inside the common window X < M (M - 1): lower read = upper read = K on {int(((kread(stw, lo1, mc) == Kw) & (kread(stw, up1, mc) == Kw)).sum())} of {n}')
dl = rng.integers(1, M, size=n, dtype=np.int64); g2 = (st0['g'] + dl) % M; dint = g2 - st0['g']
stf = {'g': g2, 'lane': {p: g2 % p for p in LANES}, 's': st0['s']}
okmod = True
for c in CS:
    lo, up = tray(mc, 'lo', c), tray(mc, 'up', c); A_lo, A_up = mc['meta'][lo]['A0'], mc['meta'][up]['A0']
    okmod &= bool(np.all((kread(stf, lo, mc) - (K0 - c*dint)) % A_lo == 0)) and bool(np.all((kread(stf, up, mc) - (K0 + c*dint)) % A_up == 0))
P(f'(b) a fault d in the shell value (lanes consistent with it), {n} sources, any d: lower read = K - c d and upper read = K + c d on every flank: {okmod}; such a state is refused by the lane locks on {int((~gate(stf, mc, src, tags)).sum())} of {n}')
nc = 100_000; Kc = rng.integers(200, 20000, size=nc, dtype=np.int64); rc = rng.integers(200, M - 200, size=nc, dtype=np.int64)
dc = rng.integers(1, 101, size=nc, dtype=np.int64)*rng.choice(np.array([-1, 1]), size=nc); Xc = rc + M*Kc
stc = load(Xc, mc); stc = {**stc, 'g': stc['g'] + dc}
klo, kup = kread(stc, lo1, mc), kread(stc, up1, mc)
P(f'    small faults (|d| <= 100) on small windings: mean of the two reads = K on {int(((klo + kup) == 2*Kc).sum())} of {nc}; half their difference = d on {int(((kup - klo) == 2*dc).sum())} of {nc}')
# (c) single-lane fault, decoded from the two flank reads alone
ns = 20_000; Xs = rng.integers(1, 1000*M, size=ns, dtype=np.int64); sts = load(Xs, mc); Ks = Xs//M
eidem = {p: (M//p)*inv_mod((M//p) % p, p) for p in LANES}
cands = [0] + [(eps*eidem[p]) % M for p in LANES for eps in range(1, p)]
tot_f = 0; ok_f = 0; amb = 0
for dtrue in cands[1:]:
    gf = (sts['g'] + dtrue) % M; hits = np.zeros(ns, dtype=np.int64); good = np.zeros(ns, dtype=bool)
    for dcand in cands:
        gt = (gf - dcand) % M
        a_ = (sts['s'][lo1] - gt) % (M - 1); b_ = (gt - sts['s'][up1]) % (M + 1)
        acc = (a_ == b_) & (a_ < 1000); hits += acc
        if dcand == dtrue: good = acc & (a_ == Ks)
    tot_f += ns; ok_f += int((good & (hits == 1)).sum()); amb += int((hits != 1).sum())
P(f'(c) one lane wrong (all {len(cands)-1} single-lane faults), windings below 1000, decoded from the two flank reads alone: located and corrected {ok_f} of {tot_f}; not unique {amb}')
P()

P('== F4 winding reversed ==')
Xbar = st0['g'] - K0*M; stb = load(Xbar, mc)
refl = all(bool(np.array_equal(stb['s'][A], (2*st0['g'] - st0['s'][A]) % A)) for A in mc['sis'])
neg = all(bool(np.all((kread(stb, tray(mc, s_, c), mc) + kread(st0, tray(mc, s_, c), mc)) % mc['meta'][tray(mc, s_, c)]['A0'] == 0)) for c in CS for s_ in ('lo', 'up'))
iv = True
for side in ('lo', 'up'):
    A = tray(mc, side, 1); A0 = mc['meta'][A]['A0']; s_ = st0['s'][A] % A0; kk = K0 % A0; g_ = st0['g']
    iv &= bool(np.all((s_*((2*g_ - s_) % A0) - (g_*g_ - kk*kk)) % A0 == 0))
P(f'reversed sources g - K M pass every lock: {bool(gate(stb, mc, src, tags).all())}; their shell reading is unchanged: {bool(np.array_equal(stb["g"], st0["g"]))}; every sister reading is the reflection 2g - s: {refl} ({len(mc["sis"])} trays)')
P(f'both reads of K change sign on every flank: {neg}; on the c = 1 flanks s (2g - s) = g^2 - K^2: {iv}; M^2 mod (M-1) = {M*M % (M-1)}, M^2 mod (M+1) = {M*M % (M+1)}')
P()

P('== F5 the space around larger multiples (whole-number sources; seating: yours) ==')
import random; random.seed(2912202609)
c1 = M*M - 1; c2 = ((c1*M)**3 - c1*M)//M
for name, c in (('c = M^2 - 1, shell (M-1) M (M+1)', c1), ('the next: shell P^3 - P with P = (M-1) M (M+1)', c2)):
    A_lo, A_up = c*M - 1, c*M + 1; T_lo, T_up = 5*A_lo, 13*A_up; bad = 0; lockbad = 0; m = 20000
    inv_ok = (inv_mod(M//5, A_lo) == (c*5) % A_lo) and (inv_mod(M//13, A_up) == (-c*13) % A_up)
    for _ in range(m):
        X = random.randrange(1, A_lo*A_up*M*1000); g = X % M; K = X//M; s_lo = X % T_lo; s_up = X % T_up
        lockbad += ((s_lo - g) % 5 != 0) or ((s_up - g) % 13 != 0)
        bad += ((c*(s_lo - g)) % A_lo != K % A_lo) or ((c*(g - s_up)) % A_up != K % A_up)
    P(f'  {name}: flanks have {len(str(A_lo))} digits; both reads exact on {m - bad} of {m}; lane locks hold on {m - lockbad}; inverse by inspection (-e c p) equals extended Euclid: {inv_ok}')
P()

P('== at the place it was first seen: shell 36, neighbours 35 and 37, the whole window 35 x 36 x 37 ==')
W = 35*36*37; trip = set(); f_lo = {}; f_up = {}; f_both = {}; okr = True
for X in range(W):
    r, a, b = X % 36, X % 35, X % 37; K = X//36
    trip.add((a, r, b)); f_lo[(r, b)] = f_lo.get((r, b), 0) + 1; f_up[(a, r)] = f_up.get((a, r), 0) + 1; f_both[r] = f_both.get(r, 0) + 1
    okr &= ((a - r) % 35 == K % 35) and ((r - b) % 37 == K % 37)
P(f'window {W}: distinct triples {len(trip)} (every fibre one state); both reads exact on the whole window: {okr}')
P(f'fibre sizes when a flank is dropped: lower dropped {set(f_lo.values())}, upper dropped {set(f_up.values())}, both dropped {set(f_both.values())} = 35 x 37')
P(f'seated on the Safe Basis: 35 = 5 x 7 lies inside lanes 5 and 7 (gcd with M = {math.gcd(M, 35)}); 37 with 13 is 481 = {factor(481)}, already one of the standard seven')
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
