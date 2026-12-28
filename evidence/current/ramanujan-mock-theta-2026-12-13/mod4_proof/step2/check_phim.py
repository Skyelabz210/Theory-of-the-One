import sys; sys.path.insert(0, '.')
from lseries import L, mfun
T = 60
def eul_phim(T):
    tot = [0]*(T+1)
    n = 1
    while n <= T:
        s = [0]*(T+1); s[n] = 1
        for i in range(1, 2*n):                 # (-q;q)_{2n-1}
            for e in range(T, i-1, -1): s[e] += s[e-i]
        for i in range(n):                      # 1/(q;q^2)_n
            k = 2*i + 1
            for e in range(k, T+1): s[e] += s[e-k]
        tot = [a+b for a, b in zip(tot, s)]; n += 1
    return tot
ph = eul_phim(T)
def etaq(spec, T):
    s = [0]*(T + 1); s[0] = 1
    for d, r in spec.items():
        for _ in range(abs(r)):
            m = d
            while m <= T:
                if r > 0:
                    for i in range(T, m - 1, -1): s[i] -= s[i - m]
                else:
                    for i in range(m, T + 1): s[i] += s[i - m]
                m += d
    return s
P = [0] + etaq({6: 6, 2: -2, 3: -3}, T)[:T]
m = mfun(1, 1, 3, 1, 1, T)
print("phi_- Euler:", ph[:15])
print("-m - P     :", [-m.coef(k) - P[k] for k in range(15)])
A = -mfun(-1, 1, 4, 1, 2, 3*T+5)
E = [0] + etaq({6: 2, 4: 8, 1: -2, 3: -1, 2: -10}, T)[:T]
print("U3 A(-q)   :", [A.coef(3*k) for k in range(15)])
print("phi- - 4E  :", [ph[k] - 4*E[k] for k in range(15)])
from fractions import Fraction as Fr
Ep = [Fr(ph[k] - A.coef(3*k)) / 4 for k in range(T + 1)]
print("E' := (phi_- - U3 A(-q))/4:", [int(x) if x.denominator == 1 else x for x in Ep[:15]])
print("E         :", E[:15])
from prodexp import prod_exponents, period
c, b = prod_exponents([int(x) for x in Ep[1:]], 40)
print("E'/q product: const", c, "exponents", [int(x) if x.denominator == 1 else x for x in b[:30]], "period", period(b))
