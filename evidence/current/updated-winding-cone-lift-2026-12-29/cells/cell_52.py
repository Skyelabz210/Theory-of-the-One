# Cell 52 of the session notebook (notebook.ipynb in this folder).
# Hypothesis test on the two-flank walk of section 26: if the coupling of the flanks (the walk's own clock rate) follows the carry's potential, does a packet at rest fall toward the carry? Exact …
# Run run_27766t1vj1vsqsszs62w4sw76e, admitted 2026-12-30 01:33:37 UTC, 0.7 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time
from math import comb, isqrt
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_falling_clock.txt')
out = []; failed = []; t0 = time.time()
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: failed.append(name)
    return bool(ok)
def th(fr, places=3):
    fr = Fr(fr); s = '-' if fr < 0 else ''; fr = abs(fr); q = (fr.numerator*10**places)//fr.denominator
    return s + str(q//10**places) + '.' + str(q % 10**places).zfill(places)

PRE = """PREREGISTERED (29 Dec 2026, night). FALLING TOWARD THE SLOWER CLOCK, on the two-flank walk of section 26 (S2). There the two flanks are coupled by a coin (cos, sin) = (4/5, 3/5); the walk is exactly unitary, stays inside the cone, and its rest frequency (its clock, radians per winding at rest) is the coin's angle. HYPOTHESIS UNDER TEST (the 'height clock' of the other session's notes; my construction of the test): let the coin's sine follow the carry's own potential, s(x) = min(7/10, 2/5 + (3/500) h(d)), h(d) = d (N - d)/(2N) the record's potential of the carry on a ring of N = 401 sites, d the distance from the carry. Coins are exact: sine = b/D, cosine = a/D with a^2 + b^2 = D^2, D = 5 x 13 x 17 x 29 x 37 = 1185665, b the largest leg not above D s(x). Amplitudes are Gaussian integers over D^K. Packet: both flank components equal to the binomial row C(256, 128 + offset) centred 40 sites from the carry (at rest: this is the coin's own eigenvector for every angle).
F1 (exactness). Total probability is exactly 1 at every winding, in every run.
F2 (control). With the same coin at every site the mean position does not move: exactly 0 at every recorded winding.
F3 (the fall). With the coin following the potential the mean position moves toward the carry, more at each recorded winding from 20 to 120.
F4 (both sides). The packet started 40 sites on the other side of the carry moves by exactly the opposite amount: toward the carry from both sides.
F5 (sign control). With the profile reflected in value about the starting coin (clock faster toward the carry) the packet moves away from the carry.
F6 (size). For a slowly varying coin the acceleration is s'/s (from cos w = cos(angle) cos k: rest frequency = angle, mass = tan(angle)), toward the smaller sine. At winding 40 the measured displacement is between 0.7 and 1.4 times (1/2)(s'/s) 40^2, with s'/s taken at the start.
KILL: probability not exactly 1; the control moving; the mirror not exact; the packet moving away from the slower clock."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

D = 5*13*17*29*37
legs = sorted(b for b in range(1, D) if isqrt(D*D - b*b)**2 == D*D - b*b)
P(f'D = {D}: {len(legs)} legs ({len(legs)//2} right triangles with this hypotenuse); smallest {legs[:3]}, largest {legs[-3:]}')
N = 401; xs = 200
def hpot(d): return Fr(d*(N - d), 2*N)
def dist(x): d = abs(x - xs) % N; return min(d, N - d)
def coin_for(s):                      # largest leg b with b <= D s
    lo, hi = 0, len(legs) - 1; best = legs[0]
    while lo <= hi:
        mid = (lo + hi)//2
        if legs[mid]*s.denominator <= D*s.numerator: best = legs[mid]; lo = mid + 1
        else: hi = mid - 1
    return isqrt(D*D - best*best), best
def profile(kind, x0):
    s0 = min(Fr(7, 10), Fr(2, 5) + Fr(3, 500)*hpot(dist(x0))); A = []; B = []
    for x in range(N):
        s = min(Fr(7, 10), Fr(2, 5) + Fr(3, 500)*hpot(dist(x)))
        if kind == 'same': s = s0
        if kind == 'faster': s = min(Fr(9, 10), max(Fr(1, 10), 2*s0 - s))
        a, b = coin_for(s); A.append(a); B.append(b)
    return A, B, s0
def run(kind, x0, K=120, every=20):
    A, B, s0 = profile(kind, x0); m = 128
    f = [comb(2*m, m + ((x - x0 + N//2) % N - N//2)) if abs((x - x0 + N//2) % N - N//2) <= m else 0 for x in range(N)]
    Rr = f[:]; Ri = [0]*N; Lr = f[:]; Li = [0]*N; N0 = 2*sum(v*v for v in f); rec = {}; unit = True
    for k in range(K + 1):
        if k % every == 0:
            p = [Rr[x]**2 + Ri[x]**2 + Lr[x]**2 + Li[x]**2 for x in range(N)]; tot = sum(p); unit &= (tot == N0*D**(2*k))
            mean = Fr(sum((((x - x0 + N//2) % N) - N//2)*p[x] for x in range(N)), tot)
            near = Fr(sum(p[x] for x in range(N) if dist(x) <= 15), tot); rec[k] = (mean, near)
        if k == K: break
        nRr = [0]*N; nRi = [0]*N; nLr = [0]*N; nLi = [0]*N
        for x in range(N):
            xm = x - 1 if x else N - 1; xp = x + 1 if x < N - 1 else 0
            a = A[xm]; b = B[xm]; nRr[x] = a*Rr[xm] + b*Li[xm]; nRi[x] = a*Ri[xm] - b*Lr[xm]
            a = A[xp]; b = B[xp]; nLr[x] = b*Ri[xp] + a*Lr[xp]; nLi[x] = -b*Rr[xp] + a*Li[xp]
        Rr, Ri, Lr, Li = nRr, nRi, nLr, nLi
    return rec, unit, A, B, s0

xl = xs - 40; xr = xs + 40
recL, uL, A, B, s0 = run('follows', xl); recR, uR, _, _, _ = run('follows', xr)
recC, uC, _, _, _ = run('same', xl); recF, uF, Af, Bf, _ = run('faster', xl)
levels = sorted(set(B)); P(f'coin following the potential: {len(levels)} different coins on the ring; sine at the carry {B[xs]}/{D}, at the start (40 away) {B[xl]}/{D}, far side {B[(xs + 200) % N]}/{D}; sites where the coin changes from its neighbour: {sum(1 for x in range(N) if B[x] != B[x-1])} of {N}')
P(f'F1 total probability exactly 1 at every recorded winding: follows {uL}, mirrored {uR}, same coin {uC}, clock faster toward the carry {uF}'); want('F1', uL and uR and uC and uF)
ks = sorted(recL)
P('winding | displacement toward the carry, coin follows the potential | mirrored start (its own sign) | same coin everywhere | clock faster toward the carry | share of probability within 15 sites of the carry (follows)')
for k in ks:
    P(f'  {k:3d}   | {th(recL[k][0])} | {th(recR[k][0])} | {th(recC[k][0])} | {th(recF[k][0])} | {th(recL[k][1], 4)}')
f2 = all(recC[k][0] == 0 for k in ks); f4 = all(recR[k][0] == -recL[k][0] for k in ks)
f3 = all(recL[ks[i]][0] < recL[ks[i + 1]][0] for i in range(1, len(ks) - 1)) and recL[20][0] > 0
f5 = all(recF[k][0] < 0 for k in ks if k >= 20)
P(f'F2 control exactly 0 at every recorded winding: {want("F2", f2)}')
P(f'F3 moves toward the carry, more at each recorded winding 20..120: {want("F3", f3)}')
P(f'F4 mirrored start gives exactly the opposite displacement at every recorded winding: {want("F4", f4)}')
P(f'F5 with the clock faster toward the carry the packet moves away: {want("F5", f5)}')
d0 = 40; hp = Fr(N - 2*d0, 2*N); acc = Fr(3, 500)*hp/s0; pred = acc*40*40/2
ratio = recL[40][0]/pred
P(f'F6 s at the start {s0}, slope s\' = (3/500)(N - 2d)/(2N) = {Fr(3, 500)*hp}, acceleration s\'/s = {acc} = {th(acc, 6)} sites per winding^2; (1/2)(s\'/s) 40^2 = {th(pred)} sites; measured at winding 40: {th(recL[40][0])}; ratio {th(ratio)}; between 0.7 and 1.4: {want("F6", Fr(7, 10) <= ratio <= Fr(14, 10))}')
P('   ratio of the measured displacement to (1/2)(s\'/s) K^2 at windings 20..120: ' + ', '.join(f'{k}: {th(recL[k][0]/(acc*k*k/2))}' for k in ks if k))
P(); P(f'claims failed: {failed if failed else "none"}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
