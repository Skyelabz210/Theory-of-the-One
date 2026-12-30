# Cell 8 of the session notebook (notebook.ipynb in this folder).
# Representation theorem: winding-sum form of ring amplitudes, Safe Basis ring check, Taylor enclosure and Cayley step bound, exact
# Run run_zdp0qsb6b0hggsjbj73e982mq8, admitted 2026-12-29 13:26:57 UTC, 19.6 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time
import numpy as np
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_t14_representation.txt'); open(LOG,'w').close()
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
def dec(fr, digits=15):
    fr = Fr(fr); sgn = '-' if fr < 0 else ''; fr = abs(fr)
    n = fr.numerator*10**digits//fr.denominator
    s = str(n).rjust(digits+1, '0'); return sgn + s[:-digits] + '.' + s[-digits:]
def sci(fr, sig=6):                       # exact rational -> d.ddddde-XX by integer arithmetic
    fr = Fr(fr)
    if fr == 0: return '0'
    sgn = '-' if fr < 0 else ''; fr = abs(fr); e = 0
    while fr >= 10: fr /= 10; e += 1
    while fr < 1: fr *= 10; e -= 1
    n = fr.numerator*10**(sig-1)//fr.denominator; s = str(n)
    return f'{sgn}{s[0]}.{s[1:]}e{e:+d}'
