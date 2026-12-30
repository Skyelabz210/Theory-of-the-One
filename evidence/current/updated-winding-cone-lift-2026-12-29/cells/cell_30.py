# Cell 30 of the session notebook (notebook.ipynb in this folder).
# The pasted lead on the Safe Basis: Ramanujan's f in the cyclic algebra, the transfer factor by phase order, laps as windings read by subtraction, one false-theta formula for all 30030 characters, …
# Run run_38pa4vqv6fad8hfgh564hzk1q3, admitted 2026-12-29 18:54:51 UTC, 1.4 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, random, time
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_ramanujan_transfer.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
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
random.seed(2912202677)
chi = lambda m: 0 if (m % 2 == 0 or m % 3 == 0) else (1 if m % 3 == 1 else -1)
def field_for(h, floor=10**6):
    k = floor//h + 1
    while True:
        p = k*h + 1
        if is_prime(p) and (12*h) % p != 0: break
        k += 1
    if h == 1: return p, 1
    fh = factor(h)
    while True:
        x = random.randrange(2, p - 1); g = pow(x, (p - 1)//h, p)
        if all(pow(g, h//r, p) != 1 for r in fh): return p, g
def W_def(h, z, p):                      # sum_{m<h} z^(m+1) ((1+z)...(1+z^m))^2 ; at even h the terms vanish after the half lap
    tot = 0; Pm = 1; zm = 1
    for m in range(h):
        if m: zm = zm*z % p; Pm = Pm*(1 + zm) % p
        tot = (tot + (zm*z % p)*Pm % p*Pm) % p
    return tot
def L_reg(h, z, p):                      # regularized false theta at 1/z: sum_{m=1..Pd} chi(m) (1/2 - m/Pd) z^(-(m^2-1)/24), Pd = 6h (h odd) or 12h (h even)
    Pd = 6*h if h % 2 else 12*h; zi = pow(z, -1, p); zp = [1]*h
    for i in range(1, h): zp[i] = zp[i - 1]*zi % p
    tot = 0
    for m in range(1, Pd + 1):
        c = chi(m)
        if c: tot += c*(Pd//2 - m)*zp[((m*m - 1)//24) % h]
    return tot % p*pow(Pd, -1, p) % p

PRE = """PREREGISTERED (29 Dec 2026, afternoon). The pasted lead (Ramanujan's f in a cyclic algebra, transfer factor by phase order), run on the Safe Basis.
N = 15015 (the odd lanes 3, 5, 7, 11, 13), M = 30030 (the unbroken Safe Basis). T_n = z^(n^2) / ((1+z)...(1+z^n))^2 is the n-th term of f.
R1 (the lead's transfer law): at a phase z of odd order d dividing N, the product of (1+z^j)^-2 over j = 1..N equals 4^(-N/d), and T_(n+N) = T_n 4^(-N/d). All 32 orders d.
R2 (laps are windings): over the unbroken shell M, T_n = T_g 4^(-(M/d) K) with g = n mod M and K read by one subtraction on a flank. Checked against direct stepping.
R3 (one formula for every odd order): f(z) = (4/3) W_d(z) = 2 L(1/z), L the regularized false theta, on all 32 odd orders.
R4 (even orders; a claim not yet tested anywhere in this work): at a phase of even order h the compensated value -4 W_h(z) also equals 2 L(1/z), with period 12h in place of 6h. Hand check at h = 2: both sides are 4. Tested on every even h to 200 and on the 32 even orders 2d of the Safe Basis.
R5 (one element for the whole Safe Basis ring): the single sum 2 sum_{m=1..12M} chi(m) (1/2 - m/(12M)) U^(-(m^2-1)/24), reduced by U^M = 1, takes the value f(z) at every odd-order phase and the compensated value at every even-order phase: 64 orders.
R6 (lane 2 is the pole lane): at a phase of order 2d the factor 1 + z^j is zero exactly at j = d, 3d, 5d, ...
R7 (the other third-order functions of the letter, lap factor over N by order d): phi: 2^(-N/d); chi: 1 when 3 does not divide d and 4^(-N/d) when it does; psi: a zero factor (no value) at every odd order.
MUTANTS: R3 and R4 with z in place of 1/z; R4 with period 6h.
KILL: one order where a stated equality fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()
N = 15015; M = 30030; divs = sorted(d for d in range(1, N + 1) if N % d == 0)
p, g = field_for(M); i3 = pow(3, -1, p); t0 = time.time()
P(f'field {p}; phase generator of order {M}; odd orders d dividing {N}: {len(divs)}')
P('== R1 transfer factor by phase order ==')
bad = badlaw = 0
for d in divs:
    z = pow(g, M//d, p); prod = 1; zj = 1; Tn = {}
    den = 1
    for j in range(1, N + 18):
        zj = zj*z % p; den = den*(1 + zj) % p
        if j == N: prod = pow(den*den % p, -1, p)
        if j in (1, 17, N + 1, N + 17): Tn[j] = pow(z, j*j, p)*pow(den*den % p, -1, p) % p
    lam = pow(pow(4, N//d, p), -1, p)
    if prod != lam: bad += 1
    if Tn[N + 1] != Tn[1]*lam % p or Tn[N + 17] != Tn[17]*lam % p: badlaw += 1
P(f'product over one lap of N equals 4^(-N/d): failures {bad} of {len(divs)}; T_(n+N) = T_n 4^(-N/d) at n = 1 and 17: failures {badlaw} of {len(divs)}')
P()
P('== R2 laps are windings read by subtraction (shell M, both flanks) ==')
tot2 = bad2 = badflank = 0
for d in (15015, 1001, 35, 3):
    z = pow(g, M//d, p); T = [0]*(8*M); den = 1; zj = 1; T[0] = 1
    for n in range(1, 8*M):
        zj = zj*z % p; den = den*(1 + zj) % p; T[n] = pow(z, (n*n) % d, p)*pow(den*den % p, -1, p) % p if n < M else 0
    lamM = pow(pow(4, M//d, p), -1, p)
    den = 1; zj = 1; direct = {}
    want = sorted(set(random.randrange(M, 8*M) for _ in range(300)))
    wi = 0
    for n in range(1, 8*M):
        zj = zj*z % p; den = den*(1 + zj) % p
        if wi < len(want) and n == want[wi]:
            direct[n] = pow(z, (n*n) % d, p)*pow(den*den % p, -1, p) % p; wi += 1
    for n, val in direct.items():
        gph = n % M; K = (gph - n % (M + 1)) % (M + 1); Klo = (n % (M - 1) - gph) % (M - 1); tot2 += 1
        if T[gph]*pow(lamM, K, p) % p != val: bad2 += 1
        if K != Klo: badflank += 1
P(f'T_n = T_g 4^(-(M/d) K), K = g - v on the upper flank, against direct stepping: {tot2} terms over 4 orders, failures {bad2}; lower-flank read of K differs on {badflank}  ({time.time()-t0:.0f} s)')
big = [random.randrange(M*M//2, M*(M - 1)) for _ in range(20000)]
P('for 20000 indices up to M(M-1) the two flank reads of the winding agree on', sum(1 for n in big if (n % M - n % (M + 1)) % (M + 1) == (n % (M - 1) - n % M) % (M - 1) == n//M), '(so the term is read without stepping through', max(big)//M, 'laps)')
P()
P('== R3 one formula on every odd order of the Safe Basis ==')
bad3 = mut3 = 0
for d in divs:
    z = pow(g, M//d, p); lhs = 4*i3*W_def(d, z, p) % p
    if lhs != 2*L_reg(d, z, p) % p: bad3 += 1
    if d > 1 and lhs == 2*L_reg(d, pow(z, -1, p), p) % p: mut3 += 1
P(f'(4/3) W_d(z) = 2 L(1/z): failures {bad3} of {len(divs)}; mutant with z in place of 1/z fits {mut3}')
P()
P('== R4 even orders: the compensated value ==')
tot4 = bad4 = mutz = mutp = 0; t0 = time.time()
def L_reg_wrong_period(h, z, p):
    Pd = 6*h; zi = pow(z, -1, p); tot = 0
    for m in range(1, Pd + 1):
        c = chi(m)
        if c: tot += c*(Pd//2 - m)*pow(zi, ((m*m - 1)//24) % h, p)
    return tot % p*pow(Pd, -1, p) % p
for h in range(2, 201, 2):
    pp, zz = field_for(h); tot4 += 1; lhs = (-4*W_def(h, zz, pp)) % pp
    if lhs != 2*L_reg(h, zz, pp) % pp: bad4 += 1
    if h > 2 and lhs == 2*L_reg(h, pow(zz, -1, pp), pp) % pp: mutz += 1
    if lhs == 2*L_reg_wrong_period(h, zz, pp) % pp: mutp += 1
P(f'-4 W_h(z) = 2 L(1/z) with period 12h, every even h from 2 to 200: failures {bad4} of {tot4}; mutants that fit: z in place of 1/z {mutz}, period 6h {mutp}')
bad4s = 0
for d in divs:
    z = pow(g, M//(2*d), p)
    if (-4*W_def(2*d, z, p)) % p != 2*L_reg(2*d, z, p) % p: bad4s += 1
P(f'the 32 even orders 2d of the Safe Basis ring: failures {bad4s}  ({time.time()-t0:.0f} s)')
P()
P('== R5 one element of the Safe Basis ring for all 64 orders ==')
t0 = time.time(); coef = [0]*M; Pd = 12*M
for m in range(1, Pd + 1):
    c = chi(m)
    if c: coef[(-((m*m - 1)//24)) % M] += c*(Pd//2 - m)
nz = sum(1 for x in coef if x); scale = pow(6*M, -1, p); bad5 = 0
for d in divs:
    for even in (0, 1):
        h = 2*d if even else d; z = pow(g, M//h, p); acc = 0; zj = 1
        for j in range(M):
            if coef[j]: acc += coef[j]*zj
            zj = zj*z % p
        val = acc % p*scale % p
        ref = (-4*W_def(h, z, p)) % p if even else 4*i3*W_def(h, z, p) % p
        if val != ref: bad5 += 1
P(f'the sum over m = 1..{Pd}, reduced by U^M = 1: {nz} of {M} coefficients are nonzero; value at each of the 64 orders equals f (odd) or the compensated value (even): failures {bad5} of 64  ({time.time()-t0:.0f} s)')
P('whole-number coefficients (times 6M) at U^0, U^1, U^2, U^5, U^7:', [coef[j] for j in (0, 1, 2, 5, 7)], '; sum of all coefficients over 6M =', sum(coef), '/', 6*M, '(the value at the phase 1, which is 4/3:', sum(coef)*3 == 4*6*M, ')')
P()
P('== R6 lane 2 is the pole lane ==')
bad6 = 0
for d in divs:
    z = pow(g, M//(2*d), p); zj = 1; zeros = []
    for j in range(1, 6*d + 1):
        zj = zj*z % p
        if (1 + zj) % p == 0: zeros.append(j)
    if zeros != [d, 3*d, 5*d]: bad6 += 1
P(f'at a phase of order 2d the factor 1 + z^j is zero exactly at j = d, 3d, 5d (j up to 6d): failures {bad6} of {len(divs)}; so the {M//2} phases that move lane 2 are the poles and the {M//2} that do not are where f has a value')
P()
P('== R7 lap factors of the other third-order functions of the letter ==')
badphi = badchi = badpsi = 0
for d in divs:
    z = pow(g, M//d, p); zj = 1; fphi = 1; fchi = 1; psizero = False
    for j in range(1, N + 1):
        zj = zj*z % p; fphi = fphi*(1 + zj*zj) % p; fchi = fchi*(1 - zj + zj*zj) % p
        if (1 - pow(z, 2*j - 1, p)) % p == 0: psizero = True
    if pow(fphi, -1, p) != pow(pow(2, N//d, p), -1, p): badphi += 1
    want = pow(pow(4, N//d, p), -1, p) if d % 3 == 0 else 1
    if pow(fchi, -1, p) != want: badchi += 1
    if not psizero: badpsi += 1
P(f'phi: lap factor 2^(-N/d): failures {badphi} of 32; chi: 1 when 3 does not divide d, 4^(-N/d) when it does: failures {badchi} of 32; psi: a zero factor at every odd order: failures {badpsi} of 32')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
