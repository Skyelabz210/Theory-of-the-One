"""Sections 5, 6, 8, 9 and open problems 3, 4. Exact integers only."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from math import comb, gcd
from functools import reduce
from qseries import *
from eisenstein_fit import decompose, euler_numbers
OUT = {}
N = 201; J = 200
A, t = basis(N)
TP = tpowers(t, J, N)
def u(s, Jmax=J): return in_t(shift(pw(A, -s, N), 1, N), TP, Jmax)
u0 = u(0)
# ---------- parity and 2-adic structure of u_n(0) ----------
odd = [n for n in range(1, J+1) if u0[n] % 2]
OUT['odd_steps_u_n(0)_n<=200'] = odd
OUT['all_odd_steps_are_1_mod_8'] = all(n % 8 == 1 for n in odd)
OUT['u_n(0)_mod4_nonzero_only_n=1mod4(n<=200)'] = all(u0[n] % 4 == 0 for n in range(1, J+1) if n % 4 != 1)
OUT['u_n(0)_mod8_zero_for_even_n(n<=200)'] = all(u0[n] % 8 == 0 for n in range(2, J+1, 2))
OUT['u_n(0)_mod4_n=1..20'] = [u0[n] % 4 for n in range(1, 21)]
OUT['v2_u_n(0)_even_n<=40'] = {n: (lambda x: (x & -x).bit_length()-1)(abs(u0[n])) for n in range(2, 41, 2)}
# F2 functional equation: rho(t) = t / psi(rho(t^8)), psi = sum q^{T_k}
def f2_rho(M):
    # bit lists over F2, length M+1
    psi = [0]*(M+1); k = 0
    while k*(k+1)//2 <= M: psi[k*(k+1)//2] = 1; k += 1
    def f2mul(a, b):
        r = 0; x = a
        bb = b
        # use python int bitsets: polynomials as ints, carry-less multiply truncated
        while bb:
            if bb & 1: r ^= x
            bb >>= 1; x <<= 1
        return r & ((1 << (M+1)) - 1)
    def f2inv(a):  # a has constant term 1
        # Newton: r <- r*(2 - a r) = r*a*r in char 2 ... use r_{2k} = r^2 * a  (r <- r^2 a)
        r = 1; prec = 1
        while prec < M+1:
            prec *= 2
            r = f2mul(f2mul(r, r), a) & ((1 << prec) - 1)
        return r & ((1 << (M+1)) - 1)
    psiint = sum(1 << i for i, b in enumerate(psi) if b)
    def compose(F, G):  # F(G), G has zero constant term
        res = 0; powG = 1; i = 0
        Gb = G
        while F >> i:
            if (F >> i) & 1: res ^= powG
            powG = f2mul(powG, Gb); i += 1
            if powG == 0: break
        return res
    rho = 2  # t
    for it in range(40):
        # rho(t^8): substitute
        r8 = 0
        for i in range(M+1):
            if (rho >> i) & 1 and 8*i <= M: r8 |= 1 << (8*i)
        new = (f2inv(compose(psiint, r8)) << 1) & ((1 << (M+1)) - 1)
        if new == rho: break
        rho = new
    return [n for n in range(M+1) if (rho >> n) & 1]
F2 = f2_rho(2000)
OUT['F2_functional_equation_odd_steps_matches_direct_n<=200'] = [n for n in F2 if n <= 200] == odd
OUT['odd_steps_n<=2000_via_functional_equation'] = F2
OUT['omega_m_support_m<=60 (odd step n=8m+1)'] = [(n-1)//8 for n in F2 if n <= 481]
# ---------- Theorem 10 for general s ----------
W1 = {}
B = inv(A, N); B[0] -= 1
c1 = in_t(shift(B, 1, N), TP, 60)
OUT['thm10_mod16_law'] = all((u(s, 60)[j] - u0[j] - s*c1[j]) % 16 == 0 for s in range(-12, 30) for j in range(1, 61))
OUT['thm10_mod4_invariance'] = all((u(s, 60)[j] - u0[j]) % 4 == 0 for s in range(-12, 30) for j in range(1, 61))
# ---------- Theorem 11 periods and the Lucas-type factorization ----------
Ainv = inv(A, N)
alpha = in_t(Ainv, TP, 60)               # A^{-1} as a series in t
rho = u0[:61]
def lucas_pred(s, p, Jm):
    K = 1
    while p**K <= Jm: K += 1
    sm = s % (p**K); digs = []
    for k in range(K): digs.append(sm % p); sm //= p
    G = [x % p for x in rho[:Jm+1]]
    for k, dg in enumerate(digs):
        a = [0]*(Jm+1)
        for m, c in enumerate(alpha[:Jm+1]):
            if m*(p**k) <= Jm: a[m*(p**k)] = c % p
        G = [x % p for x in mul(G, pw(a, dg, Jm+1), Jm+1)]
    return G
bad = []
for p in (3, 5, 7, 11, 13):
    for s in list(range(-30, 60)):
        us = u(s, 40)
        G = lucas_pred(s, p, 40)
        for j in range(1, 41):
            if (us[j] - G[j]) % p: bad.append((p, s, j))
OUT['lucas_factorization_mismatches(p<=13, -30<=s<60, j<=40)'] = bad
def minimal_period(p, j):
    vals = [u(s, j)[j] % p for s in range(0, 2*p**3+1)]
    for P in range(1, len(vals)//2+1):
        if all(vals[i] == vals[i+P] for i in range(len(vals)-P)): return P
per = {}
for (p, j) in [(3, 3), (3, 4), (5, 5), (7, 7), (3, 9), (3, 10), (5, 6), (5, 7)]:
    e = 0
    while p**(e+1) <= j-1: e += 1
    per[f'{p},{j}'] = {'claimed_bound': p**(e+1), 'minimal': minimal_period(p, j)}
OUT['thm11_periods'] = per
# ---------- Theorem 12 / step-2 laws ----------
def blind3(p): return sorted({s % p for s in range(p) if (4*(2*s*s-47*s+213)) % p == 0})
OUT['thm12_step3_blind_classes'] = {p: blind3(p) for p in (3, 5, 7, 11, 13, 101, 17, 19, 23)}
def is_sq(a, p): return any((x*x - a) % p == 0 for x in range(p))
OUT['thm12_iff_505_square'] = all((len(blind3(p)) > 0) == is_sq(505, p) for p in [3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103])
# ---------- Section 5: residual law, slip extraction ----------
def gcdl(xs): return reduce(gcd, [abs(x) for x in xs], 0)
s = 11; us = u(s, 60); d = (s-1)//4
OUT['s11_gcd_u3..u8'] = gcdl(us[3:9])
OUT['s11_gcd_u3..u9'] = gcdl(us[3:10])
OUT['s11_gcd_u3..u60'] = gcdl(us[3:61])
# gamma_n and the unimodular equivalence
As = pw(A, s, N)
cmat = lambda n, j: mul(As, TP[j], N)[n]
gam = [sum(cmat(n, j)*us[j] for j in range(d+1, n+1)) for n in range(d+1, 30)]
OUT['s11_gcd_gamma_n_n=3..8'] = gcdl(gam[:6])
OUT['s11_gcd_gamma_n_n=3..9'] = gcdl(gam[:7])
OUT['lattice_equal_gcd_gamma=gcd_u_all_N'] = all(gcdl(gam[:k]) == gcdl(us[d+1:d+1+k]) for k in range(1, len(gam)+1))
gl = {}
for s2 in range(5, 41):
    us2 = u(s2, 120); d2 = (s2-1)//4
    gl[s2] = {'gcd_d<j<=8': gcdl(us2[d2+1:9]) if d2 < 8 else None, 'gcd_d<j<=120': gcdl(us2[d2+1:121])}
OUT['tail_gcd_by_s'] = gl
# residual law with a slip, paper normalization, s = 11 and 15
def paper_line(s):
    r = decompose(s, 60)
    E = euler_numbers(s)[(s-1)//2]
    Ns = Fraction(abs(E), 2)
    k = [int(x*Ns) for x in r['k']]
    As = pw(A, s, 60)
    V = [0]*60
    for n, kn in enumerate(k, 1):
        P = mul(As, pw(t, n, 60), 60)
        V = [a + kn*b for a, b in zip(V, P)]
    return k, V
for s3, e1 in [(11, 6144), (15, 7)]:
    k, V = paper_line(s3); d3 = len(k)
    us3 = u(s3, 40)
    kp = [k[j-1] + e1*us3[j] for j in range(1, d3+1)]      # k_1 slipped by e1, later coefficients derived (L e = e1 e_1)
    As3 = pw(A, s3, 60)
    R = [V[n] - sum(mul(As3, pw(t, j, 60), 60)[n]*kp[j-1] for j in range(1, d3+1)) for n in range(1, 30)]
    pred = [-e1 if n == 1 else (0 if n <= d3 else e1*sum(mul(As3, pw(t, j, 60), 60)[n]*us3[j] for j in range(d3+1, n+1))) for n in range(1, 30)]
    OUT[f's{s3}_paper_k'] = k
    OUT[f's{s3}_residual_law_holds_n<30_e1={e1}'] = R == pred
    OUT[f's{s3}_gcd_R3..R8'] = gcdl(R[d3:8]); OUT[f's{s3}_gcd_R_n_n<30'] = gcdl(R[d3:29])
k15, V15 = paper_line(15)
OUT['s15_star_read'] = {'M3+1': -u(15, 4)[3]+1, '(k2-V(3)) mod 169': (k15[1]-V15[3]) % 169, 'k1 mod 169': k15[0] % 169}
# ---------- top coefficient law, section 8.1 ----------
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'check_arith.json'), 'w'), indent=1, default=str)
for k_, v in OUT.items(): print(k_, '=>', str(v)[:300])
