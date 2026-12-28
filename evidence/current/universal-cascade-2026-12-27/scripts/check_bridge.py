"""Lagrange form check, half-integral s (odd numbers of squares, weight-1/2 objects), class-number line s = 3/2."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from math import comb, isqrt, gcd
from qseries import *
OUT = {}
N = 62; J = 60
A, t = basis(N); TP = tpowers(t, J, N)
th = theta(N)
# Lagrange form u_j = (1/j)[q^{j-1}] (d/dq (q A^{-s})) (q/t)^j
qt = inv(t[1:]+[0], N)          # q/t
def lagr(s, j):
    H = shift(pw(A, -s, N), 1, N)
    dH = [(n+1)*H[n+1] for n in range(N-1)] + [0]
    return F(mul(dH, pw(qt, j, N), N)[j-1], j)
OUT['cor51_lagrange_ok_j<=20'] = all(lagr(s, j) == in_t(shift(pw(A, -s, N), 1, N), TP, j)[j] for s in [0, 3, 11, -4] for j in range(1, 21))
# half-integral s: A^{1/2} = theta, so A^{-s} = theta^{-2s}
def u_half(two_s):
    Ts = pw(th, -two_s, N)
    return in_t(shift(Ts, 1, N), TP, J)
OUT['u_j(s)_integral_for_s_in_halfZ'] = {f'{k}/2': all(isinstance(x, int) for x in u_half(k)) for k in [1, 3, 5, -1, -3, 9]}
# polynomial form at s = 1/2 agrees with theta^{-1}
B = inv(A, N); B[0] -= 1
W = []
Bi = [1]+[0]*(N-1)
for i in range(J):
    W.append(in_t(shift(Bi, 1, N), TP, J)); Bi = mul(Bi, B, N)
def binomF(x, i):
    r = F(1)
    for k in range(i): r = r*(x-k)/(k+1)
    return r
def upoly(x, j): return sum(W[i][j]*binomF(x, i) for i in range(j))
OUT['poly_at_s=1/2_equals_theta^-1_line'] = all(upoly(F(1, 2), j) == u_half(1)[j] for j in range(1, 31))
OUT['u_2,u_3_at_s=1/4'] = [str(upoly(F(1, 4), 2)), str(upoly(F(1, 4), 3))]
OUT['u_2_at_s=1/3'] = str(upoly(F(1, 3), 2))
# Hurwitz class numbers H(n) (forms of discriminant -n, weights 1/2 and 1/3), Gauss: r_3(n) = 12(H(4n) - 2H(n))
def H(n):
    if n == 0: return F(-1, 12)
    if n % 4 in (1, 2): return F(0)
    D = -n; h = F(0)
    a = 1
    while 3*a*a <= n:
        for b in range(-a+1, a+1):
            if (b*b - D) % (4*a): continue
            c = (b*b - D)//(4*a)
            if c < a: continue
            if b < 0 and (a == c): continue
            w = F(1)
            if a == b == c: w = F(1, 3)
            elif a == c and b == 0: w = F(1, 2)
            h += w
        a += 1
    return h
r3 = pw(theta(400), 3, 400)
OUT['gauss_r3_eq_12(H(4n)-2H(n))_n<400'] = all(r3[n] == 12*(H(4*n) - 2*H(n)) for n in range(1, 400))
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'check_bridge.json'), 'w'), indent=1)
for k, v in OUT.items(): print(k, '=>', v)
