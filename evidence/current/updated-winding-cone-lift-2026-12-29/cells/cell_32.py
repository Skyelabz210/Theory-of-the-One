# Cell 32 of the session notebook (notebook.ipynb in this folder).
# T3b follow-up: time-summed intensity on screens behind the slow disc, to separate bending from delay
# Run run_jc6xrahm4trnh1ff70hqq4rhcq, admitted 2026-12-29 18:56:48 UTC, 3.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, time
import numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache')
LOG = os.path.join(CACHE, 'log_T3_fluence.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
PRE = """PREREGISTERED (29 Dec 2026, afternoon). T3b follow-up. Same beam and disc as the run before (two open directions, weight 1/4, shell multiple 2 inside the disc). The first run measured the beam at one winding and found it displaced away from the disc, which a delay alone would also give. Here the intensity is summed over windings 1..200 on three screens (x = 70, 85, 100), so a late arrival still counts. Claims: with no disc the summed sideways position is exactly 0 on every screen; the mirrored discs give exactly opposite values; the sign on each screen is reported, not predicted. Also reported: the share of the summed intensity that arrives after winding 130, with and without the disc (the delay)."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()
NX, NY = 121, 141; YC = NY//2; XS = 22; WB = 10; KEND = 200; SCREENS = (70, 85, 100)
pulse = [math.comb(8, j) for j in range(9)]
def nb(A):
    S = np.zeros(A.shape, dtype=object)
    S[1:, :] += A[:-1, :]; S[:-1, :] += A[1:, :]; S[:, 1:] += A[:, :-1]; S[:, :-1] += A[:, 1:]
    return S
ys = list(range(-YC, YC + 1))
def run(disc):
    xx, yy = np.meshgrid(np.arange(NX), np.arange(NY) - YC, indexing='ij')
    mask2 = np.zeros((NX, NY), dtype=bool) if disc is None else ((xx - disc[0])**2 + (yy - disc[1])**2 <= disc[2]**2)
    Z = lambda: np.zeros((NX, NY), dtype=object); h = [Z(), Z(), Z(), Z()]
    S0 = {x: 0 for x in SCREENS}; S1 = {x: 0 for x in SCREENS}; late = {x: 0 for x in SCREENS}
    for K in range(1, KEND + 1):
        new = np.where(mask2, 4*nb(h[1]) + 16*h[1] - 256*h[3], nb(h[0]) + 4*h[0] - 16*h[1])
        if K <= len(pulse): new[XS, YC - WB:YC + WB + 1] += pulse[K - 1]*4**K
        h = [new, h[0], h[1], h[2]]; w = 16**(KEND - K)                       # common denominator 16^KEND
        for x in SCREENS:
            col = new[x, :]*new[x, :]; a = int(col.sum())*w; S0[x] += a; S1[x] += int(sum(int(c)*y for c, y in zip(col, ys)))*w
            if K > 130: late[x] += a
    return S0, S1, late
t0 = time.time(); out = {}
for name, disc in (('no disc', None), ('disc above the axis, radius 7', (55, 9, 7)), ('disc below the axis, radius 7', (55, -9, 7))):
    out[name] = run(disc); S0, S1, late = out[name]
    th = lambda a, b: (a*1000//b if a >= 0 else -((-a)*1000//b))
    P(f'{name}: summed sideways position on screens x = 70, 85, 100, in thousandths of a step: {[th(S1[x], S0[x]) for x in SCREENS]}; exactly zero: {[S1[x] == 0 for x in SCREENS]}; share arriving after winding 130, in thousandths: {[late[x]*1000//S0[x] for x in SCREENS]}')
a, b = out['disc above the axis, radius 7'], out['disc below the axis, radius 7']
P('mirror: exactly opposite on every screen:', all(a[0][x] == b[0][x] and a[1][x] == -b[1][x] for x in SCREENS), '; total summed intensity on each screen, with the disc over without, in thousandths:', [a[0][x]*1000//out['no disc'][0][x] for x in SCREENS], f'({time.time()-t0:.0f} s)')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
