"""Even half: Psi0(2k) vs -(-1)^k N_A(15k) (Chen-Garvan: N_A(n) == (-1)^(n+1) H(8n-1)), and psi1 odd half
Psi1(2k+1) vs (-1)^k N_A(15k+9). Residuals R = Psi_part - target: are they 4 * (a product with periodic exponents)?
Also the odd half: (U_{5,r} E24 - Psi part)/4."""
import sys; sys.path.insert(0, '.')
from lseries import *
from prodexp import *
from fractions import Fraction as Fr
exec(open('stageB2.py').read().split("for name, Psi, par, r in")[0])
LA = 15*K + 20
def eul_A(T):
    tot = [0]*(T+1); n = 0
    while n+1 <= T:
        t = [0]*(T+1); t[n+1] = 1
        for i in range(1, n+1):
            for e in range(T, 2*i-1, -1): t[e] += t[e-2*i]
        for i in range(0, n+1):
            k = 2*i+1
            for e in range(k, T+1): t[e] += t[e-k]
        tot = [x+y for x, y in zip(tot, t)]; n += 1
    return tot
A = [int(x) for x in (-mfun(1, 1, 4, 1, 2, LA)).intlist(0, LA)]   # H-M (4.1), checked against the Eulerian A in test_m.py
def show(name, R):
    ok = all(x % 4 == 0 for x in R)
    print(name, "residual == 0 mod 4:", ok, " first:", R[:16])
    if ok:
        Y = [x//4 for x in R]
        i0 = next((i for i, x in enumerate(Y) if x), None)
        if i0 is None: print("   residual is exactly 0"); return
        c, b = prod_exponents(Y[i0:], min(120, len(Y)-i0-1))
        print("   residual/4 = q^%d *" % i0, c, "* product, period", period(b), [int(x) if x.denominator == 1 else x for x in b[:40]])
R0e = [int(Psi0.coef(2*k)) + (-1)**k * A[15*k] for k in range(K+1)]      # Psi0(2k) - ( -(-1)^k N_A(15k) )
R0e[0] = 0
show("psi0 even m", R0e)
R1o = [int(Psi1.coef(2*k+1)) - (-1)**k * A[15*k+9] for k in range(K+1)]
show("psi1 odd m", R1o)
P0 = [int(Psi0.coef(2*k+1)) for k in range(K+1)]; U0 = [E24[5*k+2] for k in range(K+1)]
show("psi0 odd m (U_5 E24 - Psi)", [u - p for u, p in zip(U0, P0)])
P1 = [int(Psi1.coef(2*k)) for k in range(K+1)]; U1 = [E24[5*k] for k in range(K+1)]
show("psi1 even m (U_5 E24 - Psi)", [u - p for u, p in zip(U1, P1)])
