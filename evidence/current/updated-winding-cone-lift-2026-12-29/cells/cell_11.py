# Cell 11 of the session notebook (notebook.ipynb in this folder).
# Independent checks of the four results by second routes (fresh kernel)
# Run run_z7htnn2xkd75q1d6tez2hrghcn, admitted 2026-12-29 13:36:49 UTC, 30.7 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, itertools, time, random
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_checks_29dec.txt'); open(LOG,'w').close()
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
random.seed(29122026)

# ================= V1: carry chain, three further routes =================
P('== V1 carry chain ==')
def P_enum(M, n):                                    # route A: enumerate every digit tuple
    num = [[0]*n for _ in range(n)]
    for d in itertools.product(range(M), repeat=n):
        s = sum(d)
        for i in range(n): num[i][(i+s)//M] += 1
    return num
def P_holte(M, n):                                   # route B: Holte's closed formula
    num = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            num[i][j] = sum((-1)**r*math.comb(n+1, r)*math.comb(n-1-i+(j+1-r)*M, n) for r in range(0, j - i//M + 1))
    return num
def eul(n): return [sum((-1)**r*math.comb(n+1, r)*(j+1-r)**n for r in range(j+1)) for j in range(n)]
bad = 0; cnt = 0
for M, n in [(2,4),(3,4),(4,4),(5,4),(6,4),(3,5),(4,5),(2,6),(3,6),(2,8),(7,3),(9,2)]:
    cnt += 1
    if P_enum(M, n) != P_holte(M, n): bad += 1
P('enumeration against Holte\'s formula,', cnt, 'chains: disagreements', bad)
bad4 = 0
for M in range(2, 2001):
    Pm = P_holte(M, 4); A = [1, 11, 11, 1]
    J = lambda i, j: Fr(A[i]*Pm[i][j] - A[j]*Pm[j][i], 24*M**4)
    w = Fr(M*M - 1, 144*M**3)
    if not (J(0,2) == w == J(2,3) and J(0,1) == -w == J(1,3) and J(0,3) == 0 == J(1,2)): bad4 += 1
P('n = 4 current formula by Holte\'s formula, M = 2..2000: bases where it fails', bad4)
# eigen-structure: left eigenvectors v_k(j) = sum_r (-1)^r C(n+1,r) (j+1-r)^(n-k), eigenvalue M^-k, parity (-1)^k
ev_bad = 0; par_bad = 0; ev_n = 0
for n in range(2, 10):
    for M in range(2, 8):
        Pm = P_holte(M, n)
        for k in range(n):
            v = [sum((-1)**r*math.comb(n+1, r)*(j+1-r)**(n-k) for r in range(j+1)) for j in range(n)]
            ev_n += 1
            if any(sum(v[i]*Pm[i][j] for i in range(n))*M**k != v[j]*M**n for j in range(n)): ev_bad += 1
            if any(v[n-1-j] != (-1)**k*v[j] for j in range(n)): par_bad += 1
P('left eigenvectors for eigenvalue M^-k, n = 2..9, M = 2..7:', ev_n, 'vectors; not eigenvectors', ev_bad, '; wrong parity (-1)^k under complement', par_bad)
# the chain continued to M = 1, 0, -1 as a polynomial in M (valid count for M >= n)
def cpoly(x, n):                                     # x(x-1)...(x-n+1)/n! for any integer x
    v = Fr(1)
    for t in range(n): v *= (x - t)
    return v/math.factorial(n)
def N_at(n, M):                                      # polynomial N_ij evaluated at any integer M
    return [[sum((-1)**r*math.comb(n+1, r)*cpoly(n-1-i+(j+1-r)*M, n) for r in range(j+1)) for j in range(n)] for i in range(n)]
ok1 = ok0 = okm = True
for n in range(2, 41):
    N1 = N_at(n, 1); N0 = N_at(n, 0); Nm = N_at(n, -1)
    ok1 &= all(N1[i][j] == (1 if i == j else 0) for i in range(n) for j in range(n))
    ok0 &= all(N0[i][j] == 0 for i in range(n) for j in range(n))
    okm &= all(Nm[i][j] == ((-1)**n if i + j == n-1 else 0) for i in range(n) for j in range(n))
P('polynomial chain at M = 1 is the identity (n = 2..40):', ok1, '; at M = 0 is zero:', ok0, '; at M = -1 is (-1)^n times the complement flip:', okm)
# degree of q = J n! M^n / (M (M^2-1)), by interpolation of exact values
def lagrange_degree(xs, ys):
    # degree of the interpolating polynomial via finite elimination (Newton divided differences)
    n = len(xs); c = [Fr(y) for y in ys]
    for lvl in range(1, n):
        for i in range(n-1, lvl-1, -1): c[i] = (c[i] - c[i-1])/(xs[i] - xs[i-lvl])
    deg = max([k for k in range(n) if c[k] != 0], default=-1)
    return deg
degs = {}
for n in range(4, 13):
    A = eul(n); xs = list(range(n, 2*n + 6)); mx = -1; one_sign = None
    for i in range(n):
        for j in range(i+1, n):
            ys = []
            for M in xs:
                Pm = P_holte(M, n); val = Fr(A[i]*Pm[i][j] - A[j]*Pm[j][i])
                ys.append(val/(M*(M*M-1)))
            mx = max(mx, lagrange_degree(xs, ys))
    # sign of the (0,1) current for every M in 2..400 directly
    sg = set()
    for M in range(2, 401):
        Pm = P_holte(M, n); sg.add((A[0]*Pm[0][1] - A[1]*Pm[1][0] > 0) - (A[0]*Pm[0][1] - A[1]*Pm[1][0] < 0))
    degs[n] = (mx, sorted(sg))
P('degree of q_ij (largest over edges) for n = 4..12, against n - 4:', {n: degs[n][0] for n in degs}, '; sign of the (0,1) current over M = 2..400:', {n: degs[n][1] for n in degs})
P()

# ================= V2: amplitudes =================
P('== V2 amplitudes ==')
def matmul(A, B):
    n = len(A); return [[sum(A[i][k]*B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
bad = 0; cnt = 0
for N in (8, 12, 37):
    H = [[0]*N for _ in range(N)]
    for x in range(N): H[x][x] = 2; H[x][(x+1) % N] -= 1; H[x][(x-1) % N] -= 1
    Pw = [[int(i == j) for j in range(N)] for i in range(N)]
    for k in range(0, 61 if N < 37 else 91):
        if k: Pw = matmul(Pw, H)
        for x in (0, 3):
            for y in range(N):
                d = (x - y) % N; tot = 0
                for w in range(-((k+d)//N), (k-d)//N + 1):
                    m = d + w*N; tot += (-1 if m % 2 else 1)*math.comb(2*k, k+m)
                cnt += 1; bad += (tot != Pw[x][y])
P('explicit matrix powers of H\' against the winding sum (N = 8, 12, 37):', cnt, 'entries, mismatches', bad)
# per-eigenvalue Cayley bound at rational eigenvalues lam = 2, 4 (ring of 4 has spectrum 0, 2, 2, 4)
def cis_enclosure(x, K=80):                          # e^{-ix} = cos x - i sin x, exact partial sums, remainder bound
    c = Fr(0); s = Fr(0); term = Fr(1)
    for k in range(K+1):
        if k % 2 == 0: c += term*(1 if (k//2) % 2 == 0 else -1)
        else: s += term*(1 if (k//2) % 2 == 0 else -1)
        term = term*x/(k+1)
    return c, -s, abs(term)*2
okb = True; rows = []
for tau in (Fr(1), Fr(5, 2)):
    for lam in (2, 4):
        cr, ci, R = cis_enclosure(lam*tau, 120)
        for n in (1, 2, 4, 8, 16, 32, 64):
            a = tau/n; x = a*lam/2
            zr, zi = (1 - x*x)/(1 + x*x), -2*x/(1 + x*x)   # (1 - ix)/(1 + ix)
            pr, pi_ = Fr(1), Fr(0)
            for _ in range(n): pr, pi_ = pr*zr - pi_*zi, pr*zi + pi_*zr
            err2 = (pr - cr)**2 + (pi_ - ci)**2
            B = tau**3*lam**3/(12*n*n)
            okb &= err2 <= (B + R)**2 and (pr*pr + pi_*pi_ == 1)
P('Cayley eigenvalue against e^(-i lam tau), lam = 2 and 4, tau = 1 and 5/2, n = 1..64: every case on the unit circle and inside tau^3 lam^3/(12 n^2):', okb)
okJ = True
for m in range(0, 13):
    val = sum(Fr((-1)**j, math.factorial(j)*math.factorial(j+m)) for j in range(60))   # J_m(2) with tau = 1
    okJ &= abs(val) <= Fr(1, math.factorial(m))
P('|J_m(2 tau)| <= tau^m/m! at tau = 1, m = 0..12 (exact partial sums, 60 terms):', okJ)
P()

# ================= V3: directions =================
P('== V3 directions ==')
Mb = 30030; LANES = [2, 3, 5, 7, 11, 13]; STD7 = [34, 57, 115, 203, 341, 481, 584]
def comps_by_factoring(trays):
    best = {}
    for A in trays:
        for p, e in factor(A).items(): best[p] = max(best.get(p, 0), e)
    return sorted(p**e for p, e in best.items())
def window(cs, k=3):
    hs = [h for h in range(1, (max(cs)-1)//2 + 1) if sum(1 for c in cs if c > 2*h+1) == k]
    return (hs[0], hs[-1], len(hs)) if hs else None
for name, trays in [('star lift alone, by components', [36, 37, 73]), ('Safe Basis + 36, 37, 73', LANES + [36, 37, 73]), ('Safe Basis + standard seven + 36', LANES + STD7 + [36]), ('Safe Basis + 37, 73, 181', LANES + [37, 73, 181])]:
    cs = comps_by_factoring(trays); P(f'  {name}: components {cs}; three open for half-sides (first, last, count) {window(cs)}')
for name, cyc in [('star lift alone, each tray one cycle', [36, 37, 73]), ('Safe Basis + star, tray 36 as one cycle carrying lanes 2 and 3', [5, 7, 11, 13, 36, 37, 73])]:
    P(f'  {name}: cycles {cyc}; three open for half-sides (first, last, count) {window(cyc)}')
P('  brute-force idempotent of tray 36 in Z/97236 (step that moves tray 36 by one, 37 and 73 by none):', [e for e in range(97236) if e % 36 == 1 and e % 37 == 0 and e % 73 == 0])
P('  brute-force idempotents of the 4- and 9-part:', [e for e in range(97236) if e % 4 == 1 and e % 9 == 0 and e % 37 == 0 and e % 73 == 0], [e for e in range(97236) if e % 4 == 0 and e % 9 == 1 and e % 37 == 0 and e % 73 == 0])
P('  star anchors c*M + 1 of the Safe Basis shell and their factors:')
anch = {}
for c in (1, 2, 8, 27):
    A = c*Mb + 1; anch[c] = A; P(f'     c = {c}: {A} = {factor(A)}')
for name, extra in [('standard seven + anchors M+1, 8M+1, 27M+1', [anch[1], anch[8], anch[27]]), ('standard seven + anchors M+1, 2M+1, 8M+1, 27M+1', [anch[1], anch[2], anch[8], anch[27]])]:
    cs = comps_by_factoring(LANES + STD7 + extra)
    P(f'  Safe Basis + {name}: largest components {cs[-6:]}; three open for half-sides {window(cs)}; two open {window(cs, 2)}; one open {window(cs, 1)}')
P()

# ================= V4: the rule for f at roots of unity, finite-field route =================
P('== V4 rule for W_h, in finite fields, from the definition ==')
def field_for(h, floor=10**9):
    k = floor//h + 1
    while not is_prime(k*h + 1): k += 1
    q = k*h + 1
    while True:
        x = random.randrange(2, q-1); g = pow(x, (q-1)//h, q)
        if all(pow(g, h//r, q) != 1 for r in factor(h)): return q, g
def W_def(h, g, q):                                  # sum_{m<h} g^(m+1) prod_{j<=m} (1+g^j)^2
    tot = 0; Pm = 1; gm = 1
    for m in range(h):
        if m: gm = gm*g % q; Pm = Pm*(1 + gm) % q
        tot = (tot + (gm*g % q)*Pm % q*Pm) % q
    return tot
def f_lap(h, g, q):                                  # sum_{n<h} g^(n^2) / prod_{j<=n} (1+g^j)^2
    tot = 0; Pm = 1; gm = 1
    for n in range(h):
        if n: gm = gm*g % q; Pm = Pm*(1 + gm) % q
        tot = (tot + pow(g, n*n % h, q)*inv_mod(Pm*Pm % q, q)) % q
    return tot
def closed2(h, g, q):                                # 2 * closed form = sigma * sum_{|n|<=(h-1)/2} (3[3|n] - 1) g^((1-n^2)/24)
    i24 = inv_mod(24, h); sigma = 1 if h % 3 == 1 else -1; tot = 0
    for n in range(-(h-1)//2, (h-1)//2 + 1):
        tot += (2 if n % 3 == 0 else -1)*pow(g, ((1 - n*n)*i24) % h, q)
    return sigma*tot % q
def gauss_form2(h, g, q):                            # sigma * (3 * third-length sum - full Gauss sum)
    i24 = inv_mod(24, h); sigma = 1 if h % 3 == 1 else -1
    third = sum(pow(g, ((1 - 9*m*m)*i24) % h, q) for m in range(-((h-1)//6), (h-1)//6 + 1))
    full = sum(pow(g, ((1 - n*n)*i24) % h, q) for n in range(h))
    return sigma*(3*third - full) % q
t0 = time.time(); tested = 0; bad = 0; badg = 0; badf = 0; nprimes = 0
for p in range(5, 600):
    if not is_prime(p): continue
    nprimes += 1; q, g = field_for(p)
    for k in range(1, p):
        gk = pow(g, k, q); w = W_def(p, gk, q); tested += 1
        if 2*w % q != closed2(p, gk, q): bad += 1
        if k <= 3:
            if 2*w % q != gauss_form2(p, gk, q): badg += 1
            if 3*f_lap(p, gk, q) % q != 3*w % q: badf += 1
P(f'primes 5 <= p < 600 ({nprimes} primes), every primitive root, field size above 10^9: {tested} evaluations, closed form wrong at {bad}; Gauss-sum form wrong at {badg}; lap sum of f not equal to W at {badf}  ({time.time()-t0:.0f} s)')
bigbad = 0; bigs = [3001, 5003, 10007, 20011, 50021, 100003]
for p in bigs:
    q, g = field_for(p)
    for k in (1, 2, 5):
        gk = pow(g, k, q)
        if 2*W_def(p, gk, q) % q != closed2(p, gk, q): bigbad += 1
P('large primes', bigs, 'three roots each: closed form wrong at', bigbad)
# mutants in the finite-field route
p = 97; q, g = field_for(p); w2 = 2*W_def(p, g, q) % q
i24 = inv_mod(24, p)
m_shift = sum((2 if n % 3 == 0 else -1)*pow(g, ((1 - n*n)*i24) % p, q) for n in range(0, p)) % q
m_sign = (-closed2(p, g, q)) % q
P('mutants at p = 97: root window [0, p) equals W:', m_shift == w2, '; opposite sign equals W:', m_sign == w2)
# exploration: odd composite orders prime to 6, with sigma = +1 if h = 1 mod 3 else -1
comp = [h for h in range(25, 400, 2) if h % 3 and not is_prime(h)]
good = []; fail = []
for h in comp:
    q, g = field_for(h); ks = [k for k in range(1, h) if math.gcd(k, h) == 1][:12]
    ok = all(2*W_def(h, pow(g, k, q), q) % q == closed2(h, pow(g, k, q), q) for k in ks)
    (good if ok else fail).append(h)
P(f'exploration, composite odd orders prime to 3 below 400 ({len(comp)} orders, 12 primitive roots each): closed form holds at {len(good)}; fails at {fail}')
P()
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
