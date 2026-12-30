# Cell 43 of the session notebook (notebook.ipynb in this folder).
# Rerun the checkable claims of the three fresh attachments (the background 1/V as a replacement for Einstein's lambda, its audit, and the elevation note) by exact arithmetic
# Run run_6kbq4edqnb9npk4xcpj9rx94jq, admitted 2026-12-30 00:40:32 UTC, 47.8 s, status cancelled.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time, random
from math import gcd
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_intake_fresh_results.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)
M = 30030; seed = int.from_bytes(os.urandom(4), 'big'); rng = random.Random(seed)

PRE = """PREREGISTERED (29 Dec 2026, 18:37). INTAKE of three more attachments: a note replacing Einstein's lambda by the background 1/V (six tests, no run of its own), another agent's audit of that note, and a third agent's elevation of it. Checkable claims rerun by exact arithmetic; signs fixed here: W = second difference (neighbours minus centre), L+ = -W.
F1 (the note and the elevation: '1/V is never an eigenvalue'; the audit: 'on a ring 1/V lies above the first level from V = 40 on'). Both, in my statement: 1/V is never an eigenvalue of an integer Laplacian for V >= 2 (an eigenvalue of an integer matrix is an algebraic integer, and 1/V is a rational non-integer); on the ring Z/V the number of distinct nonzero levels of L+ below 1/V is 0 for V <= 39 and at least 1 from V = 40 on; on the Safe Basis ring it is 27. Counted exactly by sign changes of the Chebyshev chain U_0..U_(V-1) at y = 1 - 1/(2V). The audit's repair: on a square torus R x R with V = R^2 no nonzero level lies below 1/V, R = 2..3000.
F2 (difference identity at lambda = 1/V). With (W - lambda) phi = delta and W G = delta - 1/V, sum G = 0: mean phi = -1, and W(phi - G) = lambda (phi - mean phi) at every site (the audit's form); the elevation's form W(phi - G) = (1/V) phi fails. Rings 6, 30, 66.
F3 (the audit's split of 'signed curvature'). Exact: M = c^-1 on cM - 1 and M = -c^-1 on cM + 1 (the two orientations of the K read). Putting the integer c into the rational equation as lambda = -c makes W + c singular exactly when c is a level of L+: 6 | V at c = 1, 4 | V at c = 2, 3 | V at c = 3, 2 | V at c = 4; and where it is not singular the operator has levels of both signs. Rings 3..60 by exact determinant; inertia on ring 37.
F4 (the elevation's mirror and its test Gamma; predictions mine). X -> -X on Z/(c^2 M^2 - 1) sends a lower-flank field to a lower-flank field (it does not swap the flanks); X -> X^-1 does not carry the wave law across: a lower-flank field composed with inversion violates the wave law. Shell 6, c = 1 (ring 35) and shell 30 (ring 899).
F5 (the elevation's first Lean statement). As written (row sums zero and symmetric) it is false: L = 0 satisfies both hypotheses and has no solution; the missing hypothesis is that only constants are in the kernel. Checked on a disconnected tray.
A claim that fails is listed; the run continues."""
P(PRE); P(f'seed: {seed}'); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

def roots_above(n_deg, y):          # number of roots of U_n greater than y = sign changes in U_0(y)..U_n(y)
    a, b = Fr(1), 2*y; ch = 0; prev = 1
    seq = [a, b]
    for k in range(2, n_deg + 1):
        a, b = b, 2*y*b - a; seq.append(b)
    seq = seq[:n_deg + 1]; s_prev = 1
    for v in seq[1:]:
        s = (v > 0) - (v < 0)
        if s == 0: continue
        if s != s_prev: ch += 1
        s_prev = s
    return ch
