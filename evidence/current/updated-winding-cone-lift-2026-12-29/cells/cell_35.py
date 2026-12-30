# Cell 35 of the session notebook (notebook.ipynb in this folder).
# Tests A to D of the coefficient-transduction lead: the squares table by the fifth operator's step on every tray, inherited errors, the star read on both flanks of each multiplier, and the lane-37 …
# Run run_wp9rkssdgv1xw8zkcx5ty96wnp, admitted 2026-12-29 19:19:49 UTC, 63.5 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, math, hashlib, time
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_coefficient_transduction.txt'); open(LOG, 'w').close()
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
PRE = """PREREGISTERED (29 Dec 2026, afternoon). The coefficient-transduction lead, tests A to D.
Source: Ramanujan, Collected Papers 18, Table VI (sums of 2s squares), as printed: 1385 f_18: 24416, -256; 31 f_20: 616, -128; 50521 f_22: 1103272, -821888; 691 f_24: 16576, -32768. Each line: k1, k2, multiplier m = the exponent of f(-q) in the first product, and the reading at the second address V(2) = k2 + m k1.
Judge (independent, exact): e_2s(n) = r_2s(n) - delta_2s(n), with r from the 2s-th power of 1 + 2q + 2q^4 + ... and delta from the divisor sums with Euler and Bernoulli numbers; then k1 = D e(1)/2, V(2) = D e(2)/2, k2 = V(2) - m k1, D the printed left factor.
O (the judge is sound): e = 0 for 4, 6, 8 squares at n = 1..6; the one-term lines give 16, 8, 728, 256 for 10, 12, 14, 16 squares.
A (the step, his fifth operator as in SquaresStep.lean): on every tray b the reading V(2) mod b comes out of k2 and a supplied first coefficient q exactly when q = k1 modulo b/gcd(m, b). Every q class tried, on six lanes, the standard seven sisters and the two cone-lift trays, lines 18 to 40.
B (inherited errors): a printed pair that differs from the judge's has a wrong transition only if delta k2 is not -m delta k1. Expected: lines 18, 20, 24 agree with the judge; line 22 differs by (-6144, +122880) = inherited; the printed second coefficient then reads right exactly on the trays where b/gcd(20, b) divides 6144.
C (star read on both flanks of the multiplier): k1 = k2 - V(2) modulo m+1 and k1 = V(2) - k2 modulo m-1, lines 18 to 40.
D (the lane-37 tower): the lock is 37^t dividing B_w/w. At lift t the reading (B_w/w)/37^t mod 37 at weights w + j 36 37^(t-1) moves by one fixed step per lap, so two adjacent observations give the digit. Expected digits 7, 28, 21, 30, 4, 17, 26 and step 21 at every lift (the values in the pasted lead); each new weight is then checked to hold the deeper lock.
KILL: one tray, line or lift where a stated equality fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

# ---- the judge
def theta_pow(n2s, N=6):
    th = [0]*(N + 1); th[0] = 1
    j = 1
    while j*j <= N: th[j*j] = 2; j += 1
    out = [1] + [0]*N
    for _ in range(n2s):
        new = [0]*(N + 1)
        for i, a in enumerate(out):
            if a:
                for k, b in enumerate(th):
                    if b and i + k <= N: new[i + k] += a*b
        out = new
    return out
def euler_numbers(K):                       # unsigned E_0, E_2, ..., E_2K
    E = [1]
    for n in range(1, K + 1):
        s = 0
        for k in range(n): s += math.comb(2*n, 2*k)*((-1)**k)*E[k]
        E.append(abs(s))                    # sum_{k<=n} C(2n,2k) (-1)^k E_2k = 0
    return E
def bernoulli(K):
    B = [Fr(1)]
    for m in range(1, K + 1):
        B.append(-sum(math.comb(m + 1, k)*B[k] for k in range(m))/Fr(m + 1))
    return B
EU = euler_numbers(30); BN = bernoulli(44)
chi4 = lambda d: 0 if d % 2 == 0 else (1 if d % 4 == 1 else -1)
divs = lambda n: [d for d in range(1, n + 1) if n % d == 0]
def delta(s, n):
    if s % 2 == 1:
        E = EU[(s - 1)//2]; sg = (-1)**((s - 1)//2)
        return Fr(4, E)*(2**(s - 1)*sum(chi4(n//d)*d**(s - 1) for d in divs(n)) + sg*sum(chi4(d)*d**(s - 1) for d in divs(n)))
    c = Fr(2*s)/((2**s - 1)*abs(BN[s]))
    if s % 4 == 0: return c*(-1)**n*sum((-1)**d*d**(s - 1) for d in divs(n))
    return c*(-1)**(n - 1)*sum((-1)**(d + n//d)*d**(s - 1) for d in divs(n))
e = lambda s, n: theta_pow(2*s)[n] - delta(s, n)
P('== O the judge ==')
P('e = 0 for 4, 6, 8 squares at n = 1..6:', all(e(s, n) == 0 for s in (2, 3, 4) for n in range(1, 7)), '; one-term lines, D e(1)/2 for 10, 12, 14, 16 squares:', [str(D*e(s, 1)/2) for s, D in ((5, 5), (6, 1), (7, 61), (8, 17))])
def line(s):
    D = math.lcm(e(s, 1).denominator, e(s, 2).denominator); k1 = D*e(s, 1)/2; V2 = D*e(s, 2)/2; m = 4*s - 24
    assert k1.denominator == 1 and V2.denominator == 1
    return D, int(k1), int(V2 - m*k1), int(V2), m
printed = {9: (1385, 24416, -256), 10: (31, 616, -128), 11: (50521, 1103272, -821888), 12: (691, 16576, -32768)}
P()
P('== B printed lines against the judge ==')
for s in (9, 10, 11, 12):
    D, k1, k2, V2, m = line(s); pD, pk1, pk2 = printed[s]
    if s == 12: k1, k2, V2 = 64*k1, 64*k2, 64*V2          # the 24-squares line is printed on a scale 64 times the judge's lowest terms
    dk1, dk2 = pk1 - k1, pk2 - k2
    P(f'{2*s} squares: left factor {D} (printed {pD}); multiplier {m}; judge ({k1}, {k2}), V(2) = {V2}; printed ({pk1}, {pk2}); difference ({dk1}, {dk2}); printed pair obeys the step with the same V(2): {pk2 + m*pk1 == V2}; inherited (dk2 = -m dk1): {dk2 == -m*dk1}')
D, k1, k2, V2, m = line(11)
P(f'22 squares: judge k1 = 22 x 50521 - (2^11 - 2): {k1 == 22*50521 - (2**11 - 2)}; printed k1 = 22 x 50521 - (2^j - 2) for j = {[j for j in range(1, 40) if 1103272 == 22*50521 - (2**j - 2)]}')
LANES = [2, 3, 5, 7, 11, 13]; SIS = [34, 57, 115, 203, 341, 481, 584, 150145, 390403]; TR = LANES + SIS
agree = [b for b in TR if (-821888) % b == k2 % b]; rule = [b for b in TR if 6144 % (b//math.gcd(20, b)) == 0]
P(f'printed second coefficient reads right on trays {agree}; trays where b/gcd(20,b) divides 6144: {rule}; same list: {agree == rule}; printed first coefficient reads right on {[b for b in TR if 1103272 % b == k1 % b]}')
P()
P('== A the step on every tray, every supplied q ==')
t0 = time.time(); tot = good = wrongpass = cls = 0; lines = {s: line(s) for s in range(9, 21)}
for s, (D, k1, k2, V2, m) in lines.items():
    for b in TR:
        h = b//math.gcd(m, b); tot += 1
        proj = lambda q: ((k2 % b) + (m % b)*q) % b               # targetLaneProjection (k2 mod b) q (m mod b) b
        if proj(k1 % h) == V2 % b: good += 1
        for q in range(h):
            cls += 1
            if q != k1 % h and proj(q) == V2 % b: wrongpass += 1
P(f'lines for 18 to 40 squares x {len(TR)} trays = {tot} cases: right with q = k1 mod b/gcd(m,b): {good}; wrong q classes tried {cls - tot}, of which give the right reading: {wrongpass}  ({time.time()-t0:.0f} s)')
P('lines (squares: multiplier, k1, k2):', '; '.join(f'{2*s}: {v[4]}, {v[1]}, {v[2]}' for s, v in list(lines.items())[:7]))
P()
P('== C the star read on both flanks of the multiplier ==')
okup = oklo = 0
for s, (D, k1, k2, V2, m) in lines.items():
    okup += ((k2 - V2) % (m + 1) == k1 % (m + 1)); oklo += ((V2 - k2) % (m - 1) == k1 % (m - 1))
P(f'k1 = k2 - V(2) mod m+1 on {okup} of {len(lines)} lines; k1 = V(2) - k2 mod m-1 on {oklo} of {len(lines)}')
P('flank pairs (m-1, m+1) by line:', '; '.join(f'{2*s}: ({v[4]-1}, {v[4]+1})' for s, v in lines.items()))
P('18 squares: the flanks are lanes 11 and 13 of the Safe Basis; 30 squares: the flanks are 35 = 5 x 7 and 37, the flanks of shell 36')
D, k1, k2, V2, m = lines[15]
P(f'30 squares: judge ({k1}, {k2}), V(2) = {V2}; equal to the Lean file (5980796664, -42401497344, 172907182560): {(k1, k2, V2) == (5980796664, -42401497344, 172907182560)}; reads: k1 mod 37 = {k1 % 37} from the upper flank {(k2 - V2) % 37}; k1 mod 35 = {k1 % 35} from the lower flank {(V2 - k2) % 35}')
P()
P('== D the lane-37 tower from two adjacent observations ==')
p = 37
def g_mod(w, N):                             # B_w / w modulo p^(2N), from the power sum below p^N
    mod = p**(3*N); S = 0
    for a in range(1, p**N):
        if a % p: S += pow(a, w, mod)
    S %= mod; assert S % p**N == 0
    Bw = (S//p**N) % p**(2*N)
    return Bw*inv_mod(w, p**(2*N)) % p**(2*N)
t0 = time.time(); w = 32; digits = []; steps = []; ok_lock = []
assert g_mod(32, 3) % p == 0
for t in range(1, 8):
    N = 3 if t <= 5 else 4; S_t = 36*p**(t - 1)
    L0 = (g_mod(w, N)//p**t) % p; L1 = (g_mod(w + S_t, N)//p**t) % p
    assert g_mod(w, N) % p**t == 0
    b = (L1 - L0) % p; d = (-L0*inv_mod(b, p)) % p; w = w + d*S_t; digits.append(d); steps.append(b)
    if t + 1 <= 2*N: ok_lock.append(g_mod(w, N) % p**(t + 1) == 0)
    P(f'lift {t}: shell {S_t}; two readings {L0}, {L1}; step per lap {b}; digit {d}; new weight {w}; lock one power deeper there: {ok_lock[-1]}  ({time.time()-t0:.0f} s)')
P('digits', digits, '; equal to 7, 28, 21, 30, 4, 17, 26:', digits == [7, 28, 21, 30, 4, 17, 26], '; step 21 at every lift:', all(x == 21 for x in steps))
P('numerator of B_32 is 7709321041217 = 37 x 683 x 305065927:', 37*683*305065927 == 7709321041217, '; B_32 =', BN[32])
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
