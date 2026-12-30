# Cell 31 of the session notebook (notebook.ipynb in this folder).
# T3 (does the cone respond; a null beam through a region with a larger shell multiple) and the Schrödinger equation on the cone lift (hop in phase equals hop in winding; the two-flank walk with …
# Run run_8bgqv0rzsb4ggt7pj7q331bdme, admitted 2026-12-29 18:56:14 UTC, 2.5 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, time
import numpy as np
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_T3_and_schrodinger.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
PRE = """PREREGISTERED (29 Dec 2026, afternoon). T3 of the pasted plan, and the Schrodinger equation on the cone lift.
T3a (the machine as it stands): the edge steps of the cone are the same at every source, whatever its winding: step M+1 fixes the upper flank reading, step M-1 the lower, for sources with small and with very large winding alike. So the cone does not respond to a source.
T3b (hypothesis, Claude's: a region where the shell multiple is 2 instead of 1). Wave law in two open directions, weight 1/4 each, every site stepping by its own multiple c: phi(x, K) = (1/4)(four neighbours at K-c) + phi(x, K-c) - phi(x, K-2c). A beam is sent along +x past a disc with c = 2. With no disc the beam's mean sideways position is exactly 0. With the disc above the axis it is not 0; with the disc mirrored below the axis it is exactly the opposite. Exact whole numbers (field times 4^K).
S1 (hop in phase = hop in winding): on every field of the two flanks, (U + U^-1)^k phi = (U^M + U^-M)^k phi for k = 1..10. So the Schrodinger hop Hamiltonian 2 - U - U^-1 of the phase ring equals the same Hamiltonian in the winding on these fields, and the wave law is that equality.
S2 (the two flanks coupled, coin 4/5 and 3/5): R'(g) = (4/5) R(g-1) - i (3/5) L(g-1), L'(g) = -i (3/5) R(g+1) + (4/5) L(g+1). Exactly: total probability stays 1; each component obeys psi[K+1] + psi[K-1] = (4/5)(psi[K](g+1) + psi[K](g-1)); nothing leaves the cone. In Hamiltonian words: winding hop = 2/5 + (4/5) phase hop.
S3 (the exact Schrodinger step has no cone): one Cayley step (1 - (i/2) H)/(1 + (i/2) H) on a ring of 37 sites from one site gives a nonzero amplitude at every site, the antipode included; total probability exactly 1.
KILL: one source, one winding or one site where a stated equality fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()
M = 30030; rng = np.random.default_rng(29122026_9); n = 200_000

P('== T3a the cone as the machine stands ==')
Xsm = rng.integers(0, 5*M, size=n, dtype=np.int64); Xbg = rng.integers(1 << 58, 1 << 61, size=n, dtype=np.int64)
for name, X in (('windings below 5', Xsm), ('windings above 9 x 10^12', Xbg)):
    u, v = X % (M - 1), X % (M + 1)
    P(f'{name}: step M+1 leaves the upper flank reading fixed on {int((((v + M + 1) % (M + 1)) == v).sum())}, step M-1 the lower on {int((((u + M - 1) % (M - 1)) == u).sum())} of {n}')
P()

P('== T3b a beam past a region with shell multiple 2 (hypothesis) ==')
NX, NY = 121, 141; YC = NY//2; XS = 22; WB = 10; KEND = 130
pulse = [math.comb(8, j) for j in range(9)]
def nb(A):
    S = np.zeros(A.shape, dtype=object)
    S[1:, :] += A[:-1, :]; S[:-1, :] += A[1:, :]; S[:, 1:] += A[:, :-1]; S[:, :-1] += A[:, 1:]
    return S
def run(disc):
    xx, yy = np.meshgrid(np.arange(NX), np.arange(NY) - YC, indexing='ij')
    mask2 = np.zeros((NX, NY), dtype=bool) if disc is None else ((xx - disc[0])**2 + (yy - disc[1])**2 <= disc[2]**2)
    Z = lambda: np.zeros((NX, NY), dtype=object); h = [Z(), Z(), Z(), Z()]               # K-1, K-2, K-3, K-4
    for K in range(1, KEND + 1):
        new = np.where(mask2, 4*nb(h[1]) + 16*h[1] - 256*h[3], nb(h[0]) + 4*h[0] - 16*h[1])
        if K <= len(pulse): new[XS, YC - WB:YC + WB + 1] += pulse[K - 1]*4**K
        h = [new, h[0], h[1], h[2]]
    A = h[0]; x0 = 75
    I = A[x0:, :]*A[x0:, :]; col = I.sum(axis=0); S0 = int(col.sum()); S1 = int(sum(int(c)*y for c, y in zip(col, range(-YC, YC + 1))))
    return S0, S1, int(mask2.sum())
t0 = time.time(); res = {}
for name, disc in (('no disc', None), ('disc above the axis, radius 7', (55, 9, 7)), ('disc below the axis, radius 7', (55, -9, 7)), ('disc above the axis, radius 4', (55, 9, 4))):
    S0, S1, cnt = run(disc); res[name] = (S0, S1)
    P(f'{name} ({cnt} sites with multiple 2): mean sideways position of the beam beyond x = 75 at winding {KEND}: {S1*1000//S0 if S1 >= 0 else -((-S1)*1000//S0)} thousandths of a step; exactly zero: {S1 == 0}')
a, b = res['disc above the axis, radius 7'], res['disc below the axis, radius 7']
P(f'mirror: the two radius-7 runs are exactly opposite: {a[0] == b[0] and a[1] == -b[1]}; toward the disc: {a[1] > 0}  ({time.time()-t0:.0f} s)')
P()

P('== S1 hop in phase = hop in winding on the two flanks ==')
X0 = rng.integers(1 << 40, 1 << 61, size=50_000, dtype=np.int64); u, v = X0 % (M - 1), X0 % (M + 1)
F = rng.integers(-1000, 1001, size=M - 1, dtype=np.int64); H = rng.integers(-1000, 1001, size=M + 1, dtype=np.int64); G = rng.integers(-1000, 1001, size=M, dtype=np.int64)
phi = lambda e: F[(u + e) % (M - 1)] + H[(v + e) % (M + 1)]
ok = []; okg = []
for k in range(1, 11):
    a = sum(math.comb(k, j)*phi(k - 2*j) for j in range(k + 1)); b = sum(math.comb(k, j)*phi((k - 2*j)*M) for j in range(k + 1)); ok.append(int((a == b).sum()))
    gph = X0 % M; ag = sum(math.comb(k, j)*G[(gph + k - 2*j) % M] for j in range(k + 1)); bg = sum(math.comb(k, j)*G[gph] for j in range(k + 1)); okg.append(int((ag == bg).sum()))
P('sources on which (U + U^-1)^k phi = (U^M + U^-M)^k phi, k = 1..10:', ok, 'of 50000 each')
P('mutant, a field of the phase alone:', okg)
P()

P('== S2 the two flanks coupled with the coin 4/5, 3/5 ==')
KW = 300; Wd = 2*KW + 5; c0 = Wd//2
Z = lambda: np.zeros(Wd, dtype=object)
Rr, Ri, Lr, Li = Z(), Z(), Z(), Z(); Rr[c0] = 1                       # scaled by 5^K; start: all of it on the R flank at one site
sh = lambda A, s: np.concatenate([[0]*s, A[:-s]]).astype(object) if s > 0 else np.concatenate([A[-s:], [0]*(-s)]).astype(object)
prev = None; oknorm = okwave = okcone = True; dd = np.abs(np.arange(Wd) - c0)
for K in range(1, KW + 1):
    a_r, a_i, b_r, b_i = sh(Rr, 1), sh(Ri, 1), sh(Lr, 1), sh(Li, 1)       # values at g-1
    c_r, c_i, d_r, d_i = sh(Rr, -1), sh(Ri, -1), sh(Lr, -1), sh(Li, -1)   # values at g+1
    nRr, nRi = 4*a_r + 3*b_i, 4*a_i - 3*b_r                               # 4 R(g-1) - 3i L(g-1)
    nLr, nLi = 3*c_i + 4*d_r, -3*c_r + 4*d_i                              # -3i R(g+1) + 4 L(g+1)
    cur = (Rr, Ri, Lr, Li); new = (nRr, nRi, nLr, nLi)
    oknorm &= (int(sum((x*x).sum() for x in new)) == 25**K)
    okcone &= all(bool(np.all(x[dd > K] == 0)) for x in new)
    if prev is not None:
        okwave &= all(bool(np.all(x2 + 25*x0 == 4*(sh(x1, 1) + sh(x1, -1)))) for x2, x1, x0 in zip(new, cur, prev))
    prev = cur; Rr, Ri, Lr, Li = new
P(f'{KW} windings: total probability exactly 1 at every winding: {oknorm}; each component obeys psi[K+1] + psi[K-1] = (4/5)(psi[K](g+1) + psi[K](g-1)): {okwave}; nothing outside the cone: {okcone}')
prob = (Rr*Rr + Ri*Ri + Lr*Lr + Li*Li); tot = 25**KW
edge = int(prob[c0 + KW]); mid = int(sum(prob[c0 - 30:c0 + 31]))
P(f'at winding {KW}: probability on the leading edge site = (16/25)^{KW}: {edge*25**KW == 16**KW*tot}; probability within 30 steps of the start, in millionths: {mid*10**6//tot}; largest numerator has {len(str(int(max(prob))))} digits')
P()

P('== S3 the exact Schrodinger step has no cone ==')
Nn = 37; half = Fr(1, 2)
def csolve(Ar, Ai, br, bi):                      # Gaussian elimination over the Gaussian rationals, pairs of exact fractions
    m = len(br); A = [[complex_(Ar[i][j], Ai[i][j]) for j in range(m)] + [complex_(br[i], bi[i])] for i in range(m)]
    for k in range(m):
        pv = next(i for i in range(k, m) if A[i][k] != (0, 0)); A[k], A[pv] = A[pv], A[k]; inv = cinv(A[k][k])
        A[k] = [cmul(x, inv) for x in A[k]]
        for i in range(m):
            if i != k and A[i][k] != (0, 0):
                f = A[i][k]; A[i] = [csub(x, cmul(f, y)) for x, y in zip(A[i], A[k])]
    return [A[i][m] for i in range(m)]
complex_ = lambda a, b: (Fr(a), Fr(b)); cmul = lambda x, y: (x[0]*y[0] - x[1]*y[1], x[0]*y[1] + x[1]*y[0]); csub = lambda x, y: (x[0] - y[0], x[1] - y[1])
cinv = lambda x: (x[0]/(x[0]*x[0] + x[1]*x[1]), -x[1]/(x[0]*x[0] + x[1]*x[1]))
Hm = [[(2 if i == j else (-1 if (i - j) % Nn in (1, Nn - 1) else 0)) for j in range(Nn)] for i in range(Nn)]
Ar = [[(1 if i == j else 0) for j in range(Nn)] for i in range(Nn)]; Ai = [[half*Hm[i][j] for j in range(Nn)] for i in range(Nn)]
br = [1 if i == 0 else 0 for i in range(Nn)]; bi = [-half*Hm[i][0] for i in range(Nn)]
psi = csolve(Ar, Ai, br, bi); pr = [x[0]*x[0] + x[1]*x[1] for x in psi]
P(f'ring of {Nn} sites, one Cayley step from site 0: total probability exactly 1: {sum(pr) == 1}; sites with nonzero amplitude: {sum(1 for x in pr if x != 0)} of {Nn}; probability at the antipode (site 18) is a nonzero fraction with a {len(str(pr[18].denominator))}-digit denominator; its size: 1 part in 10^{len(str(pr[18].denominator // pr[18].numerator)) - 1}')
P('for comparison, after one step the two-flank walk is nonzero on 2 sites')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
