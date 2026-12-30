# Cell 12 of the session notebook (notebook.ipynb in this folder).
# Rule 2 for the lap-sum coefficients (root taken as 2 nu), tested out of sample on all primes below 3000 with working mutants
# Run run_mwbg90ctyzymhs95y9k0a3khgz, admitted 2026-12-29 13:38:30 UTC, 40.1 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time
import numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache')
LOG = os.path.join(CACHE, 'log_n7_rule2.txt'); open(LOG,'w').close()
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

PRE = """RULE 1 (preregistered sha 343627a4...) FAILED as stated: 98968 of 593818 coefficients off, at 427 of 428 primes.
What RULE 1 got right in that run: the three-way split by the address A = 24i - 1 at all 428 primes; the sign sigma = +1 / -1 for p = 1 / 2 mod 3; the count of special roots, (p-1)/6 or (p-5)/6.
What it got wrong: which roots are special. Seen at p = 7, 11, 13 only: the special roots are the ones whose HALF is divisible by 3.
My window mutant in that run was the same rule written differently (a no-op); it is replaced below.

RULE 2 (29 Dec 2026, written after reading p = 7, 11, 13 of the failed run; every other prime is out of sample):
   with nu the least absolute residue of n/2 (so -A = (2 nu)^2 mod p, |nu| <= (p-1)/2),
   c_i = 1 + sigma        if p divides A,
   c_i = 1 + 2 sigma      if 3 divides nu,
   c_i = 1 - sigma        if 3 does not divide nu,
   c_i = 1                if -A is a non-residue.
Closed form: W_p = (sigma/2) * sum_{|nu| <= (p-1)/2} (3*[3 divides nu] - 1) * z^((1 - 4 nu^2)/24).
Range: every prime 5 <= p < 3000 (428 primes; 425 out of sample). KILL: one coefficient at one prime off the rule.
MUTANTS that must fail: root n itself (RULE 1); nu = n/3; nu = n/4; divisor 2, 4, 5 in place of 3; sigma fixed to +1; exponents scrambled."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

def primes_upto(n):
    s = bytearray([1])*(n+1); s[0:2] = b'\0\0'
    for i in range(2, int(n**0.5)+1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n+1) if s[i]]
def W_mod(h, Q):
    S = np.zeros(h, dtype=np.int64); S[0] = 1
    W = np.roll(S, 1).copy()
    for m in range(1, h):
        S = (S + 2*np.roll(S, m) + np.roll(S, (2*m) % h)) % Q
        W = (W + np.roll(S, (m+1) % h)) % Q
    return W
Q1, Q2 = 33554393, 16777213
def centred(v, Q):
    v = v % Q; return np.where(v > Q//2, v - Q, v)
def rule2(p, scale=2, div=3, sigma_plus=False, scramble=None):
    # special iff div | nu, nu = least absolute residue of n/scale; exponent i = (1 - (scale*nu)^2)/24
    i24 = inv_mod(24, p); sigma = 1 if (sigma_plus or p % 3 == 1) else -1
    c = np.ones(p, dtype=np.int64)
    for nu in range(-(p-1)//2, (p-1)//2 + 1):
        i = ((1 - (scale*nu)**2)*i24) % p
        c[i] += sigma*(2 if nu % div == 0 else -1)       # nu = 0 adds 2 sigma once -> corrected below
    c[(i24) % p] = 1 + sigma                              # the exponent 1/24 (nu = 0): p divides A
    if scramble is not None: c = c[scramble]
    return c
ps = [p for p in primes_upto(2999) if p >= 5]
t0 = time.time(); tot = 0; mism = 0; bad_primes = []; twomod = 0; per_prime_counts_ok = 0
mut = {'root n itself (rule 1)': 0, 'nu = n/3': 0, 'nu = n/4': 0, 'divisor 2': 0, 'divisor 4': 0, 'divisor 5': 0, 'sigma = +1': 0, 'scrambled': 0}
mutp = {k: 0 for k in mut}; rng = np.random.default_rng(11); keep = {}
for p in ps:
    W1 = W_mod(p, Q1); W2 = W_mod(p, Q2)
    sq = set(n*n % p for n in range(1, p))
    ref = next(i for i in range(p) if (1 - 24*i) % p not in sq and (1 - 24*i) % p != 0)
    c = centred(W1 - W1[ref], Q1) + 1; c2 = centred(W2 - W2[ref], Q2) + 1
    twomod += (not np.array_equal(c, c2))
    r = rule2(p); d = int((c != r).sum()); tot += p; mism += d
    if d: bad_primes.append((p, d))
    sigma = 1 if p % 3 == 1 else -1
    n_special = int((c == 1 + 2*sigma).sum()); n_plain = int((c == 1 - sigma).sum())
    per_prime_counts_ok += (n_special == (p - 1)//6 and n_plain == (p - 1)//2 - (p - 1)//6)
    perm = rng.permutation(p)
    for name, rr in [('root n itself (rule 1)', rule2(p, scale=1)), ('nu = n/3', rule2(p, scale=3)), ('nu = n/4', rule2(p, scale=4)), ('divisor 2', rule2(p, div=2)), ('divisor 4', rule2(p, div=4)), ('divisor 5', rule2(p, div=5)), ('sigma = +1', rule2(p, sigma_plus=True)), ('scrambled', rule2(p, scramble=perm))]:
        dd = int((c != rr).sum()); mut[name] += dd; mutp[name] += (dd > 0)
    if p in (7, 11, 13, 17, 37, 73): keep[p] = (c.copy(), r.copy())
P(f'{len(ps)} primes, {tot} coefficients, {time.time()-t0:.1f} s; two moduli disagree at {twomod} primes')
P('RULE 2: mismatching coefficients', mism, 'of', tot, '; primes with a mismatch:', bad_primes[:10])
P('out of sample (all primes except 7, 11, 13): coefficients', tot - 31, 'mismatches', mism - sum(d for p, d in bad_primes if p in (7, 11, 13)))
P('special count floor((p-1)/6) and plain count hold at', per_prime_counts_ok, 'of', len(ps), 'primes')
P('mutants (mismatching coefficients; primes where the mutant fails, of', len(ps), '):')
for k in mut: P(f'   {k}: {mut[k]} coefficients, {mutp[k]} primes')
for p in (7, 11, 13, 17):
    P(f'p = {p}: measured c = {keep[p][0].tolist()} ; rule 2 = {keep[p][1].tolist()}')
for p in (37, 73):
    c = keep[p][0]; i24 = inv_mod(24, p); i2 = inv_mod(2, p)
    three = sorted(int(i) for i in np.nonzero(c == 3)[0])
    pred = sorted(set((i24 - 3*mu*mu*i2) % p for mu in range(1, (p-1)//6 + 1)))
    P(f'p = {p}: exponents with c = 3: {three}')
    P(f'        1/24 - 3 mu^2/2 mod p for mu = 1..{(p-1)//6}: {pred} ; equal: {three == pred}')
    # in the basis 1, z, ..., z^(p-2) (subtract the last coefficient): the form reported on 28 December
    red = (c - c[p-1])[:p-1]
    P(f'        coefficients in the basis 1..z^{p-2}: min {int(red.min())}, max {int(red.max())}; last coefficient c_(p-1) = {int(c[p-1])}')
P()
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