def dsqrt(fr, digits=15):
    fr = Fr(fr); n = math.isqrt(fr.numerator*10**(2*digits)//fr.denominator); return Fr(n, 10**digits)

PRE = """PREREGISTERED (29 Dec 2026). Ring of N sites, H = J(2 - U - U^-1), tau = J t, d = x - y.
R1 integer form: (H/J)^k [x,y] = sum over windings w of (-1)^(d+wN) C(2k, k+d+wN), for every N, k, d.
R2 on the Safe Basis ring N = 30030 the same identity holds at orders where windings -1, 0, +1 all contribute.
R3 each winding term is the line amplitude e^(-2i tau) i^m J_m(2 tau), m = d + wN (Bessel), as a power-series identity.
R4 Taylor enclosure: |amplitude - S_K| <= (4 tau)^(K+1)/(K+1)! * (K+2)/(K+2-4 tau) for rational tau, K+2 > 4 tau.
R5 Cayley: C_n = [(1 - i tau H'/2n)(1 + i tau H'/2n)^-1]^n is exactly unitary over Q(i) and every entry lies within 16 tau^3/(3 n^2) of the true amplitude; errors shrink by 4 per doubling.
R6 sheet sum: amplitudes on the a-fold cover ring, summed over sheets, give the ring amplitude; the sheet is the winding K read by the sister.
KILL: one mismatching coefficient, one entry outside its bound, or a non-shrinking enclosure."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

# ---------- R1: exact integers, small rings ----------
def ring_powers(N, kmax):
    c = [0]*N; c[0] = 1; out = [c[:]]
    for k in range(1, kmax+1):
        c = [2*c[d] - c[d-1] - c[(d+1) % N] for d in range(N)]
        out.append(c[:])
    return out
def winding_sum(N, k, d, only=None):
    tot = 0; nt = 0
    for w in range(-((k+d)//N), (k-d)//N + 1):
        m = d + w*N
        if only is not None and w not in only: continue
        tot += (-1 if m % 2 else 1)*math.comb(2*k, k+m); nt += 1
    return tot, nt
P('== R1: integer form, exact ==')
for N, kmax in [(8, 60), (30, 90), (36, 120), (37, 120), (73, 180)]:
    T = ring_powers(N, kmax); bad = 0; n = 0; maxw = 0
    for k in range(kmax+1):
        for d in range(N):
            v, nt = winding_sum(N, k, d); n += 1; maxw = max(maxw, nt)
            if v != T[k][d]: bad += 1
    # mutant: keep only the shortest representative (no winding)
    mut = 0
    for k in range(kmax+1):
        for d in range(N):
            ds = d if d <= N//2 else d - N
            m = ds
            v = (-1 if m % 2 else 1)*math.comb(2*k, k+m) if abs(m) <= k else 0
            if v != T[k][d]: mut += 1
    P(f'N = {N}: orders 0..{kmax}, {n} coefficients, mismatches {bad}, most windings in one coefficient {maxw}; mutant without windings wrong on {mut}')
P('odd N: the winding w enters with sign (-1)^(wN), so on rings 37 and 73 successive windings alternate in sign; on even rings they add.')
P()

# ---------- R2: the Safe Basis ring, N = 30030, two prime moduli ----------
P('== R2: Safe Basis ring N = 30030 (coefficients compared modulo two primes; integers only) ==')
N = 30030; q1 = (1 << 61) - 1; q2 = (1 << 31) - 1
qs = np.array([[q1], [q2]], dtype=np.int64)
c = np.zeros((2, N), dtype=np.int64); c[:, 0] = 1
checks = [15014, 15015, 20000, 30029, 30030, 30031, 31000]; kmax = max(checks); snaps = {}
t0 = time.time()
for k in range(1, kmax+1):
    c = (2*c + 2*qs - np.roll(c, 1, axis=1) - np.roll(c, -1, axis=1)) % qs
    if k in checks: snaps[k] = c.copy()
P(f'iterated c -> 2c - shift(c) - shift^-1(c) for {kmax} orders on {N} sites, {time.time()-t0:.1f} s')
def fold_rhs(N, k, q, line_only=False):
    f = [1]*(2*k+1)
    for i in range(1, 2*k+1): f[i] = f[i-1]*i % q
    inv = [1]*(2*k+1); inv[2*k] = inv_mod(f[2*k], q)
    for i in range(2*k, 0, -1): inv[i-1] = inv[i]*i % q
    acc = [0]*N; top = f[2*k]; nw = [0]*N
    for j in range(2*k+1):
        m = j - k; d = m % N
        if line_only:
            ds = d if d <= N//2 else d - N
            if m != ds: continue
        b = top*inv[j] % q*inv[2*k-j] % q
        acc[d] = (acc[d] + (b if m % 2 == 0 else q - b)) % q; nw[d] += 1
    return acc, nw
tot = 0; bad = 0
for k in checks:
    row = []
    for qi, q in enumerate((q1, q2)):
        rhs, nw = fold_rhs(N, k, q); lhs = snaps[k][qi].tolist()
        mm = sum(1 for a, b in zip(lhs, rhs) if a != b); tot += N; bad += mm
        rhs0, _ = fold_rhs(N, k, q, line_only=True)
        mut = sum(1 for a, b in zip(lhs, rhs0) if a != b)
        row.append((mm, mut))
    multi = sum(1 for x in nw if x >= 2); three = sum(1 for x in nw if x >= 3)
    P(f'  order {k}: mismatches (mod 2^61-1, mod 2^31-1) = ({row[0][0]}, {row[1][0]}); sites with 2+ windings {multi}, with 3 windings {three}; line-only mutant wrong on ({row[0][1]}, {row[1][1]}) sites')
P(f'R2 total: {tot} coefficient comparisons, mismatches {bad}')
P('the winding first enters at order k = N - |d|: order 15015 for the antipode, order 30030 for the return to the start.')
P()

# ---------- Gaussian rationals ----------
class G:
    __slots__ = ('r', 'i')
    def __init__(s, r=0, i=0): s.r = Fr(r); s.i = Fr(i)
    def __add__(s, o): return G(s.r+o.r, s.i+o.i)
    def __sub__(s, o): return G(s.r-o.r, s.i-o.i)
    def __mul__(s, o): return G(s.r*o.r - s.i*o.i, s.r*o.i + s.i*o.r)
    def __eq__(s, o): return s.r == o.r and s.i == o.i
    def conj(s): return G(s.r, -s.i)
    def n2(s): return s.r*s.r + s.i*s.i
    def inv(s): d = s.n2(); return G(s.r/d, -s.i/d)
    def scale(s, f): return G(s.r*f, s.i*f)
IP = [G(1,0), G(0,1), G(-1,0), G(0,-1)]
def ipow(n): return IP[n % 4]

# ---------- R3: Bessel form, power-series identity ----------
P('== R3: each winding term is e^(-2i tau) i^m J_m(2 tau) ==')
K3 = 60; bad = 0; n = 0
for m in range(0, 13):
    for k in range(0, K3+1):
        lhs = ipow(3*k).scale(Fr((-1 if m % 2 else 1)*math.comb(2*k, k+m), math.factorial(k)))
        rhs = G(0, 0)
        j = 0
        while 2*j + m <= k:
            a = k - 2*j - m
            term = (ipow(3*a).scale(Fr(2**a, math.factorial(a)))*ipow(m)).scale(Fr((-1)**j, math.factorial(j)*math.factorial(j+m)))
            rhs = rhs + term; j += 1
        n += 1
        if not (lhs == rhs): bad += 1
P(f'coefficient of tau^k, k = 0..{K3}, m = 0..12: {n} Gaussian-rational comparisons, mismatches {bad}')
P('so amplitude(x,y;t) = sum over windings w of e^(-2i tau) i^m J_m(2 tau), m = d + wN, and |term| <= tau^|m|/|m|!.')
sys.set_int_max_str_digits(0)
for NN in (30030, 510510):
    f = math.factorial(NN); b = f.bit_length(); kk = (b-1)*30103//100000
    while 10**(kk+1) <= f: kk += 1
    while 10**kk > f: kk -= 1
    P(f'  N = {NN}: N! has {kk+1} decimal digits, so at tau = 1 the first return winding is below 10^-{kk}; at the antipode (m = N/2) the bound is 1/({NN//2})!')
P()

# ---------- R4, R5: enclosure and Cayley on N = 8 ----------
def conv(u, v):
    N = len(u); out = []
    for d in range(N):
        acc = G(0, 0)
        for e in range(N): acc = acc + u[e]*v[(d-e) % N]
        out.append(acc)
    return out
def taylor(N, tau, K):
    T = ring_powers(N, K); S = [G(0,0) for _ in range(N)]; tp = Fr(1)
    for k in range(K+1):
        co = ipow(3*k).scale(tp/math.factorial(k))
        for d in range(N):
            if T[k][d]: S[d] = S[d] + co.scale(T[k][d])
        tp *= tau
    R = (4*tau)**(K+1)/Fr(math.factorial(K+1))*Fr(K+2)/(Fr(K+2) - 4*tau)
    return S, R
def solve_circ(N, diag, off):             # (diag*I + off*(U + U^-1)) x = e0, Gaussian elimination over Q(i)
    A = [[G(0,0) for _ in range(N)] for _ in range(N)]; b = [G(0,0) for _ in range(N)]; b[0] = G(1,0)
    for r in range(N):
        A[r][r] = diag; A[r][(r+1) % N] = A[r][(r+1) % N] + off; A[r][(r-1) % N] = A[r][(r-1) % N] + off
    for col in range(N):
        piv = next(r for r in range(col, N) if not (A[r][col] == G(0,0)))
        A[col], A[piv] = A[piv], A[col]; b[col], b[piv] = b[piv], b[col]
        iv = A[col][col].inv(); A[col] = [x*iv for x in A[col]]; b[col] = b[col]*iv
        for r in range(N):
            if r != col and not (A[r][col] == G(0,0)):
                f = A[r][col]; A[r] = [x - f*y for x, y in zip(A[r], A[col])]; b[r] = b[r] - f*b[col]
    return b
def cayley_step(N, a):                    # symbol of (1 - i a H'/2)(1 + i a H'/2)^-1, H' = 2 - U - U^-1
    x = solve_circ(N, G(1, a), G(0, -a/2))
    return [G(1, -a)*x[d] + G(0, a/2)*(x[d-1] + x[(d+1) % N]) for d in range(N)]
P('== R4, R5: N = 8, exact over Q(i) ==')
N = 8
for tau, K in [(Fr(1), 70), (Fr(5, 2), 110)]:
    S, R = taylor(N, tau, K)
    P(f'tau = {tau}: Taylor order {K}, remainder bound {sci(R)}')
    for KK in (10, 20, 40):
        if KK + 2 > 4*tau:
            SK, RK = taylor(N, tau, KK)
            gap = max((SK[d] - S[d]).n2() for d in range(N))
            P(f'   order {KK}: stated remainder {sci(RK)}, actual distance to the order-{K} sum {sci(dsqrt(gap, 60))}, inside: {dsqrt(gap, 60) <= RK}')
    P(f'   return amplitude [0,0] = {dec(S[0].r, 30)} + i*({dec(S[0].i, 30)})  (+- {sci(R)})')
    P(f'   total probability from the enclosure centre: {dec(sum(S[d].n2() for d in range(N)), 30)}')
    prev = None
    for n in (1, 2, 4, 8, 16, 32, 64):
        cst = cayley_step(N, tau/n)
        unit = all((sum((cst[e]*cst[(e-s) % N].conj() for e in range(N)), G(0,0)) == (G(1,0) if s == 0 else G(0,0))) for s in range(N))
        Cn = cst; m = n
        while m > 1: Cn = conv(Cn, Cn); m //= 2
        e2 = max((Cn[d] - S[d]).n2() for d in range(N)); e = dsqrt(e2, 40)
        B = 16*tau**3/(3*n*n)
        ok = e2 <= (B - R)**2
        ratio = '' if prev is None else f', error ratio to the previous step {dec(dsqrt(prev/e2, 20), 6)}'
        P(f'   n = {n:2d}: step exactly unitary {unit}; largest entry error {sci(e)}; bound 16 tau^3/(3 n^2) = {sci(B)}; inside the bound {ok}{ratio}')
        prev = e2
P('proof of the bound: on each eigenvalue lam of H\' (0 <= lam <= 4) the Cayley phase is 2 arctan(a lam/2) against a lam, a = tau/n;')
P('   x - 2 arctan(x/2) has derivative (x^2/4)/(1 + x^2/4) <= x^2/4, so it lies in [0, x^3/12]; n steps give at most tau^3 lam^3/(12 n^2) <= 16 tau^3/(3 n^2);')
P('   both operators are functions of H\', so the operator norm of the difference is the largest eigenvalue gap, and every entry is below it.')
P()

# ---------- R6: sheet sum, shell 36 with its star anchor 37, and N = 8 with a 3-fold cover ----------
P('== R6: sheets of the cover are windings ==')
for N0, a, kmax in [(8, 3, 80), (36, 37, 1400)]:
    Tb = ring_powers(N0, kmax); Tc = ring_powers(N0*a, kmax); bad = 0; n = 0
    for k in range(0, kmax+1, 1 if N0 == 8 else 7):
        for d in range(N0):
            n += 1
            if sum(Tc[k][d + N0*kap] for kap in range(a)) != Tb[k][d]: bad += 1
    P(f'ring {N0}, cover {N0*a} ({a} sheets): two separately iterated rings, {n} comparisons to order {kmax}, mismatches {bad}')
    if N0 == 36:
        # sheet index as the K read: X on the cover, r = X mod 36, s = X mod 37, K = (r - s) mod 37 (36 = -1 mod 37)
        okK = all(((X % 36) - (X % 37)) % 37 == X//36 for X in range(36*37))
        k = 1400; r = 5
        nzK = [(K, 1) for K in range(37) if Tc[k][r + 36*K] != 0]
        P(f'   sheet = K read by the anchor (r - s mod 37) on all 1332 cover sites: {okK}')
        P(f'   at order {k}, reading r = {r}: sheets with a nonzero coefficient: {len(nzK)} of 37')
        k = 40
        P(f'   at order 40, reading r = 5: nonzero sheets and coefficients: {[(K, Tc[k][r+36*K]) for K in range(37) if Tc[k][r+36*K] != 0]}')
# which-winding: probabilities with the sheet read against the ring's own
N0, a, tau, K = 8, 3, Fr(5, 2), 110
Sc, Rc = taylor(N0*a, tau, K); Sb, Rb = taylor(N0, tau, K)
same = all((sum((Sc[r + N0*kap] for kap in range(a)), G(0,0)) == Sb[r]) for r in range(N0))
P(f'which-winding at N = 8, 3 sheets, tau = 5/2 (enclosure width {sci(Rc)}): sheet-summed amplitude equals the ring amplitude exactly: {same}')
P('   r | ring (windings add as amplitudes) | sister attached (windings add as probabilities) | difference')
for r in range(N0):
    pc = Sb[r].n2(); pi = sum(Sc[r + N0*kap].n2() for kap in range(a))
    P(f'   {r} | {dec(pc, 12)} | {dec(pi, 12)} | {dec(pc - pi, 12)}')
P(f'   totals: {dec(sum(Sb[r].n2() for r in range(N0)), 12)} and {dec(sum(Sc[x].n2() for x in range(N0*a)), 12)}')
P()
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
