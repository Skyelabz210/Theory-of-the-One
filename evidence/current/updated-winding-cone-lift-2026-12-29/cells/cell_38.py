# Cell 38 of the session notebook (notebook.ipynb in this folder).
# Rerun the pasted 30-squares results on the exact judge with wrong-class and planted-error controls, then extend the squares lines to all coefficients and test every later address
# Run run_wprz17jep4ewmmbwexescjj77f, admitted 2026-12-29 19:40:06 UTC, 0.5 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, hashlib, time
from math import gcd
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd()); CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_squares_chain.txt')
out = []; kills = []
def P(s=''):
    s = str(s); print(s); out.append(s)
def want(name, ok):
    if not ok: kills.append(name)
    return ok

PRE = """PREREGISTERED (29 Dec 2026, 13:33 paste). The 30-squares line: the pasted results rerun on the exact judge, and the whole line as a chain.
Judge (as before, exact): e_2s(n) = r_2s(n) - delta_2s(n); t(n) = D e_2s(n)/2, D the left factor.
Basis (the rule of the repo's algorithm file for Table VI, a = 4s - 24j, b = 24j - 2s, carried to more squares): g_j(q) = q^j E(-q)^a E(q^2)^b, E(x) = prod (1 - x^n), j = 1..J, J = floor((s-1)/4). Line: t = sum_j K_j g_j. The first J addresses fix the K_j; every later address is then a test.
P1 (pasted items 1, 2, 4): K1, V(2), K2 of the 30-squares line from the judge equal the pasted numbers; star read on 37 gives 3; lower flank 35 gives 24.
P3 (pasted item 3 in the form that can fail): on trays 2, 3, 5, 7, 11, 13, 17, 36, 37, 73, 30030, 30031, 2701 the reading V(2) mod b from K2 and a supplied q is right exactly when q = K1 mod b/gcd(36, b). Expected trays where every q reads right (period 1): 2, 3, 36.
P5 (pasted item 5 with planted errors): K1 moved by d, K2 by -36 d; the planted second coefficient reads wrong on tray b exactly when b/gcd(36, b) does not divide d.
C1 (chain): for 18 to 64 squares the J-coefficient line reproduces t(n) at each of the 8 addresses after J. Expected 0 mismatches; every line with one coefficient moved by 1 must mismatch; (K1, K2) for 18 to 30 squares equal the earlier run's.
C2 (last step read): at address J+1, which the fit never used, both flanks of the last multiplier read the last coefficient. 30 squares in detail: second multiplier 12 with flanks 11 and 13, third multiplier -12.
C3 (measured, no kill): at which addresses 1..10 the printed 22-squares pair reproduces the judge.
L (left factors, second route by exact Bernoulli numbers): for weights w = 32 + 36 j the left factor of the line for 2w squares carries 37; the readings (B_w/w)/37 mod 37 are 1, 22 at j = 0, 1 with step 21, and 37^2 first at j = 7 (568 squares); lift 2 readings at 284 and 1616 are 4, 25.
KILL: any stated equality failing."""
P(PRE); P('sha256 of preregistration: ' + hashlib.sha256(PRE.encode()).hexdigest()); P()

# ---------- exact tools (integers only) ----------
def zigzag(N):
    prev = [1]; z = [1]
    for n in range(1, N + 1):
        row = [0]*(n + 1)
        for k in range(1, n + 1): row[k] = row[k-1] + prev[n-k]
        prev = row; z.append(row[n])
    return z
def mul(A, B, L):
    C = [0]*L
    for i, a in enumerate(A):
        if a:
            for j in range(L - i):
                b = B[j]
                if b: C[i+j] += a*b
    return C
def inv(A, L):
    B = [0]*L; B[0] = 1
    for n in range(1, L): B[n] = -sum(A[k]*B[n-k] for k in range(1, n + 1))
    return B
def spow(A, e, L):
    if e < 0: A = inv(A, L); e = -e
    R = [1] + [0]*(L - 1)
    while e:
        if e & 1: R = mul(R, A, L)
        A = mul(A, A, L); e >>= 1
    return R
def euler(L):
    A = [1] + [0]*(L - 1)
    for n in range(1, L):
        for i in range(L - 1, n - 1, -1): A[i] -= A[i-n]
    return A
def basis(s, j, L):
    E = euler(L); Em = [c*(-1)**i for i, c in enumerate(E)]; E2 = [0]*L
    for i, c in enumerate(E):
        if 2*i < L: E2[2*i] = c
    G = mul(spow(Em, 4*s - 24*j, L), spow(E2, 24*j - 2*s, L), L)
    return [0]*j + G[:L-j]
