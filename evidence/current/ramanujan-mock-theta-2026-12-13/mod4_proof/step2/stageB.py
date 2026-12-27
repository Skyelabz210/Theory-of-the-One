import sys; sys.path.insert(0, '.')
from lseries import *
from prodexp import *
exec(open('stageA.py').read().split("AL0 =")[0].split("th4 = jfun")[0])
T = int(sys.argv[1])
th4 = jfun(1, 1, 2, T); N0 = cone_partner(0, T); N1 = cone_partner(1, T)
Psi0 = N0 / th4; Psi1 = N1 / th4
# triangular cube
tri = [0]*(16*T+10); n = 0
while n*(n+1)//2 < len(tri): tri[n*(n+1)//2] = 1; n += 1
def mulc(a, b, n):
    o = [0]*n
    for i, x in enumerate(a[:n]):
        if x:
            for j in range(0, n-i):
                if b[j]: o[i+j] += x*b[j]
    return o
LEN = 15*(T//2) + 30
t2 = mulc(tri, tri, LEN); t3 = mulc(t2, tri, LEN)
K = T//2 - 2
P0odd = [Psi0.coef(2*k+1) for k in range(K+1)]
Tt0 = [t3[15*k+7] for k in range(K+1)]
print("psi0 odd m: Psi0(2k+1) + t3(15k+7) == 0 mod 4:", all((x+y) % 4 == 0 for x, y in zip(P0odd, Tt0)))
print("  Psi0(2k+1):", P0odd[:20]); print("  t3(15k+7):", Tt0[:20])
c, b = prod_exponents(P0odd, K); print("  Psi0 odd part as product: c =", c, "period", period(b), "b:", [int(x) if x.denominator == 1 else x for x in b[:60]])
c, b = prod_exponents(Tt0, K); print("  t3(15k+7) as product: c =", c, "period", period(b), "b:", [int(x) if x.denominator == 1 else x for x in b[:60]])
# psi1: even m -> M = 120k+11 = 8(15k+1)+3
P1ev = [Psi1.coef(2*k) for k in range(K+1)]; Tt1 = [t3[15*k+1] for k in range(K+1)]
print("psi1 even m: Psi1(2k) + t3(15k+1) == 0 mod 4:", all((x+y) % 4 == 0 for x, y in zip(P1ev, Tt1)))
print("  Psi1(2k):", P1ev[:20]); print("  t3(15k+1):", Tt1[:20])
c, b = prod_exponents(P1ev, K); print("  Psi1 even part product: c =", c, "period", period(b), "b:", [int(x) if x.denominator == 1 else x for x in b[:60]])
