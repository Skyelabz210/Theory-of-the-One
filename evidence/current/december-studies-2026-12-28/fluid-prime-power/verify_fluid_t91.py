"""Independent exact check of Theorem 9.1 (noninjective D1Q3 step) from the
step-2063 fluid paper, eqs (q) and (stream). Fractions only, no floats."""
from fractions import Fraction as F
from math import gcd
from functools import reduce
b = F(10000)
def step(d, J):
    rho = [b + x for x in d]
    g = [J[i]**2 / (2*rho[i]) for i in range(3)]
    q = [(d[i] - 3*J[i]) / 6 + g[i] for i in range(3)]
    S = lambda z: [z[-1], z[0], z[1]]          # (Sz)_i = z_{i-1}
    Si = lambda z: [z[1], z[2], z[0]]          # (S^-1 z)_i = z_{i+1}
    SJ, Sq, Siq = S(J), S(q), Si(q)
    d2 = [d[i] + (SJ[i] - J[i]) + (Sq[i] + Siq[i] - 2*q[i]) for i in range(3)]
    J2 = [SJ[i] + (Sq[i] - Siq[i]) for i in range(3)]
    return d2, J2, rho
D = 7
x = ([30000, 30000, -60000], [-50000, 50000, 0])
y = ([-45000, -45000, 90000], [25000, -25000, 0])
out = {}
for name, (n, m) in (("x", x), ("y", y)):
    d = [F(v, D) for v in n]; J = [F(v, D) for v in m]
    d2, J2, rho = step(d, J)
    R = [int(bD) for bD in (10000*D + v for v in n)]
    prim = reduce(gcd, n + m + [D])
    out[name] = (d2, J2)
    print(f"{name}: R=bD+n={R} product={R[0]*R[1]*R[2]} gcd(7-tuple)={prim} sum d={sum(d)} sum J={sum(J)} rho>0={all(r>0 for r in rho)}")
    print(f"   d'={[str(v) for v in d2]}  J'={[str(v) for v in J2]}")
print("inputs distinct:", x != y, "| outputs identical:", out["x"] == out["y"])
d2, J2 = out["x"]
den = reduce(lambda a, c: a*c // gcd(a, c), [v.denominator for v in d2 + J2])
print("common output denominator (lcm of reduced):", den)
print("density numerators/1e17 at 4.2e15 denominator:", [str((b + v) * 4200000000000000 / 10**17) for v in d2])
print("momentum numerators/1e17 at 4.2e15 denominator:", [str(v * 4200000000000000 / 10**17) for v in J2])
qq = F(2); A = 3*b*(qq + 1/qq) / (2*(qq**2 + 1 + 1/qq**2))
print(f"q=2: A={A}, r+=Aq={A*qq}, r-=A/q={A/qq}; witness bit sign(r-A): x {'+' if F(100000,7)>A else '-'}, y {'+' if F(25000,7)>A else '-'}")
# Prop (affine wall) arithmetic at 7^5
v = [169, 13497, 14820]; m5 = 7**5
print(f"affine wall: second difference mod 7^5 = {(v[2]-2*v[1]+v[0]) % m5}, 2*7^4 = {2*7**4}")
