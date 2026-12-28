"""Exact 5-dissection of E24 = J3^3 J2^2 / J1^2 (Chen-Garvan (2.6): coefficients are H(24n+11)) via Ramanujan's
identities, with R(q) := rho(q) = (q,q^4;q^5)/(q^2,q^3;q^5):
   (I)  J1 = J25 (R5^-1 - q - q^2 R5)
   (II) 1/J1 = J25^5/J5^6 (R5^-4 + q R5^-3 + 2q^2 R5^-2 + 3q^3 R5^-1 + 5q^4 - 3q^5 R5 + 2q^6 R5^2 - q^7 R5^3 + q^8 R5^4)
   R5 = R(q^5), and (I) at q -> q^2, q^3 for J2, J3.
Both identities are checked here exactly; the U_{5,r} components are then exact Laurent polynomials in
R1 = R(q), R2 = R(q^2), R3 = R(q^3) times J15^3 J10^2 J5^10 / J1^12."""
import sys; sys.path.insert(0, '.')
from closed_forms_lib import *
n = 400
# check (I), (II)
R5 = prod_series(Rfac(5, 1), n); iR5 = prod_series(Rfac(5, -1), n)
J1 = prod_series([J(1, 1)], n); J25 = prod_series([J(25, 1)], n)
rhs = [0]*n
for i in range(n): rhs[i] += iR5[i]
rhs[1] -= 1
for i in range(n-2): rhs[i+2] -= R5[i]
print("(I) J1 == J25 (R5^-1 - q - q^2 R5):", mul(J25, rhs, n) == J1)
iJ1 = prod_series([J(1, -1)], n)
poly = {(-4, 0): 1, (-3, 1): 1, (-2, 2): 2, (-1, 3): 3, (0, 4): 5, (1, 5): -3, (2, 6): 2, (3, 7): -1, (4, 8): 1}
Rp = {p: prod_series(Rfac(5, p), n) for p in range(-4, 5)}
acc = [0]*n
for (p, e), c in poly.items():
    for i in range(n-e): acc[i+e] += c*Rp[p][i]
pref = prod_series([J(25, 5), J(5, -6)], n)
print("(II) 1/J1 == J25^5/J5^6 * (...):", mul(pref, acc, n) == iJ1)
# symbolic expansion: monomials (i5, i10, i15, e) -> coefficient
def smul(A, B):
    o = {}
    for (a1, a2, a3, ae), x in A.items():
        for (b1, b2, b3, be), y in B.items():
            k = (a1+b1, a2+b2, a3+b3, ae+be); o[k] = o.get(k, 0) + x*y
    return {k: v for k, v in o.items() if v}
L1 = {(-1, 0, 0, 0): 1, (0, 0, 0, 1): -1, (1, 0, 0, 2): -1}       # J1/J25
L2 = {(0, -1, 0, 0): 1, (0, 0, 0, 2): -1, (0, 1, 0, 4): -1}       # J2/J50
L3 = {(0, 0, -1, 0): 1, (0, 0, 0, 3): -1, (0, 0, 1, 6): -1}       # J3/J75
IP = {(p, 0, 0, e): c for (p, e), c in poly.items()}               # (1/J1) / (J25^5/J5^6)
X = smul(smul(smul(L3, L3), L3), smul(L2, L2)); X = smul(X, smul(IP, IP))
# E24 = J75^3 J50^2 (J25^5/J5^6)^2 * X ;  U_{5,r}: keep e == r mod 5, e -> (e - r)/5, J_{5d} -> J_d, R_{5d} -> R_d
import json
comp = {}
for r in range(5):
    comp[r] = {(a, b, c, (e - r)//5): v for (a, b, c, e), v in X.items() if e % 5 == r}
json.dump({str(r): [[list(k), v] for k, v in comp[r].items()] for r in comp}, open("U5_components.json", "w"))
# numeric check of U_{5,r} formula against E24 directly
N2 = 150
E24 = prod_series([J(3, 3), J(2, 2), J(1, -2)], 5*N2 + 10)
pre = prod_series([J(15, 3), J(10, 2), J(5, 10), J(1, -12)], N2)
for r in (0, 2):
    acc = [0]*N2
    for (a, b, c, e), v in comp[r].items():
        if e < 0: raise SystemExit("negative exponent")
        t = prod_series(Rfac(1, a) + Rfac(2, b) + Rfac(3, c), N2)
        for i in range(N2 - e): acc[i+e] += v*t[i]
    U = mul(pre, acc, N2)
    print(f"U_(5,{r})(E24) == J15^3 J10^2 J5^10/J1^12 * Laurent poly:", U == [E24[5*k + r] for k in range(N2)], " terms:", len(comp[r]))
