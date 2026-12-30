# Cell 51 of the session notebook (notebook.ipynb in this folder).
# The pull at a point on the star torus 36 x 37 x 73, with proved two-sided bounds from whole-number arithmetic: tests the inverse-square law at points, the link the record has carried as open
# Run run_52yyjxrx63eeg4nd55qzeq2ce1, admitted 2026-12-30 01:30:28 UTC, 1.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_star_torus_points.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)

PRE = """PREREGISTERED (29 Dec 2026, night). THE PULL AT A POINT on the star torus 36 x 37 x 73 (97,236 sites): the link the record has carried as open since section 10 (my prediction T1b failed at boundary 12; node S1 / Q1). Route (the other session's diagonal form, with sizes added): the lanewise operator L = sum over the three directions of (2 - step - step back) is diagonal in the three ring modes, so the potential of one unit source with the uniform background (L G = source - 1/V, sum G = 0) is G(x) = (1/V) sum over modes of cos cos cos / level. Every cosine is enclosed between two whole numbers over 2^240 (pi by Machin's formula, cosine by its alternating series, whole-number arithmetic, every rounding outward), so every printed number is a proved two-sided bound. No floating point.
J0 (the judge is tested first). On the ring of 73 the same pipeline must enclose the record's exact closed form G(d) = ((N^2-1)/12 - d(N-d)/2)/N at every d. On the star torus the summed pull out of the boxes of half-side 1..6 must enclose the flux law's exact value 1 - (2r+1)^3/V.
P1. On each axis the pull F(r) = G(r) - G(r+1) is positive and falls with r for r = 0..15.
P2 (inverse square at a point). For r = 3..8 on each of the three axes, 4 pi (r + 1/2)^2 F(r) lies between 0.92 and 1.10. Equivalently the pull on the axis is 6/pi times the box's mean pull 1/(6 (2r+1)^2), inside that band.
P3 (same distance, different direction). The potential at the 9 sites (5,0,0), (0,5,0), (0,0,5), (3,4,0) and its arrangements differs by less than 3 per cent of 1/(4 pi 5).
P4 (measured). Einstein's form (L + lambda) psi = source with lambda = 1/V along the 73 axis: how far its pull is from the background form's.
P5 (measured). Far along the 73 axis, where only one direction is still open, the point pull against the one-direction mean pull (1 - (2r+1)/73)/(2 x 36 x 37).
A claim that fails is listed; the run continues."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

PB = 240; ONE = 1 << PB; ONE2 = ONE*ONE
def atan_inv(n, J):
    s = Fr(0); prev = Fr(0)
    for j in range(J + 1):
        prev = s; s += Fr((-1)**j, (2*j + 1)*n**(2*j + 1))
    return min(prev, s), max(prev, s)
a5 = atan_inv(5, 112); a239 = atan_inv(239, 36)
pl = 16*a5[0] - 4*a239[1]; ph = 16*a5[1] - 4*a239[0]
PI = ((pl.numerator << PB)//pl.denominator, -((-ph.numerator << PB)//ph.denominator))
def dstr(iv, places=9):
    lo = (iv[0]*10**places)//ONE; hi = -((-iv[1]*10**places)//ONE)
    def f(q):
        s = '-' if q < 0 else ''; q = abs(q); return s + str(q//10**places) + '.' + str(q % 10**places).zfill(places)
    return f(lo) if hi - lo <= 1 else f(lo) + '..' + f(hi)
P(f'pi enclosed: {dstr(PI, 30)} (width {PI[1] - PI[0]} units of 2^-240)')
def icos(x, m=60):
    x2 = ((x[0]*x[0]) >> PB, -((-(x[1]*x[1])) >> PB)); term = (ONE, ONE); s = (ONE, ONE); sums = []
    for j in range(1, m + 2):
        d = (2*j - 1)*(2*j); t = ((term[0]*x2[0]) >> PB, -((-(term[1]*x2[1])) >> PB)); term = (t[0]//d, -((-t[1])//d))
        s = (s[0] - term[1], s[1] - term[0]) if j % 2 else (s[0] + term[0], s[1] + term[1]); sums.append(s)
    a, b = sums[m - 1], sums[m]; return (min(a[0], b[0]), max(a[1], b[1]))
def costab(N):
    half = {}
    for aa in range(N//2 + 1): half[aa] = icos(((2*aa*PI[0])//N, -((-(2*aa*PI[1]))//N)))
    return [half[min(a, N - a)] for a in range(N)]
def mutab(C): return [(2*ONE - 2*c[1], 2*ONE - 2*c[0]) for c in C]
def smul(c, r):      # c any sign, r positive: product at scale ONE^2
    return (c[0]*r[0] if c[0] >= 0 else c[0]*r[1], c[1]*r[1] if c[1] >= 0 else c[1]*r[0])
def down(lo, hi, n=1): return ((lo >> PB)//n, -((-(-((-hi) >> PB)))//n))

P('== J0a the judge on the ring of 73 against the exact closed form ==')
N = 73; C = costab(N); mu = mutab(C); okj = 0; wmax = 0
for d in range(N):
    lo = hi = 0
    for a in range(1, N):
        r = (ONE2//mu[a][1], -((-ONE2)//mu[a][0])); q = smul(C[(a*d) % N], r); lo += q[0]; hi += q[1]
    g = down(lo, hi, N); ex = Fr(N*N - 1, 12*N) - Fr(d*(N - d), 2*N)
    okj += (Fr(g[0], ONE) <= ex <= Fr(g[1], ONE)); wmax = max(wmax, g[1] - g[0])
P(f'enclosure holds the exact value at {okj} of {N} sites; widest enclosure {wmax} units of 2^-240'); want('J0a', okj == N)

N1, N2, N3 = 36, 37, 73; V = N1*N2*N3
C1, C2, C3 = costab(N1), costab(N2), costab(N3); m1, m2, m3 = mutab(C1), mutab(C2), mutab(C3)
lam = (ONE//V, ONE//V + 1)
RL = [[[0]*N3 for _ in range(N2)] for _ in range(N1)]; RH = [[[0]*N3 for _ in range(N2)] for _ in range(N1)]
S1 = [[0, 0] for _ in range(N1)]; S2 = [[0, 0] for _ in range(N2)]; S3 = [[0, 0] for _ in range(N3)]; S3L = [[0, 0] for _ in range(N3)]
for a in range(N1):
    for b in range(N2):
        abl = m1[a][0] + m2[b][0]; abh = m1[a][1] + m2[b][1]; rl_row = RL[a][b]; rh_row = RH[a][b]
        for c in range(N3):
            if a == 0 and b == 0 and c == 0: continue
            dl = abl + m3[c][0]; dh = abh + m3[c][1]; rl = ONE2//dh; rh = -((-ONE2)//dl)
            rl_row[c] = rl; rh_row[c] = rh
            S1[a][0] += rl; S1[a][1] += rh; S2[b][0] += rl; S2[b][1] += rh; S3[c][0] += rl; S3[c][1] += rh
            S3L[c][0] += ONE2//(dh + lam[1]); S3L[c][1] += -((-ONE2)//(dl + lam[0]))
def axis(Ctab, S, Nn, rmax):
    res = []
    for r in range(rmax + 1):
        lo = hi = 0
        for a in range(Nn):
            q = smul(Ctab[(a*r) % Nn], S[a]); lo += q[0]; hi += q[1]
        res.append(down(lo, hi, V))
    return res
G1 = axis(C1, S1, N1, 18); G2 = axis(C2, S2, N2, 18); G3 = axis(C3, S3, N3, 36); G3L = axis(C3, S3L, N3, 36)
P(f'modes summed: {V - 1}; potential at the source between {dstr(G1[0], 15)} (three axis routes agree: {max(G1[0][0], G2[0][0], G3[0][0]) <= min(G1[0][1], G2[0][1], G3[0][1])})   ({int(time.time() - t0)} s)')

ZM = 7; T = []
for z in range(ZM + 1):
    cz = [C3[(c*z) % N3] for c in range(N3)]; Tz = [[None]*N2 for _ in range(N1)]
    for a in range(N1):
        for b in range(N2):
            lo = hi = 0; rl_row = RL[a][b]; rh_row = RH[a][b]
            for c in range(N3):
                cl, ch = cz[c]; lo += cl*rl_row[c] if cl >= 0 else cl*rh_row[c]; hi += ch*rh_row[c] if ch >= 0 else ch*rl_row[c]
            Tz[a][b] = (lo >> PB, -((-hi) >> PB))
    T.append(Tz)
Gc = {}
for x in range(ZM + 1):
    cx = [C1[(a*x) % N1] for a in range(N1)]
    for y in range(ZM + 1):
        cy = [C2[(b*y) % N2] for b in range(N2)]
        prod = [[None]*N2 for _ in range(N1)]
        for a in range(N1):
            al, ah = cx[a]
            for b in range(N2):
                bl, bh = cy[b]; p = (al*bl, al*bh, ah*bl, ah*bh); prod[a][b] = (min(p) >> PB, -((-max(p)) >> PB))
        for z in range(ZM + 1):
            lo = hi = 0; Tz = T[z]
            for a in range(N1):
                pa = prod[a]; ta = Tz[a]
                for b in range(N2):
                    pl_, ph_ = pa[b]; tl, th = ta[b]; q = (pl_*tl, pl_*th, ph_*tl, ph_*th); lo += min(q); hi += max(q)
            Gc[(x, y, z)] = down(lo, hi, V)
P(f'potential enclosed at the {len(Gc)} sites of the corner 0..7 in each direction   ({int(time.time() - t0)} s)')
cons = all(max(Gc[(r, 0, 0)][0], G1[r][0]) <= min(Gc[(r, 0, 0)][1], G1[r][1]) and max(Gc[(0, r, 0)][0], G2[r][0]) <= min(Gc[(0, r, 0)][1], G2[r][1]) and max(Gc[(0, 0, r)][0], G3[r][0]) <= min(Gc[(0, 0, r)][1], G3[r][1]) for r in range(ZM + 1))
P(f'the two routes (axis sums and corner sums) enclose common values on all three axes, r = 0..7: {cons}'); want('routes agree', cons)

P(); P('== J0b the flux law at boxes of half-side 1..6, from the point values ==')
okf = 0; rows = []
for r in range(1, 7):
    lo = hi = 0; rng = range(-r, r + 1)
    for u in rng:
        for w in rng:
            for ins, outs in (((r, abs(u), abs(w)), (r + 1, abs(u), abs(w))), ((abs(u), r, abs(w)), (abs(u), r + 1, abs(w))), ((abs(u), abs(w), r), (abs(u), abs(w), r + 1))):
                lo += 2*(Gc[ins][0] - Gc[outs][1]); hi += 2*(Gc[ins][1] - Gc[outs][0])
    ex = 1 - Fr((2*r + 1)**3, V); ok = Fr(lo, ONE) <= ex <= Fr(hi, ONE); okf += ok; rows.append((r, 6*(2*r + 1)**2, str(ex), ok))
P(f'(half-side, boundary edges, exact 1 - (2r+1)^3/V, enclosed by the summed point pulls): {rows}'); want('J0b flux', okf == 6)

P(); P('== P1, P2 the pull on each axis ==')
def pulls(G): return [(G[r][0] - G[r + 1][1], G[r][1] - G[r + 1][0]) for r in range(len(G) - 1)]
F = {'36': pulls(G1), '37': pulls(G2), '73': pulls(G3)}
p1 = all(F[k][r][0] > F[k][r + 1][1] > 0 for k in F for r in range(0, 16)); P(f'P1 positive and falling for r = 0..15 on all three axes: {want("P1", p1)}')
def Q(f, r):
    q = (PI[0]*f[0] if f[0] >= 0 else PI[1]*f[0], PI[1]*f[1]); return ((q[0] >> PB)*(2*r + 1)**2, (-((-q[1]) >> PB))*(2*r + 1)**2)
p2 = True
P('  r | pull on axis 36 | 37 | 73 | 4 pi (r+1/2)^2 x pull on 36 | 37 | 73 | the same divided by 1 + 1/(r+1/2)^2 (axis 73) | box mean pull 1/(6(2r+1)^2) with background')
for r in range(0, 17):
    qs = [Q(F[k][r], r) for k in ('36', '37', '73')]
    if 3 <= r <= 8: p2 &= all(100*q[0] >= 92*ONE and 100*q[1] <= 110*ONE for q in qs)
    n = (2*r + 1)**2; corr = ((qs[2][0]*n)//(n + 4), -((-qs[2][1]*n)//(n + 4)))
    mean = Fr(V - (2*r + 1)**3, V*6*n)
    P(f'  {r:2d} | {dstr(F["36"][r])} | {dstr(F["37"][r])} | {dstr(F["73"][r])} | {dstr(qs[0], 6)} | {dstr(qs[1], 6)} | {dstr(qs[2], 6)} | {dstr(corr, 6)} | {mean}')
P(f'P2 for r = 3..8 on all three axes, 4 pi (r+1/2)^2 x pull between 0.92 and 1.10: {want("P2", p2)}')

P(); P('== P3 same distance, different direction ==')
pts = [(5, 0, 0), (0, 5, 0), (0, 0, 5), (3, 4, 0), (4, 3, 0), (3, 0, 4), (4, 0, 3), (0, 3, 4), (0, 4, 3)]
lo = min(Gc[p][0] for p in pts); hi = max(Gc[p][1] for p in pts); sp = hi - lo
rel = ((sp*20*PI[0]) >> PB, -((-(sp*20*PI[1])) >> PB)); p3 = 100*rel[1] <= 3*ONE
P('potential at distance 5: ' + ', '.join(f'{p}: {dstr(Gc[p], 9)}' for p in pts))
P(f'largest minus smallest, as a share of 1/(4 pi 5): {dstr(rel, 6)}; below 0.03: {want("P3", p3)}')
for grp in ([(3, 0, 0), (0, 0, 3), (2, 2, 1), (1, 2, 2), (2, 1, 2)], [(6, 0, 0), (0, 0, 6), (4, 4, 2), (2, 4, 4), (4, 2, 4)], [(7, 0, 0), (0, 0, 7), (6, 3, 2), (2, 3, 6), (3, 6, 2)]):
    d2 = sum(v*v for v in grp[0]); lo = min(Gc[p][0] for p in grp); hi = max(Gc[p][1] for p in grp)
    P(f'  distance^2 = {d2}: ' + ', '.join(f'{p}: {dstr(Gc[p], 9)}' for p in grp))

P(); P('== P4 Einstein\'s form at lambda = 1/V, along the 73 axis ==')
FL = pulls(G3L); worst = 0
for r in range(0, 17):
    d = (F['73'][r][0] - FL[r][1], F['73'][r][1] - FL[r][0]); ppm = -((-d[1]*10**6)//F['73'][r][0]); worst = max(worst, ppm)
P(f'pull of the background form minus pull of Einstein\'s form, r = 0..16: at most {worst} parts per million of the pull; at r = 0: {dstr(FL[0])} against {dstr(F["73"][0])}')

P(); P('== P5 far along the 73 axis: one open direction ==')
line = []
for r in (10, 14, 18, 22, 26, 30, 34):
    f = F['73'][r]; m = Fr(73 - (2*r + 1), 73*2*36*37); ratio = ((f[0]*m.denominator)//m.numerator, -((-f[1]*m.denominator)//m.numerator)); line.append(f'r = {r}: {dstr(ratio, 6)}')
P('point pull over the one-direction mean pull (1 - (2r+1)/73)/2664: ' + '; '.join(line))
P(); P(f'claims failed: {failed if failed else "none"}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
