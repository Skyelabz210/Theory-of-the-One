# Cell 17 of the session notebook (notebook.ipynb in this folder).
# The space between a shell and its neighbours: carry chain read modulo M+1 and M-1, exact, at 36 and at the Safe Basis shell
# Run run_qzsebd83wby1k0rhxnfb73jf2k, admitted 2026-12-29 13:56:42 UTC, 3.5 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import os, sys, math, hashlib, itertools
from fractions import Fraction as Fr
WD = os.environ.get('CS_WORKDIR', os.getcwd())
CACHE = os.path.join(WD, '.cache'); os.makedirs(CACHE, exist_ok=True)
LOG = os.path.join(CACHE, 'log_space_between.txt'); open(LOG,'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG,'a') as f: f.write(s+'\n')
def is_prime(n):
    if n < 2: return False
    d = 2
    while d*d <= n:
        if n % d == 0: return False
        d += 1
    return True
def factor(n):
    f = {}; d = 2
    while d*d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f

PRE = """PREREGISTERED (29 Dec 2026, after the correction: the object is the space between the shell and its neighbour, not two trays).
Carry chain of n summands in base M. N[i][j] = number of digit tuples taking carry i to carry j (an integer; P = N / M^n). F = complement flip (i -> n-1-i).
G1 read on the upper neighbour: N = (-1)^n F  modulo M+1, whenever n! is prime to M+1.
G2 read on the lower neighbour: N = identity  modulo M-1, whenever n! is prime to M-1.
G3 so both neighbours see every current numerator A_i N_ij - A_j N_ji as 0: the current is not visible from either side; it sits in the shell, with size (M-1)(M+1) q / (n! M^(n-1)).
Instances: M = 36 (neighbours 35, 37), M = 30030 (neighbours 30029, 30031), and every M = 2..60.
MUTANTS that must fail: modulo M+2, modulo M-2, G1 with the wrong sign.
KILL: one (M, n) inside the stated condition where the congruence fails."""
P(PRE); P('sha256 of preregistration:', hashlib.sha256(PRE.encode()).hexdigest()); P()

def N_holte(M, n):
    return [[sum((-1)**r*math.comb(n+1, r)*math.comb(n-1-i+(j+1-r)*M, n) for r in range(0, j - i//M + 1)) for j in range(n)] for i in range(n)]
def N_enum(M, n):
    num = [[0]*n for _ in range(n)]
    for d in itertools.product(range(M), repeat=n):
        s = sum(d)
        for i in range(n): num[i][(i+s)//M] += 1
    return num
def eul(n): return [sum((-1)**r*math.comb(n+1, r)*(j+1-r)**n for r in range(j+1)) for j in range(n)]
P('oracle: Holte formula against enumeration of every digit tuple:', all(N_holte(M, n) == N_enum(M, n) for M, n in [(2,4),(3,4),(4,4),(5,3),(6,4),(3,6),(7,3),(36,2),(36,3)]))
def reads(M, n):
    N = N_holte(M, n); A = eul(n); up = M + 1; lo = M - 1; sg = (-1)**n
    flip = all((N[i][j] - (sg if i + j == n-1 else 0)) % up == 0 for i in range(n) for j in range(n))
    flip_wrong = all((N[i][j] + (sg if i + j == n-1 else 0)) % up == 0 for i in range(n) for j in range(n))
    ident = (lo == 1) or all((N[i][j] - (1 if i == j else 0)) % lo == 0 for i in range(n) for j in range(n))
    cur_up = all((A[i]*N[i][j] - A[j]*N[j][i]) % up == 0 for i in range(n) for j in range(n))
    cur_lo = all((A[i]*N[i][j] - A[j]*N[j][i]) % lo == 0 for i in range(n) for j in range(n))
    m_up2 = all((N[i][j] - (sg if i + j == n-1 else 0)) % (M+2) == 0 for i in range(n) for j in range(n))
    m_lo2 = (M - 2 >= 2) and all((N[i][j] - (1 if i == j else 0)) % (M-2) == 0 for i in range(n) for j in range(n))
    return flip, ident, cur_up, cur_lo, flip_wrong, m_up2, m_lo2

P()
P('== M = 36: neighbours 35 = 5 x 7 and 37 (prime) ==')
for n in range(2, 13):
    fl, idn, cu, cl, fw, mu, ml = reads(36, n)
    P(f'  n = {n:2d}: read mod 37 is (-1)^n flip: {fl} (n! prime to 37: {math.gcd(math.factorial(n), 37) == 1}); read mod 35 is identity: {idn} (n! prime to 35: {math.gcd(math.factorial(n), 35) == 1}); currents 0 mod 37: {cu}; currents 0 mod 35: {cl}; mutants (wrong sign, mod 38, mod 34): {fw}, {mu}, {ml}')
n = 4; N = N_holte(36, n); A = eul(n)
P('  n = 4, the count matrix itself:'); 
for row in N: P('     ', row)
P('  the same modulo 37:', [[x % 37 for x in row] for row in N])
P('  the same modulo 35:', [[x % 35 for x in row] for row in N])
J = Fr(A[0]*N[0][2] - A[2]*N[2][0], 24*36**4)
P(f'  current on 0 -> 2 at M = 36, n = 4: {J} ; (36^2 - 1)/(144 * 36^3) = {Fr(36*36-1, 144*36**3)} ; 36^2 - 1 = {36*36-1} = 35 x 37 = {factor(36*36-1)}')
P()

P('== M = 30030 (the Safe Basis shell): neighbours 30029 and 30031 ==')
P('  30029 prime:', is_prime(30029), '; 30031 =', factor(30031))
okf = oki = okc = True; nmax = 58
for n in range(2, nmax + 1):
    fl, idn, cu, cl, fw, mu, ml = reads(30030, n)
    okf &= fl; oki &= idn; okc &= (cu and cl)
    if fw or mu or ml: P('   mutant passed at n =', n, fw, mu, ml)
P(f'  n = 2..{nmax} (n! prime to both neighbours): read mod 30031 is (-1)^n flip: {okf}; read mod 30029 is identity: {oki}; every current numerator 0 mod both: {okc}')
fl59, id59, *_ = reads(30030, 59)
P(f'  first n outside the condition on the upper side, n = 59 (59 divides 30031): flip holds: {fl59}; identity mod 30029 still holds: {id59}')
J = Fr(30030**2 - 1, 144*30030**3)
P(f'  current on 0 -> 2 at n = 4: (M^2-1)/(144 M^3) = {J.numerator}/{J.denominator}; numerator before reduction = 30029 x 30031 = {30029*30031}')
P()

P('== every shell M = 2..60, n = 2..12 ==')
tot = inside_up = inside_lo = bad_up = bad_lo = out_up_hold = out_up = out_lo_hold = out_lo = 0
mut_w = mut_u = mut_l = 0; cur_bad = 0
for M in range(2, 61):
    for n in range(2, 13):
        fl, idn, cu, cl, fw, mu, ml = reads(M, n); tot += 1
        if math.gcd(math.factorial(n), M+1) == 1:
            inside_up += 1; bad_up += (not fl); cur_bad += (not cu)
        else:
            out_up += 1; out_up_hold += fl
        if math.gcd(math.factorial(n), M-1) == 1:
            inside_lo += 1; bad_lo += (not idn); cur_bad += (not cl)
        else:
            out_lo += 1; out_lo_hold += idn
        mut_w += fw; mut_u += mu; mut_l += ml
P(f'  {tot} chains. Upper neighbour: {inside_up} inside the condition, failures {bad_up}; outside it {out_up}, of which the flip still holds at {out_up_hold}')
P(f'  Lower neighbour: {inside_lo} inside the condition, failures {bad_lo}; outside it {out_lo}, of which the identity still holds at {out_lo_hold}')
P(f'  current numerators not 0 on a neighbour inside its condition: {cur_bad}')
P(f'  mutants that passed, of {tot}: wrong sign {mut_w} ; modulo M+2 {mut_u} ; modulo M-2 {mut_l}')
P()
P('== the star line, from your June record, recomputed ==')
S = lambda k: 6*k*(k-1) + 1
P('  star numbers S_1..S_6:', [S(k) for k in range(1, 7)], '; gaps:', [S(k+1) - S(k) for k in range(1, 6)], '; S_4 - S_3 =', S(4) - S(3), '; 37 = 36 + 1, 73 = 2 x 36 + 1')
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