P('== F1 is 1/V a level, and where does it sit ==')
below = {V: roots_above(V - 1, 1 - Fr(1, 2*V))//2 for V in list(range(3, 201))}
first = min(V for V in below if below[V] >= 1)
P(f'ring Z/V, V = 3..200: distinct nonzero levels of L+ below 1/V: 0 for every V <= {first - 1}, at least 1 from V = {first}: {want("F1 threshold", first == 40 and all(below[V] == 0 for V in range(3, 40)) and all(below[V] >= 1 for V in range(40, 201)))}; at V = 36: {below[36]}, 73: {below[73]}, 157: {below[157]}, 158: {below[158]}')
def chain_int(V):                   # same count with integers only: w_k = (2V)^k U_k(1 - 1/(2V))
    a, b = 1, 2*(2*V - 1); ch = 0; sp = 1; q = 2*V
    for k in range(2, V):
        a, b = b, 2*(2*V - 1)*b - q*q*a
        s = (b > 0) - (b < 0)
        if s and s != sp: ch += 1
        if s: sp = s
    return ch//2
P(f'Safe Basis ring V = 30030: distinct nonzero levels below 1/V: {chain_int(M)} (each double), so 1/V does not sit under the first level there: {want("F1 safe basis", chain_int(M) == 27)}; the integer chain agrees with the rational one at V = 73, 158: {chain_int(73) == below[73] and chain_int(158) == below[158]}')
def det_ring(V, shift):             # det(L+ - shift) on the ring, exact
    A = [[Fr(0)]*V for _ in range(V)]
    for i in range(V): A[i][i] += 2 - shift; A[i][(i + 1) % V] -= 1; A[i][(i - 1) % V] -= 1
    det = Fr(1)
    for c in range(V):
        pv = next((r for r in range(c, V) if A[r][c] != 0), None)
        if pv is None: return Fr(0)
        if pv != c: A[c], A[pv] = A[pv], A[c]; det = -det
        det *= A[c][c]
        for r in range(c + 1, V):
            if A[r][c] != 0:
                f = A[r][c]/A[c][c]; A[r] = [x - f*z for x, z in zip(A[r], A[c])]
    return det
nz = all(det_ring(V, Fr(1, V)) != 0 for V in range(3, 61))
P(f'det(L+ - 1/V) nonzero on every ring V = 3..60 (exact determinant): {want("F1 never a level", nz)}')
sq = all(roots_above(R - 1, 1 - Fr(1, 2*R*R)) <= 1 for R in range(2, 3001))
P(f'square torus R x R, V = R^2: no nonzero level below 1/V for every R = 2..3000: {want("F1 square", sq)}'); P()

def solve(V, rows, rhs):
    A = [list(r) + [b] for r, b in zip(rows, rhs)]
    for c in range(V):
        pv = next(r for r in range(c, len(A)) if A[r][c] != 0); A[c], A[pv] = A[pv], A[c]; iv = 1/A[c][c]; A[c] = [v*iv for v in A[c]]
        for r in range(len(A)):
            if r != c and A[r][c] != 0:
                f = A[r][c]; A[r] = [a - f*b for a, b in zip(A[r], A[c])]
    return [A[i][V] for i in range(V)]
P('== F2 the difference identity at lambda = 1/V ==')
for V in (6, 30, 66):
    lam = Fr(1, V); Wm = [[Fr(0)]*V for _ in range(V)]
    for i in range(V): Wm[i][i] = Fr(-2); Wm[i][(i + 1) % V] += 1; Wm[i][(i - 1) % V] += 1
    phi = solve(V, [[Wm[i][j] - (lam if i == j else 0) for j in range(V)] for i in range(V)], [Fr(int(i == 0)) for i in range(V)])
    h = [Fr(t*(V - t), 2*V) for t in range(V)]; hm = sum(h)/V; G = [x - hm for x in h]
    WG = all(G[(i + 1) % V] + G[(i - 1) % V] - 2*G[i] == (i == 0) - Fr(1, V) for i in range(V))
    d = [phi[i] - G[i] for i in range(V)]; Wd = [d[(i + 1) % V] + d[(i - 1) % V] - 2*d[i] for i in range(V)]; mean = sum(phi)/V
    a = all(Wd[i] == lam*(phi[i] - mean) for i in range(V)); b = sum(Wd[i] == lam*phi[i] for i in range(V))
    P(f'ring {V}: W G = delta - 1/V and sum G = 0: {WG and sum(G) == 0}; mean phi = {mean}; W(phi - G) = lambda (phi - mean phi) at every site: {a}; the form (1/V) phi holds at {b} of {V} sites; phi - G constant: {len(set(d)) == 1}')
    want(f'F2 ring {V}', WG and mean == -1 and a and b == 0)
P()
P('== F3 the multiplier c is not a rational lambda ==')
P(f'M = c^-1 on cM - 1 and M = -c^-1 on cM + 1, c = 1..300 on the Safe Basis shell: {want("F3 modular", all((c*M) % (c*M - 1) == 1 and (c*M) % (c*M + 1) == c*M for c in range(1, 301)))}')
sing = {c: [V for V in range(3, 61) if det_ring(V, Fr(c)) == 0] for c in (1, 2, 3, 4)}
pred = {1: [V for V in range(3, 61) if V % 6 == 0], 2: [V for V in range(3, 61) if V % 4 == 0], 3: [V for V in range(3, 61) if V % 3 == 0], 4: [V for V in range(3, 61) if V % 2 == 0]}
P(f'rings 3..60 where W + c is singular: computed sets equal 6 | V, 4 | V, 3 | V, 2 | V for c = 1, 2, 3, 4: {want("F3 singular", sing == pred)}; e.g. c = 1: {sing[1]}')
n37 = roots_above(36, Fr(1, 2))
P(f'ring 37 (the upper flank of shell 36), lambda = -1: levels of L+ below 1: {1 + 2*(n37//2)} of 37, so W + 1 has both signs; ring 35, lambda = +1: W - 1 has one sign (screened)'); P()

P('== F4 the mirror X -> -X and the inversion X -> X^-1 ==')
for Mm in (6, 30):
    A1 = Mm - 1; A2 = Mm + 1; N = A1*A2; Fv = [rng.randrange(-50, 50) for _ in range(A1)]
    phi = [Fv[X % A1] for X in range(N)]
    law = lambda f: sum(f[(X + 1) % N] + f[(X - 1) % N] != f[(X + Mm) % N] + f[(X - Mm) % N] for X in range(N))
    neg = [phi[(-X) % N] for X in range(N)]
    low = all(neg[X] == neg[(X + A1) % N] for X in range(N)); up = all(neg[X] == neg[(X + A2) % N] for X in range(N))
    units = [X for X in range(N) if gcd(X, N) == 1]; invf = {X: phi[pow(X, -1, N)] for X in units}
    quad = [X for X in units if all(((X + d) % N) in invf for d in (1, -1, Mm, -Mm))]
    bad = sum(invf[(X + 1) % N] + invf[(X - 1) % N] != invf[(X + Mm) % N] + invf[(X - Mm) % N] for X in quad)
    P(f'shell {Mm}, ring {N}: a lower-flank field obeys the wave law (violations {law(phi)}); after X -> -X it still obeys it ({law(neg)}), is still a function of X mod {A1}: {low}, and is a function of X mod {A2}: {up}; after X -> X^-1 the wave law fails at {bad} of the {len(quad)} sites where all four neighbours are units')
    want(f'F4 shell {Mm}', law(phi) == 0 and law(neg) == 0 and low and not up and bad > 0)
P()
P('== F5 the Lean statement as written ==')
V = 6; Wd = [[Fr(0)]*V for _ in range(V)]
for blk in ((0, 1, 2), (3, 4, 5)):
    for i in blk:
        for j in blk:
            Wd[i][j] = Fr(-2) if i == j else Fr(1)
rows0 = all(sum(r) == 0 for r in Wd); sym = all(Wd[i][j] == Wd[j][i] for i in range(V) for j in range(V))
blocksum = sum((i == 0) - Fr(1, V) for i in (3, 4, 5))
P(f'two triangles side by side (6 sites): row sums zero {rows0}, symmetric {sym}; the right side delta - 1/6 sums to {blocksum} over the second triangle while every W G sums to 0 there, so no G exists; L = 0 is the smallest counterexample. The statement needs: only constants in the kernel')
want('F5', rows0 and sym and blocksum != 0)
P(); P(f'claims failed: {failed if failed else "none"}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
