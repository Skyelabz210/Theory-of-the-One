# Cell 27 of the session notebook (notebook.ipynb in this folder).
# Proof support for the closed form of Ramanujan's f on odd orders: his partial theta identity to q^2000, the elementary lemma for every order prime to 6 up to 3001, the linear-weight form in finite …
# Run run_2p7eswrf0sydxhjc7qvvrg50r0, admitted 2026-12-29 18:43:02 UTC, 3.1 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, random, time
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_closed_form_proof.txt'); open(LOG, 'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG, 'a') as f: f.write(s + '\n')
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
random.seed(2912202655)
chi = lambda m: 0 if (m % 2 == 0 or m % 3 == 0) else (1 if m % 3 == 1 else -1)     # the character of the false theta: odd m, sign by m mod 3

PRE = """PREREGISTERED (29 Dec 2026, afternoon). A proof route for the closed form of section 19, through Ramanujan's own partial theta identity.
Notation: z a primitive root of unity of odd order h; W_h(z) = sum_{m<h} z^(m+1) ((1+z)...(1+z^m))^2; chi(m) = 0 for m even or divisible by 3, +1 for m = 1 mod 6, -1 for m = 5 mod 6.
S1 (Ramanujan, lost notebook, the case a = -1 of his partial theta identity), as whole-number power series to q^2000:
   sum_{n>=0} q^n / ((1+q)...(1+q^n))^2  =  2 sum_{n>=0} q^(n(3n+1)/2) (1 - q^(2n+1))  -  ((1-q)(1-q^3)(1-q^5)...)^2 sum_{n>=0} (-1)^n q^(n(n+1)/2),
   and the first sum on the right equals 2 sum_{m>=1} chi(m) q^((m^2-1)/24).
S2 as whole-number power series to q^2000: f(q) = sum q^(n^2)/((1+q)...(1+q^n))^2 = 1 + sum_{n>=1} (-1)^(n-1) q^n/((1+q)...(1+q^n)).
S3 (elementary lemma, proved in the text by three cases of nu mod 3; checked here for every h prime to 6 up to 3001, every residue):
   2 sum_{m=1..6h} chi(m) (1/2 - m/(6h)) z^(-(m^2-1)/24) = (2 sigma/3) sum_{|nu|<=(h-1)/2} (3[3|nu] - 1) z^((1-4nu^2)/24), sigma = +1 / -1 for h = 1 / 2 mod 3, as an identity of coefficients of powers of z.
S4 (the statement the route proves, checked from the definition in fields above 10^6): for EVERY odd h, multiples of 3 included,
   (4/3) W_h(z) = 2 sum_{m=1..6h} chi(m) (1/2 - m/(6h)) z^(-(m^2-1)/24).
S5 (inside equals outside): for every odd h, 1 + (2/3) sum_{n=1..h} (-1)^(n-1) z^n/((1+z)...(1+z^n)) = (4/3) W_h(z).
MUTANTS that must fail: S4 with exponent +(m^2-1)/24; S4 with weight (1/2 - m/(3h)); S4 with the character of period 12 (signs +,-,-,+ on m = 1,5,7,11).
KILL: one coefficient in S1, S2, S3, or one order and root in S4, S5."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

N = 2000; t0 = time.time()
P('== S1 Ramanujan partial theta identity at a = -1, power series to q^%d ==' % N)
inv2 = [0]*(N + 1); inv2[0] = 1; lhs = [0]*(N + 1); lhs[0] = 1; fser = [0]*(N + 1); fser[0] = 1
inv1 = [0]*(N + 1); inv1[0] = 1; alt = [0]*(N + 1); alt[0] = 1
for n in range(1, N + 1):
    for _ in (0, 1):
        for i in range(n, N + 1): inv2[i] -= inv2[i - n]            # divide by (1 + q^n), twice
    for i in range(n, N + 1): inv1[i] -= inv1[i - n]                # divide by (1 + q^n), once
    for i in range(0, N + 1 - n): lhs[i + n] += inv2[i]
    if n*n <= N:
        for i in range(0, N + 1 - n*n): fser[i + n*n] += inv2[i]
    sg = 1 if n % 2 == 1 else -1
    for i in range(0, N + 1 - n): alt[i + n] += sg*inv1[i]
first = [0]*(N + 1); n = 0
while n*(3*n + 1)//2 <= N:
    e = n*(3*n + 1)//2; first[e] += 2
    if e + 2*n + 1 <= N: first[e + 2*n + 1] -= 2
    n += 1
ft = [0]*(N + 1); m = 1
while (m*m - 1)//24 <= N:
    if chi(m): ft[(m*m - 1)//24] += 2*chi(m)
    m += 1
s = [0]*(N + 1); s[0] = 1
for j in range(1, N + 1, 2):
    for _ in (0, 1):
        for i in range(N, j - 1, -1): s[i] -= s[i - j]              # multiply by (1 - q^j), twice
second = [0]*(N + 1); n = 0
while n*(n + 1)//2 <= N:
    e = n*(n + 1)//2; sg = 1 if n % 2 == 0 else -1
    for i in range(0, N + 1 - e): second[i + e] += sg*s[i]
    n += 1
bad1 = sum(1 for i in range(N + 1) if lhs[i] != first[i] - second[i])
P(f'coefficients compared: {N+1}; mismatches: {bad1}; the first sum equals 2 sum chi(m) q^((m^2-1)/24): {first == ft}; nonzero terms of that sum below q^{N+1}: {sum(1 for x in ft if x)}')
P('left side begins', lhs[:12], '; largest coefficient has', len(str(max(abs(x) for x in lhs))), 'digits')
mut = sum(1 for i in range(N + 1) if lhs[i] != first[i] + second[i])
P('mutant (plus sign before the second term): mismatches', mut)
P()
P('== S2 the alternating series for f, power series to q^%d ==' % N)
P(f'mismatches: {sum(1 for i in range(N + 1) if fser[i] != alt[i])}; f begins {fser[:12]}  ({time.time()-t0:.0f} s)')
P()

P('== S3 the elementary lemma, every h prime to 6 up to 3001, every residue ==')
t0 = time.time(); nh = nres = bad3 = badexp = badcount = 0
for h in range(1, 3002):
    if h % 2 == 0 or h % 3 == 0: continue
    nh += 1; sigma = 1 if h % 3 == 1 else -1; i24 = inv_mod(24, h) if h > 1 else 0; seen = 0
    for nu in range(-(h - 1)//2, (h - 1)//2 + 1):
        nres += 1; coef = 0                                          # coefficient times 3h, on both sides
        for mm in (2*nu + h, 2*nu + 3*h, 2*nu + 5*h):
            c = chi(mm)
            if c:
                seen += 1; coef += c*(3*h - mm)
                if h > 1 and (-((mm*mm - 1)//24)) % h != ((1 - 4*nu*nu)*i24) % h: badexp += 1
        if coef != sigma*2*h*(2 if nu % 3 == 0 else -1): bad3 += 1
    if seen != 2*h: badcount += 1
P(f'orders {nh}; residues {nres}; coefficient mismatches {bad3}; exponent mismatches {badexp}; orders where the m coprime to 6 in 1..6h are not each used once: {badcount}  ({time.time()-t0:.0f} s)')
P()

def field_for(h, floor=10**6):
    k = floor//h + 1
    while True:
        p = k*h + 1
        if is_prime(p) and (6*h) % p != 0: break
        k += 1
    if h == 1: return p, 1
    fh = factor(h)
    while True:
        x = random.randrange(2, p - 1); g = pow(x, (p - 1)//h, p)
        if all(pow(g, h//r, p) != 1 for r in fh): return p, g
def W_def(h, g, p):
    tot = 0; Pm = 1; gm = 1
    for m in range(h):
        if m: gm = gm*g % p; Pm = Pm*(1 + gm) % p
        tot = (tot + (gm*g % p)*Pm % p*Pm) % p
    return tot
def lin(h, g, p, sign=-1, wmul=1, char=chi):
    tot = 0; gi = pow(g, -1, p) if sign == -1 else g
    zp = [1]*h
    for i in range(1, h): zp[i] = zp[i - 1]*gi % p
    for m in range(1, 6*h + 1):
        c = char(m)
        if c: tot += c*(3*h - wmul*m)*zp[((m*m - 1)//24) % h]
    return tot % p*pow(3*h, -1, p) % p
chi12 = lambda m: 0 if math.gcd(m, 6) > 1 else (1 if m % 12 in (1, 11) else -1)
P('== S4 and S5 from the definition, every odd order to 301 and the flanks 30029, 30031 ==')
t0 = time.time(); tot4 = bad4 = bad5 = tot3 = bad43 = m_exp = m_w = m_c = 0
orders = list(range(1, 302, 2)) + [30029, 30031]
for h in orders:
    for rep in range(2 if h < 1000 else 1):
        p, g = field_for(h); w = W_def(h, g, p); lhs4 = 4*pow(3, -1, p)*w % p; tot4 += 1
        ok = (lhs4 == lin(h, g, p))
        if not ok: bad4 += 1
        if h % 3 == 0:
            tot3 += 1
            if not ok: bad43 += 1
        if h > 1:
            m_exp += (lhs4 == lin(h, g, p, sign=+1)); m_w += (lhs4 == lin(h, g, p, wmul=2)); m_c += (lhs4 == lin(h, g, p, char=chi12))
        inside = 0; Pm = 1; gm = 1
        for n in range(1, h + 1):
            gm = gm*g % p; Pm = Pm*(1 + gm) % p
            inside += (1 if n % 2 == 1 else -1)*gm*pow(Pm, -1, p)
        if (1 + 2*pow(3, -1, p)*inside) % p != lhs4: bad5 += 1
P(f'S4: {tot4} evaluations over {len(orders)} odd orders; failures {bad4}; of these, orders divisible by 3: {tot3} evaluations, failures {bad43}')
P(f'S5 (inside series equals (4/3) W): failures {bad5} of {tot4}')
P(f'mutants that fit (of {tot4 - 2} evaluations with h > 1): exponent sign {m_exp}; weight {m_w}; period-12 character {m_c}  ({time.time()-t0:.0f} s)')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
