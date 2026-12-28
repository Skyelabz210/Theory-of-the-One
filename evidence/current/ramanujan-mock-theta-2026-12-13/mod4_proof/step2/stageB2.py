import sys; sys.path.insert(0, '.')
from lseries import *
from prodexp import *
exec(open('stageA.py').read().split("AL0 =")[0].split("th4 = jfun")[0])
T = int(sys.argv[1]) if len(sys.argv) > 1 else 160
th4 = jfun(1, 1, 2, T); N0 = cone_partner(0, T); N1 = cone_partner(1, T)
Psi0 = N0 / th4; Psi1 = N1 / th4
K = T//2 - 2
def etaprod(spec, n):   # spec: {d: r} -> prod (q^d;q^d)^r, ints, length n
    s = [0]*n; s[0] = 1
    for d, r in spec.items():
        for _ in range(abs(r)):
            for k in range(d, n, d):
                if r > 0:
                    for i in range(n-1, k-1, -1): s[i] -= s[i-k]
                else:
                    for i in range(k, n): s[i] += s[i-k]
    return s
LEN = 5*K + 10
E24 = etaprod({3: 3, 2: 2, 1: -2}, LEN)
import cypari2; pari = cypari2.Pari()
from fractions import Fraction
print("check (2.6): E24 coeff == H(24n+11):", all(E24[n] == int(Fraction(str(pari.qfbhclassno(24*n+11)))) for n in range(40)))
for name, Psi, par, r in (("psi0 odd m", Psi0, 1, 2), ("psi1 even m", Psi1, 0, 0)):
    P = [int(Psi.coef(2*k+par)) for k in range(K+1)]
    U = [E24[5*k+r] for k in range(K+1)]
    print(name, ": Psi == U_{5,%d}(E24) mod 4:" % r, all((x-y) % 4 == 0 for x, y in zip(P, U)))
    c, b = prod_exponents(U, K); print("   U_5 E24 as product: c =", c, "period", period(b), [int(x) if x.denominator == 1 else x for x in b[:30]])
    c, b = prod_exponents(P, K); print("   Psi part as product: c =", c, "period", period(b), [int(x) for x in b[:30]])
    # ratio U / P
    from fractions import Fraction as Fr
    ratio = [Fr(0)]*(K+1)
    for i in range(K+1):
        ratio[i] = (Fr(U[i]) - sum(ratio[j]*P[i-j] for j in range(i))) / P[0]
    print("   U/P:", [int(x) if x.denominator == 1 else x for x in ratio[:30]])
    c, b = prod_exponents(ratio, K); print("   U/P product: c =", c, "period", period(b), [int(x) if x.denominator == 1 else x for x in b[:30]])
