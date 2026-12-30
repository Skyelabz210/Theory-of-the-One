# Pure integer arithmetic used to write the N4b prereg (no contract module). Rung moduli P_t and their shared factors with the view moduli.
from math import gcd
M = 30030
views = [260, 365, 584, 819, 242, 1332, 23, 37, 17, 19, 30029]
P = [M]
for _ in range(9):
    P.append(P[-1] * (P[-1] + 1))
for t in range(0, 10):
    sh = {m: gcd(m, P[t] - 1) for m in views if gcd(m, P[t] - 1) > 1}
    sh2 = {m: gcd(m, P[t] + 1) for m in views if gcd(m, P[t] + 1) > 1}
    print("t=%d digits(P_t)=%d  P_t mod 19=%d  gcd(M,P_t-1)=%d  shared(P_t-1)=%s  shared(P_t+1)=%s" % (t, len(str(P[t])), P[t] % 19, gcd(M, P[t] - 1), sh, sh2))
# rung of 10^n by the contract's rule, restated
def rung(x):
    Pq, t = M, 0
    while not (-(Pq // 2) < x // Pq < Pq // 2):
        Pq *= Pq + 1; t += 1
    return t
ns = (9,12,15,18,21,27,33,40,50,60,70,80,100,120,140,150,200,250,280,300,400,500,570,600,800,1000,1140,1200,1500,2000,2280)
print({n: rung(10 ** n) for n in ns})
