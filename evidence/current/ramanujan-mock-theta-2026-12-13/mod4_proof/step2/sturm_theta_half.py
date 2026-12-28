"""Piece 2: U_{5,2}(E24) == -E rho (mod 4) and U_{5,0}(E24) == E/rho (mod 4), proved by Sturm's bound on Gamma1(60).
f0 = U_{5,2}(E24)/D0 + 1, D0 = E rho W;  f1 = U_{5,0}(E24)/D1 - 1, D1 = (E/rho) W;  W = J1^4/J2^2 == 1 (mod 4).
Each term of U_{5,r}(E24) (exact Laurent polynomial, dissect5.py) divided by D is checked to be a modular function on
Gamma1(60) (Robins' conditions, and the q-power offsets agree), so f is one. Phi = Delta(tau)^n clears its poles at
every cusp; Phi f is then in M_{12n}(Gamma1(60)) with integer coefficients, and Sturm's bound is n * [SL2(Z):Gamma1(60)] = 2304 n.
Phi f == 0 (mod 4) through that bound gives f == 0 (mod 4) entirely (Sturm mod 2 twice), hence the congruence."""
import sys, json; sys.path.insert(0, '.')
from fractions import Fraction as Fr
from geneta import *
from closed_forms_lib import prod_series, J, Rfac
import numpy as np
N = 60
C = cusps_gamma1(N)
comp = {int(r): {tuple(k): v for k, v in lst} for r, lst in json.load(open("U5_components.json")).items()}
def Jd(d, p): return {(d, 0): Fr(p, 2)}
def Rd(d, p): return {(5*d, d): Fr(p), (5*d, 2*d): Fr(-p)}
def qo_J(d, p): return Fr(d*p, 24)
pre = mul(mul(mul(Jd(15, 3), Jd(10, 2)), Jd(5, 10)), Jd(1, -12))
pre_qo = qo_J(15, 3) + qo_J(10, 2) + qo_J(5, 10) + qo_J(1, -12)
def term(a, b, c, e):
    F = mul(mul(mul(pre, Rd(1, a)), Rd(2, b)), Rd(3, c))
    qo = q_order(F)
    return F, e - qo
results = []
for r, sgnR, name in ((2, 1, "psi0 odd m: U_(5,2)(E24) == -E*rho"), (0, -1, "psi1 even m: U_(5,0)(E24) == E/rho")):
    D = mul(mul(mul(mul(mul(Jd(2, 1), Jd(3, 2)), Jd(5, 1)), Jd(6, -1)), Rd(1, sgnR)), {})
    D_off = 0 - q_order(D)
    assert weight(D) == Fr(3, 2)
    need = {}
    ok_all = True
    for (a, b, c, e), v in comp[r].items():
        F, off = term(a, b, c, e)
        ratio = mul(F, D, -1)
        if off != D_off or not robins(ratio, N) or weight(ratio) != 0:
            ok_all = False; print("term fails:", (a, b, c, e), off, D_off, robins(ratio, N)); break
        for (ca, cc, h) in C:
            o = order_at(ratio, ca, cc, h)
            need[(ca, cc, h)] = min(need.get((ca, cc, h), 0), o)
    # constant term +-1 has order 0 everywhere (already min with 0)
    nmax = 0
    for (ca, cc, h), o in need.items():
        k = (-o + h - 1)//h if o < 0 else 0      # Delta has order h at a cusp of width h
        k = -((o) // h) if o < 0 else 0
        nmax = max(nmax, int(k))
    n = nmax
    B = 2304*n
    print(name, "| every term / D is a modular function on Gamma1(60):", ok_all, "| Delta power n =", n, "| weight", 12*n, "| Sturm bound", B)
    # numeric part mod 4 (exact ring arithmetic mod 4; D has constant term 1)
    L = B + 50
    E24 = prod_series([J(3, 3), J(2, 2), J(1, -2)], 5*L + 5)
    U = np.array([E24[5*k + r] % 4 for k in range(L)], dtype=np.int64)
    Ds = np.array(prod_series([J(2, 1), J(3, 2), J(5, 1), J(6, -1)] + Rfac(1, sgnR), L), dtype=np.int64) % 4
    # invert Ds mod 4
    inv = np.zeros(L, dtype=np.int64); inv[0] = 1
    for i in range(1, L):
        inv[i] = (-int(np.dot(Ds[1:i+1], inv[i-1::-1]))) % 4
    def mulm(x, y):
        out = np.zeros(L, dtype=np.int64)
        nz = np.nonzero(x)[0]
        for i in nz: out[i:] = (out[i:] + x[i]*y[:L-i]) % 4
        return out
    f = mulm(U, inv); f[0] = (f[0] + sgnR) % 4
    Phi = np.array(prod_series([J(1, 24*n)], L), dtype=np.int64) % 4     # q^{-n} Delta^n; the shift q^n does not change the check
    g = mulm(f, Phi)
    zero = not np.any(g[:B+1] % 4)
    print("   Phi*f == 0 (mod 4) through the bound:", zero, "| f == 0 (mod 4) through the bound:", not np.any(f[:B+1] % 4))
    results.append((name, ok_all, n, B, zero))
open("sturm_theta_half_out.txt", "w").write("\n".join(str(x) for x in results) + "\n")
