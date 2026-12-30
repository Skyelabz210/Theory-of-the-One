# Cell 10 of the session notebook (notebook.ipynb in this folder).
# Ramanujan f at prime roots of unity: test a preregistered rule for the 0/3 split of the lap-sum coefficients
# Run run_vt2cdv1mvbmykgfhe7zzjgc12y, admitted 2026-12-29 13:34:11 UTC, 36.8 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time
import numpy as np
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_n7_rule.txt'); open(LOG,'w').close()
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

PRE = """PREREGISTERED (29 Dec 2026), written after one hand computation at p = 5 and before any run on other primes.
Object: W_p = sum_{m=0}^{p-1} z^(m+1) ((1+z)...(1+z^m))^2 at a primitive p-th root of unity z (Ramanujan's f(z) = (4/3) W_p), p prime >= 5.
Write W_p = sum_i c_i z^i, the c_i fixed up to one common shift. Put A = 24 i - 1 (the address of the exponent), sigma = +1 if p = 1 mod 3, -1 if p = 2 mod 3.
RULE (primary): with the shift that makes c_i = 1 wherever -A is a non-residue mod p,
   c_i = 1 + sigma                    if p divides A,
   c_i = 1 + sigma*(+2)               if -A = n^2 mod p and the least absolute root n (|n| < p/2) is divisible by 3,
   c_i = 1 + sigma*(-1)               if -A = n^2 mod p and that root is not divisible by 3.
Equivalent closed form: W_p = (sigma/2) * sum_{|n| <= (p-1)/2} (3*[3 divides n] - 1) * z^((1 - n^2)/24).
Range: every prime 5 <= p < 3000. KILL: one coefficient at one prime off the rule.
MUTANTS that must fail: root taken in [0, p) ; sigma fixed to +1 ; 'divisible by 3' replaced by 'divisible by 2', 'by 4', 'by 5' ; exponents scrambled."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

def primes_upto(n):
    s = bytearray([1])*(n+1); s[0:2] = b'\0\0'
    for i in range(2, int(n**0.5)+1):
        if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(n+1) if s[i]]
def W_mod(h, Q):                           # coefficients of W_h in Z[z]/(z^h - 1), reduced mod Q
    S = np.zeros(h, dtype=np.int64); S[0] = 1
    W = np.roll(S, 1).copy()
    for m in range(1, h):
        S = (S + 2*np.roll(S, m) + np.roll(S, (2*m) % h)) % Q
        W = (W + np.roll(S, (m+1) % h)) % Q
    return W
def W_exact(h):                            # the same with exact integers (oracle for the modular route)
    S = [0]*h; S[0] = 1; W = [0]*h; W[1 % h] += 1
    for m in range(1, h):
        S = [S[j] + 2*S[(j-m) % h] + S[(j-2*m) % h] for j in range(h)]
        for j in range(h): W[(j+m+1) % h] += S[j]
    return W
Q1, Q2 = 33554393, 16777213
def centred(v, Q):
    v = v % Q; return np.where(v > Q//2, v - Q, v)
def rule(p, window='abs', sigma_mode='legendre', div=3, scramble=None):
    i24 = inv_mod(24, p); sigma = 1 if (sigma_mode == 'plus' or p % 3 == 1) else -1
    root = {}
    if window == 'abs':
        for n in range(0, (p-1)//2 + 1): root[n*n % p] = n
    else:
        for n in range(p-1, -1, -1): root[n*n % p] = n      # keeps the smallest root in [0, p)
    c = np.zeros(p, dtype=np.int64)
    for i in range(p):
        D = (1 - 24*i) % p
        if D == 0: c[i] = 1 + sigma
        elif D in root: c[i] = 1 + sigma*(2 if root[D] % div == 0 else -1)
        else: c[i] = 1
    if scramble is not None: c = c[scramble]
    return c
def measured(p, W):
    # shift so that the non-residue class reads 1; returns c and whether that class is constant
    sq = set(n*n % p for n in range(1, p))
    ns = [i for i in range(p) if (1 - 24*i) % p not in sq and (1 - 24*i) % p != 0]
    ref = ns[0]
    c1 = centred(W - W[ref], Q1) + 1
    return c1, ns

P('== oracle fidelity: modular route against exact integers ==')
bad = 0
for p in [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 73, 97]:
    We = W_exact(p); Wm = W_mod(p, Q1)
    if any((We[j] - We[0]) != int(centred(Wm - Wm[0], Q1)[j]) for j in range(p)): bad += 1
P('14 primes, exact against modular differences: primes that disagree', bad)
We = W_exact(5); P('p = 5 exact coefficients:', We, '-> differences from the smallest:', [x - min(We) for x in We], '(hand computation: [69, 68, 68, 69, 67])')
P()

P('== the rule, every prime 5 <= p < 3000 ==')
ps = [p for p in primes_upto(2999) if p >= 5]
t0 = time.time(); tot = 0; mism = 0; bad_primes = []; ns_const = 0; twomod = 0
stats = {1: [0, 0, 0], 2: [0, 0, 0]}        # by p mod 3: [primes, coefficients, value histogram dummy]
hist = {1: {}, 2: {}}; mut = {'root in [0,p)': 0, 'sigma = +1': 0, 'div 2': 0, 'div 4': 0, 'div 5': 0, 'scrambled': 0}
mut_primes = {k: 0 for k in mut}
rng = np.random.default_rng(7)
store = {}
for p in ps:
    W1 = W_mod(p, Q1); W2 = W_mod(p, Q2)
    c, ns = measured(p, W1)
    c2 = centred(W2 - W2[ns[0]], Q2) + 1
    if not np.array_equal(c, c2): twomod += 1
    if all(c[i] == 1 for i in ns): ns_const += 1
    r = rule(p)
    d = int((c != r).sum()); tot += p; mism += d
    if d: bad_primes.append((p, d))
    for v, k in zip(*np.unique(c, return_counts=True)): hist[p % 3][int(v)] = hist[p % 3].get(int(v), 0) + int(k)
    stats[p % 3][0] += 1; stats[p % 3][1] += p
    perm = rng.permutation(p)
    for name, rr in [('root in [0,p)', rule(p, window='nonneg')), ('sigma = +1', rule(p, sigma_mode='plus')), ('div 2', rule(p, div=2)), ('div 4', rule(p, div=4)), ('div 5', rule(p, div=5)), ('scrambled', rule(p, scramble=perm))]:
        dd = int((c != rr).sum()); mut[name] += dd; mut_primes[name] += (dd > 0)
    if p in (5, 7, 11, 13, 37, 73): store[p] = (c.copy(), r.copy())
P(f'{len(ps)} primes, {tot} coefficients, {time.time()-t0:.1f} s')
P('two moduli give different small values at', twomod, 'primes; non-residue class constant at', ns_const, 'of', len(ps), 'primes')
P('RULE: mismatching coefficients', mism, 'of', tot, '; primes with a mismatch:', bad_primes[:10])
P('by p mod 3: primes', {k: stats[k][0] for k in stats}, 'coefficients', {k: stats[k][1] for k in stats})
P('values seen, p = 1 mod 3:', dict(sorted(hist[1].items())), '| p = 2 mod 3:', dict(sorted(hist[2].items())))
P('mutants (mismatching coefficients; primes where the mutant fails, of', len(ps), '):')
for k in mut: P(f'   {k}: {mut[k]} coefficients, {mut_primes[k]} primes')
for p in (5, 7, 11, 13):
    P(f'p = {p}: measured c = {store[p][0].tolist()} ; rule = {store[p][1].tolist()}')
for p in (37, 73):
    c = store[p][0]; i24 = inv_mod(24, p)
    three = sorted(int(i) for i in np.nonzero(c == 3)[0])
    pred = sorted(set(((1 - n*n)*i24) % p for n in range(3, (p-1)//2 + 1, 3)))
    P(f'p = {p}: exponents with c = 3: {three}')
    P(f'        (1 - n^2)/24 mod p for n = 3, 6, 9, ... <= (p-1)/2: {pred} ; equal: {three == pred}; exponent with c = 2: {int(np.nonzero(c == 2)[0][0])} = 1/24 mod p = {i24}')
P()
# keep the per-prime measured coefficients for the checking cell
np.save(os.path.join(CACHE, 'n7_primes.npy'), np.array(ps))
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