def theta_pow(e, L):
    T = [0]*L; n = 0
    while n*n < L: T[n*n] = 1 if n == 0 else 2; n += 1
    return spow(T, e, L)
def chi4(n): return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)
def divs(n): return [d for d in range(1, n + 1) if n % d == 0]
def v37(x):
    v = 0
    while x % 37 == 0: x //= 37; v += 1
    return v
t0 = time.time(); ZIG = zigzag(1620)
assert ZIG[:11] == [1, 1, 1, 2, 5, 16, 61, 272, 1385, 7936, 50521]
def target(s, L):
    r = theta_pow(2*s, L)
    if s % 2 == 1:
        En = ZIG[s-1]; g = gcd(4, En); cn, D = 4//g, En//g
        S = lambda n: 2**(s-1)*sum(chi4(n//d)*d**(s-1) for d in divs(n)) + (-1)**((s-1)//2)*sum(chi4(d)*d**(s-1) for d in divs(n))
    else:
        T = ZIG[s-1]; g = gcd(2**(s+1), T); cn, D = 2**(s+1)//g, T//g
        if s % 4 == 0: S = lambda n: (-1)**n*sum((-1)**d*d**(s-1) for d in divs(n))
        else: S = lambda n: (-1)**(n-1)*sum((-1)**(d + n//d)*d**(s-1) for d in divs(n))
    t = [0]*L
    for n in range(1, L):
        num = D*r[n] - cn*S(n); assert num % 2 == 0; t[n] = num//2
    return t, D, r
def line(s, extra=8):
    J = (s - 1)//4; L = J + extra + 1
    t, D, r = target(s, L); G = [basis(s, j, L) for j in range(1, J + 1)]; K = []
    for j in range(1, J + 1): K.append(t[j] - sum(G[i][j]*K[i] for i in range(j - 1)))
    mism = [n for n in range(J + 1, L) if sum(G[i][n]*K[i] for i in range(J)) != t[n]]
    return dict(s=s, J=J, L=L, t=t, D=D, r=r, G=G, K=K, mism=mism)

P('== O the judge ==')
z = all(target(s, 7)[0][n] == 0 for s in (2, 3, 4) for n in range(1, 7)); one = [target(s, 3)[0][1] for s in (5, 6, 7, 8)]
P(f'e = 0 for 4, 6, 8 squares at n = 1..6: {want("O zero", z)}; one-term lines 10, 12, 14, 16 squares: {one}; equal to 16, 8, 728, 256: {want("O one-term", one == [16, 8, 728, 256])}')
P()

# ---------- 30 squares ----------
P('== P1 the pasted numbers from the judge (30 squares) ==')
R = line(15, extra=10); K1, K2, K3 = R['K']; t = R['t']; G = R['G']; D = R['D']; V2 = t[2]; V3 = t[3]
P(f'r_30(1) = {R["r"][1]}, r_30(2) = {R["r"][2]}; left factor D = {D} (Euler number E_14); every number below is read at one address')
P(f'K1 = {K1}; V(2) = {V2}; K2 = V(2) - 36 K1 = {K2}')
P(f'equal to the pasted (5980796664, -42401497344, 172907182560): {want("P1 numbers", (K1, K2, V2) == (5980796664, -42401497344, 172907182560))}')
P(f'star read, upper flank 37: (K2 - V(2)) mod 37 = {(K2 - V2) % 37}, K1 mod 37 = {K1 % 37}: {want("P1 star 37", (K2 - V2) % 37 == K1 % 37 == 3)}')
P(f'star read, lower flank 35: (V(2) - K2) mod 35 = {(V2 - K2) % 35}, K1 mod 35 = {K1 % 35}: {want("P1 star 35", (V2 - K2) % 35 == K1 % 35 == 24)}')
P()
P('== P3 the transport on the pasted trays, every supplied q ==')
TR = [2, 3, 5, 7, 11, 13, 17, 36, 37, 73, 30030, 30031, 2701]
P(f'with the true K1: (K2 + 36 K1) mod b = V(2) mod b on {sum((K2 + 36*K1) % b == V2 % b for b in TR)} of {len(TR)} trays (this holds on every tray once the integer relation holds; it cannot fail on one tray alone)')
wrong_tried = 0; wrong_pass = 0; rule_ok = True; blind = []; rows = []
for b in TR:
    h = b//gcd(36, b); right = 0
    for q in range(b):
        ok = ((K2 % b) + (36 % b)*q) % b == V2 % b; exp = (q % h == K1 % h); rule_ok &= (ok == exp); right += ok
        if not exp: wrong_tried += 1; wrong_pass += ok
    if right == b: blind.append(b)
    rows.append(f'{b}: period {h}, {right} of {b} classes read right')
P('tray: ' + '; '.join(rows))
P(f'rule q = K1 mod b/gcd(36,b) exact on every class of every tray: {want("P3 rule", rule_ok)}; wrong classes tried {wrong_tried}, of which read right: {wrong_pass}; trays where every q reads right: {blind}; equal to [2, 3, 36]: {want("P3 blind", blind == [2, 3, 36])}')
P()
P('== P5 planted errors ==')
DL = [1, 2, 3, 4, 5, 6, 7, 11, 13, 17, 35, 37, 73, 385, 1001, 2701, 5005, 6144, 30030, 30031]; cases = 0; agree = 0; first_ok = 0
for d0 in DL:
    for d in (d0, -d0):
        for b in TR:
            h = b//gcd(36, b); cases += 1
            agree += (((K2 - 36*d) % b != K2 % b) == (d % h != 0)); first_ok += (((K1 + d) % b != K1 % b) == (d % b != 0))
P(f'{cases} cases (40 planted errors x 13 trays): inherited second coefficient reads wrong exactly when the period does not divide the error: {agree} of {cases}; first coefficient reads wrong exactly when b does not divide the error: {first_ok} of {cases}')
want('P5', agree == cases and first_ok == cases)
vis1 = [b for b in TR if (K1 + 1) % b != K1 % b]; vis2 = [b for b in TR if (K2 - 36) % b != K2 % b]
P(f'error of 1 in K1: the first coefficient shows it on trays {vis1}; the inherited second coefficient shows it on {vis2}')
P(f'a slip of 1 in K2 alone (not inherited) breaks V(2) on {sum((K2 + 1 + 36*K1) % b != V2 % b for b in TR)} of {len(TR)} trays')
P()
P('== C2 the 30-squares line past its second coefficient ==')
a3 = G[0][3]; b3 = G[1][3]; W = V3 - a3*K1
P(f'three coefficients: K1 = {K1}, K2 = {K2}, K3 = {K3}; multipliers 4s - 24j = {[G[j-1][j+1] for j in (1, 2, 3)]}')
P(f'address 3: V(3) = {V3} = K3 + {b3} K2 + {a3} K1: {V3 == K3 + b3*K2 + a3*K1}; with K1 known, W = V(3) - {a3} K1 = {W}')
P(f'second step, flanks of 12: K2 mod 13 = {K2 % 13} = (K3 - W) mod 13 = {(K3 - W) % 13}; K2 mod 11 = {K2 % 11} = (W - K3) mod 11 = {(W - K3) % 11}: {want("C2 second", K2 % 13 == (K3 - W) % 13 and K2 % 11 == (W - K3) % 11)}')
U = t[4] - G[0][4]*K1 - G[1][4]*K2
P(f'address 4 (never used by the fit): U = V(4) - {G[0][4]} K1 - {G[1][4]} K2 = {U}; equal to -12 K3 = {-12*K3}: {want("C2 addr4", U == -12*K3)}')
P(f'third step, flanks of -12: K3 mod 13 = {K3 % 13} = U mod 13 = {U % 13}; K3 mod 11 = {K3 % 11} = (-U) mod 11 = {(-U) % 11}: {want("C2 third", K3 % 13 == U % 13 and K3 % 11 == (-U) % 11)}')
P(f'addresses 4..13 from the three coefficients: mismatches {R["mism"]}')
want('C2 later', R['mism'] == [])
P()

# ---------- every line ----------
P('== C1 every line, 18 to 64 squares ==')
EARLIER = {9: (24416, -256), 10: (616, -128), 11: (1109416, -944768), 12: (16576, -32768), 13: (70263696, -244140672), 14: (152904, -797184), 15: (5980796664, -42401497344)}
tot_addr = 0; tot_mism = 0; mut_n = 0; mut_caught = 0; mult_ok = True; same = True; reads = 0; reads_ok = 0; lines = {}
for s in range(9, 33):
    Q = line(s); lines[s] = Q; J, K, Gs, ts, L = Q['J'], Q['K'], Q['G'], Q['t'], Q['L']
    tot_addr += L - 1 - J; tot_mism += len(Q['mism'])
    mult = [Gs[j-1][j+1] for j in range(1, J + 1)]; mult_ok &= (mult == [4*s - 24*j for j in range(1, J + 1)])
    if s in EARLIER: same &= (tuple(K[:2]) == EARLIER[s])
    for i in range(J):
        KK = list(K); KK[i] += 1; mut_n += 1
        mut_caught += any(sum(Gs[a][n]*KK[a] for a in range(J)) != ts[n] for n in range(J + 1, L))
    m = mult[-1]; Wl = ts[J+1] - sum(Gs[i][J+1]*K[i] for i in range(J - 1)); fl = []
    for A, val in ((abs(m + 1), -Wl), (abs(m - 1), Wl)):
        if A > 1:
            reads += 1; ok = (K[-1] % A == val % A); reads_ok += ok; fl.append(f'{A}:{K[-1] % A}' + ('' if ok else ' WRONG'))
    show = f'K = {K}' if J <= 3 else f'K1 = {K[0]}'
    P(f'{2*s} squares: {J} coefficients; multipliers {mult}; left factor {Q["D"] if len(str(Q["D"])) <= 20 else str(len(str(Q["D"]))) + " digits"}; later addresses {L-1-J}, mismatches {len(Q["mism"])}; last coefficient on the flanks of {m} (tray:reading) {fl}; {show}')
P(f'lines 24; later addresses checked {tot_addr}, mismatches {tot_mism}: {want("C1 addresses", tot_mism == 0)}')
P(f'mutants (one coefficient moved by 1): {mut_caught} of {mut_n} caught: {want("C1 mutants", mut_caught == mut_n)}')
P(f'multipliers equal 4s - 24j on every line: {want("C1 multipliers", mult_ok)}; (K1, K2) for 18 to 30 squares equal the earlier run: {want("C1 earlier", same)}')
P(f'last-step reads at address J+1 on both flanks: {reads_ok} of {reads} right: {want("C2 last reads", reads_ok == reads)}')
P()
P('== C3 the printed 22-squares pair at ten addresses ==')
Q = lines[11]; Q10 = line(11, extra=10); g1, g2, tt = Q10['G'][0], Q10['G'][1], Q10['t']
right_at = [n for n in range(1, 11) if g1[n]*1103272 + g2[n]*(-821888) == tt[n]]
P(f'printed pair (1103272, -821888) reproduces the judge at addresses {right_at} of 1..10; the judge pair {tuple(Q10["K"])} at {[n for n in range(1, 11) if g1[n]*Q10["K"][0] + g2[n]*Q10["K"][1] == tt[n]]}')
P(f'first-product coefficient against 20 x second-product coefficient, addresses 1..10: {[(g1[n], 20*g2[n]) for n in range(1, 11)]}')
P()

# ---------- left factors and the tower by exact Bernoulli numbers ----------
P('== L the 37 in the left factors, by exact Bernoulli numbers (second route) ==')
B32 = Fr(-32*ZIG[31], 2**32*(2**32 - 1)); P(f'B_32 from the tangent number: {B32}; equal to -7709321041217/510: {want("L B32", B32 == Fr(-7709321041217, 510))}')
D32 = lines[32]['D']; P(f'left factor of the 64-squares line: {D32} = 257 x 65537 x 37 x 683 x 305065927: {want("L D64", D32 == 257*65537*37*683*305065927)}')
rd = []; vals = []
for j in range(0, 9):
    w = 32 + 36*j; num = -ZIG[w-1]; den = 2**w*(2**w - 1); v = v37(num); Dw = ZIG[w-1]//gcd(2**(w+1), ZIG[w-1])
    rd.append(((num//37) * pow(den, -1, 37)) % 37); vals.append((2*w, v, v37(Dw)))
P(f'weights 32 + 36 j, j = 0..8: (squares, power of 37 in B_w/w, power of 37 in the left factor) = {vals}')
P(f'readings (B_w/w)/37 mod 37: {rd}; equal to 1 + 21 j mod 37: {want("L readings", rd == [(1 + 21*j) % 37 for j in range(9)])}; first two equal the tower log (1, 22): {rd[:2] == [1, 22]}; zero first at j = {rd.index(0)}')
want('L depth', vals[7][1] == 2 and vals[7][2] == 2 and all(v[1] == 1 and v[2] == 1 for i, v in enumerate(vals) if i != 7))
rd2 = []
for j in (0, 1):
    w = 284 + 1332*j; num = -ZIG[w-1] if (w//2 - 1) % 2 else ZIG[w-1]; den = 2**w*(2**w - 1)
    rd2.append(((num//37**2) * pow(den, -1, 37)) % 37)
P(f'lift 2 by exact Bernoulli numbers, weights 284 and 1616: readings (B_w/w)/37^2 mod 37 = {rd2}; equal to the tower log (4, 25): {want("L lift2", rd2 == [4, 25])}')
P()
P(f'KILL conditions hit: {len(kills)} {kills}   ({int(time.time() - t0)} s)')
open(LOG, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('log sha256', hashlib.sha256(open(LOG, 'rb').read()).hexdigest())
