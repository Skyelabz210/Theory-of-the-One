"""Checks of sections 1-4 of the Universal Cascade paper. Exact integers / Fractions only."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from math import comb, gcd
from qseries import *

OUT = {}
N = 61; J = 60
A, t = basis(N)
th = theta(N)
# Prop 1 via theta_2, theta_4 directly
psi2 = [0]*N; n = 0
while n*(n+1) < N: psi2[n*(n+1)] += 1; n += 1          # sum q^{n(n+1)}, theta_2 = 2 q^{1/4} psi2
th4 = [((-1)**k)*c for k, c in enumerate(th)]
t_theta = shift(mul(mul(pw(psi2, 4, N), pw(th4, 4, N), N), pw(th, -8, N), N), 1, N)   # theta2^4 theta4^4/(16 theta3^8)
OUT['prop1_A_eq_theta2'] = A == mul(th, th, N)
OUT['prop1_t_eq_theta2^4theta4^4/(16theta3^8)'] = t == t_theta
TP = tpowers(t, J, N)
Ainv = inv(A, N)
B = [x for x in Ainv]; B[0] -= 1                       # A^{-1} - 1
OUT['A_inv_minus_1_div_by_4'] = all(x % 4 == 0 for x in B)
# w_{i,j} = [t^j] q (A^{-1}-1)^i
W = {}
Bi = [1]+[0]*(N-1)
for i in range(J):
    c = in_t(shift(Bi, 1, N), TP, J)
    for j in range(1, J+1): W[(i, j)] = c[j]
    Bi = mul(Bi, B, N)
OUT['w_zero_above_diag'] = all(W[(i, j)] == 0 for i in range(J) for j in range(1, J+1) if i > j-1)
OUT['w_leading_(-4)^(j-1)'] = all(W[(j-1, j)] == (-4)**(j-1) for j in range(1, J+1))
OUT['w_div_4^i'] = all(W[(i, j)] % (4**i) == 0 for i in range(J) for j in range(1, J+1))
OUT['table1'] = {j: [W[(i, j)] for i in range(j)] for j in range(2, 7)}

def u_direct(s, J=J):
    return in_t(shift(pw(A, -s, N), 1, N), TP, J)       # [t^j] q A^{-s}

def u_poly(s, j):
    return sum(W[(i, j)]*comb_s(s, i) for i in range(j))

def comb_s(s, i):  # binomial(s, i) for any integer s
    r = Fraction(1)
    for k in range(i): r = r*(s-k)/(k+1)
    assert r.denominator == 1
    return int(r)

bad = []
for s in [-5, -1, 0, 1, 6, 9, 11, 13, 15, 17, 21, 41, 100]:
    ud = u_direct(s)
    for j in range(1, J+1):
        if ud[j] != u_poly(s, j): bad.append((s, j))
OUT['thm6_binomial_form_direct_vs_poly_mismatches(j<=60)'] = bad
# Table 2 closed forms
cf = {2: lambda s: -4*(s-6), 3: lambda s: 4*(2*s*s-47*s+213),
      4: lambda s: Fraction(-16, 3)*(2*s**3-105*s**2+1657*s-6702),
      5: lambda s: Fraction(2, 3)*(16*s**4-1488*s**3+49148*s**2-649362*s+2468691),
      6: lambda s: Fraction(-8, 15)*(16*s**5-2320*s**4+130220*s**3-3456770*s**2+41238699*s-150778530)}
OUT['table2_closed_forms_ok_s=-20..60'] = {j: all(cf[j](s) == u_poly(s, j) for s in range(-20, 61)) for j in cf}
T3 = {0: [24, 852, 35744, 1645794, 80415216, 4094489992, 214888573248],
      6: [0, 12, 576, 27450, 1357248, 69416728, 3648839040],
      9: [-12, -192, -6208, -249570, -11213352, -539261216, -27153163776],
      11: [-20, -248, -7904, -315770, -14138936, -678476272, -34111822528],
      13: [-28, -240, -7936, -319442, -14348232, -689687744, -34712141440],
      15: [-36, -168, -6816, -283626, -12917976, -625709456, -31645014336]}
OUT['table3'] = {s: {'paper': v, 'computed': u_direct(s, 8)[2:9], 'ok': u_direct(s, 8)[2:9] == v} for s, v in T3.items()}
OUT['u17'] = u_direct(17, 6)[1:7]

# Theorem 7 / 8: inverse of L_s, group law
def Lmat(s, d):
    As = pw(A, s, N)
    return [[mul(As, TP[j], N)[n] for j in range(1, d+1)] for n in range(1, d+1)]
def Linv_formula(s, d):
    Ams = pw(A, -s, N)
    cols = []
    for i in range(1, d+1):
        cols.append(in_t(shift(Ams, i, N), TP, d))
    return [[cols[i-1][n] for i in range(1, d+1)] for n in range(1, d+1)]
def matmul(X, Y):
    return [[sum(X[i][k]*Y[k][j] for k in range(len(Y))) for j in range(len(Y[0]))] for i in range(len(X))]
def eye(d): return [[int(i == j) for j in range(d)] for i in range(d)]
d = 12
OUT['thm7_L*Linv=I'] = {s: matmul(Lmat(s, d), Linv_formula(s, d)) == eye(d) for s in [-3, 0, 9, 13, 15, 17, 30]}
OUT['thm7_s17_rows'] = [row[:k+1] for k, row in enumerate(Linv_formula(17, 4))]
OUT['cor71_subdiag'] = all(Linv_formula(s, d)[i][i-1] == -4*(s-6*i) for s in range(-5, 40) for i in range(1, d))
def Toe(sig, d):
    a = pw(A, sig, N)
    return [[a[n-i] if n >= i else 0 for i in range(d)] for n in range(d)]
OUT['thm8_Ls1_Linv_s = T_(s1-s)'] = all(matmul(Lmat(s1, d), Linv_formula(s, d)) == Toe(s1-s, d) for s1 in [9, 11, 17, 4] for s in [9, 13, 0, 21])
Rev = Linv_formula(0, d)
OUT['thm8_Linv = Rev*T_-s'] = all(Linv_formula(s, d) == matmul(Rev, Toe(-s, d)) for s in [5, 11, 23, -7])
# "commuting family": do the inverses commute?
X, Y = Linv_formula(9, d), Linv_formula(11, d)
OUT['abstract_inverses_commute_9_11'] = matmul(X, Y) == matmul(Y, X)
OUT['transfer_matrices_commute'] = matmul(Toe(2, d), Toe(-5, d)) == matmul(Toe(-5, d), Toe(2, d))
# link u(s') = Linv_s * col(A^{s-s'})
a2 = pw(A, 2, N)
OUT['u2(9)=u2(11)+[q^1]A^2'] = (u_direct(9, 3)[2], u_direct(11, 3)[2] + a2[1])
OUT['link_general'] = all([sum(Linv_formula(s, d)[n][k]*pw(A, s-s1, N)[k] for k in range(d)) for n in range(d)] == u_direct(s1, d)[1:d+1] for s in [11, 3] for s1 in [9, 20, -2])
json.dump(OUT, open(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'check_core.json'), 'w'), indent=1, default=str)
for k, v in OUT.items(): print(k, '=>', v)
