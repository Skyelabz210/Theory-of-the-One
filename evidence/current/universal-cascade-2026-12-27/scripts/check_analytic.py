"""Propositions 13 and 14: exact enclosures (integer-endpoint intervals, outward only) and exact-rational ratio data."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from math import isqrt
from qseries import *
OUT = {}
D = 10**70                                   # interval endpoints are Fractions with denominator D, widened outward
def lo(x): return F((x.numerator*D)//x.denominator, D)
def hi(x): return F(-((-x.numerator*D)//x.denominator), D)
def iv(a, b): return (lo(a), hi(b))
def imul(x, y):
    ps = [x[0]*y[0], x[0]*y[1], x[1]*y[0], x[1]*y[1]]; return iv(min(ps), max(ps))
def iadd(x, y): return (x[0]+y[0], x[1]+y[1])
def iinv(x): assert x[0] > 0; return iv(1/x[1], 1/x[0])
def dec(x, k=30):
    s = '-' if x < 0 else ''; x = abs(x); ip = x.numerator//x.denominator; fr = x - ip
    return s + str(ip) + '.' + str((fr*10**k).numerator//(fr*10**k).denominator).zfill(k)
# pi by Machin, alternating partial sums bracket arctan
def atan_iv(x, n=60):
    S = F(0); terms = []
    for k in range(n):
        S += F((-1)**k)*x**(2*k+1)/(2*k+1); terms.append(S)
    a, b = terms[-1], terms[-2]
    return (min(a, b), max(a, b))
a5, a239 = atan_iv(F(1, 5)), atan_iv(F(1, 239))
PI = iv(16*a5[0]-4*a239[1], 16*a5[1]-4*a239[0])
OUT['pi_enclosure'] = [dec(PI[0], 40), dec(PI[1], 40)]
# e^{x} for x in PI, Taylor with remainder bound (x <= 4, n = 120: remainder <= 2*x^(n+1)/(n+1)!)
def exp_iv(x, n=140):
    S = F(1); term = F(1)
    for k in range(1, n+1):
        term = lo(term*x/k) if True else term; S += term
    # lower bound: partial sum with lowered terms; upper: same + generous remainder
    up = S + F(n+1) * 0
    S2 = F(1); term = F(1)
    for k in range(1, n+1):
        term = hi(term*x/k); S2 += term
    rem = hi(2*term*x/(n+1))
    return S, S2 + rem
ePlo, _ = exp_iv(PI[0]); _, ePhi = exp_iv(PI[1])
Q0 = iinv((lo(ePlo), hi(ePhi)))              # e^{-pi}
OUT['e^-pi_enclosure'] = [dec(Q0[0], 40), dec(Q0[1], 40)]
# theta(q) = 1 + 2 sum q^{n^2}, q theta'(q) = 2 sum n^2 q^{n^2}; terms positive increasing in q
def th_iv(Q, nmax=12):
    def at(q):
        p = F(1); tsum = F(1); dsum = F(0)
        for n in range(1, nmax+1):
            qq = lo(q**(n*n)) if q == Q[0] else hi(q**(n*n))
            tsum += 2*qq; dsum += 2*n*n*qq
        return tsum, dsum
    t0, d0 = at(Q[0]); t1, d1 = at(Q[1])
    tail = F(2)*Q[1]**((nmax+1)**2)*4*(nmax+1)**2      # crude bound on the remaining terms (q < 1/20)
    return (lo(t0), hi(t1+tail)), (lo(d0), hi(d1+tail))
TH, DTH = th_iv(Q0)
L = imul((2*DTH[0], 2*DTH[1]), iinv(TH))          # q A'/A = 2 q theta'/theta
TARGET = iinv((2*PI[0], 2*PI[1]))                  # 1/(2 pi)
OUT['qA\'/A_at_e^-pi'] = [dec(L[0], 40), dec(L[1], 40)]
OUT['1/(2pi)'] = [dec(TARGET[0], 40), dec(TARGET[1], 40)]
diff_hi = max(abs(L[1]-TARGET[0]), abs(L[0]-TARGET[1]))
OUT['|qA\'/A - 1/(2pi)| <= '] = dec(diff_hi, 40)
OUT['agree_to_digits'] = len(str(int(1/diff_hi))) - 1
A0 = imul(TH, TH)
OUT['A(e^-pi)=theta^2'] = [dec(A0[0], 30), dec(A0[1], 30)]
OUT['theta3(e^-pi)'] = [dec(TH[0], 30), dec(TH[1], 30)]
# ---- ratio data, exact rationals ----
N = 201; J = 200
A, t = basis(N); TP = tpowers(t, J, N)
def u(s): return in_t(shift(pw(A, -s, N), 1, N), TP, J)
u0 = u(0)
OUT['u_{j+1}/u_j(0)'] = {j: dec(F(u0[j+1], u0[j]), 4) for j in [10, 20, 30, 39, 60, 100, 150, 199]}
OUT['64(1-3/(2j))'] = {j: dec(64*(1-F(3, 2*j)), 4) for j in [10, 20, 30, 39, 40, 60, 100, 150, 199]}
# prediction A0^{-s}(1 - s L): enclosure
def pred(s):
    a = (F(1), F(1))
    for _ in range(abs(s)): a = imul(a, iinv(A0) if s > 0 else A0)
    b = (1 - s*L[1], 1 - s*L[0]) if s > 0 else (1 - s*L[0], 1 - s*L[1])
    return imul(a, b)
rat = {}
for s in [6, 9, 11, -3, 20]:
    us = u(s); P = pred(s)
    r = {j: F(us[j], u0[j]) for j in range(2, J+1)}
    # second-order Richardson in 1/j: R2_j = (j^2 r_j - 2 (j-1)^2 r_{j-1} + (j-2)^2 r_{j-2})/2
    rich = {j: (j*j*r[j] - 2*(j-1)**2*r[j-1] + (j-2)**2*r[j-2])/2 for j in [100, 150, 200]}
    rat[s] = {'prediction': dec(P[0], 12), 'j=20': dec(r[20], 6), 'j=30': dec(r[30], 6), 'j=40': dec(r[40], 6),
              'j=100': dec(r[100], 6), 'j=200': dec(r[200], 6),
              'richardson2_j=200': dec(rich[200], 12),
              '|richardson-pred|': dec(abs(rich[200]-P[0]), 12)}
OUT['prop14_ratios'] = rat
# u_j(0)^2 j^3 / 64^(2j) -> C^2 with C = pi^(3/2) e^-pi / (4 K^2), K = K(1/sqrt2) = pi/(2 agm(1, 1/sqrt 2))
def agm_iv():
    S = 10**60
    a0 = S; b0 = isqrt(S*S//2)        # 1/sqrt2 floor
    # lower/upper chains with directed integer square roots
    al, bl = a0, b0; ah, bh = a0, b0+1
    for _ in range(12):
        al, bl = (al+bl)//2, isqrt(al*bl)
        ah, bh = -((-(ah+bh))//2), isqrt(ah*bh)+1
    return F(bl, S), F(ah, S)        # agm in [bl, ah]
G = agm_iv()
K = iv(PI[0]/(2*G[1]), PI[1]/(2*G[0]))
PI3 = imul(imul(PI, PI), PI)
C2 = imul(imul(PI3, imul(Q0, Q0)), iinv(imul((16*K[0]**4, 16*K[1]**4), (F(1), F(1)))))
OUT['C^2_enclosure'] = [dec(C2[0], 10), dec(C2[1], 10)]
cj = {j: F(u0[j]**2*j**3, 64**(2*j)) for j in range(2, J+1)}
r2 = (200*200*cj[200] - 2*199*199*cj[199] + 198*198*cj[198])/2
OUT['u_j(0)^2 j^3/64^(2j)'] = {j: dec(cj[j], 8) for j in [50, 100, 200]}
OUT['richardson2_C^2_j=200'] = dec(r2, 8)
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'check_analytic.json'), 'w'), indent=1)
for k, v in OUT.items(): print(k, '=>', v)
