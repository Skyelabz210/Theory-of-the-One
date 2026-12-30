# Cell 13 of the session notebook (notebook.ipynb in this folder).
# Rule 2 in finite fields from the definition: primes, large primes, mutants, composite orders (fresh kernel)
# Run run_j07b9rjg424tvz62d82c0zmwws, admitted 2026-12-29 13:39:19 UTC, 7.8 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, time, random
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_checks_rule2_ff.txt'); open(LOG,'w').close()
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
def is_prime(n):
    if n < 2: return False
    d = 2
    while d*d <= n:
        if n % d == 0: return False
        d += 1
    return True
random.seed(2912202602)
def field_for(h, floor=10**9):
    k = floor//h + 1
    while not is_prime(k*h + 1): k += 1
    q = k*h + 1
    while True:
        x = random.randrange(2, q-1); g = pow(x, (q-1)//h, q)
        if all(pow(g, h//r, q) != 1 for r in factor(h)): return q, g
def W_def(h, g, q):
    tot = 0; Pm = 1; gm = 1
    for m in range(h):
        if m: gm = gm*g % q; Pm = Pm*(1 + gm) % q
        tot = (tot + (gm*g % q)*Pm % q*Pm) % q
    return tot
def closed2(h, g, q, scale=2, div=3, sigma=None):
    i24 = inv_mod(24, h); sg = (1 if h % 3 == 1 else -1) if sigma is None else sigma; tot = 0
    for nu in range(-(h-1)//2, (h-1)//2 + 1):
        tot += (2 if nu % div == 0 else -1)*pow(g, ((1 - (scale*nu)**2)*i24) % h, q)
    return sg*tot % q
def gauss2(h, g, q):
    i24 = inv_mod(24, h); sg = 1 if h % 3 == 1 else -1
    third = sum(pow(g, ((1 - 36*m*m)*i24) % h, q) for m in range(-((h-1)//6), (h-1)//6 + 1))
    full = sum(pow(g, ((1 - 4*n*n)*i24) % h, q) for n in range(h))
    return sg*(3*third - full) % q
P('== rule 2 in finite fields, straight from the definition of W ==')
t0 = time.time(); tested = 0; bad = 0; badg = 0; nprimes = 0
for p in range(5, 600):
    if not is_prime(p): continue
    nprimes += 1; q, g = field_for(p)
    for k in range(1, p):
        gk = pow(g, k, q); w2 = 2*W_def(p, gk, q) % q; tested += 1
        bad += (w2 != closed2(p, gk, q))
        if k <= 3: badg += (w2 != gauss2(p, gk, q))
P(f'primes 5 <= p < 600 ({nprimes} primes), every primitive root, fields above 10^9: {tested} evaluations; closed form wrong at {bad}; one-third-sum minus Gauss-sum form wrong at {badg}  ({time.time()-t0:.0f} s)')
bigs = [3001, 5003, 10007, 20011, 50021, 100003, 200003]; bigbad = 0; nb = 0
for p in bigs:
    q, g = field_for(p)
    for k in (1, 2, 5):
        gk = pow(g, k, q); nb += 1
        bigbad += (2*W_def(p, gk, q) % q != closed2(p, gk, q))
P('large primes', bigs, f'three roots each: {nb} evaluations, closed form wrong at', bigbad)
p = 97; q, g = field_for(p); w2 = 2*W_def(p, g, q) % q
P('mutants at p = 97 (True would mean the mutant also fits): root n itself', closed2(p, g, q, scale=1) == w2, '; n/3', closed2(p, g, q, scale=3) == w2, '; divisor 2', closed2(p, g, q, div=2) == w2, '; divisor 5', closed2(p, g, q, div=5) == w2, '; opposite sign', closed2(p, g, q, sigma=-1) == w2)
P()
P('== exploration (not preregistered): composite odd orders prime to 3 ==')
comp = [h for h in range(25, 500, 2) if h % 3 and not is_prime(h)]
res = {'jacobi sign': [], 'opposite sign': [], 'neither': []}
for h in comp:
    q, g = field_for(h); ks = [k for k in range(1, h) if math.gcd(k, h) == 1][:10]
    w = [2*W_def(h, pow(g, k, q), q) % q for k in ks]
    a = all(w[t] == closed2(h, pow(g, ks[t], q), q) for t in range(len(ks)))
    b = all(w[t] == closed2(h, pow(g, ks[t], q), q, sigma=-(1 if h % 3 == 1 else -1)) for t in range(len(ks)))
    res['jacobi sign' if a else ('opposite sign' if b else 'neither')].append(h)
P(f'{len(comp)} composite orders below 500, 10 primitive roots each: same closed form with sigma = +1/-1 for h = 1/2 mod 3 holds at {len(res["jacobi sign"])}; with the opposite sign at {len(res["opposite sign"])}; neither at {len(res["neither"])}')
P('   holds at:', res['jacobi sign'][:40])
P('   neither at:', res['neither'][:40])
P()
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
